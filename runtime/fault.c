/* fault.c - what orbs/profiling remembers of a game while it goes, and what it writes down when
 * the game stops by a mistake. Linked in only when a program uses it.
 *
 * Two pieces of the past are held, each a whole game and the steps that came after it, so
 * that there always is one that began a while ago. Where the game is worked on there are more, for a film of it. Nothing reaches the disk until the
 * program stops, and then it is the same kind of file as a saved game.
 */
typedef long long i64;
#if defined(__wasm__)
#include <stddef.h>
/* As orion_wasm.c names them. */
#define C_NAME(name) __asm__("c_" #name)
void *realloc(void *, size_t);
void *memcpy(void *, const void *, size_t) C_NAME(memcpy);
size_t strlen(const char *) C_NAME(strlen);
int __attribute__((import_module("env"), import_name("host_fault_why"))) host_fault_why(char *to, int room);
#else
#include <stdlib.h>
#include <string.h>
#endif
extern void (*orion_failing)(const char *why);
extern char orion_way[];     /* the way to where it stopped, orion_way.c */
char *orion_text_alloc(i64 len);
i64 orion_tlen_c(const char *p);
void orion_hold(i64 value);
void orion_drop(i64 value);
i64 save_put(const char *name, const char *bytes);
i64 __orion_monotonic_ms(void);
i64 __orion_time_now_ms(void);

#define USUAL 600            /* steps between two whole games, ten seconds */
#define SELDOM 6000          /* and when writing one down is seen as a jerk */
#define JERK_MS 4
#define MOST_STEPS (8 << 20) /* bytes */
#define PIECES 7             /* at most */
#define FILM 3000            /* steps that a film goes back if it can, fifty seconds */
#define NOTES 40
#define NOTE 160

typedef struct { char *bytes; size_t n, room; } heap;
/* The whole game is the text itself, held and not copied. */
static struct { const char *state; heap steps; i64 count; } past[PIECES];
static char name[200], head[800], notes[NOTES][NOTE];
static int is_on, now, noted, held = 2;
static i64 next_in, asked_ms;

static int add(heap *h, const char *bytes, size_t n) {
    if (h->n + n > h->room) {
        size_t room = (h->n + n) * 2;
        char *more = (char *)realloc(h->bytes, room);
        if (!more) return 0;
        h->bytes = more;
        h->room = room;
    }
    memcpy(h->bytes + h->n, bytes, n);
    h->n += n;
    return 1;
}
static int say(heap *h, const char *words) { return add(h, words, strlen(words)); }

static int say_number(heap *h, i64 n) {
    char digits[20];
    int at = 20;
    do digits[--at] = (char)('0' + n % 10); while (n /= 10);
    return add(h, digits + at, (size_t)(20 - at));
}
/* As much as there is room for. */
static void copy(char *to, const char *from, size_t room) {
    size_t n = strlen(from);
    if (n >= room) n = room - 1;
    memcpy(to, from, n);
    to[n] = 0;
}

static void keep_text(int i, const char *bytes) {
    if (bytes) orion_hold((i64)(size_t)bytes);
    if (past[i].state) orion_drop((i64)(size_t)past[i].state);
    past[i].state = bytes;
}

/* All of it up to now, as it lies in the file. `way` is whether the program stopped, and where is known. */
static char *all_of_it(const char *why, int way, i64 wanted) {
    static heap all;
    all.n = 0;
    say(&all, "orion fault 1\nwhen: ");
    say_number(&all, __orion_time_now_ms() / 1000);
    say(&all, "\nwhy: ");
    size_t n = strlen(why);
    while (n && (why[n - 1] == '\n' || why[n - 1] == ' ')) n--;
    size_t from = all.n;
    if (add(&all, why, n)) for (size_t i = from; i < all.n; i++) if (all.bytes[i] == '\n') all.bytes[i] = ' ';
    say(&all, "\n");
#if !defined(__wasm__)
    if (way) {
        say(&all, "way: ");
        say(&all, orion_way);
        say(&all, "\n");
    }
#else
    (void)way;
#endif
    say(&all, head);
    for (int k = noted > NOTES ? noted - NOTES : 0; k < noted; k++) {
        say(&all, "note: ");
        say(&all, notes[k % NOTES]);
        say(&all, "\n");
    }
    /* The one before the newest, and older ones while more is `wanted`; each goes on where the one before it ends. */
    int back = 0;
    i64 count = past[now].count;
    size_t steps = past[now].steps.n;
    while (back + 1 < held && (back == 0 || count < wanted)) {
        int i = (now + held - back - 1) % held;
        if (!past[i].state) break;
        count += past[i].count, steps += past[i].steps.n, back++;
    }
    int first = (now + held - back) % held;
    i64 whole = past[first].state ? orion_tlen_c(past[first].state) : 0;
    say(&all, "steps: ");
    say_number(&all, count);
    say(&all, "\n\n");
    say_number(&all, whole);
    say(&all, " ");
    say_number(&all, (i64)steps);
    say(&all, "\n");
    if (whole) add(&all, past[first].state, (size_t)whole);
    for (; back >= 0; back--) {
        heap *h = &past[(now + held - back) % held].steps;
        if (h->n) add(&all, h->bytes, h->n);
    }
    char *text = orion_text_alloc((i64)all.n);
    memcpy(text, all.bytes, all.n);
    return text;
}

static void write_down(const char *why) {
    if (!is_on) return;
    is_on = 0;
    save_put(name, all_of_it(why, 1, 0));
}

/* The same while it goes on. */
const char *flt_so_far(const char *why) {
    if (!is_on || !past[now].state) return orion_text_alloc(0);
    return all_of_it(why, 0, 0);
}
/* And from as long ago as a film wants. */
const char *flt_for_film(void) {
    if (!is_on || !past[now].state) return orion_text_alloc(0);
    return all_of_it("film", 0, FILM);
}

/* The game is another than the one the last step left, so that the steps before do not lead to it. */
i64 flt_anew(void) {
    for (int i = 0; i < PIECES; i++) keep_text(i, 0), past[i].steps.n = 0, past[i].count = 0;
    next_in = 0;
    return 0;
}

/* Is the game worked on, so that more is held? Said before the first step. */
i64 flt_long(i64 is_so) {
    flt_anew();
    now = 0;
    held = is_so ? PIECES : 2;
    return 0;
}

/* `about` is lines of `key: value`. */
i64 flt_watch(const char *file, const char *about) {
    copy(name, file, sizeof name);
    copy(head, about, sizeof head);
    flt_anew();
    noted = now = 0;
    is_on = 1;
    orion_failing = write_down;
    return 0;
}

/* Is it time to write the whole game down again? */
i64 flt_due(void) {
    if (!is_on) return 0;
    if (next_in-- > 0 && past[now].steps.n < MOST_STEPS) return 0;
    asked_ms = __orion_monotonic_ms();
    return 1;
}
i64 flt_keep(const char *bytes) {
    now = (now + 1) % held;
    past[now].steps.n = 0;
    past[now].count = 0;
    keep_text(now, bytes);
    next_in = __orion_monotonic_ms() - asked_ms > JERK_MS ? SELDOM : USUAL;
    return 0;
}
i64 flt_on(void) { return is_on; }
i64 flt_step(const char *bytes) {
    i64 n = orion_tlen_c(bytes);
    unsigned char size[4] = {(unsigned char)n, (unsigned char)(n >> 8), (unsigned char)(n >> 16), (unsigned char)(n >> 24)};
    if (!is_on || !add(&past[now].steps, (const char *)size, 4) || !add(&past[now].steps, bytes, (size_t)n)) return 0;
    past[now].count++;
    return 0;
}
i64 flt_note(const char *words) {
    char *to = notes[noted++ % NOTES];
    copy(to, words, NOTE);
    for (; *to; to++) if (*to == '\n' || *to == '\r') *to = ' ';
    return 0;
}

/* The file that whoever makes the game wants to have played again. */
const char *flt_asked(void) {
#if defined(__wasm__)
    const char *said = "";
#else
    const char *said = getenv("ORION_FAULT");
    if (!said) said = "";
#endif
    char *out = orion_text_alloc((i64)strlen(said));
    memcpy(out, said, strlen(said));
    return out;
}

/* Which program this is, as `orbit package` named it, or "". */
#if !defined(__wasm__)
const char *orion_build_name(void);
#endif
const char *flt_build(void) {
#if defined(__wasm__)
    return orion_text_alloc(0);
#else
    const char *said = orion_build_name();
    char *out = orion_text_alloc((i64)strlen(said));
    memcpy(out, said, strlen(said));
    return out;
#endif
}

const char *flt_system(void) {
#if defined(__wasm__)
    static const char said[] = "a web page";
#elif defined(_WIN32)
    static const char said[] = "Windows";
#elif defined(__APPLE__)
    static const char said[] = "Mac";
#elif defined(__ANDROID__)
    static const char said[] = "Android";
#else
    static const char said[] = "Linux";
#endif
    char *out = orion_text_alloc((i64)sizeof said - 1);
    memcpy(out, said, sizeof said - 1);
    return out;
}

#if defined(__wasm__)
/* What `remember` was told, for what a page says of a program that stopped: a row each, the oldest first. */
const char *flt_page_noted(void) {
    static char all[NOTES * (NOTE + 1) + 1];
    char *to = all;
    for (int k = noted > NOTES ? noted - NOTES : 0; k < noted; k++) {
        size_t n = strlen(notes[k % NOTES]);
        memcpy(to, notes[k % NOTES], n);
        to += n;
        *to++ = '\n';
    }
    *to = 0;
    return all;
}

/* The browser stopped the program itself, and says why. */
void flt_page_fault(void) {
    char why[600];
    int n = host_fault_why(why, (int)sizeof why - 1);
    why[n] = 0;
    write_down(why);
}
#endif
