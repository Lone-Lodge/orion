#!/usr/bin/env bash
# The orbs `window`, `gpu`, `shader`, `render`, `vfx`, `effects`, `glb`, `extras`, `villagers`, `cloth`, `hair`, `flesh`, `face`, `soft`, `water`, `patchwork`, `turf`, `ui`, `vista`, `acre`, `adventure`, `mannequin`, `inspect`, `editor`, `preview`, `side_view`, `views`, `studio`, `flora`, `scenery`, `heaven`, `2d`, `shine`, `material`, `stream`, `trail`, `sea`, `marks`, `settings`, `finish`, `glass`, `mini`, `miniature`, `world_map`, `flaws`, `watched`, `overture`, `upscale`, `samples`, `aside`, `soon`, `rest` and `rooms`: the same functions on the graphics card and on the
# processor give the same answers, pictures come out as they should, and a window opens,
# natively and in a page. Without a card or a screen that part is skipped, and says so.
#
#   bash tools/screen_test.sh                  # all of them
#   SCREENS="flat ui" bash tools/screen_test.sh    # these (and `card`, which tells whether there is one)
#   SLICE=2/3 bash tools/screen_test.sh        # the second third of them
#   bash tools/screen_test.sh --about flat tests/screen/ui.or    # which of them these orbs and files have
set -u
cd "$(dirname "$0")/.."

# Each program, the seconds it may take, and what it says last.
DRAWN="card 100 can grow
render 400 render: drawn
vfx 200 vfx: flown
effects 100 effects: burnt
glb 100 glb: drawn
models 100 models: come
extras 100 extras: drawn
villagers 100 villagers: followed
cloth 100 cloth: hung
adventure 100 adventure: drawn
mannequin 100 mannequin: drawn
running 100 running: drawn
ghost 300 ghost: looked for
rooms 200 rooms: measured
flaws 100 flaws: found
watched 100 watched: seen
rings 100 rings: whole
hair 100 hair: grown
flesh 100 flesh: worked
soft 100 soft: drawn
face 100 face: lived
water 100 water: drawn
patchwork 100 patchwork: drawn
turf 100 turf: grown
flora 100 flora: grown
scenery 200 scenery: shown
heaven 100 heaven: shown
marks 100 marks: drawn
settings 100 settings: asked for
edges 160 edges: taken off
finish 160 finish: put on
sea 100 sea: rolled
flat 100 flat: drawn
material 100 material: worn
stream 100 stream: came
trail 100 trail: left behind
dazzle 100 dazzle: shown
glass 100 glass: seen through
ui 100 ui: drawn
vista 200 vista: seen
acre 200 acre: shaped
mini 100 mini: painted
miniature 100 miniature: drawn
oldwood 200 oldwood: drawn
world_map 100 world_map: drawn
inspect 100 inspect: drawn
editor 100 editor: drawn
preview 100 preview: drawn
side_view 100 side_view: drawn
views 100 views: drawn
effect_window 100 effect_window: drawn
overture 100 overture: painted
opening 100 opening: shown
upscale 100 upscale: made sharp"
ALL="$(printf '%s\n' "$DRAWN" | cut -d' ' -f1) window sight rest aside soon refused slow_start slow_change"
if [ "${1:-}" = --about ]; then
    shift
    for word in "$@"; do
        case "$word" in gpu|shader) echo card ;; samples) echo overture ;; tests/screen/*.or) word="${word##*/}"; word="${word%.or}" ;; esac
        for name in $ALL; do # The picture of a part has the name of its file: `foliage` has that of `turf`.
            if [ "$name" = "$word" ] || [ -f "orbs/$word/$name.or" ]; then echo "$name"; fi; done
    done | sort -u
    exit 0
fi
[ -z "${SLICE:-}" ] || SCREENS="card $(printf '%s\n' ${SCREENS:-$ALL} | awk -v at="${SLICE%/*}" -v of="${SLICE#*/}" 'NR % of == at % of' | tr '\n' ' ')"
SCREENS="${SCREENS:+card $SCREENS}"
asked() { case " ${SCREENS:-$1} " in *" $1 "*) return 0 ;; esac; return 1; }
ROOT="$PWD"
work=dist/.screen_test
mkdir -p "$work"
cp tests/screen/*.or tests/screen/*.jpg tests/screen/*.list tests/screen/*.glb tests/screen/*.effects tests/screen/*.flesh "$work"
fail=0
x=""
trap '[ -z "$x" ] || kill "$x" 2>/dev/null' EXIT

# limit seconds command...: a program that hangs is ended. A Mac has no `timeout`.
limit() {
    if command -v timeout > /dev/null; then timeout "$@"; else perl -e 'alarm shift; exec @ARGV' "$@"; fi
}

# judge name file: every line said, and nothing wrong or missing in it.
judge() {
    sed "s/^/  $1: /" "$2" | cut -c1-400
    if grep -q SKIP "$2"; then return; fi
    # A newer layer says that it has another name for the switch below. It heeds this one, and older ones know no other.
    grep -v 'VALIDATION-SETTINGS' "$2" | grep -qE 'FAIL|Validation|orion:' && fail=1
    grep -q "$3" "$2" || { echo "  $1: FAIL it ended before \"$3\""; fail=1; }
}

# There is something to look inside only while a program is worked on.
live() { case "$1" in inspect|editor|views) echo --live ;; esac; }

build() { (cd "$work" && "$ROOT/dist/orbit.exe" build "$1.or" -o "$1" $(live "$1")) > "$work/$1.log" 2>&1 || { cat "$work/$1.log"; return 1; }; }
export -f live build limit
export ROOT work

for name in $ALL; do
    case "$name" in aside|refused) ;; *) ! asked "$name" || echo "$name" ;; esac
done | xargs -P "$(getconf _NPROCESSORS_ONLN)" -I{} bash -c 'build {}' || exit 1

# Vulkan checks every call when its layer is there, and for some of them that nothing begins before what it
# reads is written. That takes as long again, or five times as long where much is drawn.
layers="$(ls /usr/share/vulkan/explicit_layer.d/*validation* 2>/dev/null)"
[ -n "$layers" ] && export ORION_GPU_CHECK=1

# What lies behind other windows is to be done with its test all the same.
export ORION_AWAKE=1
# And a slow computer draws the same pictures as a quick one: less light in the middle of a test is another picture.
export ORION_STEADY=1

while read -r name most last; do
    asked "$name" || continue
    case "$name" in
        card|vfx|stream|water|glass|trail|marks|sea|upscale) export VK_LAYER_ENABLES=VK_VALIDATION_FEATURE_ENABLE_SYNCHRONIZATION_VALIDATION_EXT ;;
        *) unset VK_LAYER_ENABLES ;;
    esac
    limit "$most" "$work/$name" > "$work/$name.txt" 2>&1 < /dev/null
    judge "$name" "$work/$name.txt" "$last"
done <<< "$DRAWN"
unset VK_LAYER_ENABLES

# What NVIDIA's card refuses in a page is refused on every card.
if ! grep -q SKIP "$work/card.txt" 2>/dev/null; then
    build between || exit 1
    limit 60 "$work/between" > "$work/between.txt" 2>&1
    if grep -q "taken 63 7 7 72" "$work/between.txt" && grep -q "begins at byte 272" "$work/between.txt" && ! grep -q "taken between" "$work/between.txt"; then echo "  card, between: ok   a part that begins between two places is refused"
    else sed 's/^/  card, between: FAIL /' "$work/between.txt"; fail=1; fi
fi

if [ "$(uname -s)" = Linux ] && [ -z "${DISPLAY:-}" ] && command -v Xvfb > /dev/null; then
    Xvfb :87 -noreset -screen 0 800x600x24 > /dev/null 2>&1 &
    x=$!
    export DISPLAY=:87
    sleep 1
fi
if grep -q SKIP "$work/card.txt"; then echo "  window: SKIP no graphics card here"
elif ! asked window; then :
elif [ "$(uname -s)" = Linux ] && [ -z "${DISPLAY:-}" ]; then echo "  window: SKIP no screen here"
else
    limit 60 "$work/window" > "$work/window.txt" 2>&1
    judge window "$work/window.txt" "seen:"
    # What `one` lent for one picture is kept for the next: the program stops, and says so.
    build kept || exit 1
    limit 60 "$work/kept" > "$work/kept.txt" 2>&1
    if grep -q "drawn 1" "$work/kept.txt" && grep -q "lent for an earlier picture" "$work/kept.txt" && ! grep -q "drawn 2" "$work/kept.txt"; then echo "  window, kept: ok   what is lent for one picture is not read in the next"
    else sed 's/^/  window, kept: FAIL /' "$work/kept.txt"; fail=1; fi
    build own_top || exit 1
    limit 60 "$work/own_top" > "$work/own_top.txt" 2>&1
    judge "own top" "$work/own_top.txt" "top:"
    grep -q "hears that it closes" "$work/own_top.txt" || { echo "  own top: FAIL it closed without telling the program"; fail=1; }
    case "$(uname -s)" in MINGW* | MSYS*) grep -q "its own, and maximised" "$work/own_top.txt" || { echo "  own top: FAIL Windows did not maximise it"; fail=1; };; esac
    build windows || exit 1
    limit 60 "$work/windows" > "$work/windows.txt" 2>&1
    judge windows "$work/windows.txt" "windows:"
    # A card that is lost: the program begins anew.
    real="$(ldconfig -p 2>/dev/null | sed -n 's/.*libvulkan\.so\.1 .*=> //p' | head -1)"
    if [ "$(uname -s)" = Linux ] && [ -n "$real" ]; then
        mkdir -p "$work/lost"
        cc -shared -fPIC -o "$work/lost/libvulkan.so.1" tests/screen/lost_card.c || exit 1
        REAL_VULKAN="$real" LD_LIBRARY_PATH="$PWD/$work/lost" limit 60 "$work/window" > "$work/lost.txt" 2>&1
        grep -q "was lost, the program begins anew" "$work/lost.txt" || { echo "  window, card lost: FAIL it did not begin anew"; fail=1; }
        grep -v "was lost, the program begins anew" "$work/lost.txt" > "$work/lost_after.txt"
        judge "window, card lost" "$work/lost_after.txt" "seen:"
        # The window's surface is lost, as when the screens change: it is made anew, and the same program goes on.
        mkdir -p "$work/gone"
        cc -shared -fPIC -o "$work/gone/libvulkan.so.1" tests/screen/lost_surface.c || exit 1
        REAL_VULKAN="$real" LD_LIBRARY_PATH="$PWD/$work/gone" limit 60 "$work/window" > "$work/gone.txt" 2>&1
        grep -q "surface made anew" "$work/gone.txt" || { echo "  window, surface lost: FAIL no new one was asked for"; fail=1; }
        grep -v "surface made anew" "$work/gone.txt" > "$work/gone_after.txt"
        judge "window, surface lost" "$work/gone_after.txt" "seen:"
    fi
fi

if asked sight && ! grep -q SKIP "$work/card.txt" && { [ "$(uname -s)" != Linux ] || [ -n "${DISPLAY:-}" ]; }; then
    limit 60 "$work/sight" > "$work/sight.txt" 2>&1
    judge sight "$work/sight.txt" "sight: seen"
fi

# A driver that takes long for each shader: what is shown while a game is made ready goes on moving. A card in software
# makes some of a shader only when it draws, which no game can go round: the first run lets it keep that.
real="$(ldconfig -p 2>/dev/null | sed -n 's/.*libvulkan\.so\.1 .*=> //p' | head -1)"
if [ "$(uname -s)" = Linux ] && [ -n "${DISPLAY:-}" ] && [ -n "$real" ] && asked slow_start && ! grep -q SKIP "$work/card.txt"; then
    mkdir -p "$work/slow"
    cc -shared -fPIC -o "$work/slow/libvulkan.so.1" tests/screen/slow_card.c || exit 1
    limit 100 "$work/slow_start" > /dev/null 2>&1
    rm -rf "$work/slow/kept"
    REAL_VULKAN="$real" LD_LIBRARY_PATH="$PWD/$work/slow" ORION_SHADERS="$PWD/$work/slow/kept" limit 100 "$work/slow_start" > "$work/slow_start.txt" 2>&1
    # The next start has them all from the disk.
    REAL_VULKAN="$real" LD_LIBRARY_PATH="$PWD/$work/slow" ORION_SHADERS="$PWD/$work/slow/kept" limit 100 "$work/slow_start" > "$work/slow_again.txt" 2>&1
    again="$(grep -c "a shader" "$work/slow_again.txt")"
    [ "$again" -eq 0 ] || { echo "  slow start: FAIL $again shaders were made again at the second start"; fail=1; }
    grep -v "a shader" "$work/slow_start.txt" > "$work/slow_said.txt"
    judge "slow start" "$work/slow_said.txt" "slow start: moved"
    # A look says what it is for, and the start waits for no other sort of it: 82 are made, and 179 when all sorts are.
    made="$(grep -c "a shader" "$work/slow_start.txt")"
    [ "$made" -le 110 ] || { echo "  slow start: FAIL $made shaders were made before the game was there, and 82 is enough"; fail=1; }
fi

# The same driver, and a game that goes on: what is new in it comes when it is made, and no picture waits for that.
if [ "$(uname -s)" = Linux ] && [ -n "${DISPLAY:-}" ] && [ -n "$real" ] && asked slow_change && ! grep -q SKIP "$work/card.txt"; then
    mkdir -p "$work/slow"
    cc -shared -fPIC -o "$work/slow/libvulkan.so.1" tests/screen/slow_card.c || exit 1
    limit 100 "$work/slow_change" > /dev/null 2>&1
    REAL_VULKAN="$real" LD_LIBRARY_PATH="$PWD/$work/slow" ORION_SHADERS="" limit 100 "$work/slow_change" 2>&1 | grep -v "a shader" > "$work/slow_change.txt"
    judge "slow change" "$work/slow_change.txt" "slow change: went on"
fi

# A window goes as fast as it is told, and nearly not at all while another covers it. Without a desktop both open in the same corner.
if [ "$(uname -s)" = Linux ] && [ -n "$x" ] && asked rest && ! grep -q SKIP "$work/card.txt"; then
    env -u ORION_AWAKE bash -c 'limit 60 "$work/rest"' > "$work/rest.txt" 2>&1 &
    rested=$!
    for _ in $(seq 150); do grep -q "cover me" "$work/rest.txt" && break; sleep 0.1; done
    limit 30 "$work/rest" cover > "$work/cover.txt" 2>&1
    wait "$rested"
    judge rest "$work/rest.txt" "rest: rested"
fi

if ! asked soon || grep -q SKIP "$work/card.txt" || { [ "$(uname -s)" = Linux ] && [ -z "${DISPLAY:-}" ]; }; then :
else
    limit 60 "$work/soon" > "$work/soon.txt" 2>&1
    judge soon "$work/soon.txt" "soon: came"
fi

if ! node -e "require('playwright')" 2>/dev/null; then echo "  page: SKIP no Playwright here"
else
    for name in $ALL; do
        case "$name" in ghost|rooms|flaws|models|villagers|slow_start|slow_change|sight) continue ;; esac
        asked "$name" || continue
        rm -f "$work/$name.html"
        dist/orbit.exe web "$work/$name.or" $(live "$name") > "$work/$name.log" 2>&1 || { cat "$work/$name.log"; exit 1; }
        case "$name" in window) last=seen: ;; aside) last="aside: brought" ;; soon) last="soon: came" ;; refused) last="refused: gone on" ;; rest) last="rest: rested" ;;
            *) last="$(sed -n "s/^$name [0-9]* //p" <<< "$DRAWN")" ;;
        esac
        limit 1200 node tests/screen/page.js "$work" "$name" "$last" > "$work/$name.page.txt" 2>&1
    done
    if asked refused; then
        # Both are named, and all else goes on.
        [ "$(grep -c "driver refuses the shader \`never \(made\|seen\)\`" "$work/refused.page.txt")" -ge 2 ] || { echo "  page, refused: FAIL the shaders are not named"; fail=1; }
        grep -v "driver refuses the shader" "$work/refused.page.txt" > "$work/refused_after.txt"
        judge "page, refused" "$work/refused_after.txt" "refused: gone on"
    fi
    while read -r name _ last; do
        ! asked "$name" || [ "$name" = ghost ] || [ "$name" = rooms ] || [ "$name" = flaws ] || [ "$name" = models ] || [ "$name" = villagers ] || judge "page, $name" "$work/$name.page.txt" "$last"
    done <<< "$DRAWN"
    ! asked aside || judge "page, aside" "$work/aside.page.txt" "aside: brought"
    ! asked rest || judge "page, rest" "$work/rest.page.txt" "rest: rested"
    ! asked soon || judge "page, soon" "$work/soon.page.txt" "soon: came"
    if asked window; then
        judge "page, window" "$work/window.page.txt" "seen: .*, mouse_down mouse_left, mouse_up mouse_left, key_down a, text a, key_up a, wheel, key_down control, key_down v, paste Öl på ön, key_up v, key_up control, finger_down 1, mouse_down mouse_left, finger_up 1, mouse_up mouse_left, text å, key_down backspace, key_up backspace, finger_down 1, mouse_down mouse_left, finger_up 1, mouse_up mouse_left, key_down z, text z, key_up z"
        fingers="finger_down 1, mouse_down mouse_left, finger_down 2, finger_move 2, finger_up 1, mouse_up mouse_left, finger_up 2"
        sticks="stick left 0.5 0, stick right 0 1, key_down stick_right, stick left 0 0, stick right 0 0, key_up stick_right"
        grep -qE "SKIP|seen: $fingers, $sticks, " "$work/window.page.txt" || { echo "  page, window: FAIL two fingers and the sticks are not told as they should"; fail=1; }
    fi
fi
[ "$fail" = 0 ] && echo "screen: ok"
exit $fail
