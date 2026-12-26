#!/usr/bin/env bash
# A page tells its own database how fast it goes, and answers what is asked there: `orionSends`
# in runtime/orion_screen.js.
set -eu
cd "$(dirname "$0")/.."
if ! node -e "require('playwright')" 2>/dev/null; then echo "  page: SKIP no Playwright here"; exit 0; fi
work=dist/.sends_test
rm -rf "$work"
mkdir -p "$work"
cp examples/apples/* "$work"
(cd "$work" && ../../dist/orbit.exe web apples.or > web.txt 2>&1) || { cat "$work/web.txt"; exit 1; }
node tests/screen/sends.js "$work"
