#!/usr/bin/env bash
# packs.sh - writes the `lib.or` of each pack in packs/: a pack is files and a list of them, and no code is written for it by hand.
#
#   bash tools/packs.sh            after a file is laid in, or a line in a `sounds.txt` is changed
#   bash tools/packs.sh --check    says which one is not as its list
#
# A line of sounds.txt is: what sort it is, the name in the program, the file, how loud, and what it is. The sorts are
#   keys    an instrument: its notes lie in the file
#   round   one that goes round without an end
#   each    another of its files each time
#   calls   many short ones in one file, by name: the names stand where the loudness does, and a .tune beside it may have more
set -eu
cd "$(dirname "$0")/.."
wrong=0
for list in packs/*/sounds.txt; do
    dir="${list%/*}"; pack="${dir##*/}"; new="$dir/.lib.or"
    tr -d '\r' < "$list" | awk -v pack="$pack" '
        function said(from,   i, s) { s = $from; for (i = from + 1; i <= NF; i++) s = s " " $i; return s }
        function bytes(file) { return "embed \"assets/" file "\"" }
        /^[ \t]*(#.*)?$/ { next }
        { sort[++n] = $1; name[n] = $2; file[n] = $3; loud[n] = $4; says[n] = said(5); any[$1] = 1 }
        END {
            print "# " pack " - recordings by name. Written by tools/packs.sh from sounds.txt: change that, and not this.\n"
            if (any["calls"]) { print "use log (log_error)"; print "use tasks (Job, aside, wait_for)" }
            print "use sound"
            if (any["calls"]) print "use sound (Tune, read_tune, silent_tune, sound_in)"
            if (any["round"]) print "\n# No two that play at once go at the same pace, so the same one in two places is two. It is unpacked the first time it is asked for and then kept.\ndefine round_it(name: text, bytes: text, loud: f32) -> Sound: louder(looped_by(kept_recording(\"" pack " {name}\", bytes, whole: true), vary(0.95, 1.05)), loud)"
            for (i = 1; i <= n; i++) {
                print "\n# " says[i]
                if (sort[i] == "keys") {
                    print "public define " name[i] "() -> Recording:\n    example length(" name[i] "().keys) > 1\n    kept_recording(\"" pack " " name[i] "\", " bytes(file[i]) ")"
                } else if (sort[i] == "round") {
                    print "public define " name[i] "() -> Sound:\n    example lasts(" name[i] "()) is -1\n    round_it(\"" name[i] "\", " bytes(file[i]) ", " loud[i] ")"
                } else if (sort[i] == "each") {
                    many = split(file[i], f, ","); all = ""
                    for (k = 1; k <= many; k++) all = all (k > 1 ? ", " : "") "recorded(recording_in(" bytes(f[k]) "))"
                    print "public define " name[i] "() -> list of Sound:\n    example length(" name[i] "()) is " many "\n    [" all "]"
                } else if (sort[i] == "calls") {
                    split(file[i], f, ","); k = split(loud[i], c, ","); all = ""; me = name[i]; slot = pack ":" me
                    for (j = 1; j <= k; j++) all = all (j > 1 ? ", " : "") "\"" c[j] "\""
                    print "public define " me "(name: text) -> Sound:\n    example lasts(" me "(\"" c[1] "\")) > 0\n    if not slot_has(\"" slot " {name}\"): slot_set(\"" slot " {name}\", " me "_made(name))\n    slot_get(\"" slot " {name}\")\n"
                    print "# The names in the file, in the order they lie in it.\n" me "_names = [" all "]\n"
                    print "define " me "_made(name: text) -> Sound:"
                    print "    if not has(" me "_names, name): return " (f[2] ? "sound_in(" me "_read(), name)" : "sound_in(silent_tune(), name)")
                    print "    all = " me "_unpacked()\n    one_of(loop i, key in all.keys where " me "_names[key.pitch as number - 1] is name: collect recorded_by(piece_of(all, i), vary(0.93, 1.07)))\n"
                    print "define " me "_begun(_n: number) -> Recording: recording_in(" bytes(f[1]) ")\n"
                    print "# Unpacks them on another core, for whoever calls it in good time: a game as it begins, or in every picture, for only the first time does anything.\n# Without it the first call unpacks them all, and that picture is late.\n# no example: when it is done depends on the machine - proven by test_every_" me "_is_heard_and_is_over"
                    print "public define " me "s_ahead():\n    if not slot_has(\"" slot "\") and not slot_has(\"" slot " coming\"): slot_set(\"" slot " coming\", aside(" me "_begun, 0))\n"
                    print "define " me "_unpacked() -> Recording:\n    if not slot_has(\"" slot "\"):\n        if slot_has(\"" slot " coming\"):\n            job: Job<Recording> = slot_get(\"" slot " coming\")\n            slot_set(\"" slot "\", wait_for(job))\n        else: slot_set(\"" slot "\", " me "_begun(0))\n    slot_get(\"" slot "\")\n"
                    if (f[2]) print "define " me "_read() -> Tune:\n    choose read_tune(" bytes(f[2]) "):\n        ok(it) then it\n        error(why) then:\n            log_error(\"" f[2] ": {why}\")\n            silent_tune()\n"
                    print "define test_every_" me "_is_heard_and_is_over():\n    " me "s_ahead()\n    loop name in " me "_names:\n        it = " me "(name)\n        # One that never ends would be kept in the speakers for good.\n        require lasts(it) > 0.1 and lasts(it) < 9\n        # Which one it is, is chosen when it is played.\n        edit s = new_speakers()\n        _ = play(edit s, it)\n        require any(heard(edit s, 24000), (x: f32) -> truth: abs(x) > 0.02)"
                }
            }
            if (any["round"]) {
                all = ""
                for (i = 1; i <= n; i++) if (sort[i] == "round") { family = name[i]; sub(/_.*/, "", family); short = name[i]; sub(/^[a-z]+_/, "", short); all = all (all == "" ? "{" : ",\n        ") "\"" short "\": " name[i] "()"; first = first == "" ? short : first }
                print "\n# All that go round, by the names that a sound place has for its bed.\npublic define " family "_sounds() -> table of Sound:\n    example has(" family "_sounds(), \"" first "\")\n    " all "}"
            }
        }' > "$new"
    if [ "${1:-}" = --check ]; then
        tr -d '\r' < "$dir/lib.or" | cmp -s - "$new" || { echo "  FAIL  $dir/lib.or is not as sounds.txt says: bash tools/packs.sh"; wrong=1; }
        rm "$new"
    else mv "$new" "$dir/lib.or"; fi
done
exit $wrong
