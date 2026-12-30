cd /tmp/own; git checkout -q orbs/sound/lib.or; python3 /tmp/own_patch.py; (ONLY=sound timeout 110 bash tools/gates.sh orb_test 2>&1 | grep -v "ok$" | tail -${1:-20})
