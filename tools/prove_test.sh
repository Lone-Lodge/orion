#!/usr/bin/env bash
# prove.sh joins what is pushed with dev, runs the gates on that, and keeps the answer; cl.sh merge
# asks for it in a private repository. A little repository with gates of its own, and a `gh` that
# keeps the answers in a file.
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
fail=0
wants() { case "$2" in *"$3"*) ;; *) printf '  FAIL  %s\n  want: %s\n  got:  %s\n' "$1" "$3" "$2"; fail=1 ;; esac; }
case "$(uname -s)" in MINGW*|MSYS*|CYGWIN*) here=Windows ;; Darwin) here=Mac ;; *) here=Linux ;; esac
git merge-tree --write-tree HEAD HEAD > /dev/null 2>&1 || { echo "SKIP: this git is older than 2.38"; exit 0; }

mkdir "$work/bin"
export KEPT="$work/kept" PRIVATE=true GITHUB_REPOSITORY=a/b PATH="$work/bin:$PATH"
touch "$KEPT"
cat > "$work/bin/gh" <<'END2'
#!/usr/bin/env bash
case "$*" in
    *"-X PUT"*) echo merged ;;
    *statuses/*) sha="${2##*/}"; echo "$sha|${6#context=}|${4#state=}" >> "$KEPT"; echo "prove: ${6#context=} ${4#state=}, ${8#description=}" ;;
    *"/status?"*) sha="${2%/status*}"; name="${4#*== \"}"; name="${name%%\"*}"; grep "^${sha##*/}|$name|" "$KEPT" | tail -1 | cut -d'|' -f3 ;;
    *"/commits?"*) git rev-list origin/dev ;;
    *pulls/*.title*) echo "!Add Leaf" ;;
    *pulls/*.body*) echo "${TEXT:-}" ;;
    *pulls/*.head.sha*) git rev-parse leaf ;;
    *.private*) echo "$PRIVATE" ;;
esac
END2
printf "%s\n" "#!/bin/sh" "echo 0" > "$work/bin/id"   # the packages are not what is tried here
chmod +x "$work/bin/gh" "$work/bin/id"

git init -q --bare "$work/hub" && git init -q -b dev "$work/here" && cd "$work/here" || exit 1
git config user.name a; git config user.email a@b; git config core.autocrlf false
mkdir -p tools .github/actions/packages; echo true > .github/actions/packages/install.sh; cp "$ROOT"/tools/{prove,cl,dev_is_green}.sh tools/
echo 'mkdir -p dist' > tools/bootstrap.sh
echo 'echo "asked $1, $(ls | tr "\n" " ")"; [ ! -e broken ]' > tools/gates.sh
printf 'dist/\n' > .gitignore; printf 'version = "0.1.0"\n' > Orbit.toml; echo > CHANGELOG.md
keep() { git add -A && git commit -qm "$1"; }
keep one; git remote add origin "$work/hub"; git push -q origin dev
git checkout -qb leaf; echo > leaf; keep leaf
wants "what is not pushed is not asked" "$(bash tools/prove.sh 2>&1)" "push first"
git push -q origin leaf
git checkout -q dev; echo > root; keep root; git push -q origin dev; git checkout -q leaf
git fetch -q origin
wants "a merge without an answer is refused" "$(bash tools/cl.sh merge 5 2>&1)" 'no green "gates on Linux"'

echo > broken   # here and not pushed, so it is no part of it
said="$(bash tools/prove.sh 2>&1)"; rm broken
wants "it is joined with dev" "$said" "leaf root tools"
wants "what it touches is asked" "$said" "asked --touched"
wants "the answer is kept" "$said" "gates on $here success"
if [ $here = Linux ]; then
    wants "with an answer it goes in" "$(bash tools/cl.sh merge 5 2>&1)" merged
    wants "#Slow asks for every gate" "$(TEXT='#Slow' bash tools/cl.sh merge 5 2>&1)" 'no green "whole on Linux"'
    bash tools/prove.sh all > /dev/null 2>&1
    wants "and is let in with them" "$(TEXT='#Slow' bash tools/cl.sh merge 5 2>&1)" merged
fi

wants "dev the first time is every gate" "$(bash tools/prove.sh dev 2>&1)" "whole on $here success, every gate"
wants "dev that is proved is not asked again" "$(bash tools/prove.sh dev 2>&1)" "green on $here already"
green="$(git rev-parse origin/dev)"
git checkout -q dev; echo > broken; keep broken; git push -q origin dev; git checkout -q leaf
said="$(bash tools/prove.sh dev 2>&1)"
wants "then what came since" "$said" "since ${green:0:8}"
wants "red is kept too" "$said" "whole on $here failure"
wants "and holds the next one back" "$(bash tools/cl.sh merge 5 2>&1)" "$([ $here = Linux ] && echo "dev is RED" || echo "no green")"
PRIVATE=false; wants "in an open repository GitHub asks, not this" "$(bash tools/cl.sh merge 5 2>&1)" merged
[ $fail = 0 ] && echo "prove: ok"
exit $fail
