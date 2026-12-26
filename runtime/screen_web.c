/* screen_web.c - the window and the graphics card of a program in a page: all of it is
 * asked of orion_screen.js, the other side of this file. orion_wasm.c takes it in, and
 * what a program does not use is left out of its page.
 */
#include "screen.h"

#define PAGE(name) __attribute__((import_module("screen"), import_name(#name))) page_##name
int PAGE(window_open)(const char *title, int n);
void PAGE(window_title)(const char *title, int n);
int PAGE(window_width)(void);
int PAGE(window_height)(void);
double PAGE(window_scale)(void);
void PAGE(window_run)(void);
void PAGE(window_keep_mouse)(int on);
void PAGE(window_fill)(int on);
void PAGE(window_close)(void);
int PAGE(event_next)(void);
int PAGE(event_key)(void);
int PAGE(event_x)(void);
int PAGE(event_y)(void);
int PAGE(event_text)(char *out, int room);
int PAGE(event_text_bytes)(void);
void PAGE(window_copy)(const char *text, int n);
void PAGE(window_field)(int x, int y, int width, int height);
void PAGE(window_writes)(int yes);
int PAGE(card_open)(int with_window, int width, int height);
int PAGE(card_says)(char *out, int room);
int PAGE(card_name)(char *out, int room);
void PAGE(card_close)(void);
void PAGE(card_begin)(int width, int height);
void PAGE(card_show)(void);
int PAGE(card_lend)(const void *items, int bytes);
int PAGE(card_buffer)(const void *items, int bytes);
int PAGE(card_room)(int bytes);
void PAGE(card_buffer_set)(int id, const void *items, int bytes);
void PAGE(card_buffer_part)(int id, int at, const void *items, int bytes);
void PAGE(card_ready)(void);
void PAGE(card_read)(int id, void *items, int bytes);
int PAGE(card_picture)(int width, int height, const void *pixels);
int PAGE(card_light_picture)(int width, int height);
int PAGE(card_picture_size)(int id);
int PAGE(card_takes)(int format);
int PAGE(card_layers)(int format, int width, int height, int layers, int levels);
void PAGE(card_layers_fill)(int id, int layer, int level, int from, int at, int row, int top, int high);
void PAGE(card_picture_part)(int to, int x, int y, int from, int from_x, int from_y, int width, int height);
int PAGE(card_look)(const char *corners, int n, const char *pixels, int m, int how);
int PAGE(card_work)(const char *turns, int n);
void PAGE(card_give)(int slot, int id, int bytes);
void PAGE(card_clear)(double r, double g, double b, double a);
void PAGE(card_target)(int id);
void PAGE(card_part)(int x, int y, int width, int height);
void PAGE(card_draw)(int look, int corners, int items);
void PAGE(card_draw_counted)(int look, int counted);
void PAGE(card_run)(int work, int turns);
void PAGE(card_run_counted)(int work, int counted);
void PAGE(card_forget)(int id);
int PAGE(card_there)(int id);

static const char *page_text(int (*asked)(char *, int)) {
    char said[1024];
    said[asked(said, (int)sizeof said - 1)] = 0;
    return orion_text_from_c(said);
}
static int text_bytes(const char *t) { return (int)strlen(t); }
static int items_bytes(const void *list) { return (int)(list_length(list) * list_item_bytes(list)); }

/* ---- The window ---- */
i64 wnd_open(const char *title, i64 width, i64 height) { return page_window_open(title, text_bytes(title)); }
const char *wnd_says(void) { return orion_text_from_c("this page has no canvas to draw in"); }
i64 wnd_title(const char *title) { page_window_title(title, text_bytes(title)); return 0; }
i64 wnd_keep_mouse(i64 on) { page_window_keep_mouse(on != 0); return 0; }
i64 wnd_fill(i64 on) { page_window_fill(on != 0); return 0; }
i64 wnd_width(void) { return page_window_width(); }
i64 wnd_height(void) { return page_window_height(); }
double wnd_scale(void) { return page_window_scale(); }
i64 wnd_close(void) { page_window_close(); return 0; }
i64 wnd_next(void) { return page_event_next(); }
i64 wnd_event_key(void) { return page_event_key(); }
i64 wnd_event_x(void) { return page_event_x(); }
i64 wnd_event_y(void) { return page_event_y(); }
const char *wnd_event_text(void) {
    int n = page_event_text_bytes();
    if (n < 1024) return page_text(page_event_text);
    char *said = malloc((size_t)n + 1);   /* what is pasted can be long */
    said[page_event_text(said, n)] = 0;
    const char *text = orion_text_from_c(said);
    free(said);
    return text;
}
i64 wnd_copy(const char *text) { page_window_copy(text, text_bytes(text)); return 1; }
i64 wnd_field(i64 x, i64 y, i64 width, i64 height) { page_window_field((int)x, (int)y, (int)width, (int)height); return 0; }
i64 wnd_writes(i64 yes) { page_window_writes((int)yes); return 0; }

/* The browser asks for each turn, long after `main` has answered. */
static void *turn_kept;
i64 wnd_run(void *turn) {
    orion_hold((i64)(intptr_t)turn);
    turn_kept = turn;
    page_window_run();
    return 0;
}
void orion_screen_turn(void) { orion_call_turn(turn_kept, 0); }

/* ---- The card ---- */
i64 gpu_open(i64 with_window, i64 w, i64 h) { return page_card_open((int)with_window, (int)w, (int)h); }
i64 gpu_close(void) { page_card_close(); return 0; }
const char *gpu_says(void) { return page_text(page_card_says); }
const char *gpu_name(void) { return page_text(page_card_name); }
i64 gpu_language(void) { return 3; }
const char *gpu_told(i64 closely) { (void)closely; return orion_text_from_c(""); } /* a page has a meter of its own */
i64 gpu_begin(i64 w, i64 h) { page_card_begin((int)w, (int)h); return 0; }
i64 gpu_show(void) { page_card_show(); return 0; }
i64 gpu_lend(const void *list) { return page_card_lend(list_items(list), items_bytes(list)); }
i64 gpu_buffer(const void *list) { return page_card_buffer(list_items(list), items_bytes(list)); }
i64 gpu_room(i64 bytes) { return page_card_room((int)bytes); }
i64 gpu_buffer_set(i64 id, const void *list) { page_card_buffer_set((int)id, list_items(list), items_bytes(list)); return 0; }
i64 gpu_buffer_part(i64 id, i64 at, const void *list) { page_card_buffer_part((int)id, (int)at, list_items(list), items_bytes(list)); return 0; }
i64 gpu_buffer_get(i64 id, void *list) { page_card_read((int)id, (void *)list_items(list), items_bytes(list)); return 0; }
i64 gpu_picture(i64 w, i64 h, const void *pixels) { return page_card_picture((int)w, (int)h, list_length(pixels) ? list_items(pixels) : 0); }
i64 gpu_light_picture(i64 w, i64 h) { return page_card_light_picture((int)w, (int)h); }
i64 gpu_takes(i64 format) { return page_card_takes((int)format); }
i64 gpu_layers(i64 format, i64 w, i64 h, i64 layers, i64 levels) { return page_card_layers((int)format, (int)w, (int)h, (int)layers, (int)levels); }
i64 gpu_layers_fill(i64 id, i64 format, i64 layer, i64 level, i64 from, i64 at, i64 row, i64 top, i64 high) { page_card_layers_fill((int)id, (int)layer, (int)level, (int)from, (int)at, (int)row, (int)top, (int)high); return 0; }
i64 gpu_picture_part(i64 to, i64 x, i64 y, i64 from, i64 from_x, i64 from_y, i64 w, i64 h) { page_card_picture_part((int)to, (int)x, (int)y, (int)from, (int)from_x, (int)from_y, (int)w, (int)h); return 0; }
void *gpu_pixels(i64 id) {
    int count = page_card_picture_size((int)id);
    void *list = orion_list_make_shaped(count, SHAPE_U32);
    page_card_read((int)id, (void *)list_items(list), count * 4);
    return list;
}
/* New shaders are made ready side by side, and waited for when one of them is used. */
static int shaders_new;
static void shaders_ready(void) {
    if (!shaders_new) return;
    shaders_new = 0;
    page_card_ready();
}
i64 gpu_look(const char *corners, const char *pixels, const void *corner_words, const void *pixel_words, const char *shapes, i64 how) {
    shaders_new = 1;
    return page_card_look(corners, text_bytes(corners), pixels, text_bytes(pixels), (int)how);
}
i64 gpu_work(const char *turns, const void *words, const char *shapes) { shaders_new = 1; return page_card_work(turns, text_bytes(turns)); }
i64 gpu_give(i64 slot, i64 id, i64 count, i64 bytes) { page_card_give((int)slot, (int)id, (int)(count * bytes)); return 0; }
i64 gpu_clear(double r, double g, double b, double a) { page_card_clear(r, g, b, a); return 0; }
i64 gpu_target(i64 id) { page_card_target((int)id); return 0; }
i64 gpu_part(i64 x, i64 y, i64 w, i64 h) { page_card_part((int)x, (int)y, (int)w, (int)h); return 0; }
i64 gpu_draw(i64 look, i64 corners, i64 items) { shaders_ready(); page_card_draw((int)look, (int)corners, (int)items); return 0; }
i64 gpu_draw_counted(i64 look, i64 counted) { shaders_ready(); page_card_draw_counted((int)look, (int)counted); return 0; }
i64 gpu_run(i64 work, i64 turns) { shaders_ready(); page_card_run((int)work, (int)turns); return 0; }
i64 gpu_run_counted(i64 work, i64 counted) { shaders_ready(); page_card_run_counted((int)work, (int)counted); return 0; }
i64 gpu_forget(i64 id) { page_card_forget((int)id); return 0; }
i64 gpu_there(i64 id) { return page_card_there((int)id); }
i64 gpu_changes(i64 id, i64 more) { return changes_of(id, more); }
