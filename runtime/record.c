/* record.c - what a program does and says, on one time line. Included by orion_rt.c.
 *
 * `measure "find paths":`, `log_number` and `log_warn` (orbs/log) all end up here, and whatever
 * reads them reads the same recording: the text of `rec_text`, or the file that
 * ui.perfetto.dev opens. Each thread writes in a ring of its own, so nobody waits for anybody, and
 * the ring holds the last that happened. While nothing is recorded a measure is a call that looks
 * at one word. Log lines are few and always kept, so that a fault can say what came before it.
 */
#ifdef __wasm__
double IMPORT(host_exact_ms)(void);
static unsigned long long exact_ns(void) { return (unsigned long long)(host_exact_ms() * 1e6); }
#elif defined(_WIN32)
static unsigned long long exact_ns(void) {
    static LARGE_INTEGER each;
    LARGE_INTEGER now;
    if (!each.QuadPart) QueryPerformanceFrequency(&each);
    QueryPerformanceCounter(&now);
    return (unsigned long long)(now.QuadPart / each.QuadPart) * 1000000000ULL + (unsigned long long)(now.QuadPart % each.QuadPart) * 1000000000ULL / (unsigned long long)each.QuadPart;
}
#else
static unsigned long long exact_ns(void) {
    struct timespec now;
    clock_gettime(CLOCK_MONOTONIC, &now);
    return (unsigned long long)now.tv_sec * 1000000000ULL + (unsigned long long)now.tv_nsec;
}
#endif

#ifndef the_log
#define the_log stdout   /* only a page has another place for it */
#endif

/* ---- What happened ---- */
enum { HAPPENED_IN = 1, HAPPENED_OUT, HAPPENED_NUMBER, HAPPENED_PICTURE };
typedef struct { unsigned long long at; double value; int kind, name; } happened;
/* A mebibyte and a half for each thread that measures, and where all of it is recorded from the start 24: some minutes of a game. */
static unsigned RING = 1 << 16;
typedef struct ring { happened *all; unsigned long long count; int number; struct ring *next; } ring;
static ring *rings;
static ORION_TLS ring *my_ring;
static thread_lock record_lock = THREAD_LOCK_NEW;
static int volatile recording;
/* While a thread only looks at what would come, as the editor does when it goes through a game ahead, nothing it does is kept. */
static ORION_TLS int is_aside;
long long rec_aside(long long on) { is_aside = on != 0; return 0; }
static unsigned long long recorded_from;

/* Names are few, so each is kept once and has a number. */
#define NAMES 2048
static char *record_names[NAMES], *record_places[NAMES]; /* and where what is measured by that name is written */
static int record_name_count = 1;
#define NAME_CELLS 256
static ORION_TLS struct { const char *text; int name; } name_cells[NAME_CELLS];
static int name_number(const char *text) {
    size_t cell = ((size_t)text >> 3) % NAME_CELLS;
    int name = name_cells[cell].name;
    /* A text that is let go may leave its address to another. */
    if (name && name_cells[cell].text == text && strcmp(record_names[name], text) == 0) return name;
    lock_take(&record_lock);
    for (name = 1; name < record_name_count; name++) if (strcmp(record_names[name], text) == 0) break;
    if (name == NAMES) name = NAMES - 1; /* more names than anybody can read are one */
    else if (name == record_name_count) {
        size_t n = strlen(text) + 1;
        record_names[name] = (char *)malloc(n);
        memcpy(record_names[name], text, n);
        record_name_count = name + 1;
    }
    lock_give(&record_lock);
    name_cells[cell].text = text;
    name_cells[cell].name = name;
    return name;
}

static void happens(int kind, int name, double value) {
    ring *r = my_ring;
    if (!r) {
        r = (ring *)calloc(1, sizeof *r);
        r->all = (happened *)malloc(RING * sizeof *r->all);
        lock_take(&record_lock);
        r->number = rings ? rings->number + 1 : 0;
        r->next = rings;
        rings = r;
        lock_give(&record_lock);
        my_ring = r;
    }
    happened *it = &r->all[r->count % RING];
    it->at = exact_ns();
    it->kind = kind;
    it->name = name;
    it->value = value;
#ifdef __wasm__
    r->count++;
#else
    __atomic_store_n(&r->count, r->count + 1, __ATOMIC_RELEASE);
#endif
}

static char *copy_of(const char *text);
long long orion_measure_in(const char *name, const char *place) {
    if (!recording || is_aside) return 0;
    int it = name_number(name);
    if (!record_places[it] && place) record_places[it] = copy_of(place);
    happens(HAPPENED_IN, it, 0);
    return 0;
}
long long orion_measure_out(void) { if (recording && !is_aside) happens(HAPPENED_OUT, 0, 0); return 0; }
long long rec_number(const char *name, double value) { if (recording && !is_aside) happens(HAPPENED_NUMBER, name_number(name), value); return 0; }
/* ---- Memory that only grows ----
 * What a game holds goes up and down all the time, so what is looked at is the least it held in each
 * ten seconds. When that has been more than ever before every time for four minutes, something is kept that is never
 * let go. A world that is walked through fills its stores and is level after that, and so are the last three minutes
 * of a game that orbs/live_link keeps to go back to. */
#define TIDES 24
#define TIDE_MS 10000
long long rec_line(long long level, const char *place, const char *text, long long has_where, double x, double y, double z);
typedef struct { long long floors[TIDES + 1], low; int count, begun; long long since; } tide;
/* What was held when the growing began, or 0 when there is nothing to tell. */
static long long tide_grew(tide *t, long long now, long long held, long long least) {
    if (!t->begun) t->begun = 1, t->since = now, t->low = held;
    if (held < t->low) t->low = held;
    if (now - t->since < TIDE_MS) return 0;
    if (t->count && t->low <= t->floors[t->count - 1]) t->count = 0;
    t->floors[t->count++] = t->low;
    t->since = now;
    t->low = held;
    if (t->count <= TIDES) return 0;
    long long from = t->floors[0], to = t->floors[TIDES];
    for (int i = 0; i < TIDES; i++) t->floors[i] = t->floors[i + 1];
    t->count = TIDES;
    if (to - from < least || to - from < from / 20) return 0;
    t->count = 0; /* told again if it goes on for as long once more */
    return from ? from : 1;
}
/* Only while a program is being worked on, as `orbit run` does, and not in one that is handed to others. */
static void watch_memory(void) {
    static tide heap, card;
    static int turns;
    char text[256];
    if (turns++ % 30 || !live_on()) return;
    long long now = __orion_monotonic_ms(), held = orion_heap_held(), things = gpu_kept(), from = tide_grew(&heap, now, held, 4LL << 20);
    if (from) {
        snprintf(text, sizeof text, "the program holds more and more: %lld MB has become %lld MB in four minutes, and it never came down. Look for a list or a table that is added to and never made shorter", from >> 20, held >> 20);
        rec_line(1, "memory", text, 0, 0, 0, 0);
    }
    from = tide_grew(&card, now, things, 60);
    if (from) {
        snprintf(text, sizeof text, "more and more is kept on the graphics card: %lld lists and pictures have become %lld in four minutes. Look for what is made with `keep_data`, `picture` or `model` in every picture and never let go", from, things);
        rec_line(1, "memory", text, 0, 0, 0, 0);
    }
}

/* What the program's values take, in bytes: the heap's blocks that are in use. */
double rec_memory(void) { return (double)(heap_lent - heap_idle) * BLOCK_SIZE; }
/* A picture is done: gpu_show says so, and a program without a window with `log_turn`. Its value is which one it was. */
static long long turns_recorded;
#if !defined(__wasm__)
static void takes_picture(long long turn);
#endif
long long rec_turns(void) { return turns_recorded; }

/* ---- Pictures that took too long ----
 * How long each picture took goes in a jar of its size, a twentieth wide, for all of the time that is recorded, and what the worst of
 * them did is kept, for the ring goes round. The first pictures make things ready and are left out. */
#define JARS 320
#define HITCHES 8
#define PARTS 48
#define WARM 10
typedef struct { int name; double own; } hitch_part;
typedef struct { long long number; double ms, second; int count; hitch_part parts[PARTS]; } hitch;
static struct { unsigned jars[JARS]; long long count; double longest; unsigned long long last; hitch worst[HITCHES]; int hitches; } pictures_took;
static const double jar_of_most = 1.05;
/* The time that `part` of all pictures were done within. */
static double took_within(double part) {
    long long want = (long long)((double)pictures_took.count * part + 0.5), had = 0;
    if (want < 1) want = 1;
    if (want >= pictures_took.count) return pictures_took.longest;
    double ms = 0.01;
    for (int i = 0; i < JARS; i++, ms *= jar_of_most) if ((had += pictures_took.jars[i]) >= want) return ms < pictures_took.longest ? ms : pictures_took.longest;
    return pictures_took.longest;
}
/* What each name took by itself, without what was measured in it, from `from` until `end` in the ring. */
static int own_times(const ring *r, unsigned long long from, unsigned long long end, hitch_part *parts, int room) {
    int open[128], deep = 0, count = 0;
    unsigned long long since = 0;
    for (unsigned long long i = from; i < end; i++) {
        const happened *it = &r->all[i % RING];
        if (it->kind != HAPPENED_IN && it->kind != HAPPENED_OUT) continue;
        if (deep > 0 && deep <= 128 && open[deep - 1] >= 0) parts[open[deep - 1]].own += (double)(it->at - since) / 1e6;
        since = it->at;
        if (it->kind == HAPPENED_OUT) { if (deep) deep--; continue; }
        int at = 0;
        while (at < count && parts[at].name != it->name) at++;
        if (at == count) {
            if (count == room) at = -1;
            else parts[count++] = (hitch_part){it->name, 0};
        }
        if (deep < 128) open[deep] = at;
        deep++;
    }
    return count;
}
static int is_slow(double ms, double usual) { return ms >= usual * 1.5 && ms >= usual + 0.5; }
static void picture_took(ring *r) {
    unsigned long long end = r->count, now = r->all[(end - 1) % RING].at, last = pictures_took.last;
    pictures_took.last = now;
    if (!last || last < recorded_from || turns_recorded <= WARM) return;
    double ms = (double)(now - last) / 1e6, top = 0.01;
    int jar = 0, at = 0;
    while (top < ms && jar < JARS - 1) top *= jar_of_most, jar++;
    pictures_took.jars[jar]++;
    pictures_took.count++;
    if (ms > pictures_took.longest) pictures_took.longest = ms;
    /* What is usual is not known among the first ones, so those are kept too, and asked again when it is told. */
    if (pictures_took.count >= 20 && !is_slow(ms, took_within(0.5))) return;
    if (pictures_took.hitches == HITCHES) {
        for (int i = 1; i < HITCHES; i++) if (pictures_took.worst[i].ms < pictures_took.worst[at].ms) at = i;
        if (pictures_took.worst[at].ms >= ms) return;
    } else at = pictures_took.hitches++;
    hitch *h = &pictures_took.worst[at];
    unsigned long long from = end - 1, least = end > RING ? end - RING : 0;
    while (from > least && r->all[(from - 1) % RING].kind != HAPPENED_PICTURE) from--;
    memset(h, 0, sizeof *h);
    h->number = turns_recorded;
    h->ms = ms;
    h->second = (double)(last - recorded_from) / 1e9;
    h->count = own_times(r, from, end, h->parts, PARTS);
}
#ifndef __wasm__
#include <signal.h>
/* Ctrl+C ends a run that is recorded as it ends by itself, at the next picture, or nothing would be told. The second time it is over. */
static int volatile record_over;
static void record_ends(int sig) { record_over = 1; signal(sig, SIG_DFL); }
#endif
long long rec_turn(void) {
    watch_memory();
    if (!recording) return 0;
#ifndef __wasm__
    if (record_over) exit(0);
#endif
    if (turns_recorded % 30 == 0) rec_number("memory, MB", rec_memory() / 1048576.0);
    happens(HAPPENED_PICTURE, 0, (double)++turns_recorded);
    picture_took(my_ring);
#if !defined(__wasm__) && !defined(__APPLE__) && !defined(__ANDROID__) && (defined(__x86_64__) || defined(__aarch64__))
    takes_picture(turns_recorded);
#endif
    return 0;
}

/* ---- What was said ---- */
#define LINES 256
typedef struct { unsigned long long at; char *place, *text; int level, times; double where[3]; int has_where; } said_line;
static said_line said_lines[LINES];
static long long said_count, times_said;
static const char *const level_words[] = {"error", "warn", "info", "debug", "answer"};
static struct { char name[32]; int most; } layers[64];
static int layer_count, layers_read;

/* The layer of a line is the orb or the file it stands in: `orbs/ai/path.or:87:4` is `path`. */
static void layer_of(const char *place, char *out, size_t room) {
    size_t end = 0, from = 0, n;
    while (place[end] && place[end] != ':') end++;
    /* On Windows a drive has a colon of its own. */
    if (end == 1 && (place[2] == '/' || place[2] == '\\')) for (end = 2; place[end] && place[end] != ':';) end++;
    if (end >= 3 && memcmp(place + end - 3, ".or", 3) == 0) end -= 3;
    for (size_t i = 0; i < end; i++) if (place[i] == '/' || place[i] == '\\') from = i + 1;
    if (from > 1 && end - from == 3 && memcmp(place + from, "lib", 3) == 0) {
        end = from - 1;
        for (from = end; from && place[from - 1] != '/' && place[from - 1] != '\\';) from--;
    }
    n = end - from < room - 1 ? end - from : room - 1;
    memcpy(out, place + from, n);
    out[n] = 0;
}
static int level_of(const char *word) {
    for (int i = 0; i < 4; i++) if (strcmp(word, level_words[i]) == 0 || (word[0] == '0' + i && !word[1])) return i;
    return strcmp(word, "off") == 0 ? -1 : -2;
}
/* What is said of `name` from now on, "*" for all that nothing is said of. */
static int layer_most(const char *name, int most, int now) {
    int at = 0;
    while (at < layer_count && strcmp(layers[at].name, name)) at++;
    if (at == layer_count) {
        if (layer_count == 64) return 0;
        snprintf(layers[at].name, sizeof layers[at].name, "%s", name);
        layer_count++;
    } else if (!now) return 1;
    layers[at].most = most;
    return 1;
}
/* ORION_LOG=debug or ORION_LOG=warn,path=debug. What the program says itself goes before it. */
static void layers_begin(void) {
    if (layers_read++) return;
    const char *all = getenv("ORION_LOG");
    while (all && *all) {
        char part[96], *is;
        size_t n = 0;
        for (; *all && *all != ','; all++) if (*all != ' ' && n < sizeof part - 1) part[n++] = *all;
        part[n] = 0;
        if (*all) all++;
        for (is = part; *is && *is != '=';) is++;
        int bare = !*is, most = level_of(bare ? part : is + 1);
        *is = 0;
        if (most > -2) layer_most(bare ? "*" : part, most, 0);
        else if (n) fprintf(stderr, "orion: ORION_LOG knows error, warn, info, debug and off, as in `warn,path=debug`\n");
    }
}
static int most_of(const char *layer) {
    int most = 2;
    layers_begin();
    for (int i = 0; i < layer_count; i++) {
        if (strcmp(layers[i].name, layer) == 0) return layers[i].most;
        if (strcmp(layers[i].name, "*") == 0) most = layers[i].most;
    }
    return most;
}
/* 0 when nobody knows the level. */
long long rec_level(const char *layer, const char *word) {
    int most = level_of(word);
    if (most == -2) return 0;
    lock_take(&record_lock);
    layers_begin();
    most = layer_most(layer, most, 1);
    lock_give(&record_lock);
    return most;
}
/* Whether anybody hears `debug` at all: asked before each such line. */
long long rec_debugs(void) {
    if (!layers_read) lock_take(&record_lock), layers_begin(), lock_give(&record_lock);
    for (int i = 0; i < layer_count; i++) if (layers[i].most > 2) return 1;
    return 0;
}
long long rec_shows(long long level, const char *place) {
    char layer[32];
    layer_of(place, layer, sizeof layer);
    lock_take(&record_lock);
    int most = most_of(layer);
    lock_give(&record_lock);
    return level == 4 || level <= most;
}

/* A line that says a hundred things in a second is a fault told a hundred times: the first five
 * are shown, and then how many there were, when a second has gone. */
#define SHOWN_A_SECOND 5
#define PLACES 128
static struct { const char *place; unsigned long long since; int times; } spoken[PLACES];
static void say_repeats(int at) {
    if (spoken[at].times > SHOWN_A_SECOND)
        fprintf(the_log, "        %d more from %s\n", spoken[at].times - SHOWN_A_SECOND, spoken[at].place);
}
static void say_all_repeats(void) {
    for (int i = 0; i < PLACES; i++) if (spoken[i].place) say_repeats(i), spoken[i].times = 0;
}
static int is_repeated(const char *place, unsigned long long now) {
    int at = (int)(((size_t)place >> 3) % PLACES);
    if (spoken[at].place != place || now - spoken[at].since > 1000000000ULL) {
        if (spoken[at].place) say_repeats(at);
        spoken[at].place = place;
        spoken[at].since = now;
        spoken[at].times = 0;
    }
#ifndef __wasm__
    static int at_end;
    if (!at_end++) atexit(say_all_repeats);
#endif
    return ++spoken[at].times > SHOWN_A_SECOND;
}

static char *copy_of(const char *text) {
    size_t n = strlen(text) + 1;
    char *out = (char *)malloc(n);
    memcpy(out, text, n);
    return out;
}
long long rec_line(long long level, const char *place, const char *text, long long has_where, double x, double y, double z) {
    static const char *const colours[] = {"\x1b[31;1m", "\x1b[33m", "\x1b[36m", "\x1b[2m", ""};
    char layer[32], where[96] = "";
    if (is_aside || !rec_shows(level, place)) return 0;
    layer_of(place, layer, sizeof layer);
    if (has_where) snprintf(where, sizeof where, " at %.4g, %.4g, %.4g", x, y, z);
    unsigned long long now = exact_ns();
    lock_take(&record_lock);
    int repeated = level != 4 && is_repeated(place, now);
    times_said++;
    said_line *last = said_count ? &said_lines[(said_count - 1) % LINES] : NULL;
    if (last && strcmp(last->place, place) == 0 && strcmp(last->text, text) == 0) last->times++;
    else {
        said_line *it = &said_lines[said_count++ % LINES];
        free(it->place);
        free(it->text);
        *it = (said_line){now, copy_of(place), copy_of(text), (int)level, 1, {x, y, z}, (int)has_where};
    }
    if (!repeated) {
        if (level == 4) printf("%s\n", text);
        else {
            int colour = orion_console_color() != 0;
            fprintf(the_log, "%s%5s%s %s  %s%s  %s%s%s\n", colour ? colours[level] : "", level_words[level], c_off(), layer, text, where, c_dim(), place, c_off());
        }
        fflush(stdout);
    }
    lock_give(&record_lock);
    return 0;
}

/* ---- Room for what is written ---- */
typedef struct { char *all; size_t count, room; } pile;
static void pile_add(pile *p, const void *what, size_t n) {
    if (p->count + n + 1 > p->room) {
        p->room = (p->count + n + 1) * 2;
        p->all = (char *)realloc(p->all, p->room);
    }
    memcpy(p->all + p->count, what, n);
    p->count += n;
    p->all[p->count] = 0;
}
static void pile_say(pile *p, const char *text) { pile_add(p, text, strlen(text)); }
/* `v` with so many decimals, ending `wide` letters on. */
static void pile_number(pile *p, double v, int decimals, int wide) {
    char digits[48];
    size_t n = sizeof digits, count;
    if (v < 0 || v > 1e12) snprintf(digits, sizeof digits, "%.6g", v), n = 0;
    else {
        long long all, times = 1;
        for (int i = 0; i < decimals; i++) times *= 10;
        all = (long long)(v * (double)times + 0.5);
        digits[--n] = 0;
        for (int i = 0; i <= decimals || all; i++, all /= 10) {
            if (i && i == decimals) digits[--n] = '.';
            digits[--n] = (char)('0' + all % 10);
        }
    }
    count = strlen(digits + n);
    for (int i = (int)count; i < wide; i++) pile_say(p, " ");
    pile_add(p, digits + n, count);
}

/* The oldest that is still in a ring, and was not written over while it was read. */
static unsigned long long ring_begin(const ring *r) { return r->count > RING - 1024 ? r->count - (RING - 1024) : 0; }

/* A line for each layer that has said something or been told how much to say: name, tab, level. */
static char *text_answer(const char *text);
const char *rec_layers(void) {
    static pile p;
    char names[96][32];
    int count = 0;
    p.count = 0;
    pile_say(&p, "");
    lock_take(&record_lock);
    layers_begin();
    for (long long i = -layer_count; i < (said_count < LINES ? said_count : LINES) && count < 96; i++) {
        char *name = names[count];
        int at = 0, most;
        if (i < 0) snprintf(name, sizeof names[0], "%s", layers[i + layer_count].name);
        else layer_of(said_lines[i].place, name, sizeof names[0]);
        while (strcmp(names[at], name)) at++;
        if (at < count) continue;
        most = most_of(name);
        count++;
        pile_say(&p, name);
        pile_say(&p, "\t");
        pile_say(&p, most < 0 ? "off" : level_words[most]);
        pile_say(&p, "\n");
    }
    lock_give(&record_lock);
    return text_answer(p.all);
}

/* ---- As text: what costs the most first ---- */
typedef struct { int name, parent, first, next; double all, longest; long long calls; } span;
typedef struct { span *all; int count, room; } spans;
static int span_in(spans *s, int parent, int name) {
    int last = 0;
    for (int i = s->all[parent].first; i; last = i, i = s->all[i].next) if (s->all[i].name == name) return i;
    if (s->count == s->room) s->all = (span *)realloc(s->all, (size_t)(s->room *= 2) * sizeof *s->all);
    s->all[s->count] = (span){name, parent, 0, 0, 0, 0, 0};
    if (last) s->all[last].next = s->count;
    else s->all[parent].first = s->count;
    return s->count++;
}
static void say_spans(pile *p, spans *s, int parent, int in, double pictures) {
    for (;;) {
        int most = 0;
        for (int i = s->all[parent].first; i; i = s->all[i].next) if (s->all[i].calls && (!most || s->all[i].all > s->all[most].all)) most = i;
        if (!most) return;
        span *it = &s->all[most];
        size_t from = p->count;
        for (int i = 0; i <= in; i++) pile_say(p, "  ");
        pile_say(p, record_names[it->name]);
        do pile_say(p, " "); while (p->count - from < 44);
        pile_number(p, it->all / pictures, 3, 10);
        pile_number(p, it->longest, 3, 10);
        pile_number(p, (double)it->calls / pictures, 1, 10);
        pile_say(p, "\n");
        it->calls = 0;
        if (in < 12) say_spans(p, s, most, in + 1, pictures);
    }
}
static void pile_words(pile *p, const char *text, size_t wide) {
    size_t from = p->count;
    pile_say(p, text);
    while (p->count - from < wide) pile_say(p, " ");
}
/* How even the pictures were, and for the worst of them what took longer than it does. */
static void say_hitches(pile *p) {
    if (pictures_took.count < 20) { pictures_took.hitches = 0; return; }
    static const struct { const char *is; double part; } marks[] = {{"half within ", 0.5}, {"  19 of 20 ", 0.95}, {"  99 of 100 ", 0.99}, {"  longest ", 1}};
    double usual = took_within(0.5);
    pile_say(p, "\npictures, ms: ");
    for (int i = 0; i < 4; i++) pile_say(p, marks[i].is), pile_number(p, took_within(marks[i].part), 2, 0);
    pile_say(p, "\n");
    long long slow = 0;
    double jar = 0.01;
    int kept = 0;
    for (int i = 0; i < JARS; i++, jar *= jar_of_most) if (is_slow(jar, usual)) slow += pictures_took.jars[i];
    for (int i = 0; i < pictures_took.hitches; i++) if (is_slow(pictures_took.worst[i].ms, usual)) pictures_took.worst[kept++] = pictures_took.worst[i];
    pictures_took.hitches = kept;
    if (!kept) return;
    if (slow < kept) slow = kept;
    pile_number(p, (double)slow, 0, 0);
    pile_say(p, slow == 1 ? " took half as long again or more\n" : " of them took half as long again or more. The worst\n");
    /* What each name takes in the pictures that are as they should be. */
    double *normal = (double *)calloc(NAMES, sizeof *normal);
    hitch_part *parts = (hitch_part *)malloc(256 * sizeof *parts);
    long long pictures = 0;
    for (ring *r = rings; r; r = r->next) {
        unsigned long long i = ring_begin(r), n = r->count, from = 0, was = 0;
        for (; i < n; i++) {
            const happened *it = &r->all[i % RING];
            if (it->kind != HAPPENED_PICTURE) continue;
            if (from && (double)(it->at - was) / 1e6 < usual * 1.5 && it->value > WARM) {
                int count = own_times(r, from, i, parts, 256);
                for (int k = 0; k < count; k++) normal[parts[k].name] += parts[k].own;
                pictures++;
            }
            from = i + 1;
            was = it->at;
        }
    }
    for (int told = 0; told < pictures_took.hitches; told++) {
        hitch *h = NULL;
        for (int i = 0; i < pictures_took.hitches; i++) if (pictures_took.worst[i].ms > 0 && (!h || pictures_took.worst[i].ms > h->ms)) h = &pictures_took.worst[i];
        double more = h->ms - usual, found = 0;
        pile_number(p, h->ms, 2, 10);
        pile_say(p, " ms  picture ");
        pile_number(p, (double)h->number, 0, 0);
        pile_say(p, ", at ");
        pile_number(p, h->second, 1, 0);
        pile_say(p, " s\n");
        for (int row = 0; row < 3; row++) {
            int most = -1;
            double best = more / 10;
            for (int i = 0; i < h->count; i++) {
                double over = h->parts[i].own - (pictures ? normal[h->parts[i].name] / (double)pictures : 0);
                if (over > best) best = over, most = i;
            }
            if (most < 0) break;
            int name = h->parts[most].name;
            pile_say(p, "              ");
            pile_number(p, best, 2, 8);
            pile_say(p, " more in ");
            pile_words(p, record_names[name], record_places[name] ? 28 : 0);
            if (record_places[name]) pile_say(p, " "), pile_say(p, record_places[name]);
            pile_say(p, "\n");
            found += best;
            h->parts[most].own -= best * 2; /* told */
        }
        if (more - found > more / 4) {
            pile_say(p, "              ");
            pile_number(p, more - found, 2, 8);
            pile_say(p, " more where nothing is measured\n");
        }
        h->ms = -h->ms;
    }
    for (int i = 0; i < pictures_took.hitches; i++) pictures_took.worst[i].ms = -pictures_took.worst[i].ms;
    free(normal);
    free(parts);
}
static const char *record_text(void) {
    static pile p;
    p.count = 0;
    pile_say(&p, "");
    spans s = {(span *)calloc(64, sizeof(span)), 1, 64};
    double *sum = (double *)calloc(NAMES, sizeof *sum), *top = (double *)calloc(NAMES, sizeof *top), *last = (double *)calloc(NAMES, sizeof *last);
    long long *many = (long long *)calloc(NAMES, sizeof *many), pictures = 0;
    unsigned long long first = ~0ULL, end = 0, gone = 0;
    for (ring *r = rings; r; r = r->next) {
        struct { int at; unsigned long long from; } open[128];
        int deep = 0;
        gone += ring_begin(r);
        for (unsigned long long i = ring_begin(r), n = r->count; i < n; i++) {
            const happened it = r->all[i % RING];
            if (it.at < recorded_from) continue;
            if (it.at < first) first = it.at;
            if (it.at > end) end = it.at;
            if (it.kind == HAPPENED_IN) {
                if (deep < 128) open[deep].at = span_in(&s, deep ? open[deep - 1].at : 0, it.name), open[deep].from = it.at;
                deep++;
            } else if (it.kind == HAPPENED_OUT && deep && --deep < 128) {
                span *over = &s.all[open[deep].at];
                double took = (double)(it.at - open[deep].from) / 1e6;
                over->all += took;
                over->calls++;
                if (took > over->longest) over->longest = took;
            } else if (it.kind == HAPPENED_NUMBER) {
                if (!many[it.name]++ || it.value > top[it.name]) top[it.name] = it.value;
                sum[it.name] += it.value;
                last[it.name] = it.value;
            } else if (it.kind == HAPPENED_PICTURE) pictures++;
        }
    }
    double seconds = end > first ? (double)(end - first) / 1e9 : 0;
    pile_number(&p, seconds, seconds < 1 ? 3 : 1, 0);
    pile_say(&p, " seconds");
    if (pictures) {
        pile_say(&p, ", ");
        pile_number(&p, (double)pictures, 0, 0);
        pile_say(&p, " pictures");
    }
    if (gone) {
        pile_say(&p, ", the last of them: ");
        pile_number(&p, (double)gone, 0, 0);
        pile_say(&p, " things that happened before had no room");
    }
    if (s.count > 1) {
        pile_say(&p, pictures ? "\n\nms for each picture                         " : "\n\nms in all                                   ");
        pile_say(&p, "       all   longest     times\n");
        say_spans(&p, &s, 0, 0, pictures ? (double)pictures : 1);
    }
    say_hitches(&p);
    int numbers = 0;
    for (int i = 1; i < record_name_count; i++) if (many[i]) {
        size_t from;
        if (!numbers++) pile_say(&p, "\nnumbers                                           now    middle      most\n");
        from = p.count;
        pile_say(&p, "  ");
        pile_say(&p, record_names[i]);
        do pile_say(&p, " "); while (p.count - from < 44);
        pile_number(&p, last[i], 2, 10);
        pile_number(&p, sum[i] / (double)many[i], 2, 10);
        pile_number(&p, top[i], 2, 10);
        pile_say(&p, "\n");
    }
    lock_take(&record_lock);
    if (said_count) pile_say(&p, "\nsaid last\n");
    for (long long i = said_count > 40 ? said_count - 40 : 0; i < said_count; i++) {
        const said_line *it = &said_lines[i % LINES];
        char layer[32], line[160];
        layer_of(it->place, layer, sizeof layer);
        snprintf(line, sizeof line, "  %5s %s  ", level_words[it->level], layer);
        pile_say(&p, line);
        pile_say(&p, it->text);
        if (it->has_where) {
            snprintf(line, sizeof line, " at %.4g, %.4g, %.4g", it->where[0], it->where[1], it->where[2]);
            pile_say(&p, line);
        }
        if (it->times > 1) {
            snprintf(line, sizeof line, " (%d times)", it->times);
            pile_say(&p, line);
        }
        pile_say(&p, "  ");
        pile_say(&p, it->place);
        pile_say(&p, "\n");
    }
    lock_give(&record_lock);
    free(s.all);
    free(sum);
    free(top);
    free(last);
    free(many);
    return p.all;
}

/* A line for each measure of one picture, in the order they began: how many it lies in, when it began and how long it took in
   milliseconds, and its name. Nothing when the picture has been written over. Only the core that shows the pictures. */
const char *rec_picture(long long number) {
    static pile p;
    p.count = 0;
    pile_say(&p, "");
    for (ring *r = rings; r; r = r->next) {
        unsigned long long begin = ring_begin(r), end = r->count, from;
        while (end > begin && !(r->all[(end - 1) % RING].kind == HAPPENED_PICTURE && r->all[(end - 1) % RING].value <= (double)number)) end--;
        if (end == begin || r->all[(end - 1) % RING].value != (double)number) continue;
        for (from = end - 1; from > begin && r->all[(from - 1) % RING].kind != HAPPENED_PICTURE;) from--;
        /* The first picture that is recorded began before it was. */
        if (from == begin && begin) break;
        unsigned long long began = r->all[from % RING].at;
        if (from > begin) began = r->all[(from - 1) % RING].at;
        int deep = 0;
        for (unsigned long long i = from; i < end; i++) {
            const happened it = r->all[i % RING];
            if (it.kind == HAPPENED_OUT && deep) deep--;
            if (it.kind != HAPPENED_IN) continue;
            int open = 1;
            unsigned long long over = i + 1;
            for (; over < end; over++) {
                if (r->all[over % RING].kind == HAPPENED_IN) open++;
                else if (r->all[over % RING].kind == HAPPENED_OUT && !--open) break;
            }
            pile_number(&p, deep++, 0, 0);
            pile_say(&p, "\t");
            pile_number(&p, (double)(it.at - began) / 1e6, 4, 0);
            pile_say(&p, "\t");
            pile_number(&p, (double)(r->all[(over < end ? over : end - 1) % RING].at - it.at) / 1e6, 4, 0);
            pile_say(&p, "\t");
            pile_say(&p, record_names[it.name]);
            pile_say(&p, "\n");
        }
        break;
    }
    return text_answer(p.all);
}

/* How many times anything was said, so that whoever shows the lines knows when there are more. */
long long rec_said_count(void) { return times_said; }
/* The last lines, as many as `most`: level, layer, times, place and text with a tab between. */
const char *rec_said(long long most) {
    static pile p;
    p.count = 0;
    pile_say(&p, "");
    lock_take(&record_lock);
    if (most > LINES) most = LINES;
    for (long long i = said_count > most ? said_count - most : 0; i < said_count; i++) {
        const said_line *it = &said_lines[i % LINES];
        char layer[32], line[96];
        layer_of(it->place, layer, sizeof layer);
        snprintf(line, sizeof line, "%s\t%s\t%d\t", level_words[it->level], layer, it->times);
        pile_say(&p, line);
        pile_say(&p, it->place);
        pile_say(&p, "\t");
        size_t from = p.count;
        pile_say(&p, it->text);
        for (; from < p.count; from++) if (p.all[from] == '\n' || p.all[from] == '\t') p.all[from] = ' ';
        if (it->has_where) {
            snprintf(line, sizeof line, " at %.4g, %.4g, %.4g", it->where[0], it->where[1], it->where[2]);
            pile_say(&p, line);
        }
        pile_say(&p, "\n");
    }
    lock_give(&record_lock);
    return text_answer(p.all);
}

/* ---- As a file that ui.perfetto.dev opens: protobuf, Trace of perfetto_trace.proto ---- */
static void proto_whole(pile *p, int field, unsigned long long v) {
    unsigned char out[24];
    int n = 0;
    for (unsigned long long all[2] = {(unsigned long long)field << 3, v}, i = 0; i < 2; i++) {
        for (; all[i] > 127; all[i] >>= 7) out[n++] = (unsigned char)(all[i] | 128);
        out[n++] = (unsigned char)all[i];
    }
    pile_add(p, out, (size_t)n);
}
static void proto_bytes(pile *p, int field, const void *what, size_t count) {
    unsigned char out[24];
    int n = 0;
    for (unsigned long long all[2] = {(unsigned long long)field << 3 | 2, count}, i = 0; i < 2; i++) {
        for (; all[i] > 127; all[i] >>= 7) out[n++] = (unsigned char)(all[i] | 128);
        out[n++] = (unsigned char)all[i];
    }
    pile_add(p, out, (size_t)n);
    pile_add(p, what, count);
}
static void proto_text(pile *p, int field, const char *text) { proto_bytes(p, field, text, strlen(text)); }
static void proto_real(pile *p, int field, double v) {
    unsigned char out[10];
    int n = 0;
    unsigned key = (unsigned)field << 3 | 1;
    for (; key > 127; key >>= 7) out[n++] = (unsigned char)(key | 128);
    out[n++] = (unsigned char)key;
    pile_add(p, out, (size_t)n);
    pile_add(p, &v, 8);
}
/* Puts `what` in the file as a packet, and empties it. */
static void proto_packet(pile *file, pile *what) {
    proto_whole(what, 10, 1); /* trusted_packet_sequence_id */
    proto_bytes(file, 1, what->all, what->count);
    what->count = 0;
}
enum { TRACK_PROGRAM = 1, TRACK_PICTURES, TRACK_SAID, TRACK_THREADS = 100, TRACK_NUMBERS = 10000 };
static void proto_track(pile *file, unsigned long long id, const char *name, int is_number) {
    pile track = {0}, packet = {0};
    proto_whole(&track, 1, id);
    proto_text(&track, 2, name);
    if (id != TRACK_PROGRAM) proto_whole(&track, 5, TRACK_PROGRAM);
    if (is_number) proto_bytes(&track, 8, "", 0);
    proto_bytes(&packet, 60, track.all, track.count);
    proto_packet(file, &packet);
    free(track.all);
    free(packet.all);
}
static void record_file(pile *file) {
    pile packet = {0}, event = {0}, part = {0}, names = {0};
    file->count = 0;
    proto_track(file, TRACK_PROGRAM, "Orion", 0);
    proto_track(file, TRACK_PICTURES, "pictures", 0);
    proto_track(file, TRACK_SAID, "log", 0);
    for (int i = 1; i < record_name_count; i++) {
        proto_whole(&part, 1, (unsigned long long)i);
        proto_text(&part, 2, record_names[i]);
        proto_bytes(&names, 2, part.all, part.count);
        part.count = 0;
    }
    proto_bytes(&packet, 12, names.count ? names.all : "", names.count);
    proto_whole(&packet, 13, 1); /* the names begin here */
    proto_packet(file, &packet);
    char *counts = (char *)calloc(NAMES, 1);
    for (ring *r = rings; r; r = r->next) {
        char name[32];
        int deep = 0;
        snprintf(name, sizeof name, r->number ? "core %d" : "program", r->number + 1);
        proto_track(file, (unsigned long long)(TRACK_THREADS + r->number), name, 0);
        for (unsigned long long i = ring_begin(r), n = r->count; i < n; i++) {
            const happened it = r->all[i % RING];
            if (it.at < recorded_from) continue;
            unsigned long long track = (unsigned long long)(TRACK_THREADS + r->number);
            if (it.kind == HAPPENED_IN) deep++;
            else if (it.kind == HAPPENED_OUT && !deep) continue;
            else if (it.kind == HAPPENED_OUT) deep--;
            else if (it.kind == HAPPENED_PICTURE) track = TRACK_PICTURES;
            else {
                track = (unsigned long long)(TRACK_NUMBERS + it.name);
                if (!counts[it.name]) proto_track(file, track, record_names[it.name], 1);
                counts[it.name] = 1;
            }
            proto_whole(&packet, 8, it.at);
            proto_whole(&event, 9, (unsigned long long)(it.kind == HAPPENED_IN ? 1 : it.kind == HAPPENED_OUT ? 2 : it.kind == HAPPENED_PICTURE ? 3 : 4));
            proto_whole(&event, 11, track);
            if (it.kind == HAPPENED_IN) proto_whole(&event, 10, (unsigned long long)it.name);
            if (it.kind == HAPPENED_PICTURE) proto_text(&event, 23, "picture");
            if (it.kind == HAPPENED_NUMBER) proto_real(&event, 44, it.value);
            proto_bytes(&packet, 11, event.all, event.count);
            proto_whole(&packet, 13, 2);
            event.count = 0;
            proto_packet(file, &packet);
        }
    }
    lock_take(&record_lock);
    for (long long i = said_count > LINES ? said_count - LINES : 0; i < said_count; i++) {
        const said_line *it = &said_lines[i % LINES];
        if (it->at < recorded_from) continue;
        proto_whole(&packet, 8, it->at);
        proto_whole(&event, 9, 3);
        proto_whole(&event, 11, TRACK_SAID);
        proto_text(&event, 22, level_words[it->level]);
        proto_text(&event, 23, it->text);
        proto_text(&part, 10, "place");
        proto_text(&part, 6, it->place);
        proto_bytes(&event, 4, part.all, part.count);
        part.count = 0;
        proto_bytes(&packet, 11, event.all, event.count);
        event.count = 0;
        proto_packet(file, &packet);
    }
    lock_give(&record_lock);
    free(counts);
    free(packet.all);
    free(event.all);
    free(part.all);
    free(names.all);
}

/* ---- What a program and a page ask ---- */
long long rec_on(long long on) {
    if (on && !recording) recorded_from = exact_ns(), memset(&pictures_took, 0, sizeof pictures_took);
    recording = on != 0;
    return 0;
}
long long rec_is_on(void) { return recording; }
static char *text_answer(const char *text) {
    size_t n = strlen(text);
    char *out = orion_text_alloc((long long)n);
    memcpy(out, text, n);
    return out;
}
const char *rec_place(const char *name) {
    const char *at = record_places[name_number(name)];
    return text_answer(at ? at : "");
}
/* What is worst in the program, which a page is asked for. Whoever hears it in the program (orbs/profiling) takes `worst_wanted` in each
 * picture and tells what it found; where nobody has ever done that, nobody will. */
static int volatile worst_wanted, worst_heard;
static char *worst_told;
long long rec_worst_wanted(void) {
    long long is = worst_wanted;
    worst_wanted = 0;
    worst_heard = 1;
    return is;
}
long long rec_worst_tell(const char *says) {
    free(worst_told);
    worst_told = copy_of(says);
    return 0;
}
const char *rec_text(void) { return text_answer(record_text()); }
/* 1 when it is written. Beside it lies the same as text. */
long long rec_save(const char *path) {
    static pile file;
    record_file(&file);
    FILE *to = fopen(path, "wb");
    if (!to) return 0;
    size_t wrote = fwrite(file.all, 1, file.count, to);
    int closed = fclose(to);
    return wrote == file.count && closed == 0;
}
#ifdef __wasm__
/* For the page round the program, which has no texts of ours. */
void orion_page_record(int on) { rec_on(on); }
/* 1 when somebody hears it, and then `orion_page_worst_told` is not empty after some seconds. */
int orion_page_worst(void) {
    free(worst_told);
    worst_told = NULL;
    worst_wanted = worst_heard;
    return worst_heard;
}
const char *orion_page_worst_told(void) { return worst_told ? worst_told : ""; }
const char *orion_page_recorded(void) { return record_text(); }
static pile page_file;
const char *orion_page_file(void) { record_file(&page_file); return page_file.all; }
int orion_page_file_size(void) { return (int)page_file.count; }
#else
/* The same for `orbit compare`, which holds two runs beside each other: a row for the pictures and for each name, with what it takes by
 * itself in the middle picture, and where the middle half of all pictures lie, so that a chance is not taken for a change. */
static int first_less(const void *a, const void *b) { float x = *(const float *)a, y = *(const float *)b; return (x > y) - (x < y); }
static void measured_row(FILE *f, const char *kind, const char *name, float *all, long long count, const char *place) {
    qsort(all, (size_t)count, sizeof *all, first_less);
    fprintf(f, "%s\t%s\t%.5f\t%.5f\t%.5f\t%s\n", kind, name, all[count / 2], all[count / 4], all[count * 3 / 4], place);
}
static void record_measured(const char *path) {
    ring *r = rings;
    long long pictures = 0, at = 0;
    for (ring *one = rings; one; one = one->next) {
        long long found = 0;
        for (unsigned long long i = ring_begin(one); i < one->count; i++) found += one->all[i % RING].kind == HAPPENED_PICTURE;
        if (found > pictures) pictures = found, r = one;
    }
    FILE *f = pictures > 1 ? fopen(path, "wb") : NULL;
    if (!f) return;
    int names = record_name_count;
    float *took = (float *)calloc((size_t)pictures * (size_t)names, sizeof *took);
    double *sum = (double *)calloc((size_t)names, sizeof *sum);
    long long *many = (long long *)calloc((size_t)names, sizeof *many);
    hitch_part *parts = (hitch_part *)malloc(1024 * sizeof *parts);
    unsigned long long from = 0, was = 0;
    for (unsigned long long i = ring_begin(r); took && i < r->count; i++) {
        const happened *it = &r->all[i % RING];
        if (it->kind == HAPPENED_NUMBER) sum[it->name] += it->value, many[it->name]++;
        if (it->kind != HAPPENED_PICTURE) continue;
        if (from && it->value > WARM) {
            int count = own_times(r, from, i, parts, 1024);
            took[at] = (float)((double)(it->at - was) / 1e6);
            for (int k = 0; k < count; k++) took[(long long)parts[k].name * pictures + at] = (float)parts[k].own;
            at++;
        }
        from = i + 1;
        was = it->at;
    }
    if (took && at) {
        fprintf(f, "pictures\t%lld\n", turns_recorded);
        measured_row(f, "picture", "a picture", took, at, "");
        fprintf(f, "worst\t1 picture in 20\t%.5f\nworst\t1 picture in 100\t%.5f\nworst\tthe longest\t%.5f\n", took_within(0.95), took_within(0.99), pictures_took.longest);
        for (int name = 1; name < names; name++) {
            float *all = took + (long long)name * pictures;
            long long k = 0;
            while (k < at && all[k] == 0) k++;
            if (k < at) measured_row(f, "measure", record_names[name], all, at, record_places[name] ? record_places[name] : "");
            if (many[name]) fprintf(f, "number\t%s\t%.5f\n", record_names[name], sum[name] / (double)many[name]);
        }
    }
    fclose(f);
    free(took); free(sum); free(many); free(parts);
}
/* `orbit run --record`: ORION_RECORD is the file, and all is recorded from the start to the end. */
static void record_at_end(void) {
    const char *path = getenv("ORION_RECORD");
    recording = 0;
    fflush(stdout);
    fprintf(stderr, "%s", record_text());
    if (rec_save(path)) fprintf(stderr, "\nthe whole recording is in %s: open it at ui.perfetto.dev\n", path);
    else fprintf(stderr, "\norion: %s could not be written\n", path);
    const char *measured = getenv("ORION_MEASURED");
    if (measured && *measured) record_measured(measured);
}
__attribute__((constructor)) static void record_from_start(void) {
    const char *path = getenv("ORION_RECORD");
    if (!path || !*path) return;
    RING = 1 << 20;
    rec_on(1);
    signal(SIGINT, record_ends);
    signal(SIGTERM, record_ends);
    atexit(record_at_end);
}
#endif
