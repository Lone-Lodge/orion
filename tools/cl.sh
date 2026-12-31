#!/usr/bin/env bash
# cl.sh - a pull request goes into `dev` as one commit, its CL, with these words:
#
#   !Update CL-494 Fix black menu while a game loads
#
#   - Menu is drawn before the world
#
#   #Build
#
# The title of the pull request is the first line, with the number or without. The points and the tags
# stand first in its text, before any heading.
#
#   bash tools/cl.sh check "title" "text"   # is it written so, and is the version what its tag says?
#   bash tools/cl.sh tags "text"            # its tags, one on each line
#   bash tools/cl.sh message 494            # the words it would go in with
#   bash tools/cl.sh merge 494              # in it goes, when GitHub's checks are green, or those of tools/prove.sh in a private repository
#   bash tools/cl.sh undo 494               # takes it back, in the files here
#   bash tools/cl.sh news                   # what is in since the changelog was last written
#   bash tools/cl.sh version minor          # raises the version and writes the news in the changelog
set -u
cd "$(dirname "$0")/.."
REPO="${GITHUB_REPOSITORY:-Lone-Lodge/orion}"

die() { echo "cl: $*" >&2; exit 1; }
plain() { printf '%s\n' "$1" | sed -E 's/^(![A-Za-z]+) CL-[0-9]+ /\1 /'; }
top() { printf '%s\n' "$1" | tr -d '\r' | sed '/^## /,$d'; }
points() { top "$1" | grep -E '^- [^[]' || true; }
tags() { top "$1" | grep -E '^#[A-Za-z][A-Za-z0-9]*( CL-[0-9]+)?( +#[A-Za-z][A-Za-z0-9]*( CL-[0-9]+)?)*[[:space:]]*$' | sed 's/ *#/\
#/g' | sed 's/[[:space:]]*$//' | grep . || true; }
version_in() { sed -n 's/^version = "\(.*\)"$/\1/p' | head -1; }

# raised 0.1.0 minor -> 0.2.0
raised() {
    local major minor patch
    IFS=. read -r major minor patch <<< "$1"
    case "$2" in
        major) echo "$((major + 1)).0.0" ;;
        minor) echo "$major.$((minor + 1)).0" ;;
        patch) echo "$major.$minor.$((patch + 1))" ;;
        *) die "a version is raised by major, minor or patch" ;;
    esac
}

check() {
    local title said tag kind="" was now
    title="$(plain "$1")"
    printf '%s\n' "$title" | grep -qE '^!(Add|Update|Del) [^a-z ]' || die "the title begins with !Add, !Update or !Del, then a capital letter: $title"
    [ "${#title}" -le 72 ] || die "the title is ${#title} characters, 72 is the most: $title"
    case "$title" in *.) die "the title ends without a full stop: $title" ;; esac
    said="$(tags "$2")"
    while IFS= read -r tag; do
        case "$tag" in
            ""|"#Build"|"#Pages"|"#Docs"|"#Slow"|"#Perf"|"#Undo CL-"*) ;;
            "#Undo") die "#Undo says what it takes back: #Undo CL-494" ;;
            "#Major"|"#Minor"|"#Patch")
                [ -z "$kind" ] || die "one of #Major, #Minor and #Patch, not two"
                kind="$(printf '%s' "${tag#\#}" | tr 'MP' 'mp')" ;;
            *) echo "$tag starts nothing: it is read as the name of a DLC" ;;
        esac
    done <<< "$said"
    if was="$(git show "${BASE:-HEAD^1}:Orbit.toml" 2>/dev/null | version_in)" && [ -n "$was" ]; then
        now="$(version_in < Orbit.toml)"
        if [ -n "$kind" ]; then
            [ "$now" = "$(raised "$was" "$kind")" ] || die "the version was $was and is $now: bash tools/cl.sh version $kind"
            grep -qF "## [$now] - " CHANGELOG.md || die "the changelog has no list for $now: bash tools/cl.sh version $kind"
        elif [ "$now" != "$was" ]; then
            die "the version went from $was to $now without #Major, #Minor or #Patch"
        fi
    fi
    # Two that both wrote in it would clash, and what they said is in their commits.
    if [ -z "$kind" ] && ! printf '%s\n' "$said" | grep -q '^#Undo ' && ! git diff --quiet "${BASE:-HEAD^1}" -- CHANGELOG.md 2>/dev/null; then
        die "CHANGELOG.md writes itself from the points of each pull request. Take yours out of it: git fetch origin dev && git checkout \"\$(git merge-base origin/dev HEAD)\" -- CHANGELOG.md"
    fi
    echo "cl: ok"
}

# GitHub holds a merge back in an open repository. In a private one it may not, so it is done here.
proved() {
    local need="bash tools/prove.sh" said
    [ "$(gh api "repos/$REPO" --jq .private)" = true ] || return 0
    said="$(printf '%s\n' "$3" | grep "^Gates on Linux: green at $1, ")"
    ! tags "$3" | grep -qx '#Slow' || { need="$need all"; said="$(printf '%s\n' "$said" | grep ', every gate, ')"; }
    [ -n "$said" ] || die "its text has no \"Gates on Linux: green\" for ${1:0:8}: $need"
    GITHUB_REPOSITORY="$REPO" bash tools/dev_is_green.sh "$2" "$3" || exit 1
}

asked() { gh api "repos/$REPO/pulls/$1" --jq "$2"; }

message() {
    local title text found
    title="$(asked "$1" .title)" && text="$(asked "$1" '.body // ""')" || die "no pull request $1"
    title="$(plain "$title")"
    echo "${title%% *} CL-$1 ${title#* }"
    found="$(points "$text")"; [ -z "$found" ] || printf '\n%s\n' "$found"
    found="$(tags "$text")"; [ -z "$found" ] || printf '\n%s\n' "$(printf '%s\n' "$found" | tr '\n' ' ' | sed 's/ $//')"
}

merge() {
    local words sha title text
    title="$(asked "$1" .title)" && text="$(asked "$1" '.body // ""')" && sha="$(asked "$1" .head.sha)" || die "no pull request $1"
    proved "$sha" "$title" "$text"
    git fetch -q origin dev "$sha" || die "cannot fetch pull request $1"
    # The version is read in what the pull request holds, and not in what lies here.
    local room; room="$(mktemp -d)"
    git worktree add -q --detach "$room/tree" "$sha" || die "cannot lay out $sha"
    # A git that runs inside a hook or a rebase names its folder in GIT_DIR.
    (cd "$room/tree" && unset GIT_DIR GIT_WORK_TREE && cp "$OLDPWD/tools/cl.sh" "$room/cl.sh" && mkdir -p tools && cp "$room/cl.sh" tools/cl.sh &&
        BASE="$(git merge-base origin/dev "$sha")" bash tools/cl.sh check "$title" "$text")
    local good=$?
    git worktree remove --force "$room/tree"; rm -rf "$room"
    [ $good = 0 ] || exit 1
    words="$(message "$1")" || exit 1
    gh api -X PUT "repos/$REPO/pulls/$1/merge" -f merge_method=squash -f sha="$sha" \
        -f commit_title="$(printf '%s\n' "$words" | head -1)" -f commit_message="$(printf '%s\n' "$words" | tail -n +3)" --jq .message
}

undo() {
    local commit
    commit="$(git log --format='%H %s' origin/dev | grep -E "^[0-9a-f]+ ![A-Za-z]+ CL-$1 " | head -1 | cut -d' ' -f1)"
    [ -n "$commit" ] || die "no CL-$1 in origin/dev"
    git revert --no-commit "$commit" || die "what came after CL-$1 leans on it: mend the files that clash"
    echo "CL-$1 is taken back in the files here. The pull request has the tag: #Undo CL-$1"
}

# news Add: the lines of what was added, the newest first, from the commits since the one that last wrote the changelog.
# That dev was mended is news to nobody who uses it.
news() {
    git log --format='%x01%s%n%b' "$(git log -1 --format=%H -- CHANGELOG.md)..HEAD" | awk -v kind="!$1" '
        function out() { if (title != "") print "- **" title "**" (said != "" ? " - " said : "") " (" number ")"; title = said = "" }
        /^\001/ { out(); sub(/^\001/, ""); if ($1 == kind && $2 ~ /^CL-[0-9]+$/ && $3 " " $4 !~ /^Mend dev/) { number = $2; title = $0; sub(/^[^ ]+ [^ ]+ /, "", title) }; next }
        /^- / && title != "" { sub(/\.$/, ""); said = said (said != "" ? ". " : "") substr($0, 3) }
        END { out() }'
}

all_news() {
    local pair found
    for pair in Add:Added Update:Changed Del:Removed; do
        found="$(news "${pair%:*}")"
        [ -z "$found" ] || printf '### %s\n%s\n\n' "${pair#*:}" "$found"
    done
}

version() {
    local was now
    was="$(version_in < Orbit.toml)"
    now="$(raised "$was" "${1:-}")" || exit 1
    [ ! -f tools/orb_versions.sh ] || bash tools/orb_versions.sh  # and each orb that has changed since the last time
    sed -i.old "s/^version = \"$was\"\$/version = \"$now\"/" Orbit.toml
    all_news > CHANGELOG.md.news
    # Under the heading that is there already, or one of its own.
    awk -v name="## [$now] - $(date +%Y-%m-%d)" '
        function rest(   i) { for (i = 1; i <= heads; i++) if (order[i] in lines) printf "%s\n%s\n", order[i], lines[order[i]]; split("", lines) }
        FILENAME != ARGV[2] { if (/^### /) { head = $0; order[++heads] = head } else if ($0 != "") lines[head] = lines[head] $0 "\n"; next }
        $0 == "## [Unreleased]" { print; print ""; print name; open = 1; next }
        open && /^## / { rest(); open = 0 }
        { print }
        open && $0 in lines { printf "%s", lines[$0]; delete lines[$0] }
        END { if (open) { print ""; rest() } }' CHANGELOG.md.news CHANGELOG.md > CHANGELOG.md.new && mv CHANGELOG.md.new CHANGELOG.md
    rm -f Orbit.toml.old CHANGELOG.md.news
    echo "$was -> $now. A line for this change itself is written by hand, for it is no commit yet."
}

case "${1:-}" in
    check) check "${2:-}" "${3:-}" ;;
    tags) tags "${2:-}" ;;
    message|merge|undo) printf '%s\n' "${2:-}" | grep -qE '^[0-9]+$' || die "$1 takes a number"; "$1" "$2" ;;
    news) all_news ;;
    version) version "${2:-}" ;;
    *) sed -n '2,20p' "$0"; exit 1 ;;
esac
