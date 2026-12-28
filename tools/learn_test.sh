#!/usr/bin/env bash
# learn_test.sh - does what the tab "Learn" shows work, and as it does natively?
#
#   bash tools/learn_test.sh            # all of it
#   bash tools/learn_test.sh quick      # the programs of the orbs, and some of the language's tests
#
# Every program in orbs/*/examples becomes a page's own, and one that only prints says the same as
# natively. The language's tests give the answer in their name by the same road. Not when `quick`:
# the compiler itself as WebAssembly, and a program it compiles there.
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
command -v node > /dev/null || { echo "  SKIP no node here"; exit 0; }
command -v wasm-ld > /dev/null || { echo "  SKIP no wasm-ld here"; exit 0; }
case "$(uname -s)" in MINGW*|MSYS*|CYGWIN*) ;; *) ulimit -s unlimited 2>/dev/null || ulimit -s 65500 2>/dev/null || true ;; esac
# A pull request asks what it touches (tools/gates.sh --touched), and `dev` asks for all of it.
how="${1:-}"
[ -z "${REACHED+set}" ] || how=quick
bash tools/learn.sh base || exit 1
# With the compiler touched it is at least built for a page: a function the runtime lacks there shows in the link.
[ "$how" = quick ] && [ -z "${COMPILER:-}" ] || bash tools/learn.sh compiler || exit 1
node tools/learn_test.mjs $how
