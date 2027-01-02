#!/usr/bin/env bash
# Programs made by lot say the same in Orion as in Python: a few, always the same. tools/twin.py says how, and hunt.yml
# tries new ones each night.
command -v python3 >/dev/null || { echo "  twin: SKIP no python3 here"; exit 0; }
exec env PROGRAMS="${PROGRAMS:-6}" PARTS="${PARTS:-4}" SEED="${SEED:-92}" python3 "$(dirname "$0")/twin.py"
