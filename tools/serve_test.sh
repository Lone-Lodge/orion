#!/usr/bin/env bash
# A program that serves pages and one that asks for them: the orbs `window` and `net` over a socket.
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
command -v curl > /dev/null || { echo "  serve: SKIP no curl here"; exit 0; }
work=$(mktemp -d); trap 'cd /; rm -rf "$work"' EXIT
cp -r "$ROOT/tests/serve/." "$work"; cd "$work" || exit 1
printf 'body { color: red }\n' > "site/a b.css"
"$ROOT/dist/orbit.exe" run serve.or > said.txt 2>&1 < /dev/null || { cat said.txt; echo "  FAIL"; exit 1; }
grep "serve: ok" said.txt || { cat said.txt; exit 1; }

# A whole app without a window: it finds the files of its pages, answers, and ends when it is interrupted.
case "$(uname -s)" in MINGW* | MSYS* | CYGWIN*) exit 0 ;; esac
mkdir ui; echo "<h1>its page</h1>" > ui/index.html
APP_HEADLESS=1 ./serve app > app.txt 2>&1 < /dev/null & app=$!
for _i in $(seq 100); do grep -q "^serve-test at" app.txt && break; sleep 0.1; done
at="$(sed -n 's/^serve-test at \(.*\)\/  .*/\1/p' app.txt)"
page="$(curl -s "$at/")"; asked="$(curl -s "$at/said?b=2")"; window="$(curl -s "$at/api/window?do=nonsense&title=x")"
kill -INT "$app"; wait "$app"; ended=$?
[ "$page" = "<h1>its page</h1>" ] && [ "$asked" = "GET b=2 " ] && [ "$window" = '{"ok":false}' ] && [ "$ended" = 0 ] && grep -q "stopped cleanly" app.txt \
    || { cat app.txt; echo "  FAIL  an app without a window: \"$page\", \"$asked\", $window, and it ended with $ended"; exit 1; }
echo "  serve: ok   an app without a window"
