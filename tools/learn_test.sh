#!/usr/bin/env bash
# learn_test.sh - does what the tab "Learn" shows work, and as it does natively?
#
#   bash tools/learn_test.sh            # all of it
#   bash tools/learn_test.sh quick      # the programs of the orbs, and some of the language's tests
#
# Every program in orbs/*/examples becomes a page's own, and one that only prints says the same as
# natively. The language's tests give the answer in their name by the same road. Not when `quick`, but
# for a change of the compiler: the compiler itself as WebAssembly, a program it compiles there, and
# whether twice as much takes twice as long (tools/grows.mjs).
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
command -v node > /dev/null || { echo "  SKIP no node here"; exit 0; }
command -v wasm-ld > /dev/null || { echo "  SKIP no wasm-ld here"; exit 0; }
case "$(uname -s)" in MINGW*|MSYS*|CYGWIN*) ;; *) ulimit -s unlimited 2>/dev/null || ulimit -s 65500 2>/dev/null || true ;; esac
# A pull request asks what it touches (tools/gates.sh --touched), and `dev` asks for all of it.
how="${1:-}"
[ -z "${REACHED+set}" ] || how=quick
bash tools/learn.sh base || exit 1
# With the compiler touched it is at least built for a page: a function the runtime lacks there shows in the link.
[ "$how" = quick ] && [ -z "${COMPILER:-}" ] || bash tools/learn.sh compiler || exit 1
node tools/learn_test.mjs $how || exit 1

# `orbit learn` of an Orion that is installed: its own pages and nothing else, for as long as they are wanted.
work="$(mktemp -d)"
trap 'kill "${learn:-}" 2> /dev/null; wait 2> /dev/null; rm -rf "$work"' EXIT
mkdir -p "$work/dist/learn/site" "$work/runtime"
cp dist/orbit.exe "$work/dist/"
echo pages > "$work/dist/learn/site/index.html"; echo secret > "$work/dist/learn/secret.txt"
# In a project it begins with pages of that project, made of its code as it is.
echo '[{"orb":"text"}]' > "$work/dist/learn/site/learn.json"
printf '[package]\nname = "boat"\n' > "$work/Orbit.toml"
printf '# A boat.\n\n# How fast it goes.\ndefine speed(wind: number) -> number:\n    example speed(2) is 1\n    wind // 2\n\ndefine main(): print_line("{speed(4)}")\n' > "$work/boat.or"
echo 1 > "$work/beat"
(cd "$work" && exec dist/orbit.exe learn craft.craft_turn --quiet --while=beat) > "$work/said.txt" 2>&1 & learn=$!
for _ in $(seq 50); do grep -q ^ready "$work/said.txt" && break; sleep 0.2; done
address="$(sed -n 's/^ready //p' "$work/said.txt" | tr -d '\r')"
case "$address" in http://127.0.0.1:*/\#craft-craft-turn) ;; *) cat "$work/said.txt"; echo "  FAIL orbit learn says no address"; exit 1 ;; esac
said="$(node -e '
const http = require("http"), at = new URL(process.argv[1]);
const ask = (path, host = at.host) => new Promise((done) => http.get({ port: at.port, host: "127.0.0.1", path, headers: { host } }, (r) => { let all = ""; r.on("data", (d) => { all += d; }); r.on("end", () => done(`${r.statusCode}${all.trim()}`)); }));
const own = (said) => JSON.parse(said.slice(3)).map((one) => [one.orb, one.title, one.guide, ...(one.facts || []).map((f) => [f.name, f.head, f.note, f.examples, f.used_by.length])].flat().join("|")).join(" ").replace(/\n+/g, "/");
(async () => console.log(await ask("/"), own(await ask("/learn.json")), await ask("/../secret.txt"), await ask("/", "elsewhere.example")))();
' "$address")"
[ "$said" = "200pages yours|boat|# boat/A boat.|speed|define speed(wind: number) -> number:|How fast it goes.|speed(2) is 1|1 text|| 404 403" ] || { echo "  FAIL orbit learn answers $said"; exit 1; }
# Asked again with the same `--while` it shows another name from the one that is there, and leaves.
again="$(cd "$work" && dist/orbit.exe learn flora --quiet --while=beat | tr -d '\r')"
[ "$again" = "ready ${address%%#*}#flora" ] || { echo "  FAIL orbit learn asked again says $again, not ${address%%#*}#flora"; exit 1; }
# It is read again and again, and on Windows a file that somebody has open cannot be taken away just then.
for _ in $(seq 50); do rm "$work/beat" 2> /dev/null && break; sleep 0.1; done
for _ in $(seq 50); do kill -0 "$learn" 2> /dev/null || break; sleep 0.2; done
if kill -0 "$learn" 2> /dev/null; then echo "  FAIL orbit learn goes on when nobody wants it"; exit 1; fi
echo "  orbit learn: ok"
