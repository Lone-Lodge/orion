#!/usr/bin/env bash
# orb_files_test.sh - an orb is its folder: every `.or` file in it, whatever it is called.
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
work="$ROOT/dist/.orb_files"; rm -rf "$work"; mkdir -p "$work/orbs/pond/examples" "$work/orbs/shore"; cd "$work"
fail() { echo "  FAIL  $1"; [ ! -f log ] || tail -5 log | sed 's/^/        /'; exit 1; }
build() { "$ROOT/dist/orion.exe" "$1" "${2:-out.ll}" orbs "$ROOT/orbs" > log 2>&1; }

printf 'name = "pond"\nversion = "0.1.0"\ndescription = "A pond"\n' > orbs/pond/Orb.toml
printf '# pond - water and what swims in it.\nuse core\npublic type Pond: deep: number, fish: list of Fish\npublic define deep_of(p: Pond) -> number: p.deep + length(p.fish) * weight()\n' > orbs/pond/water.or
printf 'public type Fish: name: text\ndefine weight() -> number: 2\npublic define carp() -> Fish: Fish{name: trim(" carp ")}\n' > orbs/pond/fish.or
printf 'this is no Orion' > orbs/pond/examples/other.or
printf 'this is no Orion' > orbs/pond/__tests_pond.or
printf 'public define wide() -> number: 5\n' > orbs/shore/lib.or
printf '# what a program without main begins with\nwith no main\nuse pond\nuse shore\ndefine main() -> number: tell() + wide()\n' > orbs/shore/begins.or
printf '# what is given besides\nwith engine\nuse pond\ncomponent wet: truth\ndefine tell() -> number: deep_of(Pond{deep: 3, fish: [carp()]})\n' > orbs/pond/seen.or

printf 'use pond\ndefine main() -> number: deep_of(Pond{deep: 3, fish: [carp()]})\n' > whole.or
printf 'define main() -> number: length([carp()])\n' > asked.or
printf 'use pond\nuse shore\n' > begun.or
build whole.or || fail "two files are not one orb"
# The list after `use` is for the file it stands in: the one beside it finds what it needs as if there was none.
printf 'use core (starts_with)\npublic define is_carp(f: Fish) -> truth: starts_with(f.name, "carp")\n' > orbs/pond/aim.or
printf 'use pond\nuse shore\ndefine main() -> number: if is_carp(carp()) then deep_of(Pond{deep: 3, fish: []}) else 0\n' > listed.or
sed -i.old '/^use core$/d' orbs/pond/water.or; rm orbs/pond/water.or.old
build listed.or || fail "a list after use in one file hides the rest of that orb from the file beside it"
printf 'use core (starts_with)\ndefine main() -> number: length(lower("a"))\n' > alone.or
# What nobody else can mean is found beside the list, also in a program.
build alone.or || fail "a list after use hides the rest of that orb"
[ "$("$ROOT/dist/orion.exe" asked.or orbs orbs "$ROOT/orbs" | tr -d '\r' | grep -x 'ORB pond')" ] || fail "a name in the second file does not find the orb"
build begun.or || fail "a program without main is not begun"
# What an orb puts into a program means its own, also where the program calls something of its own the same.
printf 'use pond\nuse shore\ndefine deep_of(a: text, b: text) -> text: a + b\ndefine said() -> text: deep_of("a", "b")\n' > alike.or
build alike.or || fail "a name of the program stands before what an orb puts into it"
# Nor is what a feature it uses puts there taken for what an orb offers.
mv orbs/pond/seen.or seen.kept; printf 'with engine\ntype Kept: size: number\n' > orbs/pond/kept.or; printf 'public type Kept: mass: number\n' > orbs/shore/kept.or
mkdir orbs/hill; sed 's/pond/hill/' orbs/pond/Orb.toml > orbs/hill/Orb.toml; printf 'with engine\nuse pond\nuse shore\ncomponent deep: number\ndefine tell() -> number: Kept{size: 3}.size\n' > orbs/hill/high.or; printf "public define hilly() -> number: 1\n" > orbs/hill/lib.or
printf 'use pond\nuse shore\nuse hill\n' > both.or
build both.or || fail "a type that another feature puts into the program is taken for one an orb offers"
# But what its own orb offers is that one's, also when another feature that it uses has a function of the same name.
printf 'with engine\ndefine kept_now(a: text) -> text: a\ndefine shown() -> text: kept_now("a")\n' > orbs/pond/kept.or; printf 'public define hilly() -> number: 1\npublic define kept_now(a: number, b: number) -> number: a + b\n' > orbs/hill/lib.or
printf 'with engine\nuse pond\nuse shore\ncomponent deep: number\ndefine tell() -> number: kept_now(1, 2)\n' > orbs/hill/high.or
build both.or || fail "what an orb offers itself is taken for what another feature puts into the program"
rm -r orbs/hill orbs/pond/kept.or orbs/shore/kept.or; mv seen.kept orbs/pond/seen.or
build orbs/pond/fish.or && build orbs/pond/water.or || fail "an orb cannot be read by one of its files"
# A word of one feature in the list gives that feature and no other, and hides no name of the orb. Without one all of them come.
mkdir orbs/hill; sed 's/pond/hill/' orbs/pond/Orb.toml > orbs/hill/Orb.toml; printf 'public define hilly() -> number: 1\n' > orbs/hill/lib.or
printf 'with engine\ncomponent steep: number\ndefine told_steep() -> number: 1\n' > orbs/hill/a.or; printf 'with engine\ncomponent flat_top: number\ndefine told_top() -> number: is_nowhere()\n' > orbs/hill/b.or
printf 'use pond\nuse shore\nuse hill (steep)\ndefine seen() -> number: hilly() + told_steep()\n' > one.or
build one.or || fail "a feature that nobody asked for is put into the program"
sed 's/ (steep)//' one.or > every.or; build every.or && fail "without a list a feature is left out"
# One feature that asks for another of its own orb takes nothing from a program that asked for all of them.
printf 'with engine\nuse hill (steep)\ncomponent flat_top: number\ndefine told_top() -> number: told_steep()\n' > orbs/hill/b.or
sed 's/ (steep)//; s/told_steep/told_top/' one.or > every.or; build every.or || fail "a feature that asks for another one takes the rest away"
rm -r orbs/hill
# A choice of a type that the list after `use` leaves out does not stand before a function of that name.
printf 'public type Bait: still(number, number), gone\n' > orbs/pond/bait.or
printf 'public define still(a: number, b: number) -> number: a + b\n' > orbs/shore/calm.or
printf 'use pond (carp)\nuse shore\ndefine main() -> number: still(2, 3) + length([carp()])\n' > chosen.or
build chosen.or || fail "a choice that nobody asked for stands before a function"
# Nor does it in a file that has no `use` for that orb, though a file beside it has, and a function asked for by name is
# that also where two types have the choice.
printf 'public define calm() -> number: still(2, 3)\n' > orbs/shore/sea.or; printf 'use pond (carp)\npublic define lone() -> Fish: carp()\n' > orbs/shore/lone.or
printf 'use shore\nuse pond\ndefine main() -> number: calm() + length([lone()])\n' > calm.or
build calm.or || fail "a choice stands before a function in a file that never asked for its orb"
mkdir orbs/hill; sed 's/pond/hill/' orbs/pond/Orb.toml > orbs/hill/Orb.toml; printf 'public type Mood: still(number, number), glad\n' > orbs/hill/mood.or
printf 'use shore (still)\nuse pond\nuse hill\ndefine main() -> number: still(2, 3) + length([Bait.gone]) + length([Mood.glad])\n' > named.or
build named.or || fail "a function asked for by name is taken for a choice that two types have"
rm -r orbs/shore/sea.or orbs/shore/lone.or orbs/hill
rm orbs/pond/bait.or orbs/shore/calm.or
# Two orbs that use each other: the one that is read by itself is the one the other uses.
printf 'use shore\npublic define pool() -> Fish: named(carp())\ndefine test_pool(): require pool().name is "carp"\n' > orbs/pond/pool.or
printf 'use pond\npublic define wide() -> number: 5\npublic define named(f: Fish) -> Fish: Fish{..f}\n' > orbs/shore/lib.or
build orbs/pond/pool.or || fail "an orb that is used by one it uses is read twice"
mkdir -p src; printf '[package]\nname = "ring"\nversion = "0.0.1"\n\n[orbs]\npond = "path:orbs/pond"\nshore = "path:orbs/shore"\n' > Orbit.toml; printf 'define main() -> number: 0\n' > src/main.or
rm orbs/pond/__tests_pond.or
"$ROOT/dist/orbit.exe" test > log 2>&1 && grep -qE '^[1-9][0-9]* held' log || fail "the tests of an orb that is used by one it uses do not run"
printf 'define weight() -> number: 3\n' > orbs/pond/more.or
build whole.or && fail "two functions of one name in an orb went unsaid"
grep -q 'pond/\(more\|water\|fish\).or:[0-9]' log || fail "the error does not name the file"
rm orbs/pond/more.or orbs/pond/Orb.toml
build whole.or && fail "a folder without Orb.toml and lib.or is an orb"
cd "$ROOT"; rm -rf "$work"; echo "orb files ok"
