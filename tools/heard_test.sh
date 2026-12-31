#!/usr/bin/env bash
# What a command says is heard where its program says things, also when the program has no
# console: on Windows such a command gets one of its own, and what it said went there.
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
work=$(mktemp -d); trap 'cd /; rm -rf "$work"' EXIT
cd "$work" || exit 1
cat > tells.or <<'END'
use files

define main() -> number:
    if length(arguments) > 1:
        print_line("heard")
        return 0
    job = start_command(program_path(), ["again"])
    if finished_within(job, 20000) then command_result(job) else 1
END
"$ROOT/dist/orbit.exe" build tells.or > built.txt 2>&1 || { cat built.txt; exit 1; }
program=./tells; [ -f tells.exe ] && program=./tells.exe
"$program" > said.txt 2>&1 < /dev/null || { cat said.txt; echo "  FAIL  the command did not end well"; exit 1; }
grep -q heard said.txt || { echo "  FAIL  what the command said is lost"; exit 1; }
echo "  heard: what a command says comes where its program speaks"
