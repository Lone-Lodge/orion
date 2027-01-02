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
int PAGE(window_mouse_is_kept)(void);
void PAGE(window_fill)(int on);
void PAGE(window_most)(double a_second);
void PAGE(window_ease)(double a_second);
int PAGE(window_rests)(void);
int PAGE(window_rest)(int ms);
void PAGE(window_close)(void);
int PAGE(event_next)(void);
int PAGE(event_key)(void);
int PAGE(event_x)(void);
int PAGE(event_y)(void);
int PAGE(event_text)(char *out, int room);
int PAGE(event_text_bytes)(void);
void PAGE(window_copy)(const char *text, int n);
int PAGE(window_visit)(const char *address, int n);
void PAGE(window_field)(int x, int y, int width, int height);
void PAGE(window_writes)(int yes);
int PAGE(pads_fresh)(void);
int PAGE(pads_read)(double *numbers);
int PAGE(pads_by)(void);
int PAGE(pads_ask)(void);
double PAGE(pads_ms)(void);
void PAGE(pads_turns)(int on);
int PAGE(pad_far)(int index);
int PAGE(pad_report)(int index, unsigned char *out, int room);
void PAGE(pad_write)(int index, const unsigned char *report, const unsigned char *loose, int n);
void PAGE(pad_shake)(int index, double deep, double fine, double left, double right);
void PAGE(phone_shake)(double strength, int ms);
int PAGE(card_open)(int with_window, int width, int height);
int PAGE(card_says)(char *out, int room);
int PAGE(card_name)(char *out, int room);
int PAGE(card_told)(char *out, int room);
void PAGE(card_split)(void);
int PAGE(card_took)(void);
int PAGE(card_meter)(int wanted);
void PAGE(card_close)(void);
void PAGE(card_begin)(int width, int height);
void PAGE(card_show)(void);
int PAGE(card_lend)(const void *items, int bytes);
int PAGE(card_buffer)(const void *items, int bytes);
int PAGE(card_room)(int bytes);
int PAGE(card_share)(int whole, int from, int bytes);
void PAGE(card_buffer_set)(int id, const void *items, int bytes);
void PAGE(card_buffer_part)(int id, int at, const void *items, int bytes);
void PAGE(card_crate)(int id, double number, int from, int bytes);
void PAGE(card_ready)(int id);
void PAGE(card_read)(int id, void *items, int bytes);
int PAGE(card_picture)(int width, int height, const void *pixels);
int PAGE(card_light_picture)(int width, int height);
int PAGE(card_depth_picture)(int width, int height);
void PAGE(card_smooth)(int id);
int PAGE(card_picture_size)(int id);
int PAGE(card_takes)(int format);
int PAGE(card_peak)(void);
int PAGE(card_layers)(int format, int width, int height, int layers, int levels);
void PAGE(card_layers_fill)(int id, int layer, int level, int from, int at, int row, int top, int high);
void PAGE(card_picture_part)(int to, int x, int y, int from, int from_x, int from_y, int width, int height);
int PAGE(card_look)(const char *corners, int n, const char *pixels, int m, int how);
int PAGE(card_work)(const char *turns, int n);
void PAGE(card_give)(int slot, int id, int bytes);
void PAGE(card_clear)(double r, double g, double b, double a, int once);
void PAGE(card_target)(int id);
void PAGE(card_fresh)(void);
int PAGE(card_made)(int id);
int PAGE(card_coming)(int id);
int PAGE(card_may_rest)(void);
void PAGE(card_step_aside)(void);
void PAGE(card_step_back)(void);
void PAGE(card_part)(int x, int y, int width, int height);
void PAGE(card_draw)(int look, int corners, int items);
void PAGE(card_draw_counted)(int look, int counted);
/* 1 when the page has left it, for `card_ready` to do and wait for. */
int PAGE(card_run)(int work, int turns);
void PAGE(card_run_counted)(int work, int counted);
void PAGE(card_forget)(int id, int again);
void PAGE(card_filtering)(int most);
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
i64 wnd_mouse_is_kept(void) { return page_window_mouse_is_kept(); }
/* The system decides how large a window is and where it stands. */
i64 wnd_screens(void) { return 0; }
i64 wnd_screen_width(i64 i) { (void)i; return 0; }
i64 wnd_screen_height(i64 i) { (void)i; return 0; }
i64 wnd_screen(void) { return 0; }
i64 wnd_to_screen(i64 i) { (void)i; return 0; }
i64 wnd_size(i64 wide, i64 high) { (void)wide, (void)high; return 0; }

i64 wnd_ways(void) { return 2; }
i64 wnd_fill(i64 on) { page_window_fill(on != 0); return 0; }
i64 wnd_most(double a_second) { page_window_most(a_second); return 0; }
i64 wnd_ease(double a_second) { page_window_ease(a_second); return 0; }
i64 wnd_rests(void) { return page_window_rests(); }
i64 wnd_screen_turns(void) { return 0; }
__attribute__((import_module("env"), import_name("host_monotonic_ms"))) double page_clock(void);
double wnd_clock(void) { return page_clock(); }
/* A page has one window. */
i64 wnd_side(i64 which, i64 what) { return which ? 0 : what == 0 ? 1 : what == 3 ? page_window_width() : what == 4 ? page_window_height() : 0; }
i64 wnd_side_open(const char *title, i64 x, i64 y, i64 wide, i64 high) { (void)title, (void)x, (void)y, (void)wide, (void)high; return 0; }
i64 wnd_side_shut(i64 which) { (void)which; return 0; }
i64 wnd_letters(i64 on) { (void)on; return 0; }
i64 wnd_warms(i64 on) { (void)on; return 0; }
i64 wnd_side_carries(i64 on) { (void)on; return 0; }
i64 gpu_show_beside(i64 which, i64 picture) { (void)which, (void)picture; return 0; }
/* The browser has the frame. */
i64 wnd_own_top(i64 high) { (void)high; return 0; }
i64 wnd_top_button(i64 x, i64 y, i64 wide, i64 high, i64 maximises) { (void)x, (void)y, (void)wide, (void)high, (void)maximises; return 0; }
i64 wnd_does(i64 what) { (void)what; return 0; }
i64 wnd_is_maximised(void) { return 0; }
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
/* Another page beside this one, as `shell_open` opens one in the player's browser elsewhere: 0 when it could. */
i64 shell_open(const char *path) { return page_window_visit(path, text_bytes(path)) ? 0 : 1; }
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
/* What the pads are to do next, set when a program has told one to do something. */
static void (*pads_turn)(void);
void orion_screen_turn(void) {
    if (pads_turn) pads_turn();
    orion_call_turn(turn_kept, 0);
}

/* ---- The pads: the page tells how they are, and carries out what pads.h makes of it ---- */
enum { BY_PAD, BY_FINGER, BY_KEYS };
static int used_by;
#include "pads.h"

static void pads_lock(void) {
    double numbers[PADS * 10];
    unsigned char said[80];
    used_by = page_pads_by();
    if (!page_pads_fresh()) return;
    int n = page_pads_read(numbers), there[PADS] = {0};
    for (int k = 0; k < n; k++) {
        const double *p = numbers + k * 10;
        int i = (int)p[0], kind = (int)p[1], bytes = page_pad_report(i, said, sizeof said);
        pad_now is = {.kind = kind, .can = (int)p[2], .battery = -1, .down = (unsigned)p[3], .stick = {p[4], p[5], p[6], p[7]}, .pull = {p[8], p[9]}};
        sticks_down(&is);
        there[i] = 1;
        if (bytes) {
            pads[i].wireless = page_pad_far(i);
            pad_reads(&is, kind, pads[i].wireless, said, bytes);
        }
        pad_said(i, &is, 0);
    }
    for (int i = 0; i < PADS; i++) if (!there[i] && pads[i].now.kind) pad_gone(i);
    used_by = page_pads_by();
}
static void pads_unlock(void) {}
static double pads_ms(void) { return page_pads_ms(); }
static void phone_shakes(double strength, int ms) { page_phone_shake(strength, ms); }

static void pads_send(void) {
    static double sent[PADS];
    pads_lock();
    for (int i = 0; i < PADS; i++) {
        pad_do what;
        double until, now = pads_ms();
        int raw = pads[i].now.can & CAN_LIGHT, news = pad_has_news(&pads[i], now, &what, &until);
        /* A browser lets it shake for five seconds at most. */
        if (!news && !(until && !raw && now - sent[i] > 4500)) continue;
        sent[i] = now;
        if (raw) {
            unsigned char out[78], loose[78];
            int n = pad_writes(&what, pads[i].now.kind, pads[i].wireless, pads[i].turn_no, out);
            what.deep = what.fine = 0;
            for (int side = 0; side < 2; side++) push_bytes(what.push[side], PUSH_LOOSE, 0, 0, 0, 0);
            pad_writes(&what, pads[i].now.kind, pads[i].wireless, 0, loose);
            page_pad_write(i, out, loose, n);
        } else page_pad_shake(i, what.deep / 255.0, what.fine / 255.0, what.left / 255.0, what.right / 255.0);
    }
}
static void pads_wake(void) {
    pads_turn = pads_send;
    pads_send();
}
i64 wnd_tell_turning(i64 on) { page_pads_turns(on != 0); return 0; }
i64 wnd_pads_ask(void) { return page_pads_ask(); }

/* ---- The card ---- */
/* The page knows the rows, and not how many have had each. */
static int row_of(i64 id) { return (int)ROW(id); }
static i64 made(i64 at) { return at > 0 ? row_begin(at) : at; }
static i64 target;
i64 gpu_forget(i64 id);
static void gone_forget(void) { for (i64 id; (id = orion_ended(target));) gpu_forget(id); }
i64 gpu_open(i64 with_window, i64 w, i64 h) { return page_card_open((int)with_window, (int)w, (int)h); }
i64 gpu_close(void) { page_card_close(); return 0; }
const char *gpu_says(void) { return page_text(page_card_says); }
const char *gpu_name(void) { return page_text(page_card_name); }
i64 gpu_language(void) { return 3; }
/* A page has a meter of its own, so nothing is told but to one who asks for the card's own time. */
const char *gpu_told(i64 closely) {
    if (closely > 1) page_card_split();
    static char all[1 << 15];
    if (!closely) return orion_text_from_c("");
    all[page_card_told(all, (int)sizeof all - 1)] = 0;
    return orion_text_from_c(all);
}
/* A page that is not seen has no turns at all. */
i64 gpu_let_be(void) { return 0; }
i64 gpu_took(void) { return page_card_took(); }
i64 gpu_meter(i64 wanted) { return page_card_meter((int)wanted); }
i64 gpu_begin(i64 w, i64 h) { target = 0; gone_forget(); page_card_begin((int)w, (int)h); return 0; }
i64 gpu_show(void) { page_card_show(); return 0; }
/* The browser shows what was drawn, and hears what is done, only when the program has let go of it. */
i64 gpu_may_rest(void) { return page_card_may_rest(); }
i64 gpu_step_aside(void) { page_card_step_aside(); return 0; }
i64 gpu_step_back(i64 w, i64 h) { (void)w, (void)h; page_card_step_back(); return 0; }
i64 gpu_rest(i64 ms) { return page_window_rest((int)ms); }
i64 gpu_coming(i64 id) { return page_card_coming(row_of(id)); }
/* Afterwards nothing is waited for: a page can show something else in the middle of what is drawn. */
i64 gpu_rehearse(i64 on) { return on; }
i64 gpu_lend(const void *list) { return page_card_lend(list_items(list), items_bytes(list)); }
i64 gpu_buffer(const void *list) { gone_forget(); return made(page_card_buffer(list_items(list), items_bytes(list))); }
i64 gpu_room(i64 bytes) { gone_forget(); return made(page_card_room((int)bytes)); }
i64 gpu_share(i64 whole, i64 from, i64 bytes) { gone_forget(); return made(page_card_share(row_of(whole), (int)from, (int)bytes)); }
i64 gpu_buffer_set(i64 id, const void *list) { page_card_buffer_set(row_of(id), list_items(list), items_bytes(list)); return 0; }
i64 gpu_buffer_part(i64 id, i64 at, const void *list) { page_card_buffer_part(row_of(id), (int)at, list_items(list), items_bytes(list)); return 0; }
/* A piece of a crate, from where it lies: in the program's memory or in the page's. */
i64 gpu_crate_part(i64 number, i64 from, i64 bytes) {
    const char *at = aside_crate_at(number);
    if (at) page_card_buffer_part(row_of(number), (int)from, at + from, (int)bytes);
    else page_card_crate(row_of(number), (double)number, (int)from, (int)bytes);
    return 0;
}
i64 gpu_buffer_get(i64 id, void *list) { page_card_read(row_of(id), (void *)list_items(list), items_bytes(list)); return 0; }
i64 gpu_picture(i64 w, i64 h, const void *pixels) { gone_forget(); return made(page_card_picture((int)w, (int)h, list_length(pixels) ? list_items(pixels) : 0)); }
i64 gpu_light_picture(i64 w, i64 h) { gone_forget(); return made(page_card_light_picture((int)w, (int)h)); }
i64 gpu_depth_picture(i64 w, i64 h) { gone_forget(); return made(page_card_depth_picture((int)w, (int)h)); }
/* What makes a picture sharp out of few pixels, or shows pictures in between, is for Windows alone. */
i64 gpu_upscaled_picture(i64 w, i64 h) { return gpu_light_picture(w, h); }
i64 gpu_upscalers(void) { return 0; }
i64 gpu_upscale(i64 maker, i64 colour, i64 motion, i64 depth, i64 clear, i64 to, const void *list) { return 0; }
i64 gpu_moves(i64 motion, i64 depth, const void *list) { return 0; }
i64 gpu_scene_done(void) { return 0; }
i64 gpu_between(i64 on) { return 0; }
i64 gpu_prompt(i64 how) { return 0; }
/* The browser shows them in step. */
i64 gpu_in_step(i64 on) { return 0; }
i64 gpu_memory(i64 all) { return 0; }
i64 gpu_own_memory(void) { return 0; }
i64 gpu_filtering(i64 most) { page_card_filtering((int)most); return 1; }
i64 gpu_smooth(i64 id) { page_card_smooth(row_of(id)); return 0; }
i64 gpu_takes(i64 format) { return page_card_takes((int)format); }
i64 gpu_peak(void) { return page_card_peak(); }
i64 gpu_layers(i64 format, i64 w, i64 h, i64 layers, i64 levels) { gone_forget(); return made(page_card_layers((int)format, (int)w, (int)h, (int)layers, (int)levels)); }
i64 gpu_layers_fill(i64 id, i64 format, i64 layer, i64 level, i64 from, i64 at, i64 row, i64 top, i64 high) { page_card_layers_fill(row_of(id), (int)layer, (int)level, row_of(from), (int)at, (int)row, (int)top, (int)high); return 0; }
/* New shaders are made ready side by side, and one is waited for when it is used. */
static void shaders_ready(i64 id) { page_card_ready(row_of(id)); }
i64 gpu_picture_part(i64 to, i64 x, i64 y, i64 from, i64 from_x, i64 from_y, i64 w, i64 h) { shaders_ready(from); page_card_picture_part(row_of(to), (int)x, (int)y, row_of(from), (int)from_x, (int)from_y, (int)w, (int)h); return 0; }
void *gpu_pixels(i64 id) {
    int count = page_card_picture_size(row_of(id));
    void *list = orion_list_make_shaped(count, SHAPE_U32);
    page_card_read(row_of(id), (void *)list_items(list), count * 4);
    return list;
}
i64 gpu_look(const char *corners, const char *pixels, const void *corner_words, const void *pixel_words, const char *shapes, i64 how) {
    return made(page_card_look(corners, text_bytes(corners), pixels, text_bytes(pixels), (int)how));
}
i64 gpu_work(const char *turns, const void *words, const char *shapes) { gone_forget(); return made(page_card_work(turns, text_bytes(turns))); }
i64 gpu_give(i64 slot, i64 id, i64 count, i64 bytes) { page_card_give((int)slot, row_of(id), (int)(count * bytes)); return 0; }
i64 gpu_clear(double r, double g, double b, double a, i64 once) { page_card_clear(r, g, b, a, (int)once); return 0; }
i64 gpu_made(i64 id) { return page_card_made(row_of(id)); }
i64 gpu_fresh(void) { page_card_fresh(); return 0; }
i64 gpu_target(i64 id) { target = id; page_card_target(row_of(id)); return 0; }
i64 gpu_part(i64 x, i64 y, i64 w, i64 h) { page_card_part((int)x, (int)y, (int)w, (int)h); return 0; }
i64 gpu_draw(i64 look, i64 corners, i64 items) { shaders_ready(look); page_card_draw(row_of(look), (int)corners, (int)items); return 0; }
i64 gpu_draw_counted(i64 look, i64 counted) { shaders_ready(look); page_card_draw_counted(row_of(look), row_of(counted)); return 0; }
i64 gpu_run(i64 work, i64 turns) { shaders_ready(work); if (page_card_run(row_of(work), (int)turns)) shaders_ready(work); return 0; }
i64 gpu_draws_again(void) { return 0; }
i64 gpu_draw_again(i64 look, i64 corners, i64 items, i64 again) { (void)again; return gpu_draw(look, corners, items); }
i64 gpu_draw_counted_again(i64 look, i64 counted, i64 again) { (void)again; return gpu_draw_counted(look, counted); }
i64 gpu_run_counted(i64 work, i64 counted) { shaders_ready(work); page_card_run_counted(row_of(work), row_of(counted)); return 0; }
i64 gpu_forget(i64 id) { id = aside_gone(id); if (row_is(id)) page_card_forget(row_of(id), row_done(id)); return 0; }
/* `number` is from here on another number for what the card calls `id`. */
i64 gpu_same_as(i64 number, i64 id) { aside_is(number, row_real(id)); return 0; }
/* A value that gives `id` back when nobody holds it. `on` is that of what it is a part of, or 0. */
void *gpu_stand_for(i64 id, const void *on) { return orion_stand_for(id, (i64)(uintptr_t)on); }
i64 gpu_there(i64 id) { return !row_is(id) ? 0 : page_card_there(row_of(id)); }
i64 gpu_kept(void) { return rows_used; }
i64 gpu_changes(i64 id, i64 more) { return changes_of(id, more); }
