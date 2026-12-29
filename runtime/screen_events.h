/* screen_events.h - the events a window has seen and nobody has asked for yet, and
 * the loop. Included once, by the file that opens the window on this system. */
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

static FILE *follow_file(const char *name, int number, const char *how) {
    const char *said = live_on() ? getenv("ORION_FOLLOW") : NULL, *bar = said ? strrchr(said, '|') : NULL;
    char path[1024];
    if (!bar) return NULL;
    if (number) snprintf(path, sizeof path, "%.*s/%s.%s", (int)(bar - said), said, name, bar + 1);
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

/* After each picture: the first one is what the old version waits for. */
static void follow_turn(void) {
    static int is_up;
    /* A game may have closed its own window in this turn. */
    if (!live_on() || !still_open) return;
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
    if ((f = follow_file("leave", 1, "r"))) {
        fclose(f);
        still_open = 0;
        return;
    }
    follow_place(0);
}

#define EVENT_ROOM 512
static screen_event event_ring[EVENT_ROOM], event_now;
static unsigned event_first, event_last;

/* What was used last, for what shakes: a pad, a finger or the keys. */
enum { BY_PAD, BY_FINGER, BY_KEYS };
static int used_by;

static screen_event *event_add(int kind, int key, int x, int y) {
    /* `orbit run` says why the program ended. */
    if (kind == EV_CLOSE) {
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
i64 wnd_does(i64 what) { (void)what; return 0; }
i64 wnd_is_maximised(void) { return 0; }
#endif

/* `turn` again and again until the window is closed. In a page the browser does the
 * asking, and this comes back at once. */
i64 wnd_run(void *turn) {
    while (wnd_pump()) {
        orion_call_turn(turn, 0);
        follow_turn();
    }
    wnd_close();
    return 0;
}
