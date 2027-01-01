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
mkdir "$KEPT"; printf -- "- A point\n" > "$KEPT/5"
cat > "$work/bin/gh" <<'END2'
#!/usr/bin/env bash
# 5 is the pull request, 9 the issue about dev; what each says lies in a file.
for word in "$@"; do case "$word" in body=*) body="${word#body=}" ;; esac; done
case "$*" in
    *"-X PUT"*) echo merged ;;
    *"-X PATCH"*) printf '%s\n' "$body" > "$KEPT/${4##*/}" ;;
    *issues\?*) [ ! -e "$KEPT/9" ] || echo 9 ;;
    *issues/*) cat "$KEPT/${2##*/}" ;;
    */issues\ *) printf '%s\n' "$body" > "$KEPT/9" ;;
    *pulls\?*) echo 5 ;;
    *pulls/*.title*) echo "!Add Leaf" ;;
    *pulls/*.body*) cat "$KEPT/5" ;;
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
echo 'echo "asked $1, $(LC_ALL=C ls | tr "\n" " ")"; [ ! -e broken ]' > tools/gates.sh
printf 'dist/\n' > .gitignore; printf 'version = "0.1.0"\n' > Orbit.toml; echo > CHANGELOG.md
keep() { git add -A && git commit -qm "$1"; }
keep one; git remote add origin "$work/hub"; git push -q origin dev
git checkout -qb leaf; echo > leaf; keep leaf
wants "what is not pushed is not asked" "$(bash tools/prove.sh 2>&1)" "push first"
git push -q origin leaf
git checkout -q dev; echo > root; keep root; git push -q origin dev; git checkout -q leaf
git fetch -q origin
wants "a merge without an answer is refused" "$(bash tools/cl.sh merge 5 2>&1)" 'no "Gates on Linux: green"'

echo > broken   # here and not pushed, so it is no part of it
said="$(bash tools/prove.sh 2>&1)"; rm broken
wants "it is joined with dev" "$said" "leaf root tools"
wants "what it touches is asked" "$said" "asked --touched"
wants "the answer is kept" "$said" "Gates on $here: green at $(git rev-parse leaf), what is touched"
if [ $here = Linux ]; then
    wants "with an answer it goes in" "$(bash tools/cl.sh merge 5 2>&1)" merged
    printf '\n#Slow\n' >> "$KEPT/5"
    wants "#Slow asks for every gate" "$(bash tools/cl.sh merge 5 2>&1)" "prove.sh all"
    bash tools/prove.sh all > /dev/null 2>&1
    wants "and is let in with them" "$(bash tools/cl.sh merge 5 2>&1)" merged
    wants "the old answer is gone" "$(grep -c '^Gates on' "$KEPT/5")" 1
    wants "and the point is there" "$(cat "$KEPT/5")" "- A point"
fi

wants "dev the first time is every gate" "$(bash tools/prove.sh dev 2>&1)" "Gates on $here: green at $(git rev-parse origin/dev), every gate"
wants "dev that is proved is not asked again" "$(bash tools/prove.sh dev 2>&1)" "green on $here already"
green="$(git rev-parse origin/dev)"
git checkout -q dev; echo > broken; keep broken; git push -q origin dev; git checkout -q leaf
said="$(bash tools/prove.sh dev 2>&1)"
wants "then what came since" "$said" "asked --touched"
wants "red is kept too" "$(cat "$KEPT/9")" "Gates on $here: red at $(git rev-parse origin/dev), what is touched"
wants "with the last green" "$(cat "$KEPT/9")" "green at $green"
wants "and holds the next one back" "$(bash tools/cl.sh merge 5 2>&1)" "$([ $here = Linux ] && echo "dev is RED" || echo "no \"Gates on Linux")"
PRIVATE=false; wants "in an open repository GitHub asks, not this" "$(bash tools/cl.sh merge 5 2>&1)" merged
[ $fail = 0 ] && echo "prove: ok"
exit $fail
