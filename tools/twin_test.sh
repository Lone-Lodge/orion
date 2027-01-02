#!/usr/bin/env bash
# Programs made by lot say the same in Orion as in Python: a few, always the same. tools/twin.py and tools/copies.py
# say how, and hunt.yml tries new ones each night.
command -v python3 >/dev/null || { echo "  twin: SKIP no python3 here"; exit 0; }
here="$(dirname "$0")"
# The program 116 has two parts of one value written in one call, while a copy of it lives.
PROGRAMS="${COPIES:-4}" SEED=113 python3 "$here/copies.py" || exit 1
exec env PROGRAMS="${PROGRAMS:-6}" PARTS="${PARTS:-4}" SEED="${SEED:-92}" python3 "$here/twin.py"
