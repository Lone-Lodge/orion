#!/usr/bin/env bash
# release_doc.sh - docs/release.md from the orb `release`, so the page and
# `orbit check --release` are made from the one list and can never drift.
#
# WHY: a release checklist that is kept by hand goes stale the first time a
# rule is added in the code and nobody remembers the page. This renders the
# page straight from release_page(), which reads the same release_rules() the
# check reads. Nothing of it is committed (tools/site.sh), so nothing can be
# out of date; docs_check.sh runs site.sh and proves it can be made.
#
#   bash tools/release_doc.sh
set -eu
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
ORBIT="$ROOT/dist/orbit.exe"
OUT="$ROOT/docs/release.md"
[ -x "$ORBIT" ] || { echo "build orbit first: bash tools/build_orbit.sh"; exit 1; }

prog="$ROOT/dist/.release_doc.or"
printf 'use release (release_page)\n\ndefine main() -> number:\n    print_line(release_page())\n    0\n' > "$prog"
# `orbit run` prints its build lines on stdout too; the page is everything from
# its first line, which release_page() always begins with (proven by its example).
"$ORBIT" run "$prog" 2>/dev/null | sed -n '/^# Release readiness/,$p' > "$OUT"
rm -f "$prog"
[ -s "$OUT" ] || { echo "release_doc: nothing rendered - is the orb release broken?"; exit 1; }
echo "release_doc: wrote docs/release.md"
