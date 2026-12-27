#!/usr/bin/env bash
# The orbs `window`, `gpu`, `shader`, `render`, `vfx`, `glb`, `extras`, `cloth`, `hair`, `flesh`, `face`, `soft`, `water`, `patchwork`, `turf`, `ui`, `vista`, `adventure`, `mannequin`, `inspect`, `editor`, `flora`, `scenery`, `heaven`, `flat`, `shine`, `material`, `stream`, `trail`, `sea`, `marks`, `glass`, `mini`, `flaws`, `aside` and `soon`: the same functions on the graphics card and on the
# processor give the same answers, pictures come out as they should, and a window opens,
# natively and in a page. Without a card or a screen that part is skipped, and says so.
set -u
cd "$(dirname "$0")/.."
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
    grep -qE 'FAIL|Validation|orion:' "$2" && fail=1
    grep -q "$3" "$2" || { echo "  $1: FAIL it ended before \"$3\""; fail=1; }
}

# There is something to look inside only while a program is worked on.
live() { case "$1" in inspect|editor) echo --live ;; esac; }

build() { (cd "$work" && "$ROOT/dist/orbit.exe" build "$1.or" -o "$1" $(live "$1")) > "$work/$1.log" 2>&1 || { cat "$work/$1.log"; return 1; }; }
export -f live build
export ROOT work

for name in card render vfx glb extras cloth hair flesh face soft water patchwork turf ui vista adventure mannequin running inspect editor flora scenery heaven sea marks flat material stream trail glass mini dazzle ghost flaws window soon; do
    echo "$name"
done | xargs -P "$(getconf _NPROCESSORS_ONLN)" -I{} bash -c 'build {}' || exit 1

# Vulkan checks every call when its layer is there.
layers="$(ls /usr/share/vulkan/explicit_layer.d/*validation* 2>/dev/null)"
[ -n "$layers" ] && export ORION_GPU_CHECK=1

limit 100 "$work/card" > "$work/card.txt" 2>&1
judge card "$work/card.txt" "can grow"
limit 400 "$work/render" > "$work/render.txt" 2>&1
judge render "$work/render.txt" "render: drawn"
limit 200 "$work/vfx" > "$work/vfx.txt" 2>&1
judge vfx "$work/vfx.txt" "vfx: flown"
limit 100 "$work/glb" > "$work/glb.txt" 2>&1
judge glb "$work/glb.txt" "glb: drawn"
limit 100 "$work/extras" > "$work/extras.txt" 2>&1
judge extras "$work/extras.txt" "extras: drawn"
limit 100 "$work/cloth" > "$work/cloth.txt" 2>&1
judge cloth "$work/cloth.txt" "cloth: hung"
limit 100 "$work/adventure" > "$work/adventure.txt" 2>&1
judge adventure "$work/adventure.txt" "adventure: drawn"
limit 100 "$work/mannequin" > "$work/mannequin.txt" 2>&1
judge mannequin "$work/mannequin.txt" "mannequin: drawn"
limit 100 "$work/running" > "$work/running.txt" 2>&1
judge running "$work/running.txt" "running: drawn"
limit 300 "$work/ghost" > "$work/ghost.txt" 2>&1
judge ghost "$work/ghost.txt" "ghost: looked for"
limit 100 "$work/flaws" > "$work/flaws.txt" 2>&1
judge flaws "$work/flaws.txt" "flaws: found"
limit 100 "$work/hair" > "$work/hair.txt" 2>&1
judge hair "$work/hair.txt" "hair: grown"
limit 100 "$work/flesh" > "$work/flesh.txt" 2>&1
judge flesh "$work/flesh.txt" "flesh: worked"
limit 100 "$work/soft" > "$work/soft.txt" 2>&1
judge soft "$work/soft.txt" "soft: drawn"
limit 100 "$work/face" > "$work/face.txt" 2>&1
judge face "$work/face.txt" "face: lived"
limit 100 "$work/water" > "$work/water.txt" 2>&1
judge water "$work/water.txt" "water: drawn"
limit 100 "$work/patchwork" > "$work/patchwork.txt" 2>&1
judge patchwork "$work/patchwork.txt" "patchwork: drawn"
limit 100 "$work/turf" > "$work/turf.txt" 2>&1
judge turf "$work/turf.txt" "turf: grown"
limit 100 "$work/flora" > "$work/flora.txt" 2>&1
judge flora "$work/flora.txt" "flora: grown"
limit 200 "$work/scenery" > "$work/scenery.txt" 2>&1
judge scenery "$work/scenery.txt" "scenery: shown"
limit 100 "$work/heaven" > "$work/heaven.txt" 2>&1
judge heaven "$work/heaven.txt" "heaven: shown"
limit 100 "$work/marks" > "$work/marks.txt" 2>&1
judge marks "$work/marks.txt" "marks: drawn"
limit 100 "$work/sea" > "$work/sea.txt" 2>&1
judge sea "$work/sea.txt" "sea: rolled"
limit 100 "$work/flat" > "$work/flat.txt" 2>&1
judge flat "$work/flat.txt" "flat: drawn"
limit 100 "$work/material" > "$work/material.txt" 2>&1
judge material "$work/material.txt" "material: worn"
limit 100 "$work/stream" > "$work/stream.txt" 2>&1
judge stream "$work/stream.txt" "stream: came"
limit 100 "$work/trail" > "$work/trail.txt" 2>&1
judge trail "$work/trail.txt" "trail: left behind"
limit 100 "$work/dazzle" > "$work/dazzle.txt" 2>&1
judge dazzle "$work/dazzle.txt" "dazzle: shown"
limit 100 "$work/glass" > "$work/glass.txt" 2>&1
judge glass "$work/glass.txt" "glass: seen through"
limit 100 "$work/sea" > "$work/sea.txt" 2>&1
judge sea "$work/sea.txt" "sea: rolled"
limit 100 "$work/ui" > "$work/ui.txt" 2>&1
judge ui "$work/ui.txt" "ui: drawn"
limit 200 "$work/vista" > "$work/vista.txt" 2>&1
judge vista "$work/vista.txt" "vista: seen"
limit 100 "$work/mini" > "$work/mini.txt" 2>&1
judge mini "$work/mini.txt" "mini: painted"
limit 100 "$work/inspect" > "$work/inspect.txt" 2>&1
judge inspect "$work/inspect.txt" "inspect: drawn"
limit 100 "$work/editor" > "$work/editor.txt" 2>&1
judge editor "$work/editor.txt" "editor: drawn"

if [ "$(uname -s)" = Linux ] && [ -z "${DISPLAY:-}" ] && command -v Xvfb > /dev/null; then
    Xvfb :87 -noreset -screen 0 800x600x24 > /dev/null 2>&1 &
    x=$!
    export DISPLAY=:87
    sleep 1
fi
if grep -q SKIP "$work/card.txt"; then echo "  window: SKIP no graphics card here"
elif [ "$(uname -s)" = Linux ] && [ -z "${DISPLAY:-}" ]; then echo "  window: SKIP no screen here"
else
    limit 60 "$work/window" > "$work/window.txt" 2>&1
    judge window "$work/window.txt" "seen:"
    limit 60 "$work/soon" > "$work/soon.txt" 2>&1
    judge soon "$work/soon.txt" "soon: came"
    # What `one` lent for one picture is kept for the next: the program stops, and says so.
    build kept || exit 1
    limit 60 "$work/kept" > "$work/kept.txt" 2>&1
    if grep -q "drawn 1" "$work/kept.txt" && grep -q "lent for an earlier picture" "$work/kept.txt" && ! grep -q "drawn 2" "$work/kept.txt"; then echo "  window, kept: ok   what is lent for one picture is not read in the next"
    else sed 's/^/  window, kept: FAIL /' "$work/kept.txt"; fail=1; fi
    # A card that is lost: the program begins anew.
    real="$(ldconfig -p 2>/dev/null | sed -n 's/.*libvulkan\.so\.1 .*=> //p' | head -1)"
    if [ "$(uname -s)" = Linux ] && [ -n "$real" ]; then
        mkdir -p "$work/lost"
        cc -shared -fPIC -o "$work/lost/libvulkan.so.1" tests/screen/lost_card.c || exit 1
        REAL_VULKAN="$real" LD_LIBRARY_PATH="$PWD/$work/lost" limit 60 "$work/window" > "$work/lost.txt" 2>&1
        grep -q "was lost, the program begins anew" "$work/lost.txt" || { echo "  window, card lost: FAIL it did not begin anew"; fail=1; }
        grep -v "was lost, the program begins anew" "$work/lost.txt" > "$work/lost_after.txt"
        judge "window, card lost" "$work/lost_after.txt" "seen:"
    fi
fi

if ! node -e "require('playwright')" 2>/dev/null; then echo "  page: SKIP no Playwright here"
else
    for name in card render vfx glb extras cloth hair flesh face soft water patchwork turf ui vista adventure mannequin running inspect editor flora scenery heaven sea marks flat material stream trail glass mini dazzle window aside soon refused; do
        rm -f "$work/$name.html"
        dist/orbit.exe web "$work/$name.or" $(live "$name") > "$work/$name.log" 2>&1 || { cat "$work/$name.log"; exit 1; }
        limit 600 node tests/screen/page.js "$work" "$name" > "$work/$name.page.txt" 2>&1
    done
    # Both are named, and all else goes on.
    [ "$(grep -c "driver refuses the shader \`never \(made\|seen\)\`" "$work/refused.page.txt")" -ge 2 ] || { echo "  page, refused: FAIL the shaders are not named"; fail=1; }
    grep -v "driver refuses the shader" "$work/refused.page.txt" > "$work/refused_after.txt"
    judge "page, refused" "$work/refused_after.txt" "refused: gone on"
    judge "page, card" "$work/card.page.txt" "can grow"
    judge "page, render" "$work/render.page.txt" "render: drawn"
    judge "page, vfx" "$work/vfx.page.txt" "vfx: flown"
    judge "page, glb" "$work/glb.page.txt" "glb: drawn"
    judge "page, extras" "$work/extras.page.txt" "extras: drawn"
    judge "page, cloth" "$work/cloth.page.txt" "cloth: hung"
    judge "page, adventure" "$work/adventure.page.txt" "adventure: drawn"
    judge "page, mannequin" "$work/mannequin.page.txt" "mannequin: drawn"
    judge "page, running" "$work/running.page.txt" "running: drawn"
    judge "page, hair" "$work/hair.page.txt" "hair: grown"
    judge "page, flesh" "$work/flesh.page.txt" "flesh: worked"
    judge "page, soft" "$work/soft.page.txt" "soft: drawn"
    judge "page, face" "$work/face.page.txt" "face: lived"
    judge "page, water" "$work/water.page.txt" "water: drawn"
    judge "page, patchwork" "$work/patchwork.page.txt" "patchwork: drawn"
    judge "page, turf" "$work/turf.page.txt" "turf: grown"
    judge "page, flora" "$work/flora.page.txt" "flora: grown"
    judge "page, scenery" "$work/scenery.page.txt" "scenery: shown"
    judge "page, heaven" "$work/heaven.page.txt" "heaven: shown"
    judge "page, marks" "$work/marks.page.txt" "marks: drawn"
    judge "page, sea" "$work/sea.page.txt" "sea: rolled"
    judge "page, flat" "$work/flat.page.txt" "flat: drawn"
    judge "page, material" "$work/material.page.txt" "material: worn"
    judge "page, stream" "$work/stream.page.txt" "stream: came"
    judge "page, trail" "$work/trail.page.txt" "trail: left behind"
    judge "page, dazzle" "$work/dazzle.page.txt" "dazzle: shown"
    judge "page, aside" "$work/aside.page.txt" "aside: brought"
    judge "page, soon" "$work/soon.page.txt" "soon: came"
    judge "page, glass" "$work/glass.page.txt" "glass: seen through"
    judge "page, sea" "$work/sea.page.txt" "sea: rolled"
    judge "page, ui" "$work/ui.page.txt" "ui: drawn"
    judge "page, vista" "$work/vista.page.txt" "vista: seen"
    judge "page, mini" "$work/mini.page.txt" "mini: painted"
    judge "page, inspect" "$work/inspect.page.txt" "inspect: drawn"
    judge "page, editor" "$work/editor.page.txt" "editor: drawn"
    judge "page, window" "$work/window.page.txt" "seen: .*, mouse_down mouse_left, mouse_up mouse_left, key_down a, text a, key_up a, wheel, key_down control, key_down v, paste Öl på ön, key_up v, key_up control, finger_down 1, mouse_down mouse_left, finger_up 1, mouse_up mouse_left, text å, key_down backspace, key_up backspace, finger_down 1, mouse_down mouse_left, finger_up 1, mouse_up mouse_left, key_down z, text z, key_up z"
    fingers="finger_down 1, mouse_down mouse_left, finger_down 2, finger_move 2, finger_up 1, mouse_up mouse_left, finger_up 2"
    sticks="stick left 0.5 0, stick right 0 1, key_down stick_right, stick left 0 0, stick right 0 0, key_up stick_right"
    grep -qE "SKIP|seen: $fingers, $sticks, " "$work/window.page.txt" || { echo "  page, window: FAIL two fingers and the sticks are not told as they should"; fail=1; }
fi
[ "$fail" = 0 ] && echo "screen: ok"
exit $fail
