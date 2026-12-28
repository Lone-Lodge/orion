#!/bin/bash
# read_line: one line at a time from what is sent in, empty ones and long ones too, and
# `none` when there are no more.
set -e
ROOT=$(cd "$(dirname "$0")/.." && pwd)
WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT
cat > "$WORK/lines.or" <<'EOF'
define main() -> number uses console:
    edit total = 0
    loop:
        choose read_line():
            some(line) then total += length(line) + 1
            none then break
    print_line("{total}")
    0
EOF
LONG="$(printf 'a%.0s' $(seq 5000))"
GOT="$(printf '%s\n\nend' "$LONG" | "$ROOT/dist/orbit.exe" run "$WORK/lines.or" | tail -1 | tr -d '\r')"
if [ "$GOT" != 5006 ]; then
    echo "read_line: 5006 expected, got $GOT"
    exit 1
fi
echo "read_line: ok"
