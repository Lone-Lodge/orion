#!/bin/bash
# Every gate under tests/ that needs a project of its own.
#
# The smoke suite is 228 single files a runner feeds to the compiler. These
# are not: each proves something about how a PROJECT is built - a keyword the
# compiler has to certify across a whole call graph, an orb boundary that only
# exists when two orbs are compiled together. They were written, they passed,
# and then nothing ran them again for a month. This script is why that stops.
set -e
ROOT=$(cd "$(dirname "$0")/.." && pwd)
ORBIT="$ROOT/dist/orbit.exe"
[ -x "$ORBIT" ] || { echo "build orbit first: bash tools/build_orbit.sh"; exit 1; }

fail=0
for dir in "$ROOT"/tests/*/; do
    [ -f "$dir/Orbit.toml" ] || continue
    name=$(basename "$dir")
    # suite is the smoke runner; tools/test.sh drives that one.
    [ "$name" = "suite" ] && continue
    if ( cd "$dir" && "$ORBIT" run src/main.or main ); then
        :
    else
        echo "  FAIL  $name"
        fail=$((fail + 1))
    fi
done

# Files that are broken in every way, handed to the program that was just built: half a second.
if [ "$(uname -s)" = Linux ]; then
    python3 "$ROOT/tests/broken_files/gate.py" || { echo "  FAIL  broken_files: a broken file"; fail=$((fail + 1)); }
fi

# On Windows a folder is held for a moment by a program that has just ended.
away() { local _; for _ in 1 2 3 4 5; do rm -rf "$1" 2>/dev/null && return 0; sleep 1; done; echo "  left behind: $1"; }

# `orbit run` stops the run before it, and nothing that only names it.
case "$(uname -s)" in
    Linux|Darwin)
        work=$(mktemp -d)
        mkdir "$work/src"
        printf 'name = "stopper"\n' > "$work/Orbit.toml"
        printf 'define main() -> number: 0\n' > "$work/src/main.or"
        bash -c 'exec -a "build/stopper_cli.exe" sleep 60' & old=$!
        bash -c 'exec -a "clang stopper_cli.o" sleep 60' & other=$!
        sleep 0.5
        ( cd "$work" && "$ORBIT" run >/dev/null 2>&1 ) || { echo "  FAIL  orbit run in a new project"; fail=$((fail + 1)); }
        if kill "$old" 2>/dev/null; then echo "  FAIL  the run before is still going"; fail=$((fail + 1)); fi
        if ! kill "$other" 2>/dev/null; then echo "  FAIL  orbit run stopped a command that only names it"; fail=$((fail + 1)); fi
        wait "$old" "$other" 2>/dev/null || true
        away "$work" ;;
esac

# A program that has not changed keeps its exe; a changed program, or an exe
# that something else wrote, is built again.
work=$(mktemp -d)
again() { ( cd "$work" && "$ORBIT" run same.or 2>&1 ) || true; }
printf 'define main() -> number:\n    print_line("one")\n    0\n' > "$work/same.or"
again > /dev/null
exe="$work/same"; [ -f "$exe" ] || exe="$work/same.exe"
sleep 1; touch "$work/mark"
[ "$(again)" = "one" ] || { echo "  FAIL  the kept exe does not run"; fail=$((fail + 1)); }
if [ "$exe" -nt "$work/mark" ]; then echo "  FAIL  an unchanged program was built again"; fail=$((fail + 1)); fi
echo spoiled > "$exe"
[ "$(again)" = "one" ] || { echo "  FAIL  an exe that was overwritten was kept"; fail=$((fail + 1)); }
sed -i.old 's/one/two/' "$work/same.or"
[ "$(again)" = "two" ] || { echo "  FAIL  a changed program was not built again"; fail=$((fail + 1)); }
away "$work"

# Runs of one program at once wait for each other's building, and a file of a project that is
# not its main one leaves the main one alone.
work=$(mktemp -d)
printf 'define main() -> number:\n    print_line("both")\n    0\n' > "$work/twice.or"
for i in 1 2 3 4; do ( cd "$work" && "$ORBIT" run twice.or > "$work/said.$i" 2>&1 || true ) & done
wait
for i in 1 2 3 4; do [ "$(tr -d '\r' < "$work/said.$i")" = "both" ] || { echo "  FAIL  runs of one program at once"; cat "$work/said.$i"; fail=$((fail + 1)); }; done
mkdir "$work/src"
printf 'name = "pair"\n' > "$work/Orbit.toml"
printf 'define main() -> number:\n    print_line("main")\n    0\n' > "$work/src/main.or"
( cd "$work" && "$ORBIT" run > said.a 2>&1 || true ) &
( cd "$work" && "$ORBIT" run twice.or > said.b 2>&1 || true ) &
wait
[ "$(tail -1 "$work/said.a" | tr -d '\r')$(tail -1 "$work/said.b" | tr -d '\r')" = "mainboth" ] || { echo "  FAIL  two files of a project at once"; cat "$work/said.a" "$work/said.b"; fail=$((fail + 1)); }
away "$work"

# With `--lib` only what is used of the toolchain's orbs is compiled, whichever way it is
# named, and all of an orb that is not the toolchain's.
work=$(mktemp -d)
mkdir -p "$work/lib/shed" "$work/own/shed"
cat > "$work/lib/shed/lib.or" <<'EOF'
public define in_a_text(n: number) -> number: n + deep(n)
define deep(n: number) -> number: n
public define as_a_value(n: number) -> number: n * 2
public define by_a_dot(n: number) -> number: n - 1
public define unused() -> number: "not a number"
EOF
printf 'use shed\n\ndefine main() -> number:\n    f = as_a_value\n    print_line("{in_a_text(2)} {f(3)} {4.by_a_dot()}")\n    0\n' > "$work/used.or"
only() { ( cd "$work" && "$ROOT/dist/orion.exe" used.or used.ll "$1" "$ROOT/orbs" --lib="$work/lib" --quiet > used.txt 2>&1 ); }
only "$work/lib" || { echo "  FAIL  what is not used of an orb is compiled"; cat "$work/used.txt"; fail=$((fail + 1)); }
{ cat "$work/lib/shed/lib.or"; echo "# mine"; } > "$work/own/shed/lib.or"
if only "$work/own"; then echo "  FAIL  a fault in an orb of one's own is not told"; fail=$((fail + 1)); fi
away "$work"

# A kit beside the orbs is there for whoever writes `use`, and never by itself. An orb with
# the same name goes first, and only what is used of a kit is compiled.
work=$(mktemp -d)
mkdir -p "$work/orbs/shed" "$work/kits/shed" "$work/kits/barn"
printf 'public define from_shed() -> number: 1\n' > "$work/orbs/shed/lib.or"
printf 'public define from_shed() -> number: "not a number"\n' > "$work/kits/shed/lib.or"
printf 'public define from_barn() -> number: 3\npublic define unused() -> number: "not a number"\n' > "$work/kits/barn/lib.or"
kit() { ( cd "$work" && "$ROOT/dist/orion.exe" "$1" out.ll "$work/orbs" "$ROOT/orbs" --lib="$work/orbs" --quiet > out.txt 2>&1 ); }
printf 'use barn\nuse shed\n\ndefine main() -> number: from_barn() + from_shed()\n' > "$work/asks.or"
printf 'define main() -> number: from_barn()\n' > "$work/silent.or"
kit asks.or || { echo "  FAIL  a kit is not found, or it goes before an orb of the same name"; cat "$work/out.txt"; fail=$((fail + 1)); }
if kit silent.or; then echo "  FAIL  a kit came without \`use\`"; fail=$((fail + 1)); fi
# A function that a field holds is called by that name, and no orb is fetched for it.
mkdir -p "$work/orbs/doer"
printf 'public define act_on(n: number) -> number: "not a number"\n' > "$work/orbs/doer/lib.or"
printf 'type Doer: act_on: function(number) -> number\n\ndefine main() -> number:\n    d = Doer{act_on: (n: number) -> number: n + 1}\n    d.act_on(2)\n' > "$work/held.or"
printf 'define main() -> number: 2.act_on()\n' > "$work/called.or"
kit held.or || { echo "  FAIL  an orb came for a function that a field holds"; cat "$work/out.txt"; fail=$((fail + 1)); }
if kit called.or; then echo "  FAIL  an orb did not come for its function"; fail=$((fail + 1)); fi
away "$work"

# A project may be several files: `use rules` is rules.or beside the program, which reads its own
# data from there. Without an Orbit.toml each file is a program of its own.
work=$(mktemp -d)
mkdir "$work/data"
printf 'eight' > "$work/data/word.txt"
printf 'use points\n\ndefine main() -> number:\n    print_line("{doubled(4)} {word()}")\n    0\n' > "$work/game.or"
printf 'use sizes\n\npublic define doubled(n: number) -> number: n * two()\npublic define word() -> text: embed "data/word.txt"\n\ndefine test_doubled():\n    require doubled(2) is 4\n' > "$work/points.or"
printf 'public define two() -> number: 2\n' > "$work/sizes.or"
if ( cd "$work" && "$ORBIT" run game.or > /dev/null 2>&1 ); then echo "  FAIL  files without a project found each other"; fail=$((fail + 1)); fi
printf 'name = "game"\n' > "$work/Orbit.toml"
[ "$( cd "$work" && "$ORBIT" run game.or 2>&1 | tail -1 | tr -d '\r' )" = "8 eight" ] || { echo "  FAIL  a project of several files does not run"; fail=$((fail + 1)); }
[ "$( cd / && "$ORBIT" run "$work/game.or" 2>&1 | tr -d '\r' )" = "8 eight" ] || { echo "  FAIL  a project of several files does not run from elsewhere"; fail=$((fail + 1)); }
( cd "$work" && "$ORBIT" test game.or 2>&1 | grep -q "^1 held" ) || { echo "  FAIL  the tests in a project's own file are not run"; fail=$((fail + 1)); }
# What the project calls something goes before what an orb does, whichever sort of thing either is.
mkdir -p "$work/orbs/pond"
printf 'public define depth() -> number: 1\npublic tide = 1\npublic wind = 1\npublic type Weather: still, wild\ntype Fish: scales: number\npublic define fish() -> number: Fish{scales: 1}.scales\npublic define at_sea(w: Weather) -> number: if w is still then 1 else 2\n' > "$work/orbs/pond/lib.or"
printf 'public define depth() -> number: 8\npublic define tide() -> number: 8\npublic wind = 8\npublic define still() -> number: 8\npublic type Fish: fins: number\n' > "$work/shore.or"
printf 'use pond\nuse shore\n\ntype Held: does: function() -> number\n\ndefine main() -> number:\n    f = tide\n    held = Held{does: still}\n    print_line("{depth()} {tide()} {f() + held.does() - 8} {wind} {still()} {Fish{fins: 8}.fins} {fish()} {at_sea(wild)}")\n    0\n' > "$work/game.or"
( cd "$work" && "$ORBIT" run game.or > said.txt 2>&1 ) || true
[ "$(tail -1 "$work/said.txt" | tr -d '\r')" = "8 8 8 8 8 8 1 2" ] || { echo "  FAIL  an orb's names go before the project's own"; cat "$work/said.txt"; fail=$((fail + 1)); }
printf 'use sound\n\ndefine main() -> number: 0\n' > "$work/game.or"
printf 'public define bark() -> number: 1\n' > "$work/sound.or"
( cd "$work" && "$ORBIT" run game.or 2>&1 | grep -q 'sound.or:1:0 - `sound` is an orb as well' ) || { echo "  FAIL  a file with an orb's name is not told of"; fail=$((fail + 1)); }
away "$work"

# What `orbit new` makes can be built as it is, and without saying which file.
work=$(mktemp -d)
for kind in "" 3d 2d; do
    game="game$kind"
    ( cd "$work" && "$ORBIT" new "$game" $kind && cd "$game" && "$ORBIT" build && "$ORBIT" web --quick && [ -f "$game.wasm" ] ) > "$work/said.txt" 2>&1 || { echo "  FAIL  a new game (${kind:-empty}) is not built"; cat "$work/said.txt"; fail=$((fail + 1)); }
done
# The second new game is the first with another name, and begins without being built. Its own code is what counts once there is some.
# No screen here, so that it ends by itself.
if [ "$(uname -s)" = Linux ]; then
    ( cd "$work" && "$ORBIT" new first && cd first && "$ORBIT" build --live ) > "$work/said.txt" 2>&1 || { echo "  FAIL  a new game is not built to be worked on"; cat "$work/said.txt"; fail=$((fail + 1)); }
    ( cd "$work" && "$ORBIT" new second && cd second && DISPLAY= WAYLAND_DISPLAY= timeout 60 "$ORBIT" run ) > "$work/said.txt" 2>&1 || true
    if [ ! -f "$work/second/build/second_cli.exe" ] || grep -q compiled "$work/said.txt"; then echo "  FAIL  a second new game is built all over again"; cat "$work/said.txt"; fail=$((fail + 1)); fi
    echo 'define wrong() -> number: "text"' >> "$work/second/second.or"
    # The limit is only for one that hangs: a busy machine takes over a minute to read all the orbs.
    if ( cd "$work/second" && DISPLAY= WAYLAND_DISPLAY= timeout 300 "$ORBIT" run ) > "$work/said.txt" 2>&1 || ! grep -q "ERROR at second.or" "$work/said.txt"; then echo "  FAIL  a new game that is changed goes on as it began"; cat "$work/said.txt"; fail=$((fail + 1)); fi
fi
# A new game says of its sounds that they are gone with their line, so it has to stand without them.
sed -i.old '/^use sounds /d' "$work/game3d/game3d.or"
( cd "$work/game3d" && "$ROOT/dist/orion.exe" game3d.or without.ll . "$ROOT/orbs" "$ROOT/kits" ) > "$work/said.txt" 2>&1 || { echo "  FAIL  a new game cannot do without its sounds"; grep ERROR "$work/said.txt"; fail=$((fail + 1)); }
if ( cd "$work" && "$ORBIT" new game 3d > /dev/null 2>&1 ); then echo "  FAIL  a new game was laid over another"; fail=$((fail + 1)); fi
if ( cd "$work" && "$ORBIT" new other 4d > /dev/null 2>&1 ) || [ -d "$work/other" ]; then echo "  FAIL  a game began from what is not there"; fail=$((fail + 1)); fi
away "$work"

# A test that answers `false` has failed.
work=$(mktemp -d)
printf 'define test_no() -> truth:\n    1 is 2\n' > "$work/t.or"
if ( cd "$work" && "$ORBIT" test t.or > /dev/null 2>&1 ); then echo "  FAIL  a test that answers false passed"; fail=$((fail + 1)); fi
sed -i.old 's/is 2/is 1/' "$work/t.or"
( cd "$work" && "$ORBIT" test t.or > /dev/null 2>&1 ) || { echo "  FAIL  a test that answers true did not pass"; fail=$((fail + 1)); }
# An `example` is asked too, and a `require` that falls says what it compared.
printf 'define twice(n: number) -> [number]:\n    example twice(2) is [2, 2]\n    example twice(3) is [6]\n    example twice(4) is [7]\n    [n, n]\ndefine main(): print_line("{twice(1)}")\n' > "$work/t.or"
( cd "$work" && "$ORBIT" test t.or 2>&1 ) > "$work/said.txt" || true
{ grep -q 't.or:3.*example twice(3) is \[6\]' "$work/said.txt" && grep -q '1 held, 2 fell' "$work/said.txt" && grep -q 'left:  \[3, 3\]' "$work/said.txt" && grep -q 'right: \[6\]' "$work/said.txt"; } || { echo "  FAIL  an example that is wrong does not say what it was"; cat "$work/said.txt"; fail=$((fail + 1)); }
# A test that takes something is called with values that are made up, and the simplest that it falls for is told. One that
# others call is a helper of theirs. Of a type with conditions, and of one that holds itself, there are only values there may be.
cat > "$work/t.or" <<'END'
type Month = 1 to 12
type Tree: node(Tree, Tree), leaf(number)
type Hero: name: text, gold: number, born: Month, bag: list of f32, at: maybe Tree

define leaves(t: Tree) -> number:
    choose t:
        leaf(_n) then 1
        node(a, b) then leaves(a) + leaves(b)

define test_every_tree(t: Tree, m: Month): require leaves(t) > 0 and m < 13
define test_rich(h: Hero, by: table of (number, text)) -> truth: h.gold < 5 or length(h.name) < 2 or length(by) > 90
define test_helped(): test_help(3)
define test_help(n: number): require n is 3
END
( cd "$work" && "$ORBIT" test t.or 2>&1 ) > "$work/said.txt" || true
{ grep -q 'with h: Hero{name: "aa", gold: 5, born: 1, bag: \[\], at: none}, by: {}' "$work/said.txt" && grep -q '2 held, 1 fell' "$work/said.txt"; } || { echo "  FAIL  values that are made up"; cat "$work/said.txt"; fail=$((fail + 1)); }
away "$work"

# What `embed beside` left beside a program is found wherever that is started from.
work=$(mktemp -d)
mkdir "$work/my notes"
printf 'a note' > "$work/my notes/one.txt"
printf 'define main() -> number:\n    print_line(file_read(embed beside "my notes/one.txt"))\n    0\n' > "$work/reads.or"
( cd "$work" && "$ORBIT" build reads.or > /dev/null 2>&1 ) || true
exe="$work/reads"; [ -f "$exe" ] || exe="$work/reads.exe"
[ "$( cd / && "$exe" | tr -d '\r' )" = "a note" ] || { echo "  FAIL  a program does not find what lies beside it"; fail=$((fail + 1)); }
away "$work"

# With --beside a page's large files lie beside it, and the program sees no difference.
work=$(mktemp -d)
cp tests/beside/* "$work"
node -e 'let n = 1; require("fs").writeFileSync(process.argv[1], Buffer.from(Array.from({ length: 300000 }, (_, i) => [137, 80, 78, 71][i] ?? ((n = (n * 48271) % 2147483647) >> 8 & 255))))' "$work/large.bin"
( cd "$work" && "$ORBIT" run sums.or 2>&1 | tail -1 | tr -d '\r' > alone.txt && "$ORBIT" web sums.or --beside > web.txt 2>&1 ) || { echo "  FAIL  a page with large files beside it is not built"; cat "$work/web.txt"; fail=$((fail + 1)); }
# A place that keeps pages wrote its own marks into what looked like a picture, and the page stopped.
[ "$(ls "$work/beside" | grep -vc '\.bin$')" = 0 ] && [ "$(head -c 12 "$work"/beside/*)" = "orion beside" ] || { echo "  FAIL  a file beside a page can be taken for a picture"; fail=$((fail + 1)); }
[ "$(wc -c < "$work/sums.wasm")" -lt 200000 ] || { echo "  FAIL  a large file is still in the page"; fail=$((fail + 1)); }
for how in "early 1 file, 1 fetched, 0 waited for" "late 1 file, 0 fetched, 1 waited for"; do
    said=$( cd "$work" && node page.js sums.wasm orion_host.js "${how%% *}" 2>&1 ) || true
    [ "$said" = "$(cat "$work/alone.txt")
${how#* }" ] || { echo "  FAIL  a page with its large file ${how%% *} says: $said"; fail=$((fail + 1)); }
done
away "$work"

echo
if [ "$fail" -gt 0 ]; then
    echo "  $fail project gate(s) FAILED"
    exit 1
fi
echo "  project gates: green"
