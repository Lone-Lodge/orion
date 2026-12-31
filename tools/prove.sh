#!/usr/bin/env bash
# prove.sh - the gates on this machine, and the answer kept on GitHub beside the commit it is about.
#
#   bash tools/prove.sh            # what is pushed here, joined with the newest dev: what it touches
#   bash tools/prove.sh all        # the same, every gate
#   bash tools/prove.sh dev        # dev itself: what came since it was last green on this system
#   bash tools/prove.sh dev all    # dev itself, every gate
#   bash tools/prove.sh answer <commit> "gates on Linux"    # success, failure, or nothing
#
# Once the repository is private GitHub's machines cost money, so they stand still and this is
# what tools/cl.sh merge asks for. It works in a folder of its own beside this one, as GitHub does:
# nothing that is not pushed can make it green, and one may go on writing meanwhile.
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
REPO="${GITHUB_REPOSITORY:-Lone-Lodge/orion}"
case "$(uname -s)" in MINGW*|MSYS*|CYGWIN*) here=Windows ;; Darwin) here=Mac ;; *) here=Linux ;; esac
die() { echo "prove: $*" >&2; exit 1; }
answer() { gh api "repos/$REPO/commits/$1/status?per_page=100" --jq ".statuses[] | select(.context == \"$2\") | .state" | head -1 | tr -d '\r'; }

if [ "${1:-}" = answer ]; then answer "$2" "$3"; exit; fi
# Read whole before it begins: one may change this file while it runs.
main() {
dev="" all=""
for word in "$@"; do case "$word" in dev) dev=yes ;; all) all=yes ;; *) sed -n '2,8p' "$0"; exit 1 ;; esac; done

git fetch -q origin dev || die "cannot fetch dev"
base="$(git rev-parse FETCH_HEAD)"
if [ -n "$dev" ]; then
    about="$base" tree="$base" name="whole on $here"
    if [ -z "$all" ]; then
        since=""
        for commit in $(git rev-list --first-parent -n 40 "$base"); do
            [ "$(answer "$commit" "$name")" != success ] || { since="$commit"; break; }
        done
        [ "$since" != "$base" ] || { echo "prove: dev is green on $here already, ${base:0:8}"; exit 0; }
        base="$since"
        [ -n "$base" ] || { echo "prove: no green dev on $here to go from, so every gate"; all=yes; }
    fi
else
    about="$(git rev-parse HEAD)"
    [ -n "$(git branch -r --contains "$about" 2>/dev/null)" ] || die "push first: the answer lies beside a commit on GitHub"
    [ -z "$(git status --porcelain --untracked-files=no)" ] || echo "prove: what is not committed here is left out"
    joined="$(git merge-tree --write-tree "$base" "$about")" || die "it clashes with dev: take dev in first"
    tree="$(git commit-tree "$joined" -p "$base" -p "$about" -m "as dev would be")" || die "cannot join it with dev"
    name="gates on $here"; [ -z "$all" ] || name="whole on $here"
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

began=$SECONDS state=success
(cd "$room" && bash tools/bootstrap.sh --no-tests > dist/bootstrap.log 2>&1) || { tail -20 "$room/dist/bootstrap.log"; state=failure; }
if [ $state = success ]; then
    if [ -n "$all" ]; then (cd "$room" && bash tools/gates.sh); else (cd "$room" && bash tools/gates.sh --touched "$base"); fi || state=failure
fi
[ -n "$all" ] && what="every gate" || what="what is touched since ${base:0:8}"
keep=(-f state=$state -f context="$name" -f description="$what, $((SECONDS - began)) s")
if gh api "repos/$REPO/statuses/$about" "${keep[@]}" --jq '"prove: \(.context) \(.state), \(.description)"'; then :
else echo "prove: $name $state for $about, but GitHub did not take the answer: $what"; exit 1; fi
[ $state = success ] || { echo "logs: $room/dist/.gates/"; exit 1; }
}
main "$@"; exit
