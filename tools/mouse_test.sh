#!/usr/bin/env bash
# mouse_test.sh - in a page the mouse is locked, let go and taken back as `window_keep_mouse` in orbs/window says.
set -eu
cd "$(dirname "$0")/.."
if ! node -e "require('playwright')" 2>/dev/null; then echo "  page: SKIP no Playwright here"; exit 0; fi
work=dist/.mouse_test
rm -rf "$work"
mkdir -p "$work"
cp tests/screen/mouse.or "$work"
(cd "$work" && ../../dist/orbit.exe web mouse.or > web.txt 2>&1) || { cat "$work/web.txt"; exit 1; }
mv "$work/mouse.html" "$work/index.html"
node tests/screen/mouse.js "$work"
