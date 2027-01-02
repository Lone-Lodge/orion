/* screen_events.h - the events a window has seen and nobody has asked for yet, and
 * the loop. Included once, by the file that opens the window on this system. */
#ifdef _WIN32
#include <windows.h>
#else
#include <time.h>
#endif
i64 wnd_title(const char *title);
i64 wnd_pump(void);
i64 wnd_close(void);

/* Where a window stands, whether it is the one that is typed in, and on Windows which it is, so that
 * the next one can stand between the same others. */
typedef struct { int x, y, wide, high, filled, typed_in, which; } window_place;
static void window_where(window_place *p);
static void window_put(const window_place *p);
static void window_appear(const window_place *p);

/* While a game is worked on, `orbit run` starts a new version of it beside the old one.
 * The new window stays hidden until it has a picture, and then stands where the old one
 * did. ORION_FOLLOW is `<folder>|<which version this is>`, the first being 1. */
extern long long live_on(void);
extern long long live_tell_waits(void (*hands)(long long leaves));

/* `number` is 0 for a file that is the same for all of them, 1 for this version's own, and else that version's. */
static FILE *follow_file(const char *name, int number, const char *how) {
    const char *said = live_on() ? getenv("ORION_FOLLOW") : NULL, *bar = said ? strrchr(said, '|') : NULL;
    char path[1024];
    if (!bar) return NULL;
    if (number == 1) snprintf(path, sizeof path, "%.*s/%s.%s", (int)(bar - said), said, name, bar + 1);
    else if (number) snprintf(path, sizeof path, "%.*s/%s.%d", (int)(bar - said), said, name, number);
    else snprintf(path, sizeof path, "%.*s/%s", (int)(bar - said), said, name);
    return fopen(path, how);
}

static int follow_is_next(void) {
    const char *said = live_on() ? getenv("ORION_FOLLOW") : NULL, *bar = said ? strrchr(said, '|') : NULL;
    return bar && atoi(bar + 1) > 1;
}

static int follow_takes_over(window_place *p) {
    if (!follow_is_next()) return 0;
    FILE *f = follow_file("place", 0, "r");
    if (!f) return 0;
    int got = fscanf(f, "%d %d %d %d %d %d %d", &p->x, &p->y, &p->wide, &p->high, &p->filled, &p->typed_in, &p->which);
    fclose(f);
    return got == 7 && p->wide > 0 && p->high > 0;
}

/* Where the window stands, for the next version: from when it is opened, since that one may have a picture first.
 * A window that opens gets the keys, though not yet everywhere when it is asked. */
static void follow_place(int opens) {
    static window_place before;
    window_place now = {0};
    FILE *f;
    if (!live_on()) return;
    window_where(&now);
    if (opens) now.typed_in = 1;
    if (memcmp(&now, &before, sizeof now) == 0 || !(f = follow_file("place", 0, "w"))) return;
    before = now;
    fprintf(f, "%d %d %d %d %d %d %d", now.x, now.y, now.wide, now.high, now.filled, now.typed_in, now.which);
    fclose(f);
}

/* A version that gets itself ready stays hidden, and the old one goes on, until it has taken over and has a picture of that. */
static int is_warming;
i64 wnd_warms(i64 on) { is_warming = on != 0; return 0; }

static void follow_hears(void);
static void follow_hands(long long leaves);

/* After each picture: the first one is what the old version waits for. */
static void follow_turn(void) {
    static int is_up;
    if (!is_up) live_tell_waits(follow_hands);
    /* A game may have closed its own window in this turn. */
    if (!live_on() || !still_open || (!is_up && is_warming)) return;
    FILE *f;
    window_place now = {0};
    if (!is_up) {
        is_up = 1;
        if (follow_is_next()) {
            /* The old one may have moved since. */
            if (follow_takes_over(&now)) window_put(&now);
            else {
                window_where(&now);
                now.typed_in = 1;
            }
            window_appear(&now);
        }
        if ((f = follow_file("up", 1, "w"))) fclose(f);
    }
    if (follow_is_next()) follow_hears();
    if ((f = follow_file("leave", 1, "r"))) {
        fclose(f);
        still_open = 0;
        return;
    }
    follow_place(0);
}

side_window orion_sides[SIDES + 1];
void (*orion_side_ends)(int);
/* The hand holds something that can be put down in another of the windows. */
static int side_carries;
i64 wnd_side_carries(i64 on) { side_carries = on != 0; return 0; }

/* What is known of a window: whether it is there, where its inside is on the screens, and how large that is. 0 is the program's own.
 * One that somebody has shut is not there, though it still has to be ended. */
static void side_main(int *x, int *y);
i64 wnd_side(i64 which, i64 what) {
    if (which < 0 || which > SIDES) return 0;
    side_window s = orion_sides[which];
    if (!which) {
        s = (side_window){.is_open = still_open, .wide = (int)wnd_width(), .high = (int)wnd_height()};
        side_main(&s.x, &s.y);
    }
#ifdef HAS_SIDES
    if (what == 5) return wnd_handle(1) != NULL;
#else
    if (what == 5) return 0;
#endif
    return what == 0 ? s.is_open && !s.shut : what == 1 ? s.x : what == 2 ? s.y : what == 3 ? s.wide : s.high;
}

#ifdef HAS_SIDES
/* A place in window `n` as the program is told it. While something is carried it is a place in the window it is over. */
static void side_place(int n, int *x, int *y) {
    side_window *s = &orion_sides[n];
    int main_x, main_y, inside = *x >= 0 && *y >= 0 && *x < (n ? s->wide : width) && *y < (n ? s->high : height);
    if (side_carries && !inside) {
        side_main(&main_x, &main_y);
        int at_x = *x + (n ? s->x : main_x), at_y = *y + (n ? s->y : main_y);
        for (int i = 1; i <= SIDES; i++) {
            side_window *o = &orion_sides[i];
            if (!o->is_open || o->shut || o->hidden || at_x < o->x || at_y < o->y || at_x >= o->x + o->wide || at_y >= o->y + o->high) continue;
            *x = at_x - o->x + i * SIDE_STEP, *y = at_y - o->y;
            return;
        }
        if (at_x >= main_x && at_y >= main_y && at_x < main_x + width && at_y < main_y + height) {
            *x = at_x - main_x, *y = at_y - main_y;
            return;
        }
    }
    *x += n * SIDE_STEP;
}

static int side_free(void) {
    for (int i = 1; i <= SIDES; i++) if (!orion_sides[i].is_open) return i;
    return 0;
}

static __attribute__((unused)) int side_seen(void) {
    for (int i = 1; i <= SIDES; i++) if (orion_sides[i].is_open && !orion_sides[i].shut && !orion_sides[i].hidden) return 1;
    return 0;
}
#else
static void side_main(int *x, int *y) { *x = *y = 0; }
i64 wnd_side_open(const char *title, i64 x, i64 y, i64 wide, i64 high) { (void)title, (void)x, (void)y, (void)wide, (void)high; return 0; }
i64 wnd_side_shut(i64 which) { (void)which; return 0; }
#endif

#define EVENT_ROOM 512
static screen_event event_ring[EVENT_ROOM], event_now;
static unsigned event_first, event_last;

/* What was used last, for what shakes: a pad, a finger or the keys. */
enum { BY_PAD, BY_FINGER, BY_KEYS };
static int used_by;

/* Whoever closes the window is told of as an event, and the program gets one picture more to hear it in: a game saves itself
 * there. */
static int one_more;
static __attribute__((unused)) int goes_on(void) {
    if (still_open) return 1;
    int more = one_more;
    one_more = 0;
    return more;
}

static screen_event *event_add(int kind, int key, int x, int y) {
    /* `orbit run` says why the program ended. */
    if (kind == EV_CLOSE) {
        one_more = 1;
        FILE *f = follow_file("closed", 1, "w");
        if (f) fclose(f);
    }
    if (kind == EV_FINGER_DOWN) used_by = BY_FINGER;
    if (kind == EV_KEY_DOWN) used_by = key < KEY_SOUTH ? BY_KEYS : BY_PAD;
    /* Many small moves are one move. */
    screen_event *last = event_last != event_first ? &event_ring[(event_last - 1) % EVENT_ROOM] : NULL;
    if (last && kind == EV_MOUSE_MOVE && last->kind == kind) {
        last->x = x;
        last->y = y;
        return last;
    }
    if (last && (kind == EV_LOOK || kind == EV_TURN) && last->kind == kind) {
        last->x += x;
        last->y += y;
        return last;
    }
    if (event_last - event_first == EVENT_ROOM) event_first++;
    screen_event *e = &event_ring[event_last++ % EVENT_ROOM];
    memset(e, 0, sizeof *e);
    e->kind = kind;
    e->key = key;
    e->x = x;
    e->y = y;
    return e;
}

static __attribute__((unused)) void event_text(unsigned c) {
    unsigned char *t = (unsigned char *)event_add(EV_TEXT, 0, 0, 0)->text;
    if (c < 0x80) t[0] = (unsigned char)c;
    else if (c < 0x800) t[0] = (unsigned char)(0xC0 | c >> 6), t[1] = (unsigned char)(0x80 | (c & 63));
    else if (c < 0x10000) t[0] = (unsigned char)(0xE0 | c >> 12), t[1] = (unsigned char)(0x80 | (c >> 6 & 63)), t[2] = (unsigned char)(0x80 | (c & 63));
    else t[0] = (unsigned char)(0xF0 | c >> 18), t[1] = (unsigned char)(0x80 | (c >> 12 & 63)), t[2] = (unsigned char)(0x80 | (c >> 6 & 63)), t[3] = (unsigned char)(0x80 | (c & 63));
}

/* What was pasted last; it is asked for right after its event. */
static char *pasted;
static __attribute__((unused)) void event_paste(const char *text, size_t n) {
    free(pasted);
    pasted = malloc(n + 1);
    if (!pasted) return;
    memcpy(pasted, text, n);
    pasted[n] = 0;
    event_add(EV_PASTE, 0, 0, 0);
}

/* A key is named after where it sits. But one that is pressed with ctrl, as Ctrl and Z, is known by what it writes, and while tools are open it is told
 * as that: on a Swedish keyboard the minus sits where an American one has its slash. `sign` is what it writes alone, and `place` the key where it sits.
 * It is let go as what it was pressed as. */
static int by_letter;
i64 wnd_letters(i64 on) { by_letter = on != 0; return 0; }
static int pressed_as[KEY_COUNT];
static __attribute__((unused)) int key_pressed_as(int place, int is_command, unsigned sign) {
    int key = by_letter && is_command ? key_as_written(place, sign) : place;
    if (place > 0 && place < KEY_COUNT) pressed_as[place] = key;
    return key;
}
static __attribute__((unused)) int key_let_go(int place) {
    int key = place > 0 && place < KEY_COUNT ? pressed_as[place] : 0;
    if (!key) return place;
    pressed_as[place] = 0;
    return key;
}

/* The signs that ctrl and a letter write: 1 for A, 3 for C, 24 for X. */
static __attribute__((unused)) void event_command(unsigned sign) {
    int what = sign == 1 ? COMMAND_ALL : sign == 3 ? COMMAND_COPY : sign == 24 ? COMMAND_CUT : 0;
    if (what) event_add(EV_COMMAND, what, 0, 0);
}

/* What is down on the pads now, a bit for each from KEY_SOUTH on. */
static __attribute__((unused)) void event_pads(unsigned now) {
    static unsigned before;
    for (int i = 0; i < KEY_COUNT - KEY_SOUTH; i++)
        if ((now ^ before) >> i & 1) event_add(now >> i & 1 ? EV_KEY_DOWN : EV_KEY_UP, KEY_SOUTH + i, 0, 0);
    before = now;
}

/* --- What is typed while one version takes over from another ---
 * Until the new one has a picture the old window is the one that is typed in, though its program has handed over the game.
 * It hears what comes meanwhile and hands it on in `typed.<the next version>`, so that no letter is lost: a line for each
 * event, with what it writes as two signs for each byte. What a pad does, each of them sees for itself. */
static int follow_passes(const screen_event *e) {
    if (e->kind == EV_KEY_DOWN || e->kind == EV_KEY_UP) return e->key < KEY_SOUTH;
    return e->kind == EV_TEXT || e->kind == EV_PASTE || e->kind == EV_COMMAND || e->kind == EV_WHEEL || e->kind == EV_MOUSE_MOVE || e->kind == EV_MOUSE_DOWN || e->kind == EV_MOUSE_UP;
}

static void follow_hands(long long leaves) {
    wnd_pump();
    if (!leaves || event_first == event_last) return;
    int next = 0;
    FILE *f = follow_file("want", 0, "r");
    if (!f) return;
    if (fscanf(f, "%d", &next) != 1) next = 0;
    fclose(f);
    if (next < 2 || !(f = follow_file("typed", next, "w"))) return;
    for (; event_first != event_last; event_first++) {
        screen_event *e = &event_ring[event_first % EVENT_ROOM];
        if (!follow_passes(e)) continue;
        fprintf(f, "%d %d %d %d ", e->kind, e->key, e->x, e->y);
        for (const char *t = e->kind == EV_PASTE ? (pasted ? pasted : "") : e->text; *t; t++) fprintf(f, "%02x", (unsigned char)*t);
        fputs(".\n", f);
    }
    /* All of it is there when this is. */
    fputs("end\n", f);
    fclose(f);
}

static int hex_of(int c) { return c >= '0' && c <= '9' ? c - '0' : c >= 'a' && c <= 'f' ? c - 'a' + 10 : -1; }

static void follow_hears(void) {
    static int is_heard, turns;
    /* The old one is gone soon after the first picture. */
    if (is_heard || turns++ > 600) return;
    FILE *f = follow_file("typed", 1, "rb");
    if (!f) return;
    fseek(f, 0, SEEK_END);
    long size = ftell(f);
    rewind(f);
    char *all = size > 3 ? malloc((size_t)size + 1) : NULL;
    size_t got = all ? fread(all, 1, (size_t)size, f) : 0;
    fclose(f);
    if (all) all[got] = 0;
    if (got < 4 || !strstr(all + got - (got > 5 ? 5 : got), "end")) { free(all); return; }
    is_heard = 1;
    for (char *line = all; *line && *line != 'e';) {
        int kind, key, x, y, used = 0;
        if (sscanf(line, "%d %d %d %d %n", &kind, &key, &x, &y, &used) != 4 || !used) break;
        char *from = line + used, *to = from, *at = from;
        while (hex_of(at[0]) >= 0 && hex_of(at[1]) >= 0) *to++ = (char)(hex_of(at[0]) << 4 | hex_of(at[1])), at += 2;
        while (*at && *at != '\n') at++;
        line = *at ? at + 1 : at;
        if (kind == EV_PASTE) event_paste(from, (size_t)(to - from));
        else {
            screen_event *e = event_add(kind, key, x, y);
            if (kind == EV_TEXT && to - from < (long)sizeof e->text) memcpy(e->text, from, (size_t)(to - from));
        }
    }
    free(all);
}

/* How far the two sticks are pushed, left and right, a thousand all the way and up is more. */
static __attribute__((unused)) void event_sticks(const double at[4]) {
    static int before[4];
    int now[4];
    for (int i = 0; i < 4; i += 2) {
        double x = at[i], y = at[i + 1], by = stick_by(x, y);
        now[i] = (int)(x * by * 1000);
        now[i + 1] = (int)(y * by * 1000);
        if (now[i] != before[i] || now[i + 1] != before[i + 1]) event_add(EV_STICK, 1 + i / 2, now[i], now[i + 1]);
        before[i] = now[i];
        before[i + 1] = now[i + 1];
    }
}

/* The next event's kind, 0 when there is none; the rest is asked for after it. */
i64 wnd_next(void) {
    if (event_first == event_last) return 0;
    event_now = event_ring[event_first++ % EVENT_ROOM];
    return event_now.kind;
}
i64 wnd_event_key(void) { return event_now.key; }
i64 wnd_event_x(void) { return event_now.x; }
i64 wnd_event_y(void) { return event_now.y; }
const char *wnd_event_text(void) { return orion_text_from_c(event_now.kind == EV_PASTE && pasted ? pasted : event_now.text); }

/* Only a page has a keyboard that has to be asked for. */
i64 wnd_field(i64 x, i64 y, i64 wide, i64 high) { (void)x, (void)y, (void)wide, (void)high; return 0; }
i64 wnd_writes(i64 yes) { (void)yes; return 0; }

/* ---- The window's own top ----
 * A game may draw the top row itself, in place of the system's. It says for every picture how high
 * it is and where its buttons are, and the rest of it is what the window is dragged by. All in
 * the measure of `wnd_open`. */
#ifdef HAS_OWN_TOP
enum { TOP_NOT, TOP_DRAGS, TOP_BUTTON, TOP_MAXIMISES };
enum { TOP_ROOM = 32 };
static struct { int x, y, wide, high, what; } tops[TOP_ROOM];
static int top_high, top_count;

i64 wnd_top_button(i64 x, i64 y, i64 wide, i64 high, i64 maximises) {
    if (top_count == TOP_ROOM) return 0;
    tops[top_count].x = (int)x, tops[top_count].y = (int)y, tops[top_count].wide = (int)wide, tops[top_count].high = (int)high;
    tops[top_count++].what = maximises ? TOP_MAXIMISES : TOP_BUTTON;
    return 0;
}

/* What is at that pixel. */
static int top_at(int x, int y) {
    double px = x / scale, py = y / scale;
    if (py < 0 || py >= top_high) return TOP_NOT;
    for (int i = 0; i < top_count; i++)
        if (px >= tops[i].x && py >= tops[i].y && px < tops[i].x + tops[i].wide && py < tops[i].y + tops[i].high) return tops[i].what;
    return TOP_DRAGS;
}
#else
i64 wnd_own_top(i64 high) { (void)high; return 0; }
i64 wnd_top_button(i64 x, i64 y, i64 wide, i64 high, i64 maximises) { (void)x, (void)y, (void)wide, (void)high, (void)maximises; return 0; }
#ifndef HAS_DEEDS
i64 wnd_does(i64 what) { (void)what; return 0; }
i64 wnd_is_maximised(void) { return 0; }
#endif
#endif

/* ---- How often there is a turn ----
 * The screen gives the pace of a window that is in front. Behind another it goes no faster than most screens show, so
 * that the card is there for the game that is played, and one that nobody sees only keeps its time and its company.
 * ORION_AWAKE=1 leaves that out, for tests and measuring. */
enum { SEEN_NOT, SEEN_BESIDE, SEEN_FRONT };
static int wnd_seen(void);
static double wnd_hertz(void);   /* pictures a second on the screen, or 0 when nobody knows */
/* Four steps of a game that takes sixty a second: more than five in a turn and it would lose time. */
#define UNSEEN_PACE 15

static double most_turns, eased_turns;   /* a second, or 0 when nobody has said */
static int rests;                        /* 0 at full pace, 1 slower than it could, 2 when nobody sees it */

i64 wnd_most(double a_second) { most_turns = a_second; return 0; }
i64 wnd_ease(double a_second) { eased_turns = a_second; return 0; }
i64 wnd_rests(void) { return rests; }
i64 wnd_screen_turns(void) { return (i64)(wnd_hertz() + 0.5); }

static double pace_ms(void) {
#ifdef _WIN32
    LARGE_INTEGER now, each;
    QueryPerformanceCounter(&now);
    QueryPerformanceFrequency(&each);
    return (double)now.QuadPart * 1000 / (double)each.QuadPart;
#else
    struct timespec now;
    clock_gettime(CLOCK_MONOTONIC, &now);
    return (double)now.tv_sec * 1000 + (double)now.tv_nsec / 1e6;
#endif
}

/* Finer than whole milliseconds: on a screen with 165 pictures a second they are 6.06 apart. */
double wnd_clock(void) { return pace_ms(); }

static void pace_sleep(double ms) {
#ifdef _WIN32
    static HANDLE timer;
    LARGE_INTEGER due;
    due.QuadPart = -(LONGLONG)(ms * 10000);
    if (!timer) timer = CreateWaitableTimerExW(NULL, NULL, 2 /* high resolution, or it is up to 16 ms late */, TIMER_ALL_ACCESS);
    if (timer && SetWaitableTimer(timer, &due, 0, NULL, NULL, FALSE)) WaitForSingleObject(timer, INFINITE);
    else Sleep((DWORD)ms);
#else
    struct timespec t = {(time_t)(ms / 1000), (long)((ms - 1000 * (double)(long)(ms / 1000)) * 1e6)};
    nanosleep(&t, NULL);
#endif
}

/* How many ms there are to be from one turn to the next, or 0 for as the screen goes. */
static double pace_wanted(void) {
    static int awake = -1;
    static double slow = 1000.0 / 60;
    if (awake < 0) awake = getenv("ORION_AWAKE") != NULL;
    double chosen = most_turns > 0 ? 1000 / most_turns : 0, hertz = wnd_hertz();
    /* One that asks for as much as the screen shows, or more, is let go in step with it. */
    if (hertz > 0 && most_turns >= hertz * 0.98) chosen = 0;
    int seen = awake ? SEEN_FRONT : wnd_seen();
    rests = 0;
    if (seen == SEEN_NOT) {
        /* Little by little, so that the sound is made farther ahead before the turns are far apart. */
        slow *= 1.25;
        if (slow > 1000.0 / UNSEEN_PACE) slow = 1000.0 / UNSEEN_PACE;
        rests = 2;
        return slow > chosen ? slow : chosen;
    }
    slow = 1000.0 / 60;
    double eased = awake ? 0 : eased_turns;
    if (seen == SEEN_BESIDE && (eased <= 0 || eased > 60)) eased = 60;
    if (eased <= 0) return chosen;
    /* Each picture is there for as many of the screen's as the one before, or it would be seen to jerk. */
    double each = 1000 / eased;
    if (hertz > 0) {
        int times = (int)(hertz / eased + 0.5);
        if (times < 2) return chosen;
        each = times * 1000 / hertz;
    }
    if (each <= chosen) return chosen;
    rests = 1;
    return each;
}

static void keep_pace(void) {
    static double next;
    double each = pace_wanted(), now = pace_ms();
    if (each <= 0) { next = 0; return; }
    if (next > now + each) next = now + each;
    if (next > now) pace_sleep(next - now);
    /* From when it should have been, so that it comes out even, but what was lost is not taken back. */
    next = (next > now - each ? next : now) + each;
}

/* `turn` again and again until the window is closed. In a page the browser does the
 * asking, and this comes back at once. */
i64 wnd_run(void *turn) {
    while (wnd_pump()) {
        orion_call_turn(turn, 0);
        follow_turn();
        keep_pace();
    }
    wnd_close();
    return 0;
}
