#!/usr/bin/env bash
# What cl.sh takes and refuses, in a little repository of its own, with a `gh` that has one
# pull request by heart.
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
fail=0
is() { [ "$2" = "$3" ] || { printf '  FAIL  %s\n  want: %s\n  got:  %s\n' "$1" "$2" "$3"; fail=1; }; }

mkdir -p "$work/tools" "$work/bin"
cp "$ROOT/tools/cl.sh" "$work/tools/"
cd "$work" || exit 1
printf '[workspace]\nname = "orion"\nversion = "0.1.0"\n' > Orbit.toml
printf '# Changelog\n\n## [Unreleased]\n\n### Added\n- a thing\n\n## [0.1.0] - 2026-07-28\n' > CHANGELOG.md
git init -q . && git config user.name a && git config user.email a@b && git config core.autocrlf false
git add Orbit.toml CHANGELOG.md tools && git commit -qm one && export BASE=HEAD

takes() { local said; said="$(bash tools/cl.sh check "$1" "${2:-}" 2>&1)" || { echo "  FAIL  refused: $1 / ${2:-}: $said"; fail=1; }; }
refuses() { ! bash tools/cl.sh check "$1" "${2:-}" > /dev/null 2>&1 || { echo "  FAIL  taken: $1 / ${2:-}"; fail=1; }; }
takes "!Add Climbing ivy"
takes "!Update 2D games build again" $'- a point\n\n#Build #Pages'
takes "!Del Old examples" "#Undo CL-12"
takes "!Add Sand for the desert" "#Desert"
refuses "ivy that climbs"
refuses "!Fix Climbing ivy"
refuses "!Add climbing ivy"
refuses "!Add Climbing ivy."
takes "!Add CL-4 Climbing ivy"
refuses "!Add CL-4 climbing ivy"
refuses "!Add Climbing ivy that goes on for so long that nobody who reads the list sees the end"
refuses "!Del Old examples" "#Undo"
refuses "!Add Climbing ivy" "#Minor"
refuses "!Add Climbing ivy" "#Minor #Patch"

text=$'_Asked for by a_\r\n\r\n- One point\r\n- Another\r\n\r\n#Build #Undo CL-7\r\n\r\n## What proves it\r\n- [x] gates\r\n- not a point\r\n#Slow'
is "tags stand before the first heading" $'#Build\n#Undo CL-7' "$(bash tools/cl.sh tags "$text")"
is "a word with # in a line is no tag" "" "$(bash tools/cl.sh tags "it mends #Build and #12")"

cat > bin/gh <<'END'
#!/usr/bin/env bash
case "$*" in *title*) echo "${SAID:-!Update Fix black menu}" ;; *body*) printf '%s\n' "$TEXT" ;; esac
END
chmod +x bin/gh
is "the words of the commit" $'!Update CL-494 Fix black menu\n\n- One point\n- Another\n\n#Build #Undo CL-7' "$(TEXT="$text" PATH="$work/bin:$PATH" bash tools/cl.sh message 494)"
is "a number in the title is not said twice" "!Update CL-494 Fix black menu" "$(SAID="!Update CL-494 Fix black menu" TEXT="" PATH="$work/bin:$PATH" bash tools/cl.sh message 494)"
is "a commit without points or tags" "!Update CL-494 Fix black menu" "$(TEXT="" PATH="$work/bin:$PATH" bash tools/cl.sh message 494)"

echo one > thing; git add thing; git commit -qm "!Add CL-7 Thing"; git update-ref refs/remotes/origin/dev HEAD
bash tools/cl.sh undo 7 > /dev/null 2>&1
is "what is taken back is gone" no "$([ -e thing ] && echo yes || echo no)"
git reset -q --hard

# What is in since the changelog was last written is told by the commits.
in_it() { git commit -q --allow-empty -m "$1"; }
in_it $'!Add CL-8 Climbing ivy\n\n- It climbs.\n- Walls & roofs hold it\n\n#Build'; in_it $'!Del CL-9 Old examples'; in_it '!Update CL-11 Mend dev: ask less'; in_it "Take dev in"
is "patch" "0.1.0 -> 0.1.1" "$(bash tools/cl.sh version patch | cut -d. -f1-5)"; git checkout -q Orbit.toml CHANGELOG.md
is "major" "0.1.0 -> 1.0.0" "$(bash tools/cl.sh version major | cut -d. -f1-5)"; git checkout -q Orbit.toml CHANGELOG.md
is "minor" "0.1.0 -> 0.2.0" "$(bash tools/cl.sh version minor | cut -d. -f1-5)"
want="# Changelog

## [Unreleased]

## [0.2.0] - $(date +%Y-%m-%d)

### Added
- **Climbing ivy** - It climbs. Walls & roofs hold it (CL-8)
- **Thing** (CL-7)
- a thing

### Removed
- **Old examples** (CL-9)

## [0.1.0] - 2026-07-28"
is "the list is made from the commits" "$want" "$(cat CHANGELOG.md)"
takes "!Add Climbing ivy" "#Minor"
refuses "!Add Climbing ivy" "#Patch"
refuses "!Add Climbing ivy"
git commit -qam "!Add CL-10 Next" && takes "!Add Climbing ivy"
is "what the changelog has is not told again" "" "$(bash tools/cl.sh news)"
echo "- mine" >> CHANGELOG.md
refuses "!Add Climbing ivy"
takes "!Update Take ivy back" "#Undo CL-8"
[ $fail = 0 ] && echo "cl: ok"
exit $fail
