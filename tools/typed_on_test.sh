#!/usr/bin/env bash
# What is typed in the old window while a new version of the game takes over from it is heard by the new one, all of it and in order.
# The events go through the code that every window has, runtime/screen_events.h, from one process to the next as in `orbit run`.
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
CLANG="${CLANG:-C:/Program Files/LLVM/bin/clang.exe}"
[ -x "$CLANG" ] || CLANG="$(command -v clang || echo clang)"
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
cd "$work" || exit 1
cat > typed.c <<'C'
#include "screen.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static int width = 100, height = 100, still_open = 1;
#include "screen_events.h"
long long live_on(void) { return 1; }
long long live_tell_waits(void (*hands)(long long leaves)) { (void)hands; return 0; }
const char *orion_text_from_c(const char *text) { return text; }
i64 orion_call_turn(void *turn, i64 with) { (void)turn, (void)with; return 0; }
static void window_where(window_place *p) { memset(p, 0, sizeof *p); }
static void window_put(const window_place *p) { (void)p; }
static void window_appear(const window_place *p) { (void)p; }
static int wnd_seen(void) { return SEEN_FRONT; }
static double wnd_hertz(void) { return 0; }
i64 wnd_width(void) { return width; }
i64 wnd_height(void) { return height; }
i64 wnd_title(const char *title) { (void)title; return 0; }
i64 wnd_close(void) { return 0; }
/* The old window hears this while it waits. */
static int is_old;
i64 wnd_pump(void) {
    if (!is_old) return 1;
    is_old = 0;
    event_add(EV_KEY_DOWN, 5, 3, 4);
    event_text('a');
    event_text(0xE5);
    event_add(EV_KEY_UP, 5, 3, 4);
    event_add(EV_KEY_DOWN, KEY_SOUTH, 0, 0);
    event_add(EV_RESIZE, 0, 7, 7);
    event_paste("one\ntwo end", 11);
    event_add(EV_MOUSE_DOWN, 1, -20, 9);
    return 1;
}
int main(int count, char **given) {
    if (count > 1 && !strcmp(given[1], "warms")) {
        FILE *up;
        wnd_warms(1); follow_turn();
        if ((up = fopen("up.3", "r"))) { printf("it took over while it got ready\n"); return 1; }
        wnd_warms(0); follow_turn();
        if (!(up = fopen("up.3", "r"))) { printf("it never took over\n"); return 1; }
        return 0;
    }
    /* The key that writes a minus on a Swedish keyboard sits where an American one has its slash. */
    if (count > 1 && !strcmp(given[1], "keys")) {
        int is_right = key_pressed_as(KEY_SLASH, 1, '-') == KEY_SLASH && key_let_go(KEY_SLASH) == KEY_SLASH;
        wnd_letters(1);
        is_right &= key_pressed_as(KEY_SLASH, 1, '-') == KEY_MINUS && key_let_go(KEY_SLASH) == KEY_MINUS && key_let_go(KEY_SLASH) == KEY_SLASH;
        is_right &= key_pressed_as(KEY_SLASH, 0, '-') == KEY_SLASH && key_pressed_as(LETTER('q'), 1, 'A') == LETTER('a') && key_pressed_as(KEY_F1, 1, 0) == KEY_F1;
        return !is_right;
    }
    if (count > 1) { is_old = 1; follow_hands(0); follow_hands(1); return 0; }
    follow_turn();
    while (wnd_next()) printf("%d %d %d %d [%s]\n", event_now.kind, event_now.key, event_now.x, event_now.y, wnd_event_text());
    return 0;
}
C
"$CLANG" -w -I "$ROOT/runtime" typed.c -o typed.exe || { echo "  FAIL  it does not compile"; exit 1; }
printf 2 > want
ORION_FOLLOW="$PWD|1" ./typed.exe old
[ -f typed.2 ] || { echo "  FAIL  the old window handed nothing on"; exit 1; }
ORION_FOLLOW="$PWD|2" ./typed.exe | tr -d '\r' > heard
printf '1 5 3 4 []\n7 0 0 0 [a]\n7 0 0 0 [å]\n2 5 3 4 []\n13 0 0 0 [one\ntwo end]\n4 1 -20 9 []\n' > wanted
if cmp -s heard wanted; then echo "typed on: ok   what is typed meanwhile is heard by the next version"; else echo "  FAIL  the next version heard something else"; diff wanted heard; exit 1; fi
printf 3 > want
ORION_FOLLOW="$PWD|3" ./typed.exe warms || { echo "  FAIL  the next version did not wait until it was ready"; exit 1; }
./typed.exe keys || { echo "  FAIL  a key pressed with ctrl is not what it writes"; exit 1; }
echo "typed on: ok   the next version takes over when it is ready, and a key with ctrl is what it writes"
