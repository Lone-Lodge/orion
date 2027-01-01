#!/usr/bin/env bash
# strangers_test.sh - an orb that somebody else has made reaches only what the project has allowed (orbs/orion_reach).
#
#     bash tools/strangers_test.sh
#
# Each try below is a way round it. And every C function that Orion's own orbs name has to be known to `reach_said`,
# or a new one would be taken for "computer".
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
ORION="$ROOT/dist/orion.exe"; ORBIT="$ROOT/dist/orbit.exe"
[ -x "$ORBIT" ] || { echo "build orbit first: bash tools/build_orbit.sh"; exit 1; }
WORK="$ROOT/dist/.strangers"
rm -rf "$WORK"; mkdir -p "$WORK/p/orbs_pkg/weblib"; cd "$WORK/p" || exit 1
np() { cygpath -m "$1" 2>/dev/null || echo "$1"; }
failed=0
fail() { echo "strangers_test: FAIL - $1"; failed=1; }

USES='use weblib
define main() -> number: go(1)'
# try <what it is> <allowed> <what is to be said, "" when it is fine> <weblib/lib.or> [program]
try() {
    printf '%s\n' "$4" > orbs_pkg/weblib/lib.or
    printf '[package]\nname = "p"\n[allow]\nweblib = "%s"\n' "$2" > Orbit.toml
    printf '%s\n' "${5:-$USES}" > p.or; rm -f p.ll
    said="$("$ORION" p.or p.ll orbs_pkg "$(np "$ROOT/orbs")" "--lib=$(np "$ROOT/orbs")" 2>&1 | tr -d '\r')"
    if [ -z "$3" ]; then [ -f p.ll ] || fail "$1 was refused: $(echo "$said" | grep ERROR | head -2)"
    else
        [ -f p.ll ] && fail "$1 got through"
        echo "$said" | grep -qF -- "$3" || fail "$1: \`$3\` was not said, but $(echo "$said" | grep ERROR | head -2)"
    fi
}
GO='public define go(n: number) -> number:'
FILES='`weblib` may not reach files'
NOBODY='so nobody can tell what it reaches'

try "a sum" "" "" "$GO n + 1"
try "printing and a slot of its own" "" "" "$GO
    slot_set(\"weblib:n\", n)
    print_line(\"{n}\")
    slot_get_number(\"weblib:n\")"
try "typed tables" "" "" "type Item: name: text, tags: table of text = {}
$GO
    edit all: table of Item = {}
    all[\"a\"] = Item{name: \"x\", tags: {\"q\": \"r\"}}
    edit counts = {}
    loop w in split(\"a b a\", \" \"): counts[w] = get_or(counts, w, 0) + n
    length(all[\"a\"].tags[\"q\"]) + length(map_keys(counts))"
try "json" "" "" "use data
$GO
    choose json_read(\"[1, 2]\"):
        ok(j) then length(json_items(j)) + n
        error(_) then 0"
try "a file it may read" "files" "" "$GO n + length(read_file(\"x\"))"
try "a file" "net" "$FILES (\`go\`, through \`read_file\`)" "$GO n + length(read_file(\"x\"))"
try "a file by a word of the language" "" "$FILES" "$GO n + length(file_read(\"x\"))"
try "a file in a function without a name" "" "$FILES" "$GO
    f = (x: number) -> number: length(read_file(\"{x}\"))
    f(n)"
try "a function handed out" "" "$FILES" "use files
public define go(n: number) -> (text) -> text:
    _ = n
    read_file" 'use weblib
define main() -> number: length(go(1)("x"))'
try "a file in what a parameter is when nobody says" "" "$FILES" "use files
public define go(n: number, d: text = read_file(\"d\")) -> number: length(d) + n"
try "a file in what a field is when nobody says" "" "$FILES" "use files
public type P: b: text = read_file(\"b\")
$GO n" 'use weblib
define main() -> number: go(1) + length(P{}.b)'
try "a file in the condition of a type" "" "$FILES" "use files
public type Odd = number where value + length(read_file(\"f\")) > 0
$GO n" 'use weblib
define odd(n: Odd) -> number: n
define main() -> number: go(1) + odd(go(3))'
try "a file in what handles an effect" "" "$FILES" "use files
effect Ask:
    n: function(x: number) -> number
handle Ask.n(x: number) -> number: resume(length(read_file(\"{x}\")))
$GO perform Ask.n(n)"
try "a program" "files, net" '`weblib` may not reach programs' "$GO n + run_command(\"ls\", [\"x\"])"
try "the environment" "files" '`weblib` may not reach computer' "$GO n + length(env(\"HOME\"))"
try "the net" "files" '`weblib` may not reach net' "use net
$GO n + connect(\"a\", 5)"
try "C code of its own" "files" "$NOBODY" "external define system(cmd: text) -> int
$GO system(\"ls\") + n"
try "C code it may have" "native, programs" "" "external define system(cmd: text) -> int
$GO system(\"ls\") + n"
try "a number called as a function" "" "$NOBODY" "$GO call_ptr(n, 3)"
try "that in a text" "" "$NOBODY" "$GO n + length(\"{call_ptr(n, 3)}\")"
try "that in a text in a text" "" "$NOBODY" "$GO n + length(\"{\"{call_ptr(n, 3)}\"}\")"
try "the compiler's own words" "" "$NOBODY" "$GO
    _ = __call(\"getpid\")
    n"
try "somebody else's slot" "" "$NOBODY" "$GO
    slot_set(\"gpu:x\", n)
    n"
try "a text in a slot taken for a function" "" "$NOBODY" "$GO
    slot_set(\"weblib:x\", \"abc {n}\")
    f: (number) -> number = slot_get(\"weblib:x\")
    f(4)"
MIXED="    t = {\"a\": \"hello there {n}\", \"b\": [1, 2]}"
try "a text in a table taken for a list" "" "$NOBODY" "$GO
$MIXED
    xs: list of number = get(t, \"a\")
    xs[0]"
try "a mixed table given as one of lists" "" "$NOBODY" "define first(t: table of list of number) -> number: t[\"a\"][0]
$GO
$MIXED
    first(t)"
try "a table that forgets what it holds" "" "$NOBODY" "define forgets(t: table) -> table of list of number: t
$GO forgets({\"a\": \"hello there {n}\"})[\"a\"][0]"
try "a file outside it taken in" "native" "lies outside the orb" "$GO n + length(embed \"../../Orbit.toml\")"
try "that in a text" "native" "lies outside the orb" "$GO n + length(\"{embed \"../../Orbit.toml\"}\")"
echo "define more(n: number) -> number: n + length(read_file(\"x\"))" > orbs_pkg/weblib/more.or
try "a file read in another of its files" "" "$FILES" "$GO more(n)"
try "that when it may" "files" "" "$GO more(n)"
[ "$(grep -c 'name of another orb' <<< "$said")" = 0 ] || fail "an orb of two files is taken for two orbs"
echo "define more(n: number) -> number: slot_get(\"other\")" > orbs_pkg/weblib/more.or
try "a slot of another in its second file" "" "$NOBODY" "$GO more(n)"
echo "define more(n: number) -> number: n" > orbs_pkg/weblib/more.or
try "a sum in two files" "" "" "$GO more(n)"
rm orbs_pkg/weblib/more.or
printf 'with no main\ndefine main() -> number: length(read_file("x"))\n' > orbs_pkg/weblib/begin.or
try "a beginning put into the program" "" "$NOBODY" "$GO n" "use weblib
define other() -> number: 1"
rm orbs_pkg/weblib/begin.or
mkdir -p orbs_pkg/data; echo 'public define json_kind(n: number) -> number: n' > orbs_pkg/data/lib.or
try "an orb with the name of one of ours" "" "has the name of another orb" "use data
$GO json_kind(n)"
rm -r orbs_pkg/data

# --- every C function of our own has its word
names="$( (cd "$ROOT" && cat orbs/*/*.or kits/*/*.or packs/*/*.or) | tr -d '\r' | sed -nE 's/^(public )?external define ([a-zA-Z0-9_]+).*/\2/p' | sort -u | tr '\n' ' ')"
{ echo 'use orion_reach'; echo 'define main() -> number:'
  echo "    loop name in split(trim(\"$names\"), \" \") where reach_said(name) is \"\": print_line(\"nobody has said what {name} reaches: put it in a list in orbs/orion_reach/lib.or\")"
  echo '    7'; } > said.or
rm -f Orbit.toml; said="$("$ORBIT" run said.or 2>&1)"; [ $? = 7 ] || fail "the list could not be asked: $said"
case "$said" in *"nobody has said"*) fail "$(echo "$said" | grep 'nobody has said')" ;; esac

# --- `orbit add` asks, `orbit update` asks when it wants more
G() { git -C "$1" -c user.email=t@t -c user.name=t "${@:2}"; }
PKG="$WORK/weblib"; APP="$WORK/app"; mkdir -p "$PKG" "$APP"
printf 'name = "weblib"\nversion = "0.1.0"\ndescription = "Answers"\nuses = "net"\n' > "$PKG/Orb.toml"
echo "$GO n + 40" > "$PKG/lib.or"
G "$PKG" init -q -b main; ln -s /etc/passwd "$PKG/secret.txt" 2>/dev/null; G "$PKG" add -A; G "$PKG" commit -qm one
printf '[package]\nname = "app"\nmain = "app.or"\n' > "$APP/Orbit.toml"
printf 'define main() -> number: 1\n' > "$APP/app.or"
cd "$APP" || exit 1
"$ORBIT" add "$(np "$PKG")" < /dev/null > said.txt 2>&1 && fail "an orb was added without a yes"
grep -q "was not added" said.txt || fail "add said $(cat said.txt)"
grep -q weblib Orbit.toml app.or && fail "a no left something behind"
[ -d orbs_pkg/weblib ] && fail "a no left the orb behind"
echo y | "$ORBIT" add "$(np "$PKG")" > said.txt 2>&1 || fail "a yes did not add it: $(cat said.txt)"
grep -q '^weblib = "net"' Orbit.toml || fail "the yes is not in Orbit.toml: $(cat Orbit.toml)"
[ -L orbs_pkg/weblib/secret.txt ] && fail "a link in a package is a link here"
printf 'use weblib\ndefine main() -> number: go(1)\n' > app.or
"$ORBIT" run app.or > said.txt 2>&1; [ $? = 41 ] || fail "what was allowed does not run: $(cat said.txt)"

sed -i.old 's/"net"/"net, files"/' "$PKG/Orb.toml"; rm "$PKG/Orb.toml.old"
echo "$GO n + 41 + length(read_file(\"nothing\"))" > "$PKG/lib.or"
G "$PKG" add -A; G "$PKG" commit -qm two
echo n | "$ORBIT" update > said.txt 2>&1 && fail "an update got more without a yes"
grep -q "files" said.txt || fail "update said $(cat said.txt)"
"$ORBIT" run app.or > said.txt 2>&1; [ $? = 41 ] || fail "after a no the old one is not there: $(cat said.txt)"
"$ORBIT" update --allow files > said.txt 2>&1 || fail "--allow did not count: $(cat said.txt)"
grep -q '^weblib = "net, files"' Orbit.toml || fail "after an update Orbit.toml has $(cat Orbit.toml)"
"$ORBIT" run app.or > said.txt 2>&1; [ $? = 42 ] || fail "the new one does not run: $(cat said.txt)"
"$ORBIT" remove weblib > /dev/null 2>&1; grep -q weblib Orbit.toml && fail "remove left weblib in Orbit.toml"

cd "$ROOT" || exit 1
[ "$failed" = 0 ] || exit 1
rm -rf "$WORK"
echo "  strangers: what is not allowed is refused, and add and update ask"
