#!/usr/bin/env bash
# What dev_is_green.sh makes of the runs on GitHub, with a `gh` that has them by heart: run 3
# is the newest, and each says what its jobs on Linux and Windows ended with.
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
cat > "$work/gh" <<'END'
#!/usr/bin/env bash
case "$2" in
    repos/a/b) echo "${PRIVATE:-false}" ;;
    */commits\?*) printf '3\n2\n1\n' ;;
    */status*) run="${2%/status*}"; case "$4" in *Linux*) at=1 ;; *) at=2 ;; esac; cut -d, -f$at "$RUNS/${run##*/}" ;;
    *green.yml/runs*) printf '3\n2\n1\n' ;;
    *) run="${2%/jobs*}"; tr ',' '\n' < "$RUNS/${run##*/}"; [ ! -s "$RUNS/${run##*/}" ] || echo ;;
esac
END
chmod +x "$work/gh"
export RUNS="$work" GITHUB_REPOSITORY=a/b PATH="$work:$PATH"
fail=0
# asked wanted title newest before oldest [text]
asked() {
    printf '%s' "$3" > "$work/3"; printf '%s' "$4" > "$work/2"; printf '%s' "$5" > "$work/1"
    if bash "$ROOT/tools/dev_is_green.sh" "$2" "${6:-}" > "$work/said"; then local got=in; else local got=out; fi
    [ $got = "$1" ] || { echo "  FAIL  \"$2\" is let $got after $3 / $4 / $5: $(head -1 "$work/said")"; fail=1; }
}
good=success,success bad=failure,success
asked in "a word" $good $bad $bad
asked out "a word" $bad $good $good
asked in "!Update Mend dev: a word" $bad $good $good
asked in "!Update CL-9 Mend dev: a word" $bad $good $good
asked in "!Del A word" $bad $good $good "#Undo CL-12"
asked out "!Del A word" $bad $good $good "takes back #Undo CL-12"
# The newest goes on: with one answer, with none, or red already.
asked out "a word" "success,none yet" $bad $good
asked out "a word" success $bad $good
asked in "a word" "" $good $bad
asked out "a word" "none yet,failure" $good $good
# In a private repository each system has its own last word, and one that said nothing holds nobody back.
export PRIVATE=true
asked in "a word" success, ,success failure,failure
asked out "a word" success, ,failure success,success
asked in "!Update Mend dev: a word" success, ,failure success,success
asked in "a word" , , ,
[ $fail = 0 ] && echo "dev_is_green: ok"
exit $fail
