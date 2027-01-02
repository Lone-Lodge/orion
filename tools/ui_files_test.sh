#!/usr/bin/env bash
# ui_files_test.sh - what is on the screen, said in `ui/*.ui` beside the program: every way to say it comes out as the
# parts it should, what is wrong is told with its file and line, and the compiler that stays sees a file that changes or comes.
#
#   bash tools/ui_files_test.sh
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
case "$(uname -s)" in MINGW*|MSYS*|CYGWIN*) ;; *) ulimit -s unlimited 2>/dev/null || ulimit -s 65500 2>/dev/null || true ;; esac
export ORION="$ROOT/dist/orion.exe" ROOT WORK="$ROOT/dist/.ui_files_test"
rm -rf "$WORK"; mkdir -p "$WORK/shown/ui"; cd "$WORK/shown" || exit 1
fail=0
wrong() { echo "  FAIL  $1"; fail=1; }

printf '[package]\nname = "shown"\n' > Orbit.toml
cat > shown.or <<'P'
use ui
use math
use window
use world

component coin: number
singleton Purse: coins: number = 0
singleton View: wide: f32 = 800
type State: going, won
singleton Round: state: State = State.won
event Again
event Louder: value: f32 = 0
event Turned: on: truth = false
event Picked: pick: number = 0
event Wrote: written: text = ""
event Bought: what: text, many: number = 1
event PutIn: slot: number, dragged: text = ""
singleton Bag: names: list of text = [], last: text = ""
system put_away(edit bag: Bag, put_in: PutIn): bag.last = "{put_in.dragged} in {put_in.slot}"

public define many_said(n: number) -> text: "{n} coins"
public define more_of(purse: Purse) -> list of Part<Event>: [words("{purse.coins}")]
define half_of(n: number) -> number: n / 2
most = 10

define send(e: Event) -> Event: e

define hand_at(what: text, x: f32, y: f32) -> window.Event: window.Event{what: what, key: "mouse_left", x: x, y: y}

define place_or(u: Ui, says: text) -> Vec2:
    choose place_of(u, says):
        some(p) then p
        none then vec2(0, 0)

define seen(g: Game):
    edit known = nothing_known()
    print_line(read_out(screen(run_ui_all(g, edit known) + run_ui_purse(g))))

define main():
    edit g = new_game()
    loop i in 1 to 3: _ = spawn_now(edit g, Entity{coin: some(i * 3)})
    seen(g)
    g.purse.coins = 4
    g.view.wide = 500
    enable(edit g, "all", false)
    seen(g)
    edit u = new_ui()
    at_first = Screen{width: 1280, height: 720, scale: 1, time: 0, step: 0.1, events: [], down: [], mouse_x: 0, mouse_y: 0}
    g.bag.names = loop i in 0 until 1000: collect "thing {i}"
    edit bag_ui = new_ui()
    _ = ask(edit bag_ui, at_first, screen(run_ui_bag(g)))
    print_line(read_out(screen(run_ui_bag(g))))
    from = place_or(bag_ui, "thing 1")
    to = place_or(bag_ui, "slot 1")
    edit did = ask(edit bag_ui, Screen{..at_first, events: [hand_at("mouse_move", from.x, from.y), hand_at("mouse_down", from.x, from.y)]}, screen(run_ui_bag(g)))
    did = did + ask(edit bag_ui, Screen{..at_first, events: [hand_at("mouse_move", to.x, to.y)]}, screen(run_ui_bag(g)))
    did = did + ask(edit bag_ui, Screen{..at_first, events: [hand_at("mouse_up", to.x, to.y)]}, screen(run_ui_bag(g)))
    loop d in did: g.commands.sent = append(g.commands.sent, with_said(d.what, d.value, d.on, d.pick, d.written, d.carried))
    step(edit g)
    print_line(g.bag.last)
    print_line("{length(run_ui_every(g))} kinds, {length(ask(edit u, at_first, screen(run_ui_every(g))))} pressed")
P
cat > ui/purse.ui <<'P'
# Nothing is seen of it before the first one.
title purse:
    at = top
    hidden = purse.coins is 0
    says = purse.coins   # a number becomes text

template buys like button:
    sends = Again
    main = view.wide > 700
P
cat > ui/all.ui <<'P'
panel all:
    at = top_left
    words:
        says = "{many_said(purse.coins)}, # {length(all(coin))} lie there"  # a comment
    slider loud:
        says = "Sound"
        value = 0.5
        sends = Louder
    row:
        button:
            says = "Again"
            sends = Again{}
            tone = good
            tip = "From the start"
            also_sends = Again
        buys two:
            says = "Two"
            sends = Bought{what: "two", many: 2}
    words:
        each = c in all(coin)
        hidden = c.coin > 6
        says = "worth {c.coin}"
    title:
        hidden = round.state is not won
        margin = most
        says = "Won"
    title:
        hidden = round.state is won and most is 10
        says = "Lost of {most}"
    row slots:
        each = i in 0 until 2

        words:
            says = "slot {i}"

P
cat > ui/bag.ui <<'P'
list bag:
    at = left
    tall = 200
    row_tall = 50
    button:
        each = i, name in bag.names
        hidden = name is "thing 0"
        says = name
        sends = Bought{what: name, many: i}
        drags = "{name} nr {i}"
row slots:
    at = right
    button:
        each = i in 0 until 2
        says = "slot {i}"
        sends = Again
        drops = PutIn{slot: i}
image shield:
    at = top
    picture = "shield.png"
    wide = 40
P
python -c "
import struct, sys, zlib
piece = lambda kind, data: struct.pack('>I', len(data)) + kind + data + struct.pack('>I', zlib.crc32(kind + data))
open('ui/shield.png', 'wb').write(b'\x89PNG\r\n\x1a\n' + piece(b'IHDR', struct.pack('>IIBBBBB', 2, 1, 8, 6, 0, 0, 0)) + piece(b'IDAT', zlib.compress(b'\0' + b'\xff\0\0\xff' * 2)) + piece(b'IEND', b''))"
# What is seen of a feature that is not used is not there either, whatever it speaks of.
printf 'singleton Cold: at: number = 0\n' > cold.or
printf 'title cold:\n    says = cold.at\n' > ui/cold.ui
# Each kind with each thing it can have, and what every part can have: all of it has to be known to `ui` as well.
python - "$ROOT/orbs/ui/ui_live.or" > ui/every.ui <<'P'
import re, sys
source = open(sys.argv[1], encoding='utf-8').read()
said = {'says': '"a"', 'written': '"a"', 'tip': '"a"', 'badge': '"1"', 'shows': '"a"', 'hint': '"a"', 'picture': '"=star"', 'key': '"k"', 'pad': '"west"', 'action': '"jump"', 'over': 'vec3(1, 2, 3)', 'above': '2', 'stays': 'true',
    'on': 'true', 'main': 'true', 'open': 'true', 'resizes': 'true', 'small': 'true', 'centred': 'true', 'bold': 'true', 'grow': 'true', 'off': 'false', 'arrives': 'true', 'hidden': 'false',
    'options': '["a", "b"]', 'back': 'Again', 'also_sends': 'Again', 'from': 'more_of(purse)', 'at': 'top', 'align': 'right', 'tone': 'good', 'colour': 'vec4(1, 0, 0, 1)', 'each': 'n in 0 until 1', 'high': '2'}
tells = {'value': 'Louder', 'on': 'Turned', 'pick': 'Picked', 'written': 'Wrote', '': 'Again'}
common = re.search(r'^ui_common = "(.*)"', source, re.M)[1].split()
have = source[source.index('define ui_can_have'):source.index('define ui_edges')]
some = {name: re.findall(r'"(\w+)"', fields) for names, fields in re.findall(r'has\(\[(.*?)\], kind.name\) then \[(.*?)\]', have) for name in re.findall(r'"(\w+)"', names)}
said.update({'drops': 'PutIn{slot: 1}', 'takes': 'mouse'})
for i, (name, takes, rest) in enumerate(re.findall(r'\b(?:kind|holder)\("(\w+)", "([^"]*)"(?:, "(\w*)")?\)', source)):
    fields = takes.replace('!', '').split()
    print(f'{name} every{i}:')
    of_all = ['stays', 'each', 'hidden'] if name == 'hint' else [f for f in common if f != 'tip' or rest != 'written'] + some.get(name, [])
    for field in fields + [f for f in of_all if f not in fields]:
        print(f'    {field} = {tells[rest] if field == "sends" else '"shield.png"' if (name, field) == ("image", "picture") else said.get(field, "1")}')
    if name == 'list': print('    words:\n        each = n in 0 until 3\n        says = n')
P
"$ORION" shown.or shown.ll "--lib=$ROOT/orbs" "$ROOT/orbs" > log.txt 2>&1 || { cat log.txt; exit 1; }
"$ROOT/dist/orbit.exe" run shown.or 2>&1 | tr -d '\r' | grep -v '^  ' > said.txt
cat > want.txt <<'P'
0 coins, # 3 lie there
slider Sound: 50 %
button Again. From the start. Also it_again(Again{nothing: false})
button Two
worth 3
worth 6
Won
slot 0
slot 1
4
button thing 1. Can be moved
button thing 2. Can be moved
button thing 3. Can be moved
button thing 4. Can be moved
button thing 5. Can be moved
button thing 6. Can be moved
button thing 7. Can be moved
button thing 8. Can be moved
button thing 9. Can be moved
button slot 0
button slot 1
thing 1 nr 1 in 1
41 kinds, 0 pressed
P
diff want.txt said.txt || wrong "the parts are not those that are said"

# What is wrong, and where. Each has a folder of its own.
mkdir "$WORK/bad"; n=0
{ sed '/^define seen/,$d' shown.or; printf 'define main():\n    edit g = new_game()\n    print_line(read_out(screen(run_ui_bag(g))))\n    g.now.step = 1\n'; } > "$WORK/bad/shown.or"
bad() { # "file:line" "what is said" and the file on stdin
    n=$((n + 1)); local dir="$WORK/bad/$n"
    mkdir -p "$dir/ui"; cp Orbit.toml ../bad/shown.or "$dir"; cat > "$dir/ui/bag.ui"
    printf '%s\n%s\n' "$1" "$2" > "$dir/want"
}
bad 1 'there is no part called `titel`; did you mean `title`?' <<< $'titel bag:\n    says = "a"'
bad 3 'a `title` has no `sais`; did you mean `says`?' <<< $'# A word.\ntitle bag:\n    sais = "a"\n    says = "b"'
bad 1 'a `button` needs `sends`, the event that is sent when it is used' <<< $'button bag:\n    says = "a"'
bad 3 'nothing says `event Agian`; did you mean `Again`?' <<< $'button bag:\n    says = "a"\n    sends = Agian'
bad 4 'a `slider` tells `value`, and `Again` has no place for it; write `event Again: value: f32 = 0`' <<< $'slider bag:\n    says = "a"\n    value = 1\n    sends = Again'
bad 3 'this stands further in than what it belongs to' <<< $'title bag:\n    says = "a"\n        at = top'
bad 4 'say `at` before the parts that are in this one' <<< $'panel bag:\n    title:\n        says = "a"\n    at = top'
bad 2 '`at` is one of top_left, top,' <<< $'title bag:\n    at = middle\n    says = "a"'
bad 4 'only what stands outermost in the file has a place' <<< $'panel bag:\n    title:\n        says = "a"\n        at = top'
bad 3 'a `title` has no `key`' <<< $'title bag:\n    says = "a"\n    key = "k"'
bad 3 '`says` is said twice' <<< $'title bag:\n    says = "a"\n    says = "b"'
bad 2 '`says =` says nothing' <<< $'title bag:\n    says ='
bad 1 'write a part as `panel purse:`' <<< $'title'
bad 1 '`says` has to stand in a part' <<< $'says = "a"'
bad 3 'a `title` has no parts in it' <<< $'panel bag:\n    at = top\n    title:\n        says = "a"\n        words:\n            says = "b"'
bad 1 'what `arrives` needs a name' <<< $'title:\n    says = "a"\n    arrives = true'
bad 2 'write what it is called and where it is from' <<< $'title bag:\n    each = purse.coins\n    says = "a"'
bad 2 '`purse` is what a singleton is called' <<< $'title bag:\n    each = purse in 0 until 2\n    says = "a"'
bad 2 'write a template furthest out' <<< $'panel bag:\n    template b like title:\n        says = "a"'
bad 1 'there is a `title` already' <<< $'template title like words:\n    says = "a"'
bad 1 'the template `odd` is made of itself' <<< $'odd bag:\n    says = "a"\ntemplate odd like odd:\n    at = top'
bad 2 '`margin`' <<< $'title bag:\n    margin = "wide"\n    says = "a"'
bad 2 'has no field `many`' <<< $'title bag:\n    says = purse.many'
bad 2 'there is no function of that name' <<< $'title bag:\n    says = how_many(1)'
bad 2 '`half_of` is for shown.or alone; write `public` before it there' <<< $'title bag:\n    says = half_of(1)'
bad 1 'a `list` has a name and one part in it, that says `each`: `list crew:`' <<< $'list:\n    words:\n        each = i in 0 until 9\n        says = i'
bad 2 'what is in a `list` is one for each' <<< $'list bag:\n    words:\n        says = "a"'
bad 2 'there is no picture `ui/sheild.png`' <<< $'image bag:\n    picture = "sheild.png"'
bad 4 '`drops` tells what was dragged there, and `Again` has no place for it; write `event Again: dragged: text = ""`' <<< $'button bag:\n    says = "a"\n    sends = Again\n    drops = Again'
bad 3 '`takes` is `mouse`, and the keys still go to the game, or `all`; this says `keys`' <<< $'panel bag:\n    at = centre\n    takes = keys\n    words:\n        says = "a"'
bad 4 'only what stands outermost in the file takes the mouse' <<< $'panel bag:\n    title:\n        says = "a"\n        takes = all'
one() {
    cd "$WORK/bad/$1" || exit 1
    "$ORION" shown.or out.ll "--lib=$ROOT/orbs" "$ROOT/orbs" --quiet 2>&1 | tr -d '\r' > said
    local line says; { read -r line; read -r says; } < want
    grep -F "ui/bag.ui:$line:" said | grep -qF -- "$says" || { echo "  FAIL  not told at line $line: $says"; sed 's/^/        /' ui/bag.ui; grep ERROR said | head -4; exit 1; }
}
export -f one
seq "$n" | xargs -P 2 -I {} bash -c 'one {}' || fail=1

# What is plainly written is seen in the game that runs, long before a new version of it is built.
mkdir -p "$WORK/lives/ui"; cd "$WORK/lives" || exit 1
printf '[package]\nname = "lives"\n' > Orbit.toml
printf 'panel bag:\n    at = top_left\n    margin = 12\n    title:\n        says = "Shop"   # its name\n    words:\n        says = "{purse.coins} coins"\n' > ui/bag.ui
cat > lives.or <<'P'
use files
use ui
use world

external define live_on() -> int
external define sleep_ms(ms: int)
singleton Purse: coins: number = 3
event Again

define main():
    g = new_game()
    _ = run_ui_bag(g)
    _ = write_file("ui/bag.ui", replace(replace(replace(read_file("ui/bag.ui") or "", "Shop", "Store"), "margin = 12", "margin = 31"), "top_left", "bottom"))
    sleep_ms(150)
    _ = run_ui_bag(g)
    seen = run_ui_bag(g)
    print_line("{live_on()} {read_out(screen(seen))} {seen[0].edge} {seen[0].pad}")
    # A tool that points at the name of the shop writes in the file, and takes it back.
    edit u = new_ui()
    watch_told(true)
    _ = ask(edit u, Screen{width: 1280, height: 720, scale: 1, time: 0, step: 0.1, events: [], down: [], mouse_x: 0, mouse_y: 0}, screen(seen))
    parts = told_parts()
    loop p in parts where p.says is "Store":
        choose told_part_at(parts, p.x + 2, p.y + 2):
            none then print_line("nothing there")
            some(hit) then:
                at = hit.told[0]
                print_line("{at.file} {at.line} {at.kind}, {ui_values(at.file, at.line)[0].value}")
                whole = ui_write(at.file, 1, "tone", "good")
                # Its line is another by now, and it is found all the same.
                _ = ui_write(at.file, at.line, "says", "The \"best\" shop")
                _ = run_ui_bag(g)
                print_line(read_out(screen(run_ui_bag(g))))
                print_line(join(part(split(read_file(at.file) or "", "\n"), 0, 6), "|"))
                print_line("{ui_write(at.file, 6, "says", "None") is ""}")
                ui_put_back(at.file, whole)
                _ = run_ui_bag(g)
                print_line(read_out(screen(run_ui_bag(g))))
P
"$ROOT/dist/orbit.exe" run lives.or 2>&1 | tr -d '\r' | grep -v '^  ' > said.txt
cat > want.txt <<'P'
1 Store
3 coins bottom 31
ui/bag.ui 4 title, Store
The "best" shop
3 coins
panel bag:|    at = bottom|    margin = 31|    tone = good|    title:|        says = "The \"best\" shop"   # its name
true
Store
3 coins
P
diff want.txt said.txt || wrong "what is changed in the file is not seen in the game that runs, or not written there"

cd "$WORK/shown" || exit 1
# The compiler that stays, as `orbit run` has it.
mkdir "$WORK/stay"; cp -R Orbit.toml *.or ui "$WORK/stay"; cd "$WORK/stay" || exit 1
mkdir asks
"$ORION" shown.or first.ll "--lib=$ROOT/orbs" "$ROOT/orbs" --stay=asks > log.txt 2>&1 & stayed=$!
trap 'kill "$stayed" 2>/dev/null' EXIT
for _i in $(seq 600); do [ -f asks/ready ] || [ -f asks/over ] && break; sleep 0.1; done
at=0
stays() { # "what was done" "a text that is in the program now"
    at=$((at + 1)); echo "out$at.ll" > asks/tmp; mv asks/tmp "asks/ask.$at"
    for _i in $(seq 600); do
        echo "$at $_i" > asks/alive
        case "$(cat "asks/said.$at" 2>/dev/null)" in
            (ok*end) grep -qF "$2" "out$at.ll" || wrong "$1: the program is the old one"; return ;;
            (no*end) wrong "$1: it wants the whole compiled anew"; return ;;
            (wrong*end) case "$(cat "asks/said.$at")" in *"$2"*) ;; *) wrong "$1: $(cat "asks/said.$at")" ;; esac; return ;;
        esac
        # It may have answered and ended since the line above looked.
        kill -0 "$stayed" 2>/dev/null || [ -f "asks/said.$at" ] || { wrong "$1: it ended"; cat log.txt; return; }
        sleep 0.1
    done
    wrong "$1: no answer"
}
sed 's/slot {i}/room {i}/' ui/all.ui > new; cp new ui/all.ui; stays "a file changed" "room "
sed 's/says = "Sound"/sais = "Sound"/' ui/all.ui > new; cp new ui/all.ui; stays "a file made wrong" 'did you mean `says`'
sed 's/sais = "Sound"/says = "Noise"/' ui/all.ui > new; cp new ui/all.ui; stays "it is mended" "Noise"

[ "$fail" = 0 ] && { echo "ui_files_test: ok, $n mistakes told where they are"; kill "$stayed" 2>/dev/null; wait "$stayed" 2>/dev/null; cd "$ROOT"; rm -rf "$WORK"; }
exit "$fail"
