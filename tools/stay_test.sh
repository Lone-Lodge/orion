#!/usr/bin/env bash
# The compiler that stays (`--stay`, used by `orbit run`, `orbit check` and `orbit build`) gives after each change the program that a
# whole compile gives, and says what is wrong without ending.
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
ORION="$ROOT/dist/orion.exe"
work=$(mktemp -d)
cd "$work" || exit 1
mkdir stay
fail=0
wrong() { echo "  FAIL  $1"; fail=1; }

cat > a.or <<'P'
use helpers

type Place: x: number, y: number
type House: jobs: table of list of function(number) -> number

FIRST = 3

edit drawn: number = 2

define half(x: number) -> number: x / 2

define grow(edit xs: list of number, by: number):
    loop i in 0 until length(xs): xs[i] += by

define works(edit h: House, at: text):
    h.jobs[at][0] = (x: number) -> number: x + 2

define pick<T>(xs: list of T, at: number) -> T: xs[at]

define hold<T>(f: function() -> T) -> T: f()
define four() -> number: 4
define held_four() -> number: hold(four)

define main():
    edit xs = [1, 2, 3]
    grow(edit xs, FIRST)
    add = (a: number) -> number: a + length(xs)
    p = Place{x: 1, y: 2}
    edit h = House{jobs: {"hall": [(x: number) -> number: x]}}
    works(edit h, "hall")
    print_line("{h.jobs["hall"][0](1)}")
    print_line("{embed "said.txt"} {help_me(4)} {xs[0]} {add(3)} {pick(["a", "b"], 1)} {half(4)} {p.x + p.y} {held_four()}")
P
printf '%b\n' 'public define help_me(x: number) -> number: x * 3' > helpers.or
printf 'name = "a"\n' > Orbit.toml
printf hello > said.txt

"$ORION" a.or first.ll "--lib=$ROOT/orbs" "$ROOT/orbs" --stay=stay > log.txt 2>&1 & stayed=$!
trap 'kill "$stayed" 2>/dev/null; rm -rf "$work"' EXIT
for _i in $(seq 1200); do [ -f stay/ready ] || [ -f stay/over ] && break; sleep 0.1; done
[ -f stay/ready ] || { cat log.txt; wrong "it does not compile"; exit 1; }

n=0
said=""
ask() {
    local i
    n=$((n + 1)); said=""
    echo "out$n.ll" > stay/tmp; mv stay/tmp "stay/ask.$n"
    for i in $(seq 1200); do
        [ $((i % 20)) = 1 ] && echo "$n $i" > stay/alive
        said=$(cat "stay/said.$n" 2>/dev/null)
        case "$said" in *end) return ;; esac
        # It may have answered and ended since the line above looked.
        kill -0 "$stayed" 2>/dev/null || { said=$(cat "stay/said.$n" 2>/dev/null); return; }
        sleep 0.05
    done
}
# The functions, whatever numbers the texts and lambdas in them were given.
functions() { sed -n '/^define /,/^}/p' "$1" | sed -E 's/@\.(str|list|const|clist)[a-z_]*[0-9]+/@/g; s/\$[0-9]+/$/g; s/lambda_[0-9_]+/lambda/g' | sort; }
same() {
    ask
    case "$said" in ok*) ;; *) wrong "$1: $said"; return ;; esac
    "$ORION" a.or whole.ll "--lib=$ROOT/orbs" "$ROOT/orbs" --quiet > whole.txt 2>&1 || { wrong "$1: a whole compile says no"; return; }
    functions "out$n.ll" > one.txt; functions whole.ll > two.txt
    [ -s one.txt ] && cmp -s one.txt two.txt || { wrong "$1: another program than a whole compile gives"; diff one.txt two.txt | head -10; }
}
put() { sed "$1" "$2" > new.txt; grep -qF "$3" new.txt || wrong "the test itself: no \`$3\`"; cp new.txt "$2"; }

put 's|x / 2|x / 4|' a.or "x / 4";                   same "a function"
put 's|FIRST = 3|FIRST = 5|' a.or "FIRST = 5";       same "a constant"
# `hold` is handed a function by one that gets another name, and then the old one back.
put 's|hold(four)|hold(four) + 0|' a.or "hold(four) + 0"; same "a function that hands one on"
put 's|held_four|kept_four|g' a.or "kept_four";      same "it gets another name"
put 's|kept_four|held_four|g' a.or "held_four";      same "it gets its old name back"
put 's|x \* 3|x * 7|' helpers.or "x * 7";            same "another file"
put 's|x / 4|x / 4 + drawn|' a.or "x / 4 + drawn";     same "a function that reads what the file keeps"
printf '\ndefine draws(): drawn += 1\n' >> a.or;       same "a new one that changes it"
put 's|drawn += 1|drawn = "one"|' a.or 'drawn = "one"'; ask
case "$said" in wrong*'what `drawn` is given'*) ;; *) wrong "what the file keeps is given a text: $said" ;; esac
put 's|drawn = "one"|drawn += 2|' a.or "drawn += 2";     same "after that mistake"
printf goodbye > said.txt;                           same "a file in the program"
put 's|x + 2|x + 4|' a.or "x + 4";                    same "a function that writes in places where functions are kept"
grep -q goodbye "out$n.ll" || wrong "the file in the program is the old one"
put 's|by: number)|by: number, more: number)|; s|xs, FIRST)|xs, FIRST, 2)|; s|+= by|+= by * more|' a.or "FIRST, 2)"
same "what a function takes"
printf '\ndefine shout(t: text) -> text: "{t}!"\n' >> a.or
put 's|{half(4)}|{shout("hey")}|' a.or 'shout("hey")'; same "a new function, and one nobody uses"

put 's|shout("hey")|shout(unheard_of)|' a.or "unheard_of"; ask
case "$said" in wrong*unheard_of*) ;; *) wrong "a name that is not there: $said" ;; esac
[ "$(printf '%s' "$said" | grep -c ERROR)" = 1 ] || wrong "one mistake is told of as several: $said"
put 's|unheard_of|"hey"|' a.or 'shout("hey")';            same "after a mistake"

# What a wrong version asked for is not there when it is mended, and is made when it is asked for again.
put 's|x / 4 + drawn|x / 4 + length(pick([[[x]]], 0))|' a.or "pick([[["
put 's|{shout("hey")}|{shout(nowhere)}|' a.or "shout(nowhere)"; ask
case "$said" in wrong*nowhere*) ;; *) wrong "a mistake beside a new copy of a function: $said" ;; esac
put 's|shout(nowhere)|shout("a" * 2)|' a.or '"a" * 2'; ask
case "$said" in wrong*"needs numbers"*) ;; *) wrong "another mistake on the same line: $said" ;; esac
put 's|shout("a" \* 2)|shout("hey")|' a.or 'shout("hey")'; same "after a mistake beside a new copy of a function"
put 's|T: xs\[at\]|T: xs[at + 0]|' a.or "at + 0";           same "a function with copies, after a mistake"
put 's|^    p = Place|    unread = 3\n    p = Place|' a.or "unread = 3"; ask
case "$said" in wrong*"never read"*) ;; *) wrong "a name nobody reads: $said" ;; esac
put '/unread = 3/d' a.or "p = Place";                       same "after a name nobody reads"

# The first one is asked nothing until the end. It is told that somebody is there, for on a slow machine what follows takes longer than it waits.
( i=0; while kill -0 "$stayed" 2>/dev/null; do i=$((i + 1)); echo "here $i" > stay/alive; sleep 2; done ) 2>/dev/null &
# `orbit check` a second time asks the one that stayed, and gives back the reader's end at once.
"$ROOT/dist/orbit.exe" check a.or > one.txt 2>&1 && grep -q "nothing wrong" one.txt || { wrong "check says no"; cat one.txt; }
cp a.or right.or; sed 's|shout("hey")|shout(3)|' right.or > a.or
"$ROOT/dist/orbit.exe" check a.or 2>&1 | grep -q ERROR || wrong "check sees no mistake"
# What stands below lines that are new is not gone through again, and still knows its own line.
{ printf '# a note\n\n\n'; sed 's|shout("hey")|shout(3)|' right.or; } > a.or
"$ROOT/dist/orbit.exe" check a.or 2>&1 | grep -q "a.or:$(grep -n 'shout(3)' a.or | cut -d: -f1):" || wrong "check says another line when something above it is new"
cp right.or a.or
"$ROOT/dist/orbit.exe" check a.or > two.txt 2>&1 || { wrong "check after a mistake says no"; cat two.txt; }
[ "$(cat build/a_a_check/1/said.3 build/a_cli_check/1/said.3 2>/dev/null | head -1)" = ok ] || wrong "check did not ask the one that stayed: $(tail -n +1 build/*_check/*/said*)"
for f in build/*_check/*/; do echo over > "$f/alive"; done

# It stays also when the first program is wrong, so that each try until it is right is as quick.
mkdir first; cp a.or helpers.or said.txt Orbit.toml first; cd first || exit 1
put 's|shout("hey")|shout(nowhere)|; s|^    p = Place|    unread = 3\n    p = Place|' a.or "nowhere"
"$ROOT/dist/orbit.exe" check a.or > one.txt 2>&1 && wrong "check of a wrong first program says yes"
grep -q nowhere one.txt || wrong "check says nothing of the first mistake"
put 's|shout(nowhere)|shout("hey")|' a.or 'shout("hey")'
"$ROOT/dist/orbit.exe" check a.or 2>&1 | grep -q "never read" || wrong "check forgets a name nobody reads, when something else was wrong first"
put '/unread = 3/d' a.or "p = Place"
"$ROOT/dist/orbit.exe" check a.or > two.txt 2>&1 || { wrong "check after a wrong first program says no"; cat two.txt; }
[ "$(cat build/*_check/1/said.2 2>/dev/null | head -1)" = ok ] || wrong "check did not stay after a wrong first program: $(ls build/*_check/*)"
for f in build/*_check/*/; do echo over > "$f/alive"; done
cd ..

# `orbit build` asks one that stayed too. It is the same program, its parts included, as one that is built without.
mkdir built; cp a.or helpers.or said.txt Orbit.toml built; cd built || exit 1
builds() { env -u CI ORION_STAY_FROM=0 "$ROOT/dist/orbit.exe" build a.or > built.txt 2>&1; }
runs() { "$(ls build/a*_cli.exe a.exe a 2>/dev/null | head -1)" | tr -d '\r'; }
builds || { wrong "build says no"; cat built.txt; }
if [ -f "$(echo build/*_built/1)/ready" ]; then
    put 's|print_line("{embed|print_line("anew {embed|' a.or 'anew {'
    builds || { wrong "build after a change says no"; cat built.txt; }
    [ "$(cat build/*_built/1/said.1 2>/dev/null | head -1)" = ok ] || wrong "build did not ask the one that stayed: $(ls build/*_built/*)"
    runs | grep -q '^anew ' || wrong "build gives the program as it was: $(runs)"
    put 's|anew {|{nowhere} {|' a.or '{nowhere}'
    builds && wrong "build of a wrong program says yes"
    grep -q 'ERROR.*a.or' built.txt || wrong "build does not say what is wrong: $(cat built.txt)"
    put 's|{nowhere} {|mended {|' a.or 'mended {'
    builds && runs | grep -q '^mended ' || wrong "build after a mistake: $(cat built.txt) $(runs)"
    # One that was stopped from without is not waited for.
    for f in build/*_built/*/; do rm -f "$f/ready"; done; sleep 1
    for f in build/*_built/*/; do echo 1 > "$f/ready"; rm -f "$f/over"; done
    put 's|mended {|alone {|' a.or 'alone {'
    builds && runs | grep -q '^alone ' || wrong "build when the one that stayed is gone: $(cat built.txt) $(runs)"
else
    echo "  SKIP build: too little memory is free here for a compiler to stay"
fi
for f in build/*_built/*/; do rm -f "$f/ready"; done
cd ..

put 's|type Place: x: number|type Place: z: number, x: number|' a.or "z: number"; ask
case "$said" in no*) ;; *) wrong "a type cannot be changed without compiling the whole: $said" ;; esac
for _i in $(seq 50); do kill -0 "$stayed" 2>/dev/null || break; sleep 0.1; done
kill -0 "$stayed" 2>/dev/null && wrong "it stays though it said no"

[ "$fail" = 0 ] && echo "stay: $n changes, each as a whole compile makes it"
exit "$fail"
