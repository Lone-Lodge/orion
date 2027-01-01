#!/usr/bin/env bash
# fetch_test.sh - an Orion installed without its orbs: a program fetches what it reaches, once, and no more than that.
# The packages are made here (tools/orb_packages.sh) and taken from a folder, and once over http.
#
#   bash tools/fetch_test.sh
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
[ -x dist/orbit.exe ] || { echo "build orbit first: bash tools/build_orbit.sh"; exit 1; }
tar --version 2>/dev/null | grep -q GNU || { echo "fetch_test: skipped, the packages are made with GNU tar"; exit 0; }
work="$ROOT/dist/.fetchtest"
rm -rf "$work"; mkdir -p "$work"
np() { cygpath -m "$1" 2>/dev/null || echo "$1"; }
server=""
trap '[ -z "$server" ] || kill "$server" 2>/dev/null; rm -rf "$work"' EXIT
fail() { echo "fetch_test: FAIL - $1"; [ ! -f "$work/said" ] || cat "$work/said"; exit 1; }
bash tools/orb_packages.sh test "$work/packages" >/dev/null || fail "no packages"

# What the compiler says a program reaches is the same from the outlines as from the orbs themselves.
reaches() { dist/orion.exe "$1" orbs "${@:2}" | tr -d '\r' | grep '^ORB' | sort; }
for t in 2d 3d empty; do
    [ "$(reaches "templates/$t/start.or" orbs kits packs)" = "$(reaches "templates/$t/start.or" "$work/packages/outlines/orbs" "$work/packages/outlines/kits" "$work/packages/outlines/packs")" ] || fail "the outlines say something else of $t"
done

bash tools/small_install.sh "$work/packages" "$work/in" || fail "no install"
ORBIT="$work/in/dist/orbit.exe"
export ORION_PACKAGES; ORION_PACKAGES="$(np "$work/packages")"
runs() { "$ORBIT" "$@" > "$work/said" 2>&1; }
has() { [ -f "$work/in/orbs/$1/Orb.toml" ] || [ -f "$work/in/orbs/$1/lib.or" ]; }

cd "$work"
ORION_PACKAGES=/nowhere runs new hello windowless || fail "a first program needs something that is not installed"
has data && fail "it fetched what it does not need"
cd hello
runs run || fail "a program that has its orbs does not run"
grep -q 'Hello, world!' "$work/said" || fail "it said something else"

printf 'define main(): print_line(json_escape("a"))\n' > hello.or
ORION_PACKAGES=/nowhere runs run && fail "it ran without an orb it lacks"
grep -q 'no package `' "$work/said" || fail "it does not say what is missing"
runs run || fail "a name of an orb that is not here did not fetch it"
has data || fail "data is not in its place"
ORION_PACKAGES=/nowhere runs run || fail "it was fetched, and is asked for again"

# A package that is not the one that belongs to this Orion.
mv "$work/packages/data.tar.gz" "$work/packages/kept"; echo another > "$work/packages/data.tar.gz"
rm -rf "$work/in/orbs/data"
runs run && fail "a package that is another was used"
grep -q 'is not the one that belongs' "$work/said" || fail "it does not say that the package is another"
has data && fail "and it was put in its place"
mv "$work/packages/kept" "$work/packages/data.tar.gz"

runs add physics || fail "orbit add"
has physics || fail "orbit add did not fetch"
grep -q '^use physics' hello.or || fail "orbit add did not write it down"
runs run || fail "a program with an orb that was added"
runs orbs fall stack; grep -q '^+ physics' "$work/said" || fail "orbit orbs does not find it by what it is"
runs orbs water; grep -q '^  water .*Water that runs' "$work/said" || fail "orbit orbs does not say what one is that is not here"
runs orbs --plain; grep -q "^sqlite	0	0	.*	Computer" "$work/said" || fail "orbit orbs --plain does not say the group of one that is not here"
runs add nonsense && fail "orbit add took an orb that there is not"
runs remove physics || fail "orbit remove"
grep -q '^use physics' hello.or && fail "orbit remove left it"
runs remove physics && fail "orbit remove of what is not there"

# Somebody else's, by its address.
mkdir -p "$work/theirs"; printf 'public define theirs() -> text: "from afar"\n' > "$work/theirs/lib.or"
git -C "$work/theirs" init -q -b main; git -C "$work/theirs" add -A; git -C "$work/theirs" -c user.email=t@t -c user.name=t commit -qm one
printf 'define main(): print_line(theirs())\n' > hello.or
runs add "$(np "$work/theirs")" || fail "orbit add of an address"
runs run || fail "a program with somebody else's orb"
grep -q 'from afar' "$work/said" || fail "it is not theirs that answers"
grep -q '^theirs ' Orbit.lock || fail "it is not held at a version"
runs remove theirs || fail "orbit remove of somebody else's"
[ -e orbs_pkg/theirs ] && fail "orbit remove left its folder"
grep -q '^theirs\|^use theirs' Orbit.lock Orbit.toml hello.or && fail "orbit remove left its lines"

# Over http, as it is for everybody. Not where there is no python to serve with.
if command -v python3 >/dev/null && [ "$(uname -s)" = Linux ]; then
    # A busy machine takes a while to start it, and somebody else may have the door: then the next one is tried.
    port=$((20000 + $$ % 20000)) is_up=""
    for _ in $(seq 150); do
        if [ -z "$server" ] || ! kill -0 "$server" 2>/dev/null; then
            port=$((port + 1))
            python3 -m http.server "$port" --bind 127.0.0.1 --directory "$work/packages" >/dev/null 2>&1 & server=$!
        fi
        sleep 0.2
        kill -0 "$server" 2>/dev/null && curl -s --noproxy 127.0.0.1 -o /dev/null "http://127.0.0.1:$port/" && { is_up=yes; break; }
    done
    [ -n "$is_up" ] || fail "the server of the packages did not start"
    export NO_PROXY=127.0.0.1 no_proxy=127.0.0.1
    ORION_PACKAGES="http://127.0.0.1:$port" runs add water || fail "over http"
    has water || fail "water was not fetched over http"
    ORION_PACKAGES="http://127.0.0.1:$port/no" runs add ogg && fail "an address with nothing there"
fi
echo "fetch_test: ok"
