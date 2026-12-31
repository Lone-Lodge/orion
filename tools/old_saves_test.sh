#!/usr/bin/env bash
# old_saves_test.sh - what a player has saved opens in later versions, without anybody keeping a list: `orbit package` lays
# a new game of each version in `saves`, and `orbit test` opens them all.
#
#   bash tools/old_saves_test.sh
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
ORBIT="$ROOT/dist/orbit.exe"
[ -x "$ORBIT" ] || { echo "build orbit first: bash tools/build_orbit.sh"; exit 1; }
WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT
fail() { echo "old_saves_test: FAIL - $1"; [ -f said.txt ] && cat said.txt; exit 1; }
case "$(uname -s)" in MINGW*|MSYS*|CYGWIN*) here=windows ;; Darwin) here=mac ;; *) here=linux ;; esac

cd "$WORK"
"$ORBIT" new purse empty > /dev/null || fail "orbit new"
cd purse
cat > purse.or <<'END'
use engine

kept_as = "Purse test"
component coins: number
type Pocket: coins: number
singleton Purse: pockets: list of Pocket = [Pocket{coins: 3}]
END
"$ORBIT" package $here > said.txt 2>&1 || fail "orbit package stopped"
[ -f saves/0.1.save ] || fail "the version handed out left no saved game"

# A later version keeps something more, of what there are many of.
sed 's/^type Pocket: coins: number/type Pocket: coins: number, holes: number = 0/; s/coins: 3}/coins: 3, holes: 1}/' purse.or > new.txt && mv new.txt purse.or
"$ORBIT" test > said.txt 2>&1 && fail "a saved game that no longer opens was let by"
grep -q "saves/0.1.save: .Pocket.holes. is new" said.txt || fail "it does not say which, and why"

# Said once, it opens.
printf 'define kept_changes() -> list of text: ["Pocket.holes = 0"]\n' >> purse.or
"$ORBIT" test > said.txt 2>&1 || fail "a saved game does not open though the change is said"
grep -q "1 held" said.txt || fail "the saved games were not tried"
echo "old_saves_test: ok"
