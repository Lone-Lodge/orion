/* times.c - what each picture's time goes to, in the program and on the card.
 *
 * Linked in by `--times` and by nothing else. `orbit` then lets every function that is large
 * enough tell when it begins and ends (`with_times` in tools/orbit.or), and a picture ends
 * where the card is told to show it. What a function took is kept in a tree of who called whom.
 *
 * A clock is not free: a function that turns out to take next to nothing is no longer timed,
 * and its time is its caller's. Only the thread that draws is timed.
 */
#ifdef __wasm__
__attribute__((import_module("env"), import_name("host_exact_ms"))) double host_exact_ms(void);
static double exact_ms(void) { return host_exact_ms(); }
#define TIMES_TLS
#else
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define TIMES_TLS _Thread_local
#ifdef _WIN32
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
static double exact_ms(void) {
    static LARGE_INTEGER each;
    LARGE_INTEGER now;
    if (!each.QuadPart) QueryPerformanceFrequency(&each);
    QueryPerformanceCounter(&now);
    return (double)now.QuadPart * 1000.0 / (double)each.QuadPart;
}
#else
#include <time.h>
static double exact_ms(void) {
    struct timespec now;
    clock_gettime(CLOCK_MONOTONIC, &now);
    return (double)now.tv_sec * 1000.0 + (double)now.tv_nsec / 1e6;
}
#endif
#endif

/* ---- The tree ---- */
#define NODES 40000
#define DEEP 256
#define ORBS 64
#define PICTURES 120
typedef struct {
    const char *name;
    int parent, first, next, orb, still; /* `still`: no longer timed */
    double now, all, longest;            /* ms: of this picture, of all, of the longest one */
    double timed;
    long long times, calls;
} node;
static node nodes[NODES];
static int node_count = 1; /* the first is what all others are in */
static struct { int at; double from, inner; } frames[DEEP];
static int deep, skipped, root;

/* An orb's own time is what its functions took without those they call. */
static const char *orb_names[ORBS];
static int orb_count;
static double orb_now[ORBS], orb_all[ORBS], orb_longest[ORBS];
static float strip[PICTURES][ORBS + 1]; /* the last pictures: each orb, and first the time since the one before */
static long long pictures;
static double whole, longest, last_shown;
static long long counted;

static int same(const char *a, const char *b) {
    while (*a && *a == *b) a++, b++;
    return *a == *b;
}
static int orb_length(const char *name) {
    int n = 0;
    while (name[n] && !(name[n] == '_' && name[n + 1] == '_')) n++;
    return name[n] ? n : 0;
}
static int orb_of(const char *name) {
    int n = orb_length(name);
    for (int i = 0; i < orb_count; i++) {
        int k = 0;
        while (k < n && orb_names[i][k] == name[k]) k++;
        if (k == n && orb_length(orb_names[i]) == n) return i;
    }
    if (orb_count == ORBS) return ORBS - 1;
    orb_names[orb_count] = name;
    return orb_count++;
}

static int child_of(int parent, const char *name) {
    int last = 0;
    for (int i = nodes[parent].first; i; last = i, i = nodes[i].next)
        if (nodes[i].name == name) return i;
    if (node_count == NODES) return 0;
    int it = node_count++;
    nodes[it].name = name;
    nodes[it].parent = parent;
    nodes[it].orb = orb_of(name);
    if (last) nodes[last].next = it;
    else nodes[parent].first = it;
    /* One that calls itself is timed the first time only. */
    for (int i = parent; i; i = nodes[i].parent)
        if (nodes[i].name == name) nodes[it].still = 1;
    return it;
}

static TIMES_TLS int draws; /* whether this is the thread that began */
static int begun;

void orion_time_in(const char *name) {
    if (!draws) {
        if (begun) return;
        begun = draws = 1;
    }
    if (skipped) { skipped++; return; }
    int it = deep < DEEP ? child_of(deep ? frames[deep - 1].at : 0, name) : 0;
    if (!it || nodes[it].still) { skipped = 1; return; }
    frames[deep].at = it;
    frames[deep].inner = 0;
    frames[deep++].from = exact_ms();
}

/* The function on top has worked until `now`. */
static void account(double now) {
    node *it = &nodes[frames[deep - 1].at];
    double took = now - frames[deep - 1].from;
    it->now += took;
    it->timed += took;
    orb_now[it->orb] += took - frames[deep - 1].inner;
    if (deep > 1) frames[deep - 2].inner += took;
    frames[deep - 1].from = now;
    frames[deep - 1].inner = 0;
}

void orion_time_out(void) {
    if (!draws) return;
    if (skipped) { skipped--; return; }
    if (!deep) return;
    account(exact_ms());
    node *it = &nodes[frames[--deep].at];
    it->calls++;
    if (++it->times == 2000 && it->timed < 3) it->still = 1;
}

/* ---- The card, where the program is told what it took ---- */
#define PASSES 128
static struct { char name[48]; double all; } passes[PASSES];
static int pass_count;
static long long card_pictures;
static double card_all;
void orion_time_pass(const char *name, double ms) {
    int i = 0;
    while (i < pass_count && !same(passes[i].name, name)) i++;
    if (i == PASSES) return;
    if (i == pass_count) {
        int n = 0;
        for (; name[n] && n < 47; n++) passes[i].name[n] = name[n];
        passes[i].name[n] = 0;
        passes[pass_count++].all = 0;
    }
    passes[i].all += ms;
}
long long orion_times_on(void) { return 1; }
void orion_time_card(double ms) { card_all += ms; card_pictures++; }

/* ---- As text ---- */
static char out[1 << 16];
static int out_at;
static void put(const char *text) { while (*text && out_at < (int)sizeof out - 1) out[out_at++] = *text++; out[out_at] = 0; }
static void put_up_to(int column, int start) { while (out_at - start < column) put(" "); }
/* `v` with so many decimals, ending `wide` letters on. */
static void put_number(double v, int decimals, int wide) {
    char digits[32];
    int n = 0;
    long long times = 1;
    for (int i = 0; i < decimals; i++) times *= 10;
    long long whole_part = (long long)(v * (double)times + 0.5);
    do {
        if (n && n == decimals) digits[n++] = '.';
        digits[n++] = (char)('0' + whole_part % 10);
        whole_part /= 10;
    } while (n < 30 && (whole_part || n <= decimals));
    for (int i = n; i < wide; i++) put(" ");
    while (n) { char one[2] = {digits[--n], 0}; put(one); }
}
static void put_orb(const char *name) {
    int n = orb_length(name);
    char it[48];
    if (n > 47) n = 47;
    for (int i = 0; i < n; i++) it[i] = name[i];
    it[n] = 0;
    put(same(it, "prog") ? "the program itself" : it);
}

static int lines_left;
static void put_children(int parent, int in) {
    static char told[NODES];
    for (int i = nodes[parent].first; i; i = nodes[i].next) told[i] = 0;
    for (;;) {
        int most = 0;
        for (int i = nodes[parent].first; i; i = nodes[i].next)
            if (!told[i] && (!most || nodes[i].all > nodes[most].all)) most = i;
        node *it = &nodes[most];
        /* What is under a hundredth of the picture, also when it was the longest, only hides the rest. */
        if (!most || lines_left <= 0) return;
        told[most] = 1;
        if (it->all < whole * 0.01 && it->longest < longest * 0.05) continue;
        lines_left--;
        int start = out_at;
        put_up_to(2 + in * 2, start);
        int n = orb_length(it->name);
        put(it->name + (n ? n + 2 : 0));
        if (n && (!in || nodes[parent].orb != it->orb)) { put(" ("); put_orb(it->name); put(")"); }
        put_up_to(52, start);
        put_number(it->all / (double)counted, 2, 8);
        put_number(it->longest, 2, 9);
        put_number((double)it->calls / (double)counted, 1, 9);
        put("\n");
        if (in < 12) put_children(most, in + 1);
    }
}

/* What has been measured since the last time this was asked, and it begins anew. */
const char *orion_times_text(void) {
    out_at = 0;
    out[0] = 0;
    if (!counted) { put("no picture has been drawn\n"); return out; }
    put_number((double)counted, 0, 0);
    put(" pictures: the program works ");
    put_number(whole / (double)counted, 2, 0);
    put(" ms for each, ");
    put_number(longest, 2, 0);
    put(" for the longest\n\nby orb, without what others do for it                    ms  longest\n");
    for (;;) {
        int most = -1;
        for (int i = 0; i < orb_count; i++) if (orb_all[i] > 0 && (most < 0 || orb_all[i] > orb_all[most])) most = i;
        if (most < 0) break;
        if (orb_all[most] >= whole * 0.005) {
            int start = out_at;
            put("  ");
            put_orb(orb_names[most]);
            put_up_to(52, start);
            put_number(orb_all[most] / (double)counted, 2, 8);
            put_number(orb_longest[most], 2, 9);
            put("\n");
        }
        orb_all[most] = 0;
    }
    put("\nby function, with all it calls                           ms  longest    calls\n");
    lines_left = 80;
    put_children(root, 0);
    if (card_pictures) {
        put("\nthe card works ");
        put_number(card_all / (double)card_pictures, 2, 0);
        put(" ms for each\n");
        for (int turn = 0; turn < 20; turn++) {
            int most = -1;
            for (int i = 0; i < pass_count; i++) if (passes[i].all > 0 && (most < 0 || passes[i].all > passes[most].all)) most = i;
            if (most < 0) break;
            int start = out_at;
            put("  ");
            put(passes[most].name);
            put_up_to(52, start);
            put_number(passes[most].all / (double)card_pictures, 2, 8);
            put("\n");
            passes[most].all = 0;
        }
    }
    for (int i = 0; i < node_count; i++) nodes[i].all = nodes[i].longest = 0, nodes[i].calls = 0;
    for (int i = 0; i < ORBS; i++) orb_all[i] = orb_longest[i] = 0;
    pass_count = 0;
    card_all = whole = longest = 0;
    card_pictures = counted = 0;
    return out;
}

/* The last pictures, the oldest first, a line for each orb: its name and hundredths of a
 * millisecond. The first line is how long it was since the picture before. */
const char *orion_times_strip(void) {
    out_at = 0;
    out[0] = 0;
    /* All is made ready in the very first, which says nothing of those after it. */
    long long from = pictures > PICTURES ? pictures - PICTURES : 1;
    if (pictures < 2) return out;
    for (int i = 0; i <= orb_count; i++) {
        double all = 0;
        for (long long p = from; p < pictures; p++) all += strip[p % PICTURES][i];
        if (i && all == 0) continue;
        if (i) put_orb(orb_names[i - 1]);
        for (long long p = from; p < pictures; p++) { put(" "); put_number(strip[p % PICTURES][i] * 100, 0, 0); }
        put("\n");
    }
    return out;
}

/* ---- A picture ends ---- */
#ifndef __wasm__
static char *said; /* what was measured last */
static double said_at;
static void keep_text(void) {
    const char *text = orion_times_text(), *path = getenv("ORION_TIMES");
    free(said);
    said = malloc(strlen(text) + 1);
    if (said) strcpy(said, text);
    FILE *file = fopen(path && *path ? path : "times.txt", "wb");
    if (!file) return;
    fputs(text, file);
    fclose(file);
}
static void say_at_end(void) {
    if (counted >= 30 || (!said && counted)) keep_text();
    if (said) fprintf(stderr, "%s", said);
}
#endif

/* The program is done with the picture, and gives it to the card. */
void orion_time_picture(void) {
    if (!draws || !deep) return;
    double now = exact_ms(), took = 0;
    int top = frames[deep - 1].at;
    /* Those who wait for it are above what is drawn, and it is not their time. */
    account(now);
    root = nodes[top].parent;
    took = nodes[top].now;
    int is_longest = took > longest;
    float *mine = strip[pictures % PICTURES];
    mine[0] = (float)(last_shown > 0 ? now - last_shown : took);
    for (int i = 0; i < ORBS; i++) {
        mine[i + 1] = (float)orb_now[i];
        orb_all[i] += orb_now[i];
        if (is_longest) orb_longest[i] = orb_now[i];
        orb_now[i] = 0;
    }
    for (int i = 1; i < node_count; i++) {
        nodes[i].all += nodes[i].now;
        if (is_longest) nodes[i].longest = nodes[i].now;
        nodes[i].now = 0;
    }
    if (is_longest) longest = took;
    whole += took;
    counted++;
    pictures++;
    last_shown = now;
#ifndef __wasm__
    if (!said_at) { said_at = now; atexit(say_at_end); }
    if (now - said_at > 2000) { keep_text(); said_at = now; }
#endif
}

/* And has given it. What that took is the card's and the screen's time. */
void orion_time_shown(void) {
    if (!draws) return;
    double now = exact_ms();
    for (int i = 0; i < deep; i++) frames[i].from = now, frames[i].inner = 0;
}

/* `orbit` puts this in the place of `gpu_show`. */
__attribute__((weak)) long long gpu_show(void) { return 0; }
long long orion_timed_show(void) {
    orion_time_picture();
    long long said = gpu_show();
    orion_time_shown();
    return said;
}
