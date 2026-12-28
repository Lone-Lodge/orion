#!/usr/bin/env bash
# A program that serves pages and one that asks for them: the orbs `app` and `http` over a socket.
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
command -v curl > /dev/null || { echo "  serve: SKIP no curl here"; exit 0; }
work=$(mktemp -d); trap 'cd /; rm -rf "$work"' EXIT
cp -r "$ROOT/tests/serve/." "$work"; cd "$work" || exit 1
printf 'body { color: red }\n' > "site/a b.css"
"$ROOT/dist/orbit.exe" run serve.or > said.txt 2>&1 < /dev/null || { cat said.txt; echo "  FAIL"; exit 1; }
grep "serve: ok" said.txt || { cat said.txt; exit 1; }
