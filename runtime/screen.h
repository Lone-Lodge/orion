/* screen.h - what the window and graphics backends share.
 *
 * One window and one graphics card a program. A backend is a file of its own for
 * each system: window_win.c, window_x11.c, window_android.c and window_mac.m open the window,
 * gpu_vulkan.c and gpu_metal.m draw in it, and in a page screen_web.c hands all of
 * it to orion_screen.js. The functions are those that orbs/window and orbs/gpu
 * declare. `orbit` links the files in when a program uses them.
 */
#ifndef ORION_SCREEN_H
#define ORION_SCREEN_H
#include <stddef.h>
#include <stdint.h>
#ifndef __wasm__
#include <stdarg.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#endif

typedef long long i64;

/* orion_rt.c and orion_heap.c */
extern const char *orion_text_from_c(const char *s);
extern void orion_given(const char *path);
extern i64 list_item_bytes(const void *list);
extern void *orion_list_make_shaped(i64 n, i64 shape);
extern i64 orion_call_turn(void *closure, i64 arg);
extern void orion_hold(i64 word);
/* orion_aside.c */
extern const void *aside_crate_at(i64 number);
extern i64 aside_crate_gone(i64 number);
#define SHAPE_U32 7

static inline i64 list_length(const void *list) { return ((const i64 *)list)[1]; }
static inline const void *list_items(const void *list) { return (const i64 *)list + 2; }

/* How the pixels of `layers` lie, by the numbers of `format_names` in orbs/gpu: whole ones, and
 * squares of four by four packed in 16 bytes. */
enum { PIXELS_COLOUR, PIXELS_PLAIN, PIXELS_BC7, PIXELS_BC5, PIXELS_ASTC, PIXELS_EAC, PIXELS_BC7_PLAIN, PIXELS_ASTC_PLAIN, PIXELS_COUNT };
static inline int pixels_side(i64 format) { return format < PIXELS_BC7 ? 1 : 4; }
static inline int pixels_bytes(i64 format) { return format < PIXELS_BC7 ? 4 : 16; }
/* What the card keeps has a row in a table, and a row is used again when what was in it is given
 * back. So its number says the row, and above that how many have had the row before: a number for
 * something given back is never that of another. A row that has had as many as there is room to
 * count is not used again. */
#define ROW_BITS 24
#define ROW_TURNS ((1LL << 18) - 1)
/* What a helper made (orbs/gpu) has a number before it lies on the card, and is found by it when it does. */
#define MADE_ASIDE (1LL << 42)
typedef struct { i64 number, real; } made_aside;
static made_aside *asides;
static i64 asides_room, asides_used;
/* Where `number` lies, or the free place for it. */
static inline made_aside *aside_place(i64 number) {
    i64 at = (i64)((unsigned long long)number * 0x9E3779B97F4A7C15ULL >> 20) & (asides_room - 1);
    while (asides[at].number && asides[at].number != number) at = (at + 1) & (asides_room - 1);
    return &asides[at];
}
static inline i64 row_real(i64 id) { return id < MADE_ASIDE ? id : asides_room ? aside_place(id)->real : 0; }
static inline void aside_is(i64 number, i64 real) {
    if (asides_used * 2 >= asides_room) {
        made_aside *old = asides;
        i64 room = asides_room;
        asides_room = room ? room * 2 : 64;
        asides = calloc((size_t)asides_room, sizeof *asides);
        if (!asides) abort();
        for (i64 i = 0; i < room; i++) if (old[i].number) *aside_place(old[i].number) = old[i];
        free(old);
    }
    made_aside *place = aside_place(number);
    if (!place->number) asides_used++;
    *place = (made_aside){number, real};
}
/* The card's own number for `id`, which nothing is found by any longer. */
static inline i64 aside_gone(i64 id) {
    if (id < MADE_ASIDE) return id;
    aside_crate_gone(id);
    if (!asides_room) return 0;
    made_aside *place = aside_place(id);
    i64 real = place->real, at = place - asides;
    if (!place->number) return 0;
    *place = (made_aside){0, 0};
    asides_used--;
    /* Those after it may have been put there because its place was taken. */
    for (at = (at + 1) & (asides_room - 1); asides[at].number; at = (at + 1) & (asides_room - 1)) {
        made_aside one = asides[at];
        asides[at] = (made_aside){0, 0};
        *aside_place(one.number) = one;
    }
    return real;
}
#define ROW(id) ((id) > 0 ? row_real(id) & ((1LL << ROW_BITS) - 1) : (id))
typedef struct { i64 turn, changes; } card_row;
static inline card_row *row_at(i64 row) {
    static card_row *rows;
    static i64 room;
    if (row >= room) {
        i64 wider = row * 2 + 64;
        card_row *kept = calloc((size_t)wider, sizeof *kept);
        if (!kept) abort();
        if (rows) memcpy(kept, rows, (size_t)room * sizeof *kept);
        free(rows);
        rows = kept, room = wider;
    }
    return &rows[row];
}
static i64 rows_used; /* how many have something in them */
static inline i64 row_number(i64 row) { return row_at(row)->turn << ROW_BITS | row; }
static inline i64 row_begin(i64 row) { return rows_used++, row_number(row); }
static inline int row_is(i64 id) { return id > 0 && row_real(id) > 0 && row_number(ROW(id)) == row_real(id); }
/* What `id` was is given back. Whether the row may be used again. What comes there next has not been written. */
static inline int row_done(i64 id) {
    card_row *row = row_at(ROW(id));
    row->changes = 0;
    return rows_used--, ++row->turn < ROW_TURNS;
}

/* How many times what the card keeps under each number was written, and `more` to that. -1 for what was given back. */
static inline i64 changes_of(i64 id, i64 more) { return id < 1 || !ROW(id) ? 0 : !row_is(id) ? -1 : (row_at(ROW(id))->changes += more); }

/* A value that stands for what the card keeps, and what none stands for any longer (orion_heap.c). */
extern void *orion_stand_for(i64 what, i64 on);
extern i64 orion_ended(i64 but);

/* What a window tells. The numbers are those of `event_names` in orbs/window. */
enum { EV_NONE, EV_KEY_DOWN, EV_KEY_UP, EV_MOUSE_MOVE, EV_MOUSE_DOWN, EV_MOUSE_UP, EV_WHEEL, EV_TEXT, EV_RESIZE, EV_CLOSE, EV_FOCUS, EV_BLUR, EV_COMMAND, EV_PASTE,
       EV_FINGER_DOWN, EV_FINGER_MOVE, EV_FINGER_UP, EV_STICK, EV_LOOK, EV_TURN };

/* What the keys for it ask for, by the system's own letters: the numbers are those of
 * `command_names` in orbs/window. What is pasted comes as EV_PASTE. */
enum { COMMAND_ALL = 1, COMMAND_COPY, COMMAND_CUT };

/* What a window is asked to do by a button of the game's own. The numbers are those of
 * `deed_names` in orbs/window. */
enum { DOES_MINIMISE = 1, DOES_MAXIMISE, DOES_CLOSE };

/* Windows beside the program's own, for tools, by numbers from 1. What is done in one is told as if it lay SIDE_STEP pixels
 * to the right of the one before it, so that there is one hand and one place to write whichever window it is in. */
#define SIDES 8
#define SIDE_STEP 16384
typedef struct { int is_open, shut, x, y, wide, high, hidden; void *handle; } side_window;
extern side_window orion_sides[SIDES + 1];
/* What draws in them lets go of one before it is gone. */
extern void (*orion_side_ends)(int);

/* A key is named after where it sits, as on an American keyboard, so that WASD is
 * under the same fingers everywhere. What it writes comes as EV_TEXT. The numbers are
 * those of `key_names` in orbs/window. */
enum {
    KEY_NONE, KEY_A, KEY_0 = 27, KEY_F1 = 37, KEY_SPACE = 49, KEY_ENTER, KEY_ESCAPE, KEY_TAB, KEY_BACKSPACE, KEY_DELETE,
    KEY_LEFT, KEY_RIGHT, KEY_UP, KEY_DOWN, KEY_SHIFT, KEY_CONTROL, KEY_ALT, KEY_SUPER, KEY_HOME, KEY_END, KEY_PAGE_UP, KEY_PAGE_DOWN,
    KEY_INSERT, KEY_MINUS, KEY_EQUALS, KEY_BRACKET_LEFT, KEY_BRACKET_RIGHT, KEY_BACKSLASH, KEY_SEMICOLON, KEY_QUOTE, KEY_BACKQUOTE,
    KEY_COMMA, KEY_PERIOD, KEY_SLASH, KEY_RIGHT_SHIFT, KEY_RIGHT_CONTROL, KEY_RIGHT_ALT, KEY_CAPS_LOCK, KEY_PAD_0,
    KEY_PAD_PLUS = KEY_PAD_0 + 10, KEY_PAD_MINUS, KEY_PAD_TIMES, KEY_PAD_DIVIDE, KEY_PAD_ENTER, KEY_PAD_PERIOD, KEY_LESS, KEY_SOUTH, KEY_COUNT = KEY_SOUTH + 21
};
#define LETTER(c) (KEY_A + (c) - 'a')

/* The keys of a PC by the number they send; Windows and Linux agree on these. */
static inline int key_of_scan(int scan) {
    static const unsigned char keys[] = {
        0, KEY_ESCAPE, KEY_0 + 1, KEY_0 + 2, KEY_0 + 3, KEY_0 + 4, KEY_0 + 5, KEY_0 + 6, KEY_0 + 7, KEY_0 + 8, KEY_0 + 9, KEY_0,
        KEY_MINUS, KEY_EQUALS, KEY_BACKSPACE, KEY_TAB, LETTER('q'), LETTER('w'), LETTER('e'), LETTER('r'), LETTER('t'), LETTER('y'),
        LETTER('u'), LETTER('i'), LETTER('o'), LETTER('p'), KEY_BRACKET_LEFT, KEY_BRACKET_RIGHT, KEY_ENTER, KEY_CONTROL,
        LETTER('a'), LETTER('s'), LETTER('d'), LETTER('f'), LETTER('g'), LETTER('h'), LETTER('j'), LETTER('k'), LETTER('l'),
        KEY_SEMICOLON, KEY_QUOTE, KEY_BACKQUOTE, KEY_SHIFT, KEY_BACKSLASH, LETTER('z'), LETTER('x'), LETTER('c'), LETTER('v'),
        LETTER('b'), LETTER('n'), LETTER('m'), KEY_COMMA, KEY_PERIOD, KEY_SLASH, KEY_RIGHT_SHIFT, KEY_PAD_TIMES, KEY_ALT, KEY_SPACE,
        KEY_CAPS_LOCK, KEY_F1, KEY_F1 + 1, KEY_F1 + 2, KEY_F1 + 3, KEY_F1 + 4, KEY_F1 + 5, KEY_F1 + 6, KEY_F1 + 7, KEY_F1 + 8, KEY_F1 + 9,
        0, 0, KEY_PAD_0 + 7, KEY_PAD_0 + 8, KEY_PAD_0 + 9, KEY_PAD_MINUS, KEY_PAD_0 + 4, KEY_PAD_0 + 5, KEY_PAD_0 + 6, KEY_PAD_PLUS,
        KEY_PAD_0 + 1, KEY_PAD_0 + 2, KEY_PAD_0 + 3, KEY_PAD_0, KEY_PAD_PERIOD, 0, 0, KEY_LESS, KEY_F1 + 10, KEY_F1 + 11,
    };
    return scan >= 0 && scan < (int)sizeof keys ? keys[scan] : 0;
}

/* The key that writes `sign`, or else the one at its `place`. Here, since Linux has other numbers for these names in a file of its own. */
static inline int key_as_written(int place, unsigned sign) {
    static const char signs[] = "-=[]\\;'`,./";
    static const unsigned char keys[] = {KEY_MINUS, KEY_EQUALS, KEY_BRACKET_LEFT, KEY_BRACKET_RIGHT, KEY_BACKSLASH, KEY_SEMICOLON, KEY_QUOTE, KEY_BACKQUOTE, KEY_COMMA, KEY_PERIOD, KEY_SLASH};
    if (sign >= 'A' && sign <= 'Z') sign += 'a' - 'A';
    if (sign >= 'a' && sign <= 'z') return LETTER(sign);
    if (sign >= '0' && sign <= '9') return KEY_0 + (int)(sign - '0');
    for (int i = 0; signs[i]; i++) if ((unsigned char)signs[i] == sign) return keys[i];
    return place;
}

/* The same for Linux and Android, where the ones a PC got later have numbers of their own. */
static inline int key_of_evdev(int scan) {
    static const unsigned char later[] = {KEY_PAD_ENTER, KEY_RIGHT_CONTROL, KEY_PAD_DIVIDE, 0, KEY_RIGHT_ALT, 0, KEY_HOME, KEY_UP, KEY_PAGE_UP,
                                          KEY_LEFT, KEY_RIGHT, KEY_END, KEY_DOWN, KEY_PAGE_DOWN, KEY_INSERT, KEY_DELETE};
    if (scan >= 96 && scan < 96 + (int)sizeof later) return later[scan - 96];
    return scan == 125 || scan == 126 ? KEY_SUPER : key_of_scan(scan);
}

/* What both ways of a stick are to be multiplied with. In the middle it is never quite still, so
 * the first part of the way is nothing. */
static inline double stick_by(double x, double y) {
    double pushed = x * x + y * y, guess = 1;
    if (pushed <= 0.15 * 0.15) return 0;
    for (int k = 0; k < 20; k++) guess = (guess + pushed / guess) / 2;
    return (guess < 1 ? (guess - 0.15) / 0.85 : 1) / guess;
}

/* The events nobody has asked for yet. When they are too many the oldest go. */
typedef struct { int kind, key, x, y; char text[8]; } screen_event;

/* What orbs/gpu asks of a look: that nearer hides farther, that it adds light, that its
 * four numbers are put as they are. */
enum { LOOK_DEEP = 1, LOOK_LIGHT = 2, LOOK_PLAIN = 4, LOOK_ON_LIGHT = 8, LOOK_ON_USUAL = 16, LOOK_HOLES = 32, LOOK_HELD = 128 };

/* The window's own handles, for the card: the window, and what it belongs to. */
extern void *wnd_handle(int which);
extern i64 wnd_width(void), wnd_height(void);
#ifdef __ANDROID__
extern void wnd_worked(double ms); /* on a picture */
#endif

#endif
