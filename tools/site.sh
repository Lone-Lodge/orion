#!/usr/bin/env bash
# site.sh - all of docs/ that is made and not written, so nothing of it is committed:
#
#   reference.html                           every function there is, out of the code (tools/orb_reference.sh)
#   syntax.sv.html, first_game.sv.html       the two guides, out of their Markdown (tools/guide.py)
#   samples.json, orion_host.js              the programs of index.html, to run in the page (tools/playground_bake.sh)
#   release.md                               the release-readiness checklist, out of the orb `release` (tools/release_doc.sh)
#
# It is run where the site is published. docs_check.sh runs it too, and tries what comes out.
set -e
cd "$(dirname "$0")/.."
bash tools/orb_reference.sh
python tools/guide.py
bash tools/playground_bake.sh
bash tools/release_doc.sh
