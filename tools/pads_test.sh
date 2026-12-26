#!/usr/bin/env bash
# What pads say and are told, byte for byte, without a pad: runtime/pads.h with reports that are
# known. And on Linux the events of one that the system knows.
set -eu
cd "$(dirname "$0")/.."
mkdir -p dist
clang -Wall -Wextra -D_CRT_SECURE_NO_WARNINGS tests/pads/reports.c -o dist/pads_test.exe
dist/pads_test.exe
if [ "$(uname -s)" = Linux ]; then
    clang -Wall -Wextra -Werror tests/pads/linux.c -ldl -lpthread -o dist/pads_linux.exe
    dist/pads_linux.exe
fi
if ! node -e "require('playwright')" 2>/dev/null; then echo "  page: SKIP no Playwright here"; exit 0; fi
work=dist/.pads_test
mkdir -p "$work"
rm -f "$work/held.html"
cp tests/pads/held.or "$work"
dist/orbit.exe web "$work/held.or" > "$work/held.log" 2>&1 || { cat "$work/held.log"; exit 1; }
node tests/pads/page.js "$work"
