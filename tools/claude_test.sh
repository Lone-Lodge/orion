#!/usr/bin/env bash
# The button that starts Claude Code: nothing is begun before it is pressed, a wish is handed over and answered, one that is
# stopped is not the next one's answer, and it ends. tests/claude/claude.or stands in for the program: nobody's account is used.
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
ORBIT="$ROOT/dist/orbit.exe"
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
cp "$ROOT"/tests/claude/*.or "$work"
cd "$work" || exit 1
fail=0
wrong() { echo "  FAIL  $1"; fail=1; }
mkdir there
for name in claude run; do "$ORBIT" build "$name.or" > build.txt 2>&1 || { cat build.txt; echo "  FAIL  $name does not build"; exit 1; }; done
exe=""; [ -f run.exe ] && exe=.exe
[ -f "run$exe" ] || { ls; echo "  FAIL  there is no program"; exit 1; }
mv "claude$exe" there/
PATH="$work/there:$PATH" ANTHROPIC_API_KEY=mine "./run$exe" > said.txt 2>&1
holds() { grep -qF -- "$1" said.txt || wrong "$2"; }
holds "before: -1 0" "something was begun before the button was pressed"
holds "signed out: Claude Code is not signed in" "it is not said that nobody is signed in"
holds 'first: 11 ["change gate at 1"] 1: open the "gate"/slowly, åäö' "the wish was not answered"
holds "works: false" "the steps are not seen while it works"
holds "after stop: 13 3: too much|" "what was stopped is taken for the next answer"
holds "off:  -1" "it does not end"
grep -q "^key:$" asked.txt || wrong "a key in the surroundings is used instead of the account"
grep -qx -- "--strict-mcp-config" asked.txt && grep -qx "mcp__orion__start,mcp__orion__watch,mcp__orion__time,mcp__orion__ask" asked.txt || wrong "it may do more than it should"
# What an AI is told of how the code is written builds, in a game as they begin.
"$ORBIT" run told.or > levers.or && "$ORBIT" new pull 3d > new.txt 2>&1 && cd pull || { cat "$work/new.txt"; wrong "there is no game to try the example in"; }
mv ../levers.or . 2>/dev/null
main=$(ls pull.or start.or 2>/dev/null | head -1)
printf '\nuse levers\n' >> "$main"
printf '\nthing lever_one:\n    at = (-5.2, 0.6, 3)\n    lever = "north"\nthing lifted_one:\n    at = (1, 0, 1)\n    lifts = (by: "north", high: 2.5, takes: 1.5)\n' >> scenes/start.scene
"$ORBIT" check > check.txt 2>&1 || { cat check.txt; wrong "the example that an AI is told does not build"; }
cd "$work" || exit 1
[ "$fail" = 0 ] && echo "  claude: a wish is handed over, answered and stopped" || cat said.txt asked.txt
exit "$fail"
