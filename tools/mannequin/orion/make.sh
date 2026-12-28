#!/usr/bin/env bash
# make.sh <folder with MakeHuman's files>: makes orbs/mannequin/orion.manne and orion.png again, in about 3 minutes.
# See ../README.md for which files, and what has to be installed.
set -eu
here="$(cd "$(dirname "$0")" && pwd)"
export MAKEHUMAN="$(cd "$1" && pwd)" PYTHONPATH="$here"
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT
cd "$work"
for step in body cage paint bones; do python3 "$here/$step.py"; done
python3 "$here/engine.py" "${2:-$here/../../../orbs/mannequin}/"
