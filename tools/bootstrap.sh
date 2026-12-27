#!/usr/bin/env bash
# bootstrap.sh - bring a fresh clone to a working, tested toolchain from the
# checked-in seed.
#
#   a compiler -> self-compile (fixpoint) -> orbit -> test
#
#   bash tools/bootstrap.sh               # from a compiler that is here already, or the seed
#   bash tools/bootstrap.sh --fresh       # from the seed, whatever is here
#   bash tools/bootstrap.sh --no-tests    # when the gates run them next
#
# A compiler that writes itself from today's source is today's compiler, wherever it came
# from. So one in dist/ or in $ORION_BUILT, a folder that several clones share, saves most of
# the time, and the tests are not run again for one that did not change.
#
# The seed may be a BINARY (tools/seed/orion.exe) or the committed seed IR
# (tools/seed/orion.ll, linked here by clang). The .ll is what the repo actually
# carries, so this used to stop on a fresh clone with "no seed" even though a
# perfectly good seed was sitting next to it.
set -e
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
SEED="$ROOT/tools/seed/orion.exe"
SEED_LL="$ROOT/tools/seed/orion.ll"
DIST="$ROOT/dist"

BUILT="${ORION_BUILT:-/mnt/project-files/built}/$(uname -s | cut -c1-5)-$(uname -m)"
fresh="" tests=yes
for word in "$@"; do case "$word" in
    --fresh) fresh=yes ;;
    --no-tests) tests="" ;;
    *) echo "bootstrap.sh knows --fresh and --no-tests, not $word"; exit 1 ;;
esac; done

from_seed() {
rm -f "$DIST/orion.made"
if [ -f "$SEED" ]; then
    cp "$SEED" "$DIST/orion.exe"
    chmod +x "$DIST/orion.exe" 2>/dev/null || true
    echo "==> seeded dist/orion.exe from tools/seed/orion.exe"
elif [ -f "$SEED_LL" ]; then
    echo "==> no binary seed; linking tools/seed/orion.ll"
    bash "$ROOT/tools/bootstrap_from_ll.sh"
else
    echo "no seed in tools/seed/ - needs orion.exe or orion.ll"
    exit 1
fi
echo "==> self-compile to fixpoint"
bash "$ROOT/tools/self_bootstrap.sh"
}

mkdir -p "$DIST"
if [ -z "$fresh" ] && [ ! -x "$DIST/orion.exe" ] && [ -f "$BUILT/orion.made" ]; then
    cp "$BUILT"/orion.exe "$BUILT"/orion.made "$BUILT"/orbit.exe "$BUILT"/orbit.made "$DIST/"
    # A folder that is shared over a network may not keep what is a program.
    chmod +x "$DIST/orion.exe" "$DIST/orbit.exe"
    echo "==> a compiler from $BUILT"
fi
before="$(cat "$DIST/orion.made" 2>/dev/null || true)"
if [ -n "$fresh" ] || [ ! -x "$DIST/orion.exe" ]; then from_seed
else bash "$ROOT/tools/self_bootstrap.sh" || { echo "==> that compiler cannot build this source; from the seed"; from_seed; }
fi

echo "==> build orbit (project tool)"
bash "$ROOT/tools/build_orbit.sh"

if [ -d "$(dirname "$BUILT")" ] && ! cmp -s "$DIST/orion.made" "$BUILT/orion.made"; then
    # Moved into place whole: another clone may be reading it.
    rm -rf "$BUILT.$$" && mkdir -p "$BUILT.$$" "$BUILT"
    cp "$DIST"/orion.exe "$DIST"/orion.made "$DIST"/orbit.exe "$DIST"/orbit.made "$BUILT.$$/"
    for part in orbit.exe orbit.made orion.exe orion.made; do mv -f "$BUILT.$$/$part" "$BUILT/$part"; done
    rmdir "$BUILT.$$"
fi

[ -n "$tests" ] || { echo "==> bootstrap complete: orion.exe self-hosts, not tested"; exit 0; }
[ "$before" != "$(cat "$DIST/orion.made")" ] || { echo "==> bootstrap complete: the compiler is the one that was here"; exit 0; }

echo "==> run tests"
# The outcome is READ. It used to be discarded, and the line below then
# announced green whatever happened - which is how a suite that passed
# nothing at all still ended with "tests green".
suite=0
bash "$ROOT/tools/test.sh" || suite=$?
if [ "$suite" -ne 0 ]; then
    echo "==> bootstrap FAILED: orion.exe self-hosts, but the suite is not green (it ended with $suite)" >&2
    exit 1
fi

echo "==> bootstrap complete: orion.exe self-hosts, tests green"
