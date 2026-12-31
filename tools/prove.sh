#!/usr/bin/env bash
# prove.sh - the gates on this machine, and the answer kept on GitHub, as a line in words:
#
#   Gates on Linux: green at 28bb2d6..., what is touched, 412 s
#
#   bash tools/prove.sh            # what is pushed here, joined with the newest dev: what it touches
#   bash tools/prove.sh all        # the same, every gate
#   bash tools/prove.sh dev        # dev itself: what came since it was last green on this system
#   bash tools/prove.sh dev all    # dev itself, every gate
#   bash tools/prove.sh said       # what was last said of dev
#
# Once the repository is private GitHub's machines cost money, so they stand still and this is
# what tools/cl.sh merge asks for: the line stands in the text of the pull request, and those about
# dev in an issue called "Gates on dev". It works in a folder of its own beside this one, as GitHub does:
# nothing that is not pushed can make it green, and one may go on writing meanwhile.
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
REPO="${GITHUB_REPOSITORY:-Lone-Lodge/orion}"
case "$(uname -s)" in MINGW*|MSYS*|CYGWIN*) here=Windows ;; Darwin) here=Mac ;; *) here=Linux ;; esac
die() { echo "prove: $*" >&2; exit 1; }
board() { gh api "repos/$REPO/issues?state=open&per_page=100" --jq '.[] | select(.title == "Gates on dev") | .number' | head -1; }
text() { gh api "repos/$REPO/issues/$1" --jq '.body // ""' | tr -d '\r'; }
# keep number line: in the text of that issue or pull request, in place of what this system said before.
keep() {
    local words; words="$(text "$1")" || return 1
    words="$(printf '%s\n' "$words" | grep -v "^Gates on $here: ")"
    case "$words" in *"Gates on "*) ;; *) words="$words"$'\n' ;; esac
    gh api -X PATCH "repos/$REPO/issues/$1" -f body="$words"$'\n'"$2" --jq .html_url
}

if [ "${1:-}" = said ]; then at="$(board)"; [ -z "$at" ] || text "$at"; exit; fi
# Read whole before it begins: one may change this file while it runs.
main() {
dev="" all=""
for word in "$@"; do case "$word" in dev) dev=yes ;; all) all=yes ;; *) sed -n '6,10p' "$0"; exit 1 ;; esac; done

git fetch -q origin dev || die "cannot fetch dev"
base="$(git rev-parse FETCH_HEAD)"
if [ -n "$dev" ]; then
    about="$base" tree="$base"
    at="$(board)" || die "cannot ask GitHub"
    since="$([ -z "$at" ] || text "$at" | sed -n "s/^Gates on $here: .*green at \([0-9a-f]*\).*/\1/p")"
    if [ -z "$all" ]; then
        [ "$since" != "$base" ] || { echo "prove: dev is green on $here already, ${base:0:8}"; exit 0; }
        base="$since"
        [ -n "$base" ] || { echo "prove: no green dev on $here to go from, so every gate"; all=yes; }
    fi
else
    about="$(git rev-parse HEAD)"
    [ -n "$(git branch -r --contains "$about" 2>/dev/null)" ] || die "push first: the answer is about a commit on GitHub"
    [ -z "$(git status --porcelain --untracked-files=no)" ] || echo "prove: what is not committed here is left out"
    joined="$(git merge-tree --write-tree "$base" "$about")" || die "it clashes with dev: take dev in first"
    tree="$(git commit-tree "$joined" -p "$base" -p "$about" -m "as dev would be")" || die "cannot join it with dev"
    branch="$(git rev-parse --abbrev-ref HEAD)"
    at="$(gh api "repos/$REPO/pulls?state=open&per_page=100" --jq ".[] | select(.head.ref == \"$branch\") | .number" | head -1)"
fi

room="$(dirname "$ROOT")/.$(basename "$ROOT")-prove"
if [ -e "$room/.git" ]; then git -C "$room" checkout -q --force --detach "$tree" && git -C "$room" clean -fdq
else git worktree prune; git worktree add -q --detach "$room" "$tree"; fi || die "cannot lay it out in $room"
# The compiler that is here is most often almost the one that is wanted.
[ -x "$room/dist/orion.exe" ] || { mkdir -p "$room/dist"; cp dist/orion.exe dist/orion.made dist/orbit.exe dist/orbit.made "$room/dist/" 2>/dev/null; }

# Without a card made of software the gates that draw leave themselves out, and say they are green.
if [ $here = Linux ] && ! { ls /usr/share/vulkan/icd.d/lvp_icd* && command -v xvfb-run x86_64-w64-mingw32-gcc; } > /dev/null 2>&1; then
    # Only in a container does it help itself.
    [ "$(id -u)" = 0 ] || die "this Linux lacks packages: bash .github/actions/packages/install.sh ~/packages"
    bash "$room/.github/actions/packages/install.sh" "$HOME/packages" > "$room/dist/packages.log" 2>&1 || { tail -5 "$room/dist/packages.log"; die "the packages did not come"; }
fi

began=$SECONDS state=green
(cd "$room" && bash tools/bootstrap.sh --no-tests > dist/bootstrap.log 2>&1) || { tail -20 "$room/dist/bootstrap.log"; state=red; }
if [ $state = green ]; then
    if [ -n "$all" ]; then (cd "$room" && bash tools/gates.sh); else (cd "$room" && bash tools/gates.sh --touched "$base"); fi || state=red
fi
[ -n "$all" ] && what="every gate" || what="what is touched"
line="Gates on $here: $state at $about, $what, $((SECONDS - began)) s"
[ $state = green ] || [ -z "$dev" ] || [ -z "$since" ] || line="$line, green at $since"
echo "$line"
if [ -n "$at" ]; then keep "$at" "$line" || echo "GitHub did not take it: put that line last in the text of #$at"
elif [ -n "$dev" ]; then gh api "repos/$REPO/issues" -f title="Gates on dev" -f body="What tools/prove.sh dev said last on each system."$'\n\n'"$line" --jq .html_url || echo "GitHub did not take it: open an issue called \"Gates on dev\" with that line"
else echo "No pull request is open for $branch: put that line last in its text"; fi
[ $state = green ] || { echo "logs: $room/dist/.gates/"; exit 1; }
}
main "$@"; exit
