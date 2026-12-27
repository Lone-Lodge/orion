#!/usr/bin/env bash
# made_of.sh file... - one line that says what a program is made from: these files, the clang
# and how it was asked. Two programs with the same line are the same.
CLANG="${CLANG:-C:/Program Files/LLVM/bin/clang.exe}"
[ -x "$CLANG" ] || CLANG="$(command -v clang || echo clang)"
sum() { if command -v sha256sum > /dev/null; then sha256sum; else shasum -a 256; fi; }
{ cat "$@"; "$CLANG" --version | head -1; echo "${OPT:--O2}"; } | tr -d '\r' | sum | cut -c1-32
