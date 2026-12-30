#!/usr/bin/env bash
# slower.sh before.txt after.txt - what a picture costs more than it did: two lists written by
# `speed_test.sh --write`, and a warning for each number that grew by over 3 %.
awk '
    /^#/ || NF < 4 { next }
    { key = $1 " at " $2 "/s: " $3 }
    NR == FNR { was[key] = $4; next }
    (key in was) && $4 != was[key] {
        part = was[key] > 0 ? ($4 / was[key] - 1) * 100 : 100
        if (part > 3) { printf "::warning::slower: %s %s -> %s (%+.0f %%)\n", key, was[key], $4, part; worse++ }
        else if (part < -3) { printf "faster: %s %s -> %s (%+.0f %%)\n", key, was[key], $4, part; better++ }
    }
    END { printf "%d numbers worse, %d better\n", worse, better }
' "$1" "$2"
