#!/bin/bash
# Every smoke test (tests/suite/tests) built with `orbit web` and run in node:
# the answer has to be the one in the file name. Optional first arg filters by
# substring. Needs node, wasm-ld and a built dist/orbit.exe.
set -e
ROOT=$(cd "$(dirname "$0")/.." && pwd)
# The compiler recurses deep; Windows reserves stack in the exe (/STACK),
# POSIX raises it here - without this, arm64 macOS segfaulted SILENTLY on
# the deepest compiles (closure combos) while linux squeaked by on 8 MB.
case "$(uname -s 2>/dev/null || echo Windows)" in
    MINGW*|MSYS*|CYGWIN*|Windows*) : ;;
    *) ulimit -s unlimited 2>/dev/null || ulimit -s 65500 2>/dev/null || true ;;
esac
[ -x "$ROOT/dist/orbit.exe" ] || { echo "build orion first (bash tools/bootstrap.sh)"; exit 1; }
node "$ROOT/tools/wasm_conformance.js" "$ROOT" "$1"
