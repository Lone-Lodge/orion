/* orion_rt.c - runtime helpers for the native compiler.
 * Compiled alongside the generated .ll files.
 */

/* Portable C uses fopen/strcpy; MSVC's CRT flags them "deprecated" in
 * favour of non-portable _s variants. We stay portable - suppress. */
#define _CRT_SECURE_NO_WARNINGS 1

/* Darwin hides the (deprecated but fully working) ucontext routines - the
 * task scheduler's stack switching on POSIX - unless asked like this.
 * Must precede every system include. _DARWIN_C_SOURCE keeps the rest of
 * the BSD surface visible alongside the _XOPEN_SOURCE restriction. */
#if defined(__APPLE__)
#define _XOPEN_SOURCE 700
#define _DARWIN_C_SOURCE 1
#elif !defined(_WIN32) && !defined(_GNU_SOURCE)
#define _GNU_SOURCE 1   /* the registers of a fault, by name */
#endif

#include <stdarg.h>
#include <stddef.h>
#include <stdint.h>
#if !defined(__wasm__) /* orion_wasm.c brings its own */
#include <setjmp.h>
#include <stdlib.h>
#include <stdio.h>
#include <string.h>
#include <sys/stat.h>
#if !defined(_WIN32)
#include <poll.h>       /* the scheduler waits on parked sockets with one poll */
#include <fcntl.h>
#endif
#include <time.h>
#endif

/* ---- Console: color capability + VT enable --------------------------
 * ANSI styling is opt-in per stream state: orion_console_color()
 * answers "is stdout an interactive terminal", and on first ask
 * switches the console to UTF-8 + virtual-terminal processing so
 * escape codes and unicode render on classic conhost too. Redirected
 * output (gates, logs) stays plain text. */
#if defined(_WIN32)
#include <io.h>
#include <fcntl.h>
__declspec(dllimport) void *__stdcall GetStdHandle(unsigned long which);
__declspec(dllimport) int __stdcall GetConsoleMode(void *h, unsigned long *m);
__declspec(dllimport) int __stdcall SetConsoleMode(void *h, unsigned long m);
__declspec(dllimport) int __stdcall SetConsoleOutputCP(unsigned int cp);
static int console_color_state = -1;
long long orion_console_color(void) {
    if (console_color_state >= 0) return console_color_state;
    console_color_state = 0;
    if (_isatty(_fileno(stdout))) {
        void *h = GetStdHandle((unsigned long)-11); /* STD_OUTPUT_HANDLE */
        unsigned long mode = 0;
        if (h && GetConsoleMode(h, &mode) &&
            SetConsoleMode(h, mode | 0x0004 /* VT processing */)) {
            SetConsoleOutputCP(65001);
            console_color_state = 1;
        }
    }
    return console_color_state;
}
#elif defined(__wasm__)
long long orion_console_color(void) { return 0; }
#else
#include <unistd.h>
long long orion_console_color(void) { return isatty(1) ? 1 : 0; }
#endif

/* Style fragments for the runtime's own messages. Empty when the
 * stream is not an interactive terminal. */
static const char *c_dim(void) { return orion_console_color() ? "\x1b[2m" : ""; }
static const char *c_red(void) { return orion_console_color() ? "\x1b[31;1m" : ""; }
static const char *c_off(void) { return orion_console_color() ? "\x1b[0m" : ""; }

/* Write to stdout with NO trailing newline, flushed immediately, so a progress
 * line can rewrite itself with a carriage return. `print`/`print_line` all use
 * puts (which appends a newline); this is the raw variant. */
void orion_print_raw(const char *s) { fputs(s, stdout); fflush(stdout); }

/* ---- Parser recursion guard ------------------------------------------
 * The compiler's parser is recursive descent: nested parens, unary runs,
 * calls and indented blocks each add a native stack frame. On adversarial
 * input (tens of thousands deep) that overran the linked stack and the
 * compiler died with a raw SIGSEGV / ACCESS VIOLATION and no diagnostic -
 * exactly the failure the fuzzer exists to catch. The parser now bumps
 * this counter at each recursion chokepoint and refuses past a limit with
 * a located `ERROR` instead of crashing. Compilation is single-threaded,
 * so a plain global needs no atomics; `defer psr_depth_drop()` balances
 * every bump, and a fresh process starts it at zero. */
static long long psr_depth_level = 0;
long long psr_depth_bump(void) { psr_depth_level += 1; return psr_depth_level; }
long long psr_depth_drop(void) { if (psr_depth_level > 0) psr_depth_level -= 1; return psr_depth_level; }

#if defined(_WIN32)
/* A `long` has 32 bits there, and a file may be more than 2 GB. */
#define fseek _fseeki64
#define ftell _ftelli64
#endif
#if defined(_WIN32) && defined(_MSC_VER) && !defined(__clang__)
#define ORION_TLS __declspec(thread)
#else
#define ORION_TLS _Thread_local
#endif

/* ---- H1: texts carry identity - [hash:i64][len:i64][bytes..NUL],
 * the POINTER aims at bytes so every strcmp/fprintf/extern keeps
 * working. len() is a load at p[-8]; hash at p[-16] is LAZY for
 * heap texts (0 = not yet computed) and BAKED for constants
 * (rodata is unwritable). Hash algo must be identical here and in
 * the emitter's compile-time baking: polynomial base 131, seed
 * 5381, mod 1e9+7 - no overflow in plain i64, no XOR needed. */
#define OTX_MOD 1000000007LL
#define OTX_POWER_4 294499921ULL
#define OTX_POWER_8 861894827ULL
#define OTX_POWER_12 685012975ULL
#define OTX_POWER_16 609321120ULL

/* A breath for the core while a thread looks out for another. */
static inline void look_away(void) {
#if defined(__wasm__)
#elif defined(__x86_64__) || defined(__i386__)
    __builtin_ia32_pause();
#elif defined(__aarch64__) || defined(__arm__)
    __asm__ volatile("yield");
#endif
}
/* How many parallel loops there are whose turns run on several threads. A thread that is in none
 * of them goes on as if there were none, so a program without them pays for one load. */
int volatile orion_par_live = 0;
/* This thread is in such a loop now. */
static ORION_TLS int loop_inside = 0;
/* Whose loop it is, or whose it would be: 0 the program's, and one for each worker. */
#define WORKERS_MOST 8
#define LOOP_ASKERS (WORKERS_MOST + 1)
static ORION_TLS int loop_asker = 0;
/* This thread does work aside. In a page the whole worker does. */
static ORION_TLS int aside_here = 0;
#if defined(__wasm__)
/* A web page has one thread. */
#define THREADS_LIVE 0
typedef int thread_lock;
#define THREAD_LOCK_NEW 0
static void lock_take(thread_lock *lock) { (void)lock; }
static void lock_give(thread_lock *lock) { (void)lock; }
#elif defined(_WIN32)
#define THREADS_LIVE (__atomic_load_n(&orion_par_live, __ATOMIC_RELAXED) && loop_inside)
struct _RTL_SRWLOCK; /* windows.h comes further down */
__declspec(dllimport) void __stdcall AcquireSRWLockExclusive(struct _RTL_SRWLOCK *lock);
__declspec(dllimport) void __stdcall ReleaseSRWLockExclusive(struct _RTL_SRWLOCK *lock);
typedef void *thread_lock;
#define THREAD_LOCK_NEW NULL /* SRWLOCK_INIT */
static void lock_take(thread_lock *lock) { AcquireSRWLockExclusive((struct _RTL_SRWLOCK *)lock); }
static void lock_give(thread_lock *lock) { ReleaseSRWLockExclusive((struct _RTL_SRWLOCK *)lock); }
#else
#define THREADS_LIVE (__atomic_load_n(&orion_par_live, __ATOMIC_RELAXED) && loop_inside)
#include <pthread.h>
typedef pthread_mutex_t thread_lock;
#define THREAD_LOCK_NEW PTHREAD_MUTEX_INITIALIZER
/* What is kept behind a lock takes less time than to fall asleep and be woken. */
static void lock_take(thread_lock *lock) {
    for (int turn = 0; turn < 200; turn++) {
        if (pthread_mutex_trylock(lock) == 0) return;
        look_away();
    }
    pthread_mutex_lock(lock);
}
static void lock_give(thread_lock *lock) { pthread_mutex_unlock(lock); }
#endif
/* For whoever takes a free place among the open files or child processes. */
static thread_lock handle_lock = THREAD_LOCK_NEW;

/* What stopped the program, in the words it was told with, for whoever has asked to be
 * called when it stops (fault.c). */
static char stop_words[600];
void (*orion_failing)(const char *why) = NULL;
static void has_failed(void) {
    void (*told)(const char *) = orion_failing;
    orion_failing = NULL;
    if (told) told(stop_words);
}
#define STOP_SAY(where, ...) do { \
        size_t said_ = strlen(stop_words); \
        snprintf(stop_words + said_, sizeof stop_words - said_, __VA_ARGS__); \
        fprintf(where, __VA_ARGS__); \
    } while (0)

/* Several turns may fail at once. The first one here says why and ends the
 * program; the others wait for that. */
static void trap_enter(void) {
    static thread_lock lock = THREAD_LOCK_NEW;
    static ORION_TLS int trapped = 0;
    if (THREADS_LIVE && !trapped++) lock_take(&lock);
}
#include "orion_heap.c"

typedef struct { long long h; long long l; char z[1]; } OrionEmptyText;
static const OrionEmptyText otx_empty = {5381, 0, {0}};
const char *orion_text_empty(void) { return otx_empty.z; }

char *orion_text_alloc(long long len) {
    char *base = (char *)orion_new(len + 17, KIND_TEXT);
    ((long long *)base)[0] = 0;
    ((long long *)base)[1] = len;
    base[16 + len] = 0;
    return base + 16;
}

/* A number between two texts, either of which may be empty: "item {i}". */
const char *orion_text_number(const char *before, long long number, const char *after) {
    char digits[20];
    int at = 20;
    unsigned long long left = number < 0 ? 0ULL - (unsigned long long)number : (unsigned long long)number;
    do {
        digits[--at] = (char)('0' + left % 10);
        left /= 10;
    } while (left);
    long long a = ((const long long *)before)[-1], b = ((const long long *)after)[-1], n = 20 - at;
    char *text = orion_text_alloc(a + (number < 0) + n + b), *to = text + a;
    memcpy(text, before, (size_t)a);
    if (number < 0) *to++ = '-';
    for (; at < 20; at++) *to++ = digits[at];
    memcpy(to, after, (size_t)b);
    return text;
}

/* text_of(bytes_part(list, lo, hi)) without the list in between. A list is
 * [cap, len, items]. */
const char *orion_bytes_piece(long long *list, long long lo, long long hi) {
    if (lo < 0) lo = 0;
    if (hi > list[1]) hi = list[1];
    if (hi < lo) hi = lo;
    char *out = orion_text_alloc(hi - lo);
    for (long long i = lo; i < hi; i++) out[i - lo] = (char)(list[0] < 0 ? orion_list_item(list, i) : list[2 + i]);
    return out;
}

/* A text of one byte is read-only like any other, so there is one of each. */
typedef struct { long long h; long long l; char z[8]; } OrionByteText;
static OrionByteText otx_byte[256];
const char *orion_byte_text(long long byte) {
    OrionByteText *t = &otx_byte[byte & 255];
    t->z[0] = (char)byte;
    t->l = 1;
    return t->z;
}

long long orion_tlen_c(const char *p) { return ((const long long *)p)[-1]; }

/* A real number as the SHORTEST decimal that reads back as the same double.
 *
 * `%g` alone is six significant digits, so 123456789.5 came out 1.23457e+08.
 * Trying precisions until one round-trips fixes that but picks the fewest
 * DIGITS, and %g switches to exponent form when the exponent reaches the
 * precision - so ten printed as `1e+01`, which round-trips and is not what
 * anybody writes. Every precision that round-trips is tried and the shortest
 * STRING wins; for ten that is `10`, for 1e20 it is `1e+20`. A whole number below 1e15
 * is written with all its digits, as anybody would: 100000, never `1e+05`. */
static void digits_text(char *out, int minus, long long digits, int decimals) {
    char back[24];
    int n = 0;
    while (digits > 0 || n <= decimals) {
        back[n++] = (char)('0' + digits % 10);
        digits /= 10;
    }
    if (minus) *out++ = '-';
    while (n > 0) {
        *out++ = back[--n];
        if (n == decimals && n > 0) *out++ = '.';
    }
    *out = 0;
}

static int is_power_of_two(double v) {
    unsigned long long bits;
    memcpy(&bits, &v, sizeof bits);
    return (bits & 0xfffffffffffffull) == 0;
}

/* `1.29e-08` becomes `1.30e-08`. No where all are nines. */
static int one_digit_up(char *buf, int prec) {
    int end = (int)strcspn(buf, "e"), count = 0;
    for (int i = 0; i < end; i++) count += buf[i] >= '0' && buf[i] <= '9' && (count > 0 || buf[i] != '0');
    /* The zeros at the end that `%g` leaves out. */
    if (count < prec && !memchr(buf, '.', (size_t)end)) return 0;
    for (; count < prec; count++, end++) {
        memmove(buf + end + 1, buf + end, strlen(buf + end) + 1);
        buf[end] = '0';
    }
    for (int i = end - 1; i >= 0; i--) {
        if (buf[i] < '0' || buf[i] > '9') continue;
        if (buf[i] < '9') { buf[i]++; return 1; }
        buf[i] = '0';
    }
    return 0;
}

static void shortest_text(char *out, double v, int most, int narrow) {
    char buf[40];
    /* Most are whole. Their digits are the answer, as long as they are kept exactly. */
    if (v > -1e15 && v < 1e15 && v == (double)(long long)v && (!narrow || (v > -16777216 && v < 16777216))) {
        long long whole = (long long)v;
        if (whole != 0 || 1 / v > 0) {
            digits_text(out, whole < 0, whole < 0 ? -whole : whole, 0);
            return;
        }
    }
    /* Nearly all the others have a few decimals. A whole number below 2^53 through a small power of ten is rounded once, just as
     * `strtod` rounds the same decimal, so the first that reads back is the shortest. One that lies halfway between two is left to the slow way. */
    double size = v < 0 ? -v : v;
    if (size >= 0.001 && size < 1e6) {
        double ten = 1;
        for (int decimals = 1; decimals <= 6; decimals++) {
            ten *= 10;
            double scaled = size * ten;
            long long digits = (long long)(scaled + 0.5);
            double back = (double)digits / ten, off = scaled - (double)digits;
            if (narrow ? (float)back != (float)size : back != size) continue;
            if (off > 0.49 || off < -0.49) break;
            digits_text(out, v < 0, digits, decimals);
            return;
        }
    }
    out[0] = 0;
    for (int prec = 1; prec <= most; prec++) {
        snprintf(buf, sizeof buf, "%.*g", prec, v);
        double back = strtod(buf, NULL);
        /* Under a power of two the numbers lie closer than over it: the nearest decimal may be another number, and the one above it this. */
        if ((narrow ? (float)back != (float)v : back != v) && is_power_of_two(v) && one_digit_up(buf, prec)) back = strtod(buf, NULL);
        if (narrow ? (float)back != (float)v : back != v) continue;
        if (out[0] == 0 || strlen(buf) < strlen(out)) {
            memcpy(out, buf, strlen(buf) + 1);
        }
    }
    if (out[0] == 0) snprintf(out, 40, v != v ? "nan" : "%.*g", most, v);
    /* A large `f32` too, by the digits that are its own. */
    if (narrow && v > -1e15 && v < 1e15 && (v <= -1e5 || v >= 1e5) && strchr(out, 'e')) snprintf(out, 40, "%lld", (long long)strtod(out, NULL));
}
void orion_f64_text_into(char *out, double v) { shortest_text(out, v, 17, 0); }

const char *orion_text_from_c(const char *s);

/* `x` with so many decimals, worked out in whole numbers so that every system and
 * every page writes the same. Halfway goes to the even digit. */
const char *fmt_float(double x, long long decimals) {
    static const unsigned int tens[9] = {1, 10, 100, 1000, 10000, 100000, 1000000, 10000000, 100000000};
    char out[360];
    unsigned int limb[40] = {0};
    unsigned long long bits;
    if (decimals < 0) decimals = 0;
    if (decimals > 17) decimals = 17;
    if (x != x || x - x != 0) {
        orion_f64_text_into(out, x);
        return orion_text_from_c(out);
    }
    memcpy(&bits, &x, sizeof bits);
    int e = (int)(bits >> 52 & 2047), count = 2, sticky = 0;
    unsigned long long m = bits & 0xfffffffffffffull;
    if (e) m |= 1ull << 52; else e = 1;
    e -= 1075;
    limb[0] = (unsigned int)(m % 1000000000);
    limb[1] = (unsigned int)(m / 1000000000);
    for (int left = (int)decimals; e < 0 && left > 0;) {
        int step = left > 8 ? 8 : left;
        unsigned long long carry = 0;
        for (int i = 0; i <= count; i++) {
            carry += (unsigned long long)limb[i] * tens[step];
            limb[i] = (unsigned int)(carry % 1000000000);
            carry /= 1000000000;
        }
        if (limb[count]) count++;
        left -= step;
    }
    int whole = e >= 0;
    while (e > 0) {
        int step = e > 29 ? 29 : e;
        unsigned long long carry = 0;
        for (int i = 0; i <= count; i++) {
            carry += (unsigned long long)limb[i] << step;
            limb[i] = (unsigned int)(carry % 1000000000);
            carry /= 1000000000;
        }
        if (limb[count]) count++;
        e -= step;
    }
    /* All but the last bit, which says which way it is rounded. */
    while (e < 0) {
        int step = e < -30 ? 29 : e < -1 ? -1 - e : 1;
        int last = e == -1;
        unsigned long long rest = 0;
        for (int i = count - 1; i >= 0; i--) {
            rest = rest * 1000000000 + limb[i];
            limb[i] = (unsigned int)(rest >> step);
            rest &= (1ull << step) - 1;
        }
        if (last && rest && (sticky || (limb[0] & 1))) {
            for (int i = 0; ++limb[i] == 1000000000; i++) limb[i] = 0;
            if (limb[count]) count++;
        }
        sticky |= rest != 0;
        e += step;
    }
    while (count > 1 && !limb[count - 1]) count--;
    char digits[360];
    int n = 0;
    for (int i = 0; i < count; i++)
        for (unsigned int v = limb[i], k = 0; k < 9 && (v || i + 1 < count); k++, v /= 10) digits[n++] = (char)('0' + v % 10);
    int small = whole ? 0 : (int)decimals, at = 0;
    while (n <= small) digits[n++] = '0';
    if (bits >> 63) out[at++] = '-';
    while (n > small) out[at++] = digits[--n];
    if (decimals) out[at++] = '.';
    while (n > 0) out[at++] = digits[--n];
    for (int i = whole ? 0 : (int)decimals; i < decimals; i++) out[at++] = '0';
    out[at] = 0;
    return orion_text_from_c(out);
}

const char *orion_with_decimals(double x, long long decimals) { return fmt_float(x, decimals); }

/* `"{x:>8}"`: at least so many letters wide. how: 0 to the left, 1 to the right, 2 in the
 * middle, 3 with zeros before the digits. */
const char *orion_wide(const char *t, long long width, long long how) {
    long long size = (long long)strlen(t), letters = 0;
    for (long long i = 0; i < size; i++) letters += (t[i] & 0xc0) != 0x80;
    long long more = width > letters ? width - letters : 0;
    long long before = how == 1 || how == 3 ? more : how == 2 ? more / 2 : 0;
    char *out = orion_text_alloc(size + more), *to = out;
    if (how == 3 && t[0] == '-') { *to++ = '-'; t++; size--; }
    memset(to, how == 3 ? '0' : ' ', (size_t)before);
    memcpy(to + before, t, (size_t)size);
    memset(to + before + size, ' ', (size_t)(more - before));
    return out;
}

/* The same for an `f32`, where 0.1 is the nearest number 32 bits hold. */
void orion_f32_text_into(char *out, double v) { shortest_text(out, v, 9, 1); }

/* Fix the header length after a C formatter wrote into the buffer
 * (snprintf paths do not know their length up front). */
char *orion_text_seal(char *p) {
    ((long long *)p)[-1] = (long long)strlen(p);
    ((long long *)p)[-2] = 0;
    return p;
}

/* Wrap a foreign C string (argv, env) into a headered text. */
const char *orion_text_from_c(const char *s) {
    if (!s || !s[0]) return otx_empty.z;
    size_t n = strlen(s);
    char *p = orion_text_alloc((long long)n);
    memcpy(p, s, n);
    return p;
}


static long long text_hash_of(const char *p, long long len) {
    long long h = 5381;
    /* Four bytes are one number, below 2^30, and so are the powers of 131 it is weighed by:
     * four such numbers and h go to one remainder. */
#define OTX_FOUR(b) ((b)[0] * 2248091ULL + (b)[1] * 17161ULL + (b)[2] * 131ULL + (b)[3])
    long long i = 0;
    const unsigned char *b = (const unsigned char *)p;
    for (; i + 16 <= len; i += 16)
        h = (long long)(((unsigned long long)h * OTX_POWER_16 + OTX_FOUR(b + i) * OTX_POWER_12 + OTX_FOUR(b + i + 4) * OTX_POWER_8
            + OTX_FOUR(b + i + 8) * OTX_POWER_4 + OTX_FOUR(b + i + 12)) % (unsigned long long)OTX_MOD);
    if (i + 8 <= len) {
        h = (long long)(((unsigned long long)h * OTX_POWER_8 + OTX_FOUR(b + i) * OTX_POWER_4 + OTX_FOUR(b + i + 4)) % (unsigned long long)OTX_MOD);
        i += 8;
    }
    if (i + 4 <= len) {
        h = (long long)(((unsigned long long)h * OTX_POWER_4 + OTX_FOUR(b + i)) % (unsigned long long)OTX_MOD);
        i += 4;
    }
    for (; i < len; i++) h = (h * 131 + (unsigned char)p[i]) % OTX_MOD;
    return h ? h : 1;
}
long long orion_text_hash(const char *p) {
    long long *head = (long long *)p;
    if (!head[-2]) head[-2] = text_hash_of(p, head[-1]);
    return head[-2];
}

/* Where letter `k` of a long text begins, and how many letters it has. Walking there from the first letter each time
 * makes a loop over a text of 80 000 letters take half a minute. Each thread remembers a few texts: whether all letters
 * are one byte, and otherwise where every so many of them begin. A text lies still, and a new one at the same
 * place has no hash until one is asked for here, so that says if it is the same. */
#define SPOT_MARKS 256
typedef struct { const char *text; long long size, hash, letters, every, marks[SPOT_MARKS]; } text_spot;

static int letter_bytes(unsigned char first) { return first >= 240 ? 4 : first >= 224 ? 3 : first >= 192 ? 2 : 1; }

static text_spot *text_spot_of(const char *s) {
    static ORION_TLS text_spot spots[4];
    static ORION_TLS unsigned turn;
    long long size = ((const long long *)s)[-1], hash = ((const long long *)s)[-2], at = 0, k = 0;
    for (int i = 0; i < 4; i++)
        if (spots[i].text == s && spots[i].size == size && spots[i].hash == hash) return &spots[i];
    text_spot *spot = &spots[turn++ & 3];
    spot->text = s;
    spot->size = size;
    spot->hash = orion_text_hash(s);
    spot->letters = spot->every = 0;
    for (long long i = 0; i < size; i++) spot->letters += ((unsigned char)s[i] & 0xc0) != 0x80;
    while (at < size && (unsigned char)s[at] < 192) at++;
    if (at == size) return spot;
    spot->every = size / SPOT_MARKS + 1;
    for (at = 0; at < size; at += letter_bytes((unsigned char)s[at]), k++)
        if (k % spot->every == 0) spot->marks[k / spot->every] = at;
    /* Past the last letter there is nowhere to go on from. */
    for (k = (k + spot->every - 1) / spot->every; k < SPOT_MARKS; k++) spot->marks[k] = size;
    return spot;
}
long long text_letter_at(const char *s, long long k) {
    long long size = ((const long long *)s)[-1], at = 0;
    if (k <= 0) return 0;
    if (k >= 64) {
        const text_spot *spot = text_spot_of(s);
        if (!spot->every) return k < size ? k : size;
        if (k / spot->every >= SPOT_MARKS) return size;
        at = spot->marks[k / spot->every];
        k %= spot->every;
    }
    for (; k > 0 && at < size; k--) at += letter_bytes((unsigned char)s[at]);
    return at;
}
long long text_letters(const char *s) { return text_spot_of(s)->letters; }

/* The slot store of the program: a single table. */
extern void *orion_slots;

/* The slot store is shared by every thread. */
static thread_lock slot_lock = THREAD_LOCK_NEW;
static void slots_enter(void) { if (THREADS_LIVE) lock_take(&slot_lock); }
static void slots_leave(void) { if (THREADS_LIVE) lock_give(&slot_lock); }

/* A slot is one untyped word, so what was written is kept beside it: a read
 * of another kind stops instead of answering with somebody else's bits. No
 * slot is ever removed, so an entry's position is its identity. The emitter
 * passes the same numbers to orion_slot_put. */
enum { SLOT_WHOLE, SLOT_REAL, SLOT_POINTER, SLOT_GONE };
typedef struct { void *table; unsigned char *kinds; long long cap; } slot_store;
static unsigned char *program_kinds = NULL;
static long long program_kinds_cap = 0;
/* A helper that does work aside has slots of its own, and lends them to those that take turns in its loops. */
#if defined(__wasm__)
#define slot_kinds program_kinds
#define slot_kinds_cap program_kinds_cap
#else
static ORION_TLS slot_store slots_own, *slots_lent = NULL;
#define slots_aside (slots_lent ? slots_lent : &slots_own)
#define orion_slots (*(aside_here ? &slots_aside->table : &orion_slots))
#define slot_kinds (*(aside_here ? &slots_aside->kinds : &program_kinds))
#define slot_kinds_cap (*(aside_here ? &slots_aside->cap : &program_kinds_cap))
#endif

/* A compiler that stays and compiles again what was changed (`orion --stay`) says who writes,
 * a number that is not 0, and can let go of what somebody wrote first. Nobody else pays more
 * than a look at `slot_makers`. */
static int *slot_makers = NULL;
static long long slot_makers_cap = 0;
static int slot_maker = 0;
/* What each made, by where it lies. One that was let go of and made by another is in both. */
typedef struct { int *at; int n, cap; } slot_list;
static slot_list *slot_lists = NULL;
static int slot_lists_cap = 0;

static void slot_made(long long at) {
    if (at >= slot_makers_cap) {
        long long was = slot_makers_cap;
        slot_makers_cap = at * 2 + 1024;
        slot_makers = (int *)realloc(slot_makers, (size_t)slot_makers_cap * sizeof *slot_makers);
        if (!slot_makers) heap_out_of_memory();
        memset(slot_makers + was, 0, (size_t)(slot_makers_cap - was) * sizeof *slot_makers);
    }
    if (slot_makers[at] == slot_maker) return;
    slot_makers[at] = slot_maker;
    if (slot_maker >= slot_lists_cap) {
        int was = slot_lists_cap;
        slot_lists_cap = slot_maker * 2 + 64;
        slot_lists = (slot_list *)realloc(slot_lists, (size_t)slot_lists_cap * sizeof *slot_lists);
        if (!slot_lists) heap_out_of_memory();
        memset(slot_lists + was, 0, (size_t)(slot_lists_cap - was) * sizeof *slot_lists);
    }
    slot_list *list = &slot_lists[slot_maker];
    if (list->n == list->cap) {
        list->cap = list->cap * 2 + 8;
        list->at = (int *)realloc(list->at, (size_t)list->cap * sizeof *list->at);
        if (!list->at) heap_out_of_memory();
    }
    list->at[list->n++] = (int)at;
}

static long long *slot_word(long long at) {
    return (long long *)(uintptr_t)*(long long *)orion_slots + at * 2 + 1;
}

/* Write `word`, which the caller holds for the slot if `held`, and answer what the
 * slot held before, or 0. */
#define SLOT_HELD 4
#if !defined(__wasm__)
static int drafts_taken; /* orion_drafts.c */
static void slot_has_changed(long long at, long long was, long long word, int kinds);
static int helpers_there(void);
#endif
static long long slot_write(const char *key, long long word, long long kind, int held) {
    if (!orion_slots) orion_hold((long long)(uintptr_t)(orion_slots = orion_table_new(16)));
    long long was = 0, at = orion_table_find(orion_slots, key);
    if (at >= 0) {
        if (slot_kinds[at] & SLOT_HELD) was = *slot_word(at);
#if !defined(__wasm__)
        if (drafts_taken) slot_has_changed(at, *slot_word(at), word, slot_kinds[at] == (kind | (held ? SLOT_HELD : 0)));
#endif
        if (slot_makers && slot_kinds[at] == SLOT_GONE) slot_made(at);
    } else {
        at = ((long long *)orion_slots)[2];
        if (at == slot_kinds_cap) {
            slot_kinds_cap = at ? at * 2 : 64;
            slot_kinds = (unsigned char *)realloc(slot_kinds, (size_t)slot_kinds_cap);
            if (!slot_kinds) heap_out_of_memory();
        }
        orion_table_set(orion_slots, key, 0);
        if (slot_makers) slot_made(at);
    }
    *slot_word(at) = word;
    slot_kinds[at] = (unsigned char)(kind | (held ? SLOT_HELD : 0));
    return was;
}

static void slots_let_go(void) {
    if (!orion_slots) return;
    for (long long i = 0; i < ((long long *)orion_slots)[2]; i++) {
        if (slot_kinds[i] & SLOT_HELD) orion_drop(*slot_word(i));
        *slot_word(i) = 0;
    }
    orion_drop((long long)(uintptr_t)orion_slots);
    orion_slots = NULL;
}

typedef struct { long long at, word, kind; } slot_seen;

static const char *slot_key(long long at) { return (const char *)(uintptr_t)*(slot_word(at) - 1); }

static slot_seen slot_find(const char *key) {
    slot_seen seen = {-1, 0, SLOT_WHOLE};
    if (orion_slots) seen.at = orion_table_find(orion_slots, key);
    if (seen.at >= 0 && slot_kinds[seen.at] == SLOT_GONE) seen.at = -1;
    if (seen.at >= 0) {
        seen.word = *slot_word(seen.at);
        seen.kind = slot_kinds[seen.at] & (SLOT_HELD - 1);
    }
    return seen;
}

#if defined(__wasm__)
/* Here one turn runs after another. */
long long slots_draft_helps(void) { return 0; }
long long slots_draft_begins(void) { return 0; }
long long slots_draft_ends(void) { return 0; }
long long slots_drafting(void) { return 0; }
long long slots_draft_fault(void) { return 0; }
long long slots_draft_faults(void) { return 0; }
long long slots_draft_taken(long long draft) { return draft; }
long long slots_draft_remembers(long long does) { return does; }
const char *slots_draft_broke(void) { return orion_text_empty(); }
long long slots_drafts_begin(void) { return 0; }
long long slots_drafts_end(void) { return 0; }
#else
#include "orion_drafts.c"
#endif

/* The names of `places` that stand anywhere in `word`, a value made of tables and lists. */
static void names_within(long long word, void *places, void *found) {
    heap_head *cell = value_at(word);
    const long long *at = (const long long *)(uintptr_t)word;
    if (!cell) return;
    if (cell->kind == KIND_TEXT) {
        const char *name = (const char *)at;
        long long place = orion_table_find(places, name);
        if (place >= 0 && orion_table_find(found, name) < 0) orion_table_set(found, name, table_entries((const long long *)places)[place * 2 + 1]);
    } else if (cell->kind == KIND_LIST && list_shape(at) == SHAPE_WORD) {
        for (long long i = 0; i < at[1]; i++) names_within(at[2 + i], places, found);
    } else if (cell->kind == KIND_TABLE) {
        for (long long i = 0; i < table_end(at); i++)
            if (table_holds(at, i * 2 + 1)) names_within(table_entries(at)[i * 2 + 1], places, found);
    }
}
void *table_names_within(void *node, void *places) {
    void *found = orion_table_new(4);
    names_within((long long)(uintptr_t)node, places, found);
    return found;
}

/* The tables anywhere in `word` where the text `name` is `kind`: how many, and with `into` each is put there. */
static long long nodes_within(long long word, const char *name, const char *kind, long long *into, long long n) {
    heap_head *cell = value_at(word);
    const long long *at = (const long long *)(uintptr_t)word;
    if (!cell) return n;
    if (cell->kind == KIND_LIST && list_shape(at) == SHAPE_WORD) {
        for (long long i = 0; i < at[1]; i++) n = nodes_within(at[2 + i], name, kind, into, n);
    } else if (cell->kind == KIND_TABLE) {
        long long named = orion_table_find((void *)(uintptr_t)at, name);
        if (named >= 0 && same_text((const char *)(uintptr_t)table_entries(at)[named * 2 + 1], kind)) {
            if (into) {
                into[n + 2] = word;
                orion_keep(into, word);
            }
            n++;
        }
        for (long long i = 0; i < table_end(at); i++)
            if (table_holds(at, i * 2 + 1)) n = nodes_within(table_entries(at)[i * 2 + 1], name, kind, into, n);
    }
    return n;
}
void *table_nodes_within(void *node, const char *name, const char *kind) {
    long long *found = (long long *)orion_list_make(nodes_within((long long)(uintptr_t)node, name, kind, NULL, 0));
    nodes_within((long long)(uintptr_t)node, name, kind, found, 0);
    return found;
}

/* What the emitter calls. */
long long orion_slot_store(const char *key, long long word, long long kind) {
    int held = orion_hold_sure(word) != 0;
#if !defined(__wasm__)
    if (drafts_open && draft_now) {
        long long was = draft_write(draft_now, key, word, kind, held);
        if (was) orion_drop(was);
        return 0;
    }
#endif
    slots_enter();
    long long was = slot_write(key, word, kind, held);
    slots_leave();
    if (was) orion_drop(was);
    return 0;
}

static slot_seen slot_read(const char *key) {
#if !defined(__wasm__)
    if (drafts_open && draft_now) return draft_find(draft_now, key);
#endif
    slots_enter();
    slot_seen seen = slot_find(key);
    slots_leave();
    return seen;
}

long long orion_slot_holds(const char *key) { return slot_read(key).at >= 0; }

/* The number that `name` has as one who writes slots, from 1 and on in the order they are first asked for. Which it
 * gets says nothing, so many turns may ask at once and none of them is done over again for it. */
long long slots_maker(const char *name) {
    static char **names = NULL; /* by number */
    static int *places = NULL;  /* by hash: the number, or 0 */
    static long long count = 0, room = 0;
    slots_enter();
    if (count * 2 >= room) {
        long long was = room;
        room = was ? was * 2 : 1024;
        names = (char **)realloc(names, (size_t)(room / 2 + 2) * sizeof *names);
        free(places);
        places = (int *)calloc((size_t)room, sizeof *places);
        if (!names || !places) heap_out_of_memory();
        for (long long n = 1; n <= count; n++) {
            unsigned long long at = (unsigned long long)orion_text_hash(names[n]);
            while (places[at & (unsigned long long)(room - 1)]) at++;
            places[at & (unsigned long long)(room - 1)] = (int)n;
        }
    }
    unsigned long long at = (unsigned long long)orion_text_hash(name);
    int number;
    while ((number = places[at & (unsigned long long)(room - 1)]) && !same_text(names[number], name)) at++;
    if (!number) {
        size_t size = (size_t)((const long long *)name)[-1] + 17; /* with its hash and its length, which stand before it */
        char *kept = (char *)malloc(size);
        if (!kept) heap_out_of_memory();
        memcpy(kept, name - 16, size);
        number = places[at & (unsigned long long)(room - 1)] = (int)++count;
        names[number] = kept + 16;
    }
    slots_leave();
    return number;
}

/* From now on `who` writes. Answers who did. */
long long slots_written_by(long long who) {
#if !defined(__wasm__)
    if (drafts_open && draft_now) {
        long long mine = draft_now->maker;
        draft_now->maker = (int)who;
        return mine;
    }
#endif
    long long was = slot_maker;
    if (!slot_makers) slot_made(orion_slots ? ((long long *)orion_slots)[2] : 0);
    slot_maker = (int)who;
    return was;
}

static void slot_let_go(long long at) {
    if (slot_kinds[at] & SLOT_HELD) orion_drop(*slot_word(at));
    *slot_word(at) = 0;
    slot_kinds[at] = SLOT_GONE;
}

long long slot_forgotten(const char *key) {
#if !defined(__wasm__)
    if (drafts_open && draft_now) return ++draft_now->faults;
#endif
    slot_seen seen = slot_find(key);
    if (seen.at >= 0) slot_let_go(seen.at);
    return seen.at >= 0;
}

/* Every slot that `who` was the first to write and that has `part` in its name; how many. */
long long slots_let_go_of(long long who, const char *part) {
    long long gone = 0;
    for (int i = 0; who > 0 && who < slot_lists_cap && i < slot_lists[who].n; i++) {
        int at = slot_lists[who].at[i];
        if (slot_makers[at] != who || slot_kinds[at] == SLOT_GONE || !strstr(slot_key(at), part)) continue;
        slot_let_go(at);
        gone++;
    }
    return gone;
}

/* Their names, each on a line. */
const char *slots_first_by(long long who) {
    long long size = 0;
    for (int turn = 0;; turn++) {
        char *out = turn ? orion_text_alloc(size) : NULL;
        long long to = 0;
        for (int i = 0; who > 0 && who < slot_lists_cap && i < slot_lists[who].n; i++) {
            int at = slot_lists[who].at[i];
            if (slot_makers[at] != who || slot_kinds[at] == SLOT_GONE) continue;
            size_t length = strlen(slot_key(at));
            if (out) { memcpy(out + to, slot_key(at), length); out[to + (long long)length] = '\n'; }
            to += (long long)length + 1;
        }
        size = to;
        if (out) return out;
    }
}

long long orion_trail_note_trap(void);

static void slot_wrong_kind(const char *key, long long kind, const char *wanted) {
    trap_enter();
    static const char *const held[] = {
        "a whole number", "a number with decimals", "text, a list or a table"};
    fflush(stdout);
    STOP_SAY(stderr, "orion: slot \"%s\" holds %s and is read as %s%s\n",
            key, held[kind], wanted, kind == SLOT_REAL ? "; say what to expect, `slot_get(key, 0.0)`" : "");
    orion_trail_note_trap();
    exit(70);
}

long long orion_slot_whole(const char *key) {
    slot_seen seen = slot_read(key);
    if (seen.kind != SLOT_WHOLE) slot_wrong_kind(key, seen.kind, "a whole number");
    return seen.word;
}

double orion_slot_real(const char *key) {
    slot_seen seen = slot_read(key);
    if (seen.kind == SLOT_POINTER) slot_wrong_kind(key, seen.kind, "a number");
    if (seen.kind == SLOT_WHOLE) return (double)seen.word;
    double real;
    memcpy(&real, &seen.word, sizeof real);
    return real;
}

static const char *slot_pointer(const char *key, slot_seen seen) {
    if (seen.at < 0) return orion_text_empty();
    if (seen.kind != SLOT_POINTER) slot_wrong_kind(key, seen.kind, "text, a list or a table");
    return (const char *)(uintptr_t)seen.word;
}

/* A text that is written in the program lies outside the heap, which knows nothing of it: its hash is there from
 * the start, and no list or table has one that fits. */
static int is_written_text(long long word) {
    if (!word || word & 7) return 0;
    const char *text = (const char *)(uintptr_t)word;
    long long size = ((const long long *)text)[-1];
    if (size < 0 || size >= 1LL << 31 || memchr(text, 0, (size_t)size + 1) != text + size) return 0;
    return ((const long long *)text)[-2] == text_hash_of(text, size);
}

/* Held once for the caller, before another thread can empty the slot. */
const char *orion_slot_take(const char *key) {
#if !defined(__wasm__)
    if (drafts_open && draft_now) {
        slot_seen seen = draft_find(draft_now, key);
        orion_hold(seen.word);
        return slot_pointer(key, seen);
    }
#endif
    slots_enter();
    slot_seen seen = slot_find(key);
    orion_hold(seen.word);
    slots_leave();
    return slot_pointer(key, seen);
}

/* The same where the program says what it wants, `want`, one of TOLD_*: a text is no list. */
const char *orion_slot_take_told(const char *key, long long want) {
    const char *value = orion_slot_take(key);
    long long word = (long long)(uintptr_t)value;
    if (!want || value == orion_text_empty()) return value;
    const heap_head *cell = value_at(word);
    int told = cell ? told_of(cell) : want != TOLD_TEXT && is_written_text(word) ? TOLD_TEXT : TOLD_ANY;
    if (want >= TOLD_WHOLES) want = TOLD_LIST;
    if (told == TOLD_ANY || told == want) return value;
    trap_enter();
    fflush(stdout);
    STOP_SAY(stderr, "orion: slot \"%s\" holds %s and is read as %s\n", key, told_said(told), told_said((int)want));
    orion_trail_note_trap();
    exit(70);
}

#if !defined(__wasm__)
/* Change stamp for a file: mixes mtime and size, 0 when missing.
 * Lets hot-reload polls skip reading unchanged files entirely. */
long long orion_file_stamp(const char *path) {
#if defined(_WIN32)
    struct _stat64 st;
    if (_stat64(path, &st) != 0) return 0;
    return (long long)st.st_mtime * 131 + (long long)st.st_size;
#else
    struct stat st;
    if (stat(path, &st) != 0) return 0;
    return (long long)st.st_mtime * 131 + (long long)st.st_size;
#endif
}
#endif
/* Process commit charge (what Task Manager calls private bytes) - the
 * number the engine's own report anchors on. K32GetProcessMemoryInfo
 * lives in kernel32 on Win7+, declared by hand to skip psapi. */
#if defined(_WIN32)
typedef struct {
    unsigned long cb;
    unsigned long PageFaultCount;
    size_t PeakWorkingSetSize;
    size_t WorkingSetSize;
    size_t QuotaPeakPagedPoolUsage;
    size_t QuotaPagedPoolUsage;
    size_t QuotaPeakNonPagedPoolUsage;
    size_t QuotaNonPagedPoolUsage;
    size_t PagefileUsage;
    size_t PeakPagefileUsage;
} orion_pmc;
__declspec(dllimport) void *__stdcall GetCurrentProcess(void);
__declspec(dllimport) int __stdcall K32GetProcessMemoryInfo(void *proc,
                                                            orion_pmc *pmc,
                                                            unsigned long cb);
long long orion_os_private_kb(void) {
    orion_pmc pmc;
    pmc.cb = sizeof(pmc);
    if (!K32GetProcessMemoryInfo(GetCurrentProcess(), &pmc, sizeof(pmc)))
        return 0;
    return (long long)(pmc.PagefileUsage / 1024u);
}
#else
long long orion_os_private_kb(void) { return 0; }
#endif
/* Unbuffered stdout so prints survive crashes and kills. MSVCRT treats
 * _IOLBF as full buffering, so _IONBF is the only honest option; game
 * print volume is low enough that it costs nothing. */
#if defined(_WIN32)
static void orion_crash_filter_install(void);
#endif
#if (defined(__GNUC__) || defined(__clang__)) && !defined(__wasm__)
__attribute__((constructor)) static void orion_stdio_init(void) {
    setvbuf(stdout, NULL, _IONBF, 0);
#if defined(_WIN32)
    orion_crash_filter_install();
#endif
}
#endif

/* Audio null backend: weak stubs COUNT instead of play. Linking
 * wasapi_min.c (orbit native does) overrides them with the real
 * mixer; headless gates link without it and assert the counters -
 * audio is testable because emission and playback are separate. */
#if defined(__GNUC__) || defined(__clang__)
static long long audio_null_plays = 0;
static long long audio_null_sounds = 0;
__attribute__((weak)) long long orion_audio_init(void) { return 1; }
__attribute__((weak)) long long orion_audio_load(const char *path) {
    (void)path;
    return audio_null_sounds++;
}
__attribute__((weak)) long long orion_audio_play(long long id, long long gain,
                                                 long long pan, long long pitch,
                                                 long long bus) {
    (void)id; (void)gain; (void)pan; (void)pitch; (void)bus;
    return audio_null_plays++;
}
__attribute__((weak)) long long orion_audio_loop(long long id, long long gain,
                                                 long long pan, long long pitch,
                                                 long long bus,
                                                 long long fade_ms) {
    (void)id; (void)gain; (void)pan; (void)pitch; (void)bus; (void)fade_ms;
    return audio_null_plays++;
}
__attribute__((weak)) long long orion_audio_voice_gain(long long handle,
                                                       long long gain,
                                                       long long fade_ms) {
    (void)handle; (void)gain; (void)fade_ms;
    return 1;
}
__attribute__((weak)) long long orion_audio_stop_voice(long long handle,
                                                       long long fade_ms) {
    (void)handle; (void)fade_ms;
    return 1;
}
__attribute__((weak)) long long orion_audio_music(long long id, long long gain,
                                                  long long fade_ms) {
    (void)id; (void)gain; (void)fade_ms;
    return audio_null_plays++;
}
__attribute__((weak)) long long orion_audio_layer(long long id, long long gain,
                                                  long long fade_ms) {
    (void)id; (void)gain; (void)fade_ms;
    return audio_null_plays++;
}
__attribute__((weak)) long long orion_audio_stop_music(long long fade_ms) {
    (void)fade_ms;
    return 1;
}
__attribute__((weak)) long long orion_audio_bus_gain(long long bus,
                                                     long long gain,
                                                     long long fade_ms) {
    (void)bus; (void)gain; (void)fade_ms;
    return 1;
}
__attribute__((weak)) long long orion_audio_playing(void) { return 0; }
__attribute__((weak)) long long orion_audio_debug_plays(void) {
    return audio_null_plays;
}
__attribute__((weak)) void orion_audio_shutdown(void) {}

/* Without `--times` nobody asks what a picture's time goes to: see times.c. */
__attribute__((weak)) long long orion_times_on(void) { return 0; }
__attribute__((weak)) void orion_time_in(const char *name) { (void)name; }
__attribute__((weak)) void orion_time_out(void) {}
__attribute__((weak)) void orion_time_pass(const char *name, double ms) { (void)name; (void)ms; }
__attribute__((weak)) void orion_time_card(double ms) { (void)ms; }

/* Only a program that is worked on makes films of pictures: see film.c. */
char *orion_text_alloc(long long len);
__attribute__((weak)) long long film_can(void) { return 0; }
__attribute__((weak)) long long film_begin(long long width, long long height, long long rate) { (void)width; (void)height; (void)rate; return 0; }
__attribute__((weak)) long long film_picture(const void *pixels, long long wide) { (void)pixels; (void)wide; return 0; }
__attribute__((weak)) long long film_sound(const void *samples) { (void)samples; return 0; }
__attribute__((weak)) const char *film_end(void) { return orion_text_alloc(0); }

/* Without `--nsight` no tool is told what the graphics card is given: see names.c. */
__attribute__((weak)) long long orion_names_on(void) { return 0; }

/* Mic null backend: a device that is always there and always silent.
 * open() succeeds so the whole listen path RUNS on a build machine with
 * no sound card; level() is 0 forever, so anything gated on "someone is
 * talking" simply never fires instead of hanging. take_wav writes
 * nothing and says so - callers already handle an empty take. */
static long long mic_null_rate = 0;
__attribute__((weak)) long long orion_mic_open(long long rate) {
    mic_null_rate = rate;
    return 1;
}
__attribute__((weak)) long long orion_mic_level(void) { return 0; }
__attribute__((weak)) long long orion_mic_buffered(void) { return 0; }
__attribute__((weak)) long long orion_mic_rate(void) { return mic_null_rate; }
__attribute__((weak)) long long orion_mic_take_wav(const char *path) {
    (void)path;
    return 0;
}
__attribute__((weak)) void orion_mic_close(void) { mic_null_rate = 0; }
#endif

/* Embedded assets: a build step generates a strong scripts_embed.c
 * (tools/embed_assets.ps1) that overrides these weak defaults; the
 * plain build misses every lookup and games read from disk instead.
 * Callers must gate orion_embedded_text behind orion_embedded_has. */
#if defined(__GNUC__) || defined(__clang__)
__attribute__((weak)) long long orion_embedded_has(const char *path) {
    (void)path;
    return 0;
}
__attribute__((weak)) const char *orion_embedded_text(const char *path) {
    (void)path;
    return otx_empty.z;
}
/* Newline-joined paths of every embedded asset - lets ship builds
 * enumerate "directories" they no longer have. */
__attribute__((weak)) const char *orion_embedded_list(void) {
    return otx_empty.z;
}
/* Binary assets (WAVs contain NULs, so _text loses the length):
 * returns the byte pointer and writes the true size. */
__attribute__((weak)) const char *orion_embedded_data(const char *path,
                                                      long long *size) {
    (void)path;
    if (size) *size = 0;
    return otx_empty.z;
}
#endif

/* Float-literal support for the compiler: parse a decimal literal with
 * strtod and return its IEEE-754 bit pattern as a 16-digit hex string
 * ("0x3FE0000000000000"). String-in/string-out so the COMPILER's own
 * source needs no double type - the previous-generation compiler can
 * always build the next one (no bootstrap chicken-egg). */
const char *orion_f64_literal_hex(const char *s) {
    union { double d; unsigned long long i; } u;
    u.d = strtod(s, NULL);
    char *buf = orion_text_alloc(18);
    snprintf(buf, 19, "0x%016llX", u.i);
    return buf;
}

/* A decimal number and nothing else but spaces around it. strtod alone would
 * also take "inf", "nan" and hex. 0 when it is not one, 2 when no whole
 * number holds it, else 1. */
static int text_number(const char *s, double *real, long long *whole) {
    const char *p = s;
    while (*p == ' ' || (*p >= '\t' && *p <= '\r')) p++;
    const char *start = p;
    int digits = 0, fraction = 0, wide = 0, neg = *p == '-', decimals = 0, power = 0;
    long long all = 0;   /* every digit, as if there were no point: kept while there are 15 or fewer */
    long long v = 0;   /* counted downwards: the smallest number has no positive twin */
    if (*p == '-' || *p == '+') p++;
    for (; *p >= '0' && *p <= '9'; p++, digits++) {
        int d = *p - '0';
        if (v < (INT64_MIN + d) / 10) wide = 1;
        else v = v * 10 - d;
        if (digits < 15) all = all * 10 + d;
    }
    if (!neg && v == INT64_MIN) wide = 1;
    else if (!neg) v = -v;
    if (*p == '.') for (p++, fraction = 1; *p >= '0' && *p <= '9'; p++, digits++, decimals++) if (digits < 15) all = all * 10 + (*p - '0');
    if (!digits) return 0;
    if (*p == 'e' || *p == 'E') {
        p++; fraction = power = 1;
        if (*p == '-' || *p == '+') p++;
        if (*p < '0' || *p > '9') return 0;
        while (*p >= '0' && *p <= '9') p++;
    }
    while (*p == ' ' || (*p >= '\t' && *p <= '\r')) p++;
    if (*p) return 0;
    /* Both numbers are kept exactly, so the one division rounds as strtod does. A page has to ask its host for that one. */
    static const double tens[] = { 1, 1e1, 1e2, 1e3, 1e4, 1e5, 1e6, 1e7, 1e8, 1e9, 1e10, 1e11, 1e12, 1e13, 1e14, 1e15 };
    if (digits <= 15 && !power) *real = neg ? -((double)all / tens[decimals]) : (double)all / tens[decimals];
    else *real = strtod(start, NULL);
    *whole = v;
    if (!fraction) return wide ? 2 : 1;
    if (*real >= -9223372036854775808.0 && *real < 9223372036854775808.0) {
        *whole = (long long)*real;
        return 1;
    }
    return 2;   /* a real, but no whole number holds it */
}

/* A whole number written with more digits than a number with fractions keeps, noughts at its end aside: "9007199254740993" would become another
 * one, ..992, and nobody would be told. Written with a point or an `e` it is meant to be near enough. */
static int loses_digits(const char *s, double real, long long whole, int got) {
    size_t n = strlen(s);
    if (n < 16 || strpbrk(s, ".eE")) return 0;
    const char *first = s + strcspn(s, "123456789"), *last = s + n;
    while (last > first && (last[-1] < '1' || last[-1] > '9')) last--;
    if (last - first < 16) return 0;   /* 1000000000000000000000 is meant to be large, and no more than that */
    if (got == 1) return real >= 9223372036854775808.0 || (long long)real != whole;
    char said[400];
    snprintf(said, sizeof said, "%.0f", real);
    while (*s == ' ' || (*s >= '\t' && *s <= '\r') || *s == '+' || *s == '-' || *s == '0') s++;
    size_t digits = strspn(s, "0123456789");
    const char *read = said + (*said == '-');
    return strlen(read) != digits || memcmp(read, s, digits) != 0;
}

/* Is `text as number` safe to write? */
long long text_is_number(const char *s) {
    double real; long long whole;
    int got = text_number(s, &real, &whole);
    return got && !loses_digits(s, real, whole, got);
}

static void not_a_number(const char *s, const char *what, const char *where) {
    trap_enter();
    STOP_SAY(stdout, "orion: \"%s\" is not %s%s%s%s\n", s, what, *where ? " at " : "", where,
             strcmp(what, "a number") ? "" : "\n  ask `is_number(..)` first, when the text may be something else");
    orion_trail_note_trap();
    exit(70);
}

/* An orb stops the program and says why. */
long long stop_with(const char *why) {
    trap_enter();
    STOP_SAY(stdout, "orion: %s\n", why);
    orion_trail_note_trap();
    exit(70);
}

/* to_whole / to_real on a text. The compiler routes the text-typed argument
 * here; numeric arguments never reach these. */
long long orion_text_to_int_at(const char *s, const char *where) {
    double real; long long whole;
    int got = text_number(s, &real, &whole);
    if (!got) not_a_number(s, "a number", where);
    if (got == 2) not_a_number(s, "a number that fits", where);
    return whole;
}
double orion_text_to_f64_at(const char *s, const char *where) {
    double real; long long whole;
    int got = text_number(s, &real, &whole);
    if (!got) not_a_number(s, "a number", where);
    if (loses_digits(s, real, whole, got)) {
        trap_enter();
        STOP_SAY(stdout, "orion: \"%s\" has more digits than a `number` read from a text keeps%s%s\n  %s\n", s, *where ? " at " : "", where,
                 got == 1 ? "write `as i64` for a whole number, or keep it as a text when it is a name for something" : "keep it as a text");
        orion_trail_note_trap();
        exit(70);
    }
    return real;
}
/* What a compiler from before the place was told calls. */
long long orion_text_to_int(const char *s) { return orion_text_to_int_at(s, ""); }
double orion_text_to_f64(const char *s) { return orion_text_to_f64_at(s, ""); }

/* Timing primitives - backbone of the async runtime. Windows-only for now;
 * port to POSIX (clock_gettime + nanosleep) is a few extra ifdefs. */
/* Word i of a list's DATA. A list is [cap, len, data…], so the data starts at
 * word 2; a closure is a list too ([fn_ptr, flag, captures…]), which is why
 * the parallel driver and the closure caller both want this one
 * read. Reading it here rather than calling the compiler-emitted
 * `orion_list_at` keeps orion_rt.c linkable ON ITS OWN, which a pure-C
 * harness depends on.
 *
 * It lives ABOVE the _WIN32 block on purpose. There used to be three identical
 * copies of it, and the one the parallel system driver called was the copy
 * inside `#ifdef _WIN32` - so on Linux and Mac that call had no declaration
 * and no definition, and the runtime did not compile at all. Nothing caught
 * it, because the only machine that ever built it was Windows. */
static long long orion_rt_slot(void *p, long long i) {
    return ((long long *)p)[2 + i];
}

/* ---- which lines have run ----------------------------------------------
 * With ORION_COVERS=<file> set, the compiler puts covers_ran("file:line:col")
 * at every place, and the program adds each place that is not there yet to
 * <file>. Many programs do so at a time and one after another, so what is
 * there already is known by a mark in <file>.marks, at the place's hash: a
 * sparse file, one byte a mark. The byte says a little more of the hash, so
 * that two places are not taken for one. A place in a shader ends in `~`, told
 * by the compiler that wrote it. tools/covers.or reads <file>. */
#define ORION_MARKS (1u << 26)
#define ORION_RAN_N (1u << 17)
long long covers_wanted(void) {
    const char *p = getenv("ORION_COVERS");
    return p && p[0];
}
/* A page tells only who puts tools/covers_page.js before it, as covers.sh does. */
long long covers_pages(void) { return covers_wanted() && getenv("ORION_COVERS_PAGES") != NULL; }
#if defined __wasm__ && defined PAGE_BASE /* tools/learn.sh: a program that is laid beside this one is not measured */
static void covers_tell(const char *place) { (void)place; }
#elif defined __wasm__
__attribute__((import_module("env"), import_name("host_covers"))) void covers_tell(const char *place);
#else
static void covers_tell(const char *place) {
    static FILE *marks = NULL, *said = NULL;
    static volatile int state = 0; /* 0 not opened, 1 open, 2 nobody asks */
    static volatile int held = 0;
    if (state == 2) return;
    while (__sync_lock_test_and_set(&held, 1)) {}
    if (state == 0) {
        const char *path = getenv("ORION_COVERS");
        char name[1024];
        state = 2;
        if (path && path[0] && snprintf(name, sizeof name, "%s.marks", path) < (int)sizeof name) {
            FILE *made = fopen(name, "ab");
            if (made) fclose(made);
            marks = fopen(name, "r+b");
            said = fopen(path, "ab");
            if (marks && said) { state = 1; setvbuf(marks, NULL, _IONBF, 0); setvbuf(said, NULL, _IOLBF, 4096); }
        }
    }
    if (state == 1) {
        unsigned long long h = 14695981039346656037ull;
        for (const char *c = place; *c; c++) h = (h ^ (unsigned char)*c) * 1099511628211ull;
        int mark = (int)(h >> 56) | 1;
        long where = (long)((h >> 8) % ORION_MARKS);
        int was = fseek(marks, where, SEEK_SET) ? EOF : fgetc(marks);
        if (was != mark) {
            fseek(marks, where, SEEK_SET);
            fputc(mark, marks);
            fprintf(said, "%s\n", place);
            fflush(said);
        }
    }
    __sync_lock_release(&held);
}
#endif
static const char *volatile orion_ran_here[ORION_RAN_N]; /* asked by address: the text is a constant */
long long covers_ran(const char *place) {
    size_t at = (((size_t)place) * 0x9E3779B97F4A7C15ull) >> 47;
    for (size_t i = 0; i < 64; i++) {
        const char *there = orion_ran_here[(at + i) % ORION_RAN_N];
        if (there == place) return 0;
        if (!there) break;
    }
    covers_tell(place);
    for (size_t i = 0; i < 64; i++) {
        const char *volatile *free_one = &orion_ran_here[(at + i) % ORION_RAN_N];
        if (__sync_bool_compare_and_swap(free_one, NULL, place)) break;
    }
    return 0;
}
#ifndef __wasm__
/* The compiler wrote this place into a shader. A card cannot tell whether it came there. */
long long covers_drawn(const char *place) {
    char told[1024];
    if (snprintf(told, sizeof told, "%s~", place) < (int)sizeof told) covers_tell(told);
    return 0;
}
#endif

/* `require` and `ensure` stop the program and say their place. */
long long orion_trail_note_trap(void);

static void orion_contract_fail(const char *kind, const char *where) {
    trap_enter();
    fflush(stdout);
    STOP_SAY(stderr, "orion: %s failed at %s\n", kind, where);
    orion_trail_note_trap();
    fflush(stderr);
    exit(70);
}
long long orion_require_at(long long c, const char *where) {
    if (!c) orion_contract_fail("require", where);
    return c;
}
/* `require y is 7` says what y was. */
static void orion_require_fell(const char *where, const char *left, const char *right) {
    trap_enter();
    fflush(stdout);
    STOP_SAY(stderr, "orion: require failed at %s\n  left:  %s\n  right: %s\n", where, left, right);
    orion_trail_note_trap();
    fflush(stderr);
    exit(70);
}
long long orion_require_whole(long long c, const char *where, long long left, long long right) {
    char a[32], b[32];
    if (c) return c;
    snprintf(a, sizeof a, "%lld", left);
    snprintf(b, sizeof b, "%lld", right);
    orion_require_fell(where, a, b);
    return c;
}
long long orion_require_shown(long long c, const char *where, const char *left, const char *right) {
    if (!c) orion_require_fell(where, left, right);
    return c;
}
long long orion_require_text(long long c, const char *where, const char *left, const char *right) {
    if (c) return c;
    /* In quotes, so that a space at the end is seen. */
    size_t a = strlen(left) + 3, b = strlen(right) + 3;
    char *said = malloc(a + b);
    if (!said) orion_require_fell(where, left, right);
    snprintf(said, a, "\"%s\"", left);
    snprintf(said + a, b, "\"%s\"", right);
    orion_require_fell(where, said, said + a);
    return c;
}
long long orion_require_real(long long c, const char *where, double left, double right) {
    char a[40], b[40];
    if (c) return c;
    orion_f64_text_into(a, left);
    orion_f64_text_into(b, right);
    orion_require_fell(where, a, b);
    return c;
}
/* `type Month = 1 to 12` was given 13. */
static int config_refused(const char *asked, const char *given);
static void orion_require_is_fell(const char *where, const char *asked, const char *given) {
    if (config_refused(asked, given)) return;
    trap_enter();
    fflush(stdout);
    STOP_SAY(stderr, "orion: %s is no %s, at %s\n", given, asked, where);
    orion_trail_note_trap();
    fflush(stderr);
    exit(70);
}
long long orion_require_is(long long c, const char *where, const char *asked) {
    if (!c) orion_require_is_fell(where, asked, "this");
    return c;
}
long long orion_require_is_whole(long long c, const char *where, const char *asked, long long given) {
    char a[32];
    if (c) return c;
    snprintf(a, sizeof a, "%lld", given);
    orion_require_is_fell(where, asked, a);
    return c;
}
long long orion_require_is_real(long long c, const char *where, const char *asked, double given) {
    char a[40];
    if (c) return c;
    orion_f64_text_into(a, given);
    orion_require_is_fell(where, asked, a);
    return c;
}
long long orion_require_is_text(long long c, const char *where, const char *asked, const char *given) {
    if (c) return c;
    size_t n = strlen(given) + 3;
    char *said = malloc(n);
    if (said) snprintf(said, n, "\"%s\"", given);
    orion_require_is_fell(where, asked, said ? said : given);
    return c;
}
long long orion_ensure_at(long long c, const char *where) {
    if (!c) orion_contract_fail("ensure", where);
    return c;
}

/* "" for a file that cannot be read, 0 for one that cannot be written. */
static FILE *file_to_read(const char *path);
/* weak: the seed's compiler defines these two by itself. */
__attribute__((weak)) const char *orion_file_read(const char *path) {
    FILE *fp = file_to_read(path);
    if (!fp) return orion_text_empty();
    /* A folder opens on Linux and says it is as long as a number can be. */
    char first;
    if (fread(&first, 1, 1, fp) == 0) { fclose(fp); return orion_text_empty(); }
    fseek(fp, 0, SEEK_END);
    long long size = ftell(fp);
    fseek(fp, 0, SEEK_SET);
    char *buf = orion_text_alloc(size);
    size_t got = fread(buf, 1, (size_t)size, fp);
    fclose(fp);
    buf[got] = 0;
    if ((long long)got != size) ((long long *)buf)[-1] = (long long)got;
    return buf;
}
/* Why `orion_file_read` gives "": "" itself when the file is there and has nothing in it. */
const char *file_why(const char *path) {
    const char *why = "there is no file `%s`";
    FILE *fp = file_to_read(path);
#if !defined(__wasm__)
    struct stat is;
    if (stat(path, &is) == 0) why = (is.st_mode & S_IFMT) == S_IFDIR ? "`%s` is a folder, and not a file" : fp ? NULL : "`%s` is there, and may not be read";
    else if (fp) why = NULL;
#else
    if (fp) why = NULL;
#endif
    if (fp) fclose(fp);
    if (!why) return orion_text_empty();
    size_t most = strlen(why) + (size_t)orion_tlen_c(path) + 1;
    char *said = orion_text_alloc((long long)most);
    int got = snprintf(said, most, why, path);
    ((long long *)said)[-1] = got < 0 ? 0 : got;
    return said;
}
/* `host_lines_from` for file after file, all read to the same place. */
const char *host_lines_of(const char *path, const char *heads) {
    static char *held;
    static size_t room;
    FILE *fp = file_to_read(path);
    if (!fp) return orion_text_empty();
    size_t got = 0;
    for (;;) {
        if (room - got < 4096) {
            char *wider = (char *)realloc(held, room = room ? room * 2 : 1 << 20);
            if (!wider) { free(held); held = NULL; room = 0; fclose(fp); return orion_text_empty(); }
            held = wider;
        }
        size_t more = fread(held + got, 1, room - got, fp);
        if (!more) break;
        got += more;
    }
    fclose(fp);
    return lines_from(held, (long long)got, heads);
}

/* 1 only when every byte reached the disk. fwrite's count and fclose's
 * result were both discarded, so a full disk or a failed flush answered
 * "written" - and a caller that stores content under the hash of what it
 * MEANT to write then has a truncated file under a valid name. */
static int file_put(FILE *fp, const char *content) {
    size_t want = (size_t)orion_tlen_c(content);
    size_t put = fwrite(content, 1, want, fp);
    int closed = fclose(fp);
    return put == want && closed == 0;
}
#if !defined(__wasm__)
/* A file that is there is not emptied first: the new one is written beside it, as `<path>.part`, and takes its place when it is whole. So a
 * program that is stopped in the middle, or a disk that is full, leaves the one there was. 1 written, 0 not, -1 it must be written where
 * it lies: it is new, or no plain file of ours, or has another name too, or somebody else writes it or holds it open. */
#if defined(_WIN32)
__declspec(dllimport) int __stdcall ReplaceFileA(const char *path, const char *fresh, const char *old, unsigned long how, void *a, void *b);
#endif
static int file_write_beside(const char *path, const char *content) {
    struct stat was, left;
    char part[4096];
    if (stat(path, &was) != 0 || (was.st_mode & S_IFMT) != S_IFREG || was.st_size == 0) return -1;
    if (snprintf(part, sizeof part, "%s.part", path) >= (int)sizeof part) return -1;
    /* What somebody left who was stopped. */
    if (stat(part, &left) == 0 && time(NULL) - left.st_mtime > 10) remove(part);
#if defined(_WIN32)
    int file = _open(part, _O_CREAT | _O_EXCL | _O_WRONLY | _O_BINARY, _S_IREAD | _S_IWRITE);
    FILE *fp = file < 0 ? NULL : _fdopen(file, "wb");
#else
    if (lstat(path, &left) != 0 || S_ISLNK(left.st_mode) || was.st_nlink != 1 || was.st_uid != geteuid() || access(path, W_OK) != 0) return -1;
    int file = open(part, O_CREAT | O_EXCL | O_WRONLY, was.st_mode & 07777);
    if (file >= 0) (void)!fchmod(file, was.st_mode & 07777);
    FILE *fp = file < 0 ? NULL : fdopen(file, "wb");
#endif
    if (!fp) return -1;
    if (!file_put(fp, content)) { remove(part); return 0; }
#if defined(_WIN32)
    if (ReplaceFileA(path, part, NULL, 2 /* what cannot be taken over is let be */, NULL, NULL)) return 1;
#else
    if (rename(part, path) == 0) return 1;
#endif
    remove(part);
    return -1;
}
#endif
/* A program one works in sets this. What it writes is then asked onto the disk at once, by a thread, and not when the system finds the time
 * half a minute later: until then a file is all zeros if the current goes. */
int orion_write_lasts;
#if !defined(__wasm__)
static void file_onto_disk(const char *path);
#endif
__attribute__((weak)) long long orion_file_write(const char *path, const char *content) {
#if !defined(__wasm__)
    int beside = file_write_beside(path, content);
    if (beside == 1 && orion_write_lasts) file_onto_disk(path);
    if (beside >= 0) return beside;
#endif
    FILE *fp = fopen(path, "wb");
    if (!fp || !file_put(fp, content)) return 0;
#if !defined(__wasm__)
    if (orion_write_lasts) file_onto_disk(path);
#endif
    return 1;
}

/* Where every stop goes by: `orbit debug` and F5 in an editor break here. */
#ifndef __wasm__
static void way_note(void *context);
#endif
__attribute__((noinline)) long long orion_trail_note_trap(void) {
    trap_enter();
    fflush(stdout);
    fflush(stderr);
#ifndef __wasm__
    way_note(NULL);
#endif
    has_failed();
    return 0;
}

#if !defined(__wasm__)
#ifdef _WIN32
/* winsock2 must precede windows.h (the classic ordering fix) - the tcp_*
 * functions at the end of this file are the `net` orb's floor. FD_SETSIZE
 * must precede winsock2.h too: the default 64 is smaller than the task table,
 * and the scheduler selects over every socket a task is parked on. */
#define FD_SETSIZE 1024
#include <winsock2.h>
#include <ws2tcpip.h>
#pragma comment(lib, "ws2_32.lib")
#include <windows.h>
#endif
/* For who has to know that the program stops where no exit() is: shipped.c. */
void (*orion_stopping)(void) = NULL;
static int self_exe(char *path, size_t room);
#include "orion_way.c"
#include "orion_stack.c"
#endif

/* What stops a program that asks for what cannot be had. `where` is the place
 * in the source, or NULL where the runtime itself asked. */
static void orion_stop_at(const char *where) {
    if (where) STOP_SAY(stdout, " at %s", where);
    STOP_SAY(stdout, "\n");
    orion_trail_note_trap();
    exit(70);
}
void orion_no_key_at(const char *key, const char *where) {
    trap_enter();
    STOP_SAY(stdout, "orion: no key \"%s\" in the table", key);
    orion_stop_at(where);
}
void orion_no_key_ik_at(long long key, const char *where) {
    trap_enter();
    STOP_SAY(stdout, "orion: no key %lld in the table", key);
    orion_stop_at(where);
}
/* `get(t, key)` of a table that does not say what it holds, read as `want`, one of TOLD_*. */
long long orion_table_read(void *map, const char *key, const char *where, long long want) {
    long long at = orion_table_find(map, key);
    if (at < 0) orion_no_key_at(key, where);
    int told = table_bytes((const long long *)map)[at] >> 2;
    if (told != want && table_told_other((const long long *)map, at, (int)want, &told)) {
        trap_enter();
        STOP_SAY(stdout, "orion: \"%s\" in the table is %s and is read as %s", key, told_said(told), told_said((int)want));
        orion_stop_at(where);
    }
    return table_entries((const long long *)map)[at * 2 + 1];
}
/* The same of `get_or`, with what it is when there is none. A whole number is one with a fraction too. */
static long long table_read_or(const long long *table, long long at, long long other, long long want, int *told) {
    if (at < 0) return other;
    long long word = table_entries(table)[at * 2 + 1];
    *told = table_bytes(table)[at] >> 2;
    if (*told == want) return word;
    if (*told == TOLD_WHOLE && want == TOLD_REAL) {
        double real = (double)word;
        memcpy(&word, &real, 8);
        *told = TOLD_REAL;
    } else if (!table_told_other(table, at, (int)want, told)) *told = (int)want;
    return word;
}
long long orion_table_read_or(void *map, const char *key, long long other, const char *where, long long want) {
    int told = (int)want;
    long long word = table_read_or((const long long *)map, orion_table_find(map, key), other, want, &told);
    if (told != want) {
        trap_enter();
        STOP_SAY(stdout, "orion: \"%s\" in the table is %s and is read as %s", key, told_said(told), told_said((int)want));
        orion_stop_at(where);
    }
    return word;
}
long long orion_table_read_or_number(void *map, long long key, long long other, const char *where, long long want) {
    int told = (int)want;
    long long word = table_read_or((const long long *)map, orion_table_find_number(map, key), other, want, &told);
    if (told != want) {
        trap_enter();
        STOP_SAY(stdout, "orion: %lld in the table is %s and is read as %s", key, told_said(told), told_said((int)want));
        orion_stop_at(where);
    }
    return word;
}
long long orion_table_read_number(void *map, long long key, const char *where, long long want) {
    long long at = orion_table_find_number(map, key);
    if (at < 0) orion_no_key_ik_at(key, where);
    int told = table_bytes((const long long *)map)[at] >> 2;
    if (told != want && table_told_other((const long long *)map, at, (int)want, &told)) {
        trap_enter();
        STOP_SAY(stdout, "orion: %lld in the table is %s and is read as %s", key, told_said(told), told_said((int)want));
        orion_stop_at(where);
    }
    return table_entries((const long long *)map)[at * 2 + 1];
}
void orion_no_item_at(long long idx, long long len, const char *where) {
    trap_enter();
    STOP_SAY(stdout, "orion: list index %lld out of range (len %lld)", idx, len);
    orion_stop_at(where);
}
void orion_no_byte_at(long long idx, long long len, const char *where) {
    trap_enter();
    STOP_SAY(stdout, "orion: byte %lld is outside the text (it has %lld)", idx, len);
    orion_stop_at(where);
}
void orion_by_zero_at(long long rest, const char *where) {
    trap_enter();
    STOP_SAY(stdout, "orion: %s by zero", rest ? "modulo" : "division");
    orion_stop_at(where);
}
void orion_not_whole_at(double x, const char *where) {
    trap_enter();
    STOP_SAY(stdout, "orion: %g does not fit in a whole number", x);
    orion_stop_at(where);
}
void orion_no_whole_at(double x, const char *where) {
    trap_enter();
    STOP_SAY(stdout, "orion: a whole number is needed here, and %g is none", x);
    orion_stop_at(where);
}
void orion_no_room_at(long long a, long long b, long long op, const char *where) {
    trap_enter();
    if (op == '<' || op == '>') STOP_SAY(stdout, "orion: cannot shift by %lld, only by 0 to 63", b);
    else STOP_SAY(stdout, "orion: %lld %c %lld does not fit in a whole number", a, (char)op, b);
    orion_stop_at(where);
}
/* What a program built by an older compiler calls. */
void orion_no_key(const char *key) { orion_no_key_at(key, NULL); }
void orion_no_key_ik(long long key) { orion_no_key_ik_at(key, NULL); }

#if !defined(_WIN32) && !defined(__wasm__)
#include <unistd.h>
#endif

/* breakpoint() - stop here, on purpose. Prints where (the enclosing
 * function), then waits on stdin: Enter continues, q quits with 70. In `orbit debug` the
 * debugger stops here instead. When stdin is not a terminal (a gate, a pipe) it reports and
 * continues, so a forgotten breakpoint never hangs a script. */
long long orion_breakpoint(const char *where) {
    fflush(stdout);
    fprintf(stderr, "[orion] breakpoint in `%s`\n", where);
    fflush(stderr);
#ifdef _WIN32
    int interactive = _isatty(_fileno(stdin));
#else
    int interactive = isatty(0);
#endif
    if (!interactive) {
        fprintf(stderr, "[orion]   (stdin is not a terminal - continuing)\n");
        return 0;
    }
    for (;;) {
        fprintf(stderr, "[orion]   Enter = continue, q = quit: ");
        fflush(stderr);
        int c = fgetc(stdin);
        if (c == 'q') exit(70);
        if (c == '\n' || c == EOF) return 0;
        /* swallow the rest of the line, then ask again */
        while (c != '\n' && c != EOF) c = fgetc(stdin);
    }
}
#ifdef _WIN32
/* Crash forensics: on an unhandled fault, print the exception code
 * and the MODULE-RELATIVE offset (symbolizable against the link map
 * orbit emits next to the exe) before dying. Fail fast, but say
 * where. */

/* The report goes to stderr AND crash.txt - a console window dies
 * with the process, a file survives to be read (by the pilot or by
 * the recovery boot). */
static FILE *crash_tee = NULL;
static void crash_line(const char *fmt, ...) {
    va_list ap;
    va_start(ap, fmt);
    fprintf(stderr, "%s", c_red());
    vfprintf(stderr, fmt, ap);
    fprintf(stderr, "%s\n", c_off());
    va_end(ap);
    if (crash_tee) {
        va_start(ap, fmt);
        vfprintf(crash_tee, fmt, ap);
        fprintf(crash_tee, "\n");
        va_end(ap);
    }
}


/* Crashes symbolize THEMSELVES: the filter loads the link map that
 * orbit always emits next to the exe (<exe>.map) and resolves every
 * module-relative offset to `function +0x..` inline. No debugger,
 * no post-processing, no "look it up" - the crash line IS the
 * diagnosis. Falls back to raw offsets when the map is missing. */
static char *crash_map_buf = NULL;
static void crash_map_load(void) {
    char path[1024];
    DWORD n = GetModuleFileNameA(NULL, path, sizeof path);
    if (n == 0 || n > sizeof(path) - 5) return;
    /* swap .exe -> .map */
    char *dot = strrchr(path, '.');
    if (!dot) return;
    strcpy(dot, ".map");
    FILE *f = fopen(path, "rb");
    if (!f) return;
    fseek(f, 0, SEEK_END);
    long sz = ftell(f);
    fseek(f, 0, SEEK_SET);
    crash_map_buf = (char *)malloc(sz + 1);
    if (crash_map_buf && fread(crash_map_buf, 1, sz, f) == (size_t)sz)
        crash_map_buf[sz] = 0;
    else {
        free(crash_map_buf);
        crash_map_buf = NULL;
    }
    fclose(f);
}
/* Returns 1 when it resolved to a confident named symbol, 0 otherwise.
 * A match more than 8 KB past the nearest .map symbol is almost always the
 * WRONG function (the real one is absent from the map) - a confident-looking
 * bogus name like "RtlUnwind+0x8630" is worse than nothing, so callers can
 * drop those frames and show only the real trace. */
static int crash_sym(unsigned long long off, char *out, size_t cap) {
    snprintf(out, cap, "0x%llx", off);
    if (!crash_map_buf) return 0;
    /* Map lines: " 0001:HHHHHHHH  name ..." - module offset is the
     * section address + 0x1000. Find the greatest base <= off. */
    unsigned long long best = 0;
    char best_name[192] = {0};
    const char *p = crash_map_buf;
    while ((p = strstr(p, " 0001:")) != NULL) {
        unsigned long long a = strtoull(p + 6, NULL, 16) + 0x1000ULL;
        if (a <= off && a >= best) {
            const char *q = p + 6;
            while (*q && *q != ' ') q++;
            while (*q == ' ') q++;
            size_t i = 0;
            while (q[i] && q[i] != ' ' && q[i] != '\r' && q[i] != '\n' &&
                   i < sizeof(best_name) - 1) {
                best_name[i] = q[i];
                i++;
            }
            best_name[i] = 0;
            best = a;
        }
        p += 6;
    }
    if (best_name[0] && (off - best) <= 0x2000ULL) {
        snprintf(out, cap, "%s+0x%llx", best_name, off - best);
        return 1;
    }
    return 0;
}

/* Common Windows exception codes → a plain-language name, so the crash
 * header reads as English instead of a bare hex code. */
static const char *orion_exc_name(unsigned long code) {
    switch (code) {
        case 0xC0000005UL: return "ACCESS VIOLATION (bad pointer)";
        case 0xC00000FDUL: return "STACK OVERFLOW (runaway recursion)";
        case 0xC0000094UL: return "INTEGER DIVIDE BY ZERO";
        case 0xC0000095UL: return "INTEGER OVERFLOW";
        case 0xC000001DUL: return "ILLEGAL INSTRUCTION";
        case 0xC0000090UL: return "FLOAT INVALID OPERATION";
        case 0x80000003UL: return "BREAKPOINT";
        default:           return "exception";
    }
}

/* Games run with a build/ dir beside their exe; drop crash artifacts there
 * so the project root stays clean. Programs with no build/ (the compiler,
 * CLI tools) fall back to the current directory. */
static const char *orion_artifact(const char *name, char *buf, size_t n) {
    DWORD a = GetFileAttributesA("build");
    if (a != INVALID_FILE_ATTRIBUTES && (a & FILE_ATTRIBUTE_DIRECTORY)) {
        snprintf(buf, n, "build\\%s", name);
        return buf;
    }
    return name;
}

static LONG WINAPI orion_crash_filter(EXCEPTION_POINTERS *info) {
    unsigned long long base = (unsigned long long)GetModuleHandleA(NULL);
    unsigned long long at =
        (unsigned long long)info->ExceptionRecord->ExceptionAddress;
    char sym[256];
    char artbuf[512];
    crash_map_load();
    crash_tee = fopen(orion_artifact("crash.txt", artbuf, sizeof artbuf), "w");
    /* Unbuffered: the filter itself may die (nested fault in dbghelp
     * etc.) - every line must hit disk the moment it is written. */
    if (crash_tee)
        setvbuf(crash_tee, NULL, _IONBF, 0);
    crash_sym(at - base, sym, sizeof sym);
    crash_line("[orion] FATAL: %s  (0x%lx)  at %s",
               orion_exc_name(info->ExceptionRecord->ExceptionCode),
               (unsigned long)info->ExceptionRecord->ExceptionCode, sym);
    /* Backtrace: scan the crashed thread's stack for return addresses
     * inside our module, symbolized inline. No dbghelp, always works. */
    if (info->ContextRecord) {
        unsigned long long rip = info->ContextRecord->Rip;
        unsigned long long rsp = info->ContextRecord->Rsp;
        unsigned long long lo = base, hi = base + 0x200000ULL;
        int printed = 0;
        if (rip >= lo && rip < hi) {
            crash_sym(rip - base, sym, sizeof sym);
            crash_line("[orion]   at  %s", sym);
        }
        crash_line("[orion]   call stack (nearest first):");
        /* Scan only committed stack: a shallow crash puts the stack
         * top within 512 words of rsp, and reading past it would
         * nested-fault and kill the filter mid-report. */
        unsigned long long slo = 0, shi = 0;
        GetCurrentThreadStackLimits((PULONG_PTR)&slo, (PULONG_PTR)&shi);
        unsigned long long *sp = (unsigned long long *)rsp;
        for (int i = 0; i < 512 && printed < 12; i++) {
            if (shi && (unsigned long long)(sp + i + 1) > shi)
                break;
            unsigned long long v = sp[i];
            /* Only frames that resolve to a REAL named symbol: a stack scan
             * turns up stale return addresses and misresolved slots, and a
             * page of bogus "RtlUnwind+0x…" lines buries the real trace. */
            if (v >= lo && v < hi && crash_sym(v - base, sym, sizeof sym)) {
                crash_line("[orion]   #%d %s", printed, sym);
                printed++;
            }
        }
        if (printed == 0)
            crash_line("[orion]   (no named frames - see crash.dmp)");
    }
    /* Access violations carry the faulting data address; a 0xdd..dd
     * byte pattern means a read through memory that was given
     * back - a lifetime bug, not a wild pointer. Printed BEFORE the
     * minidump attempt: dbghelp can nested-fault and kill the filter,
     * and the diagnosis must never depend on it. */
    if (info->ExceptionRecord->ExceptionCode == 0xC0000005 &&
        info->ExceptionRecord->NumberParameters >= 2) {
        unsigned long long bad = info->ExceptionRecord->ExceptionInformation[1];
        int poison = ((bad >> 8) & 0xffffffffULL) == 0xddddddddULL ||
                     (bad & 0xffffffff00ULL) == 0xdddddddd00ULL ||
                     ((bad >> 16) & 0xffffffffULL) == 0xddddddddULL;
        const char *why;
        if (poison)
            why = " - 0xDD poison: memory used after it was given back (lifetime bug)";
        else if (bad == 0xffffffffffffffffULL)
            why = " - value is -1: an uninitialized field or a missing map key read as a pointer";
        else if (bad < 0x1000ULL)
            why = " - near-null: an unset struct field or empty/missing value";
        else
            why = "";
        crash_line("[orion]        %s address 0x%llx%s",
                   info->ExceptionRecord->ExceptionInformation[0] ? "writing"
                                                                  : "reading",
                   bad, why);
    }
    fflush(stderr);
    if (crash_tee) {
        fclose(crash_tee);
        crash_tee = NULL;
    }
    /* Self-service minidump: WER is unreliable on dev boxes, so the
     * filter writes crash.dmp next to the exe (dbghelp loaded
     * dynamically - zero link cost for headless builds). Open with
     * `lldb exe -c crash.dmp -o bt`. */
    {
        HMODULE dh = LoadLibraryA("dbghelp.dll");
        if (dh) {
            typedef BOOL(WINAPI *MdwFn)(HANDLE, DWORD, HANDLE, int, void *,
                                        void *, void *);
            MdwFn mdw = (MdwFn)GetProcAddress(dh, "MiniDumpWriteDump");
            if (mdw) {
                char dmpbuf[512];
                HANDLE f = CreateFileA(orion_artifact("crash.dmp", dmpbuf, sizeof dmpbuf),
                                       GENERIC_READ | GENERIC_WRITE, 0, NULL,
                                       CREATE_ALWAYS, FILE_ATTRIBUTE_NORMAL,
                                       NULL);
                if (f != INVALID_HANDLE_VALUE) {
                    struct {
                        DWORD ThreadId;
                        PEXCEPTION_POINTERS ExceptionPointers;
                        BOOL ClientPointers;
                    } mei = {GetCurrentThreadId(), info, FALSE};
                    /* try full memory, fall back to normal */
                    BOOL ok = mdw(GetCurrentProcess(), GetCurrentProcessId(),
                                  f, 2, &mei, NULL, NULL);
                    if (!ok)
                        ok = mdw(GetCurrentProcess(), GetCurrentProcessId(),
                                 f, 0, &mei, NULL, NULL);
                    if (!ok)
                        fprintf(stderr, "[orion]        dump failed: %lu\n",
                                (unsigned long)GetLastError());
                    CloseHandle(f);
                    if (ok)
                    fprintf(stderr,
                            "%s[orion]        crash.dmp written - lldb "
                            "<exe> -c crash.dmp -o bt%s\n",
                            c_red(), c_off());
                }
            }
        }
    }
    snprintf(stop_words, sizeof stop_words, "%s at %s", orion_exc_name(info->ExceptionRecord->ExceptionCode), sym);
    way_note(info->ContextRecord);
    has_failed();
    if (orion_stopping) orion_stopping();
    return EXCEPTION_CONTINUE_SEARCH; /* still crash, still WER */
}

static void orion_crash_filter_install(void) {
    SetUnhandledExceptionFilter(orion_crash_filter);
}

/* Newline-joined file names in `dir` (no paths, no subdirs). Empty
 * text when the directory is missing - callers fall back to the
 * embedded asset list in ship builds. */
/* Non-blocking console line: returns a COMPLETE line once, else "".
 * Polled once per frame by the dev console. Interactive terminals
 * accumulate keystrokes (echoed, backspace handled) via _kbhit;
 * redirected stdin (an agent driving a running game through a pipe)
 * drains available bytes via PeekNamedPipe. Zero alloc when idle. */
#include <conio.h>
const char *orion_console_readline(void) {
    static char buf[512];
    static size_t blen = 0;
    static char out_raw[512 + 16];
    char *out = out_raw + 16;
    if (_isatty(_fileno(stdin))) {
        while (_kbhit()) {
            int c = _getch();
            if (c == '\r' || c == '\n') {
                putchar('\n');
                buf[blen] = 0;
                memcpy(out, buf, blen + 1);
                blen = 0;
                if (out[0] != 0) return orion_text_seal(out);
                continue;
            }
            if (c == 8) {
                if (blen > 0) {
                    blen--;
                    printf("\b \b");
                }
                continue;
            }
            if (c >= 32 && c < 127 && blen < 511) {
                buf[blen++] = (char)c;
                putchar(c);
            }
        }
        return otx_empty.z;
    }
    HANDLE h = GetStdHandle((DWORD)-10); /* STD_INPUT_HANDLE */
    DWORD avail = 0;
    if (!PeekNamedPipe(h, NULL, 0, NULL, &avail, NULL)) return otx_empty.z;
    while (avail > 0 && blen < 511) {
        char c;
        DWORD rd = 0;
        if (!ReadFile(h, &c, 1, &rd, NULL) || rd == 0) break;
        avail--;
        if (c == '\n') {
            buf[blen] = 0;
            memcpy(out, buf, blen + 1);
            blen = 0;
            if (out[0] != 0) return orion_text_seal(out);
            continue;
        }
        if (c != '\r') buf[blen++] = c;
    }
    return otx_empty.z;
}

/* Newline-joined SUBDIRECTORY names in `dir` (no . / .., one level).
 * Feature-grouped script dirs are discovered with this. */
const char *orion_dir_subdirs(const char *dir) {
    char pattern[1024];
    WIN32_FIND_DATAA fd;
    snprintf(pattern, sizeof(pattern), "%s\\*", dir);
    HANDLE h = FindFirstFileA(pattern, &fd);
    if (h == INVALID_HANDLE_VALUE) return otx_empty.z;
    size_t cap = 1024, len = 0;
    char *out = (char *)malloc(cap);
    out[0] = 0;
    do {
        if (!(fd.dwFileAttributes & FILE_ATTRIBUTE_DIRECTORY)) continue;
        if (fd.cFileName[0] == '.') continue;
        size_t n = strlen(fd.cFileName);
        if (len + n + 2 > cap) {
            cap *= 2;
            out = (char *)realloc(out, cap);
        }
        if (len > 0) out[len++] = '\n';
        memcpy(out + len, fd.cFileName, n + 1);
        len += n;
    } while (FindNextFileA(h, &fd));
    FindClose(h);
    /* Evacuate into the scope allocator and free the growth buffer -
     * the raw malloc leaked one listing per call, forever (the soak
     * ledger billed script reloads ~16KB each for these). */
    {
        char *evac = orion_text_alloc((long long)len);
        memcpy(evac, out, len + 1);
        free(out);
        return evac;
    }
}

const char *orion_dir_list(const char *dir) {
    char pattern[1024];
    WIN32_FIND_DATAA fd;
    snprintf(pattern, sizeof(pattern), "%s\\*", dir);
    HANDLE h = FindFirstFileA(pattern, &fd);
    if (h == INVALID_HANDLE_VALUE) return otx_empty.z;
    size_t cap = 4096, len = 0;
    char *out = (char *)malloc(cap);
    out[0] = 0;
    do {
        if (fd.dwFileAttributes & FILE_ATTRIBUTE_DIRECTORY) continue;
        size_t n = strlen(fd.cFileName);
        if (len + n + 2 > cap) {
            cap *= 2;
            out = (char *)realloc(out, cap);
        }
        if (len > 0) out[len++] = '\n';
        memcpy(out + len, fd.cFileName, n + 1);
        len += n;
    } while (FindNextFileA(h, &fd));
    FindClose(h);
    {
        char *evac = orion_text_alloc((long long)len);
        memcpy(evac, out, len + 1);
        free(out);
        return evac;
    }
}
/* Absolute path of the running executable - lets orbit find its own toolchain
 * (orion.exe + runtime beside it) so projects never hard-code the engine path.
 * Placed here, after windows.h, so GetModuleFileNameA/DWORD are in scope. */
static int self_exe(char *path, size_t room) {
    DWORD n = GetModuleFileNameA(NULL, path, (DWORD)room);
    return n > 0 && n < room;
}
const char *host_self_exe(void) {
    char path[4096];
    return self_exe(path, sizeof path) ? orion_text_from_c(path) : otx_empty.z;
}
/* Subdirectories of `dir` (newline-separated, excludes . and ..). Lets orbit
 * scan a workspace for orbs regardless of folder layout. host_* so the
 * compiler auto-declares it. */
const char *host_subdirs(const char *dir) {
    char pattern[1024];
    WIN32_FIND_DATAA fd;
    snprintf(pattern, sizeof(pattern), "%s\\*", dir);
    HANDLE h = FindFirstFileA(pattern, &fd);
    if (h == INVALID_HANDLE_VALUE) return otx_empty.z;
    size_t cap = 4096, len = 0;
    char *out = (char *)malloc(cap);
    out[0] = 0;
    do {
        if (!(fd.dwFileAttributes & FILE_ATTRIBUTE_DIRECTORY)) continue;
        if (fd.cFileName[0] == '.' &&
            (fd.cFileName[1] == 0 || (fd.cFileName[1] == '.' && fd.cFileName[2] == 0)))
            continue;
        size_t n = strlen(fd.cFileName);
        if (len + n + 2 > cap) { cap *= 2; out = (char *)realloc(out, cap); }
        if (len > 0) out[len++] = '\n';
        memcpy(out + len, fd.cFileName, n + 1);
        len += n;
    } while (FindNextFileA(h, &fd));
    FindClose(h);
    {
        char *evac = orion_text_alloc((long long)len);
        memcpy(evac, out, len + 1);
        free(out);
        return evac;
    }
}
long long __orion_time_now_ms(void) {
    FILETIME ft; GetSystemTimeAsFileTime(&ft);
    unsigned long long t = ((unsigned long long)ft.dwHighDateTime << 32) | ft.dwLowDateTime;
    /* FILETIME is 100ns intervals since 1601-01-01; offset to Unix epoch. */
    return (long long)((t - 116444736000000000ULL) / 10000ULL);
}
/* QPC + high-res waitable timer: GetTickCount64/Sleep quantize to the
 * 15.6ms scheduler tick, capping any sleep-paced loop at ~30fps. */
long long __orion_monotonic_ms(void) {
    static LARGE_INTEGER freq;
    LARGE_INTEGER c;
    if (!freq.QuadPart) QueryPerformanceFrequency(&freq);
    QueryPerformanceCounter(&c);
    return (long long)(c.QuadPart * 1000 / freq.QuadPart);
}
/* Resident memory in KB - the number Task Manager shows. */
/* What programs may still take of the machine's memory. */
long long host_free_kb(void) {
    MEMORYSTATUSEX all;
    all.dwLength = sizeof(all);
    return GlobalMemoryStatusEx(&all) ? (long long)(all.ullAvailPhys / 1024u) : 0;
}
long long host_rss_kb(void) {
    orion_pmc pmc;
    pmc.cb = sizeof(pmc);
    if (!K32GetProcessMemoryInfo(GetCurrentProcess(), &pmc, sizeof(pmc)))
        return 0;
    return (long long)(pmc.WorkingSetSize / 1024u);
}
#ifndef CREATE_WAITABLE_TIMER_HIGH_RESOLUTION
#define CREATE_WAITABLE_TIMER_HIGH_RESOLUTION 0x00000002
#endif
void __orion_sleep_ms(long long ms) {
    static HANDLE timer;
    if (ms <= 0) return;
    if (!timer)
        timer = CreateWaitableTimerExW(NULL, NULL,
                    CREATE_WAITABLE_TIMER_HIGH_RESOLUTION, TIMER_ALL_ACCESS);
    if (timer) {
        LARGE_INTEGER due;
        due.QuadPart = -ms * 10000LL;
        SetWaitableTimer(timer, &due, 0, NULL, NULL, FALSE);
        WaitForSingleObject(timer, INFINITE);
    } else {
        Sleep((DWORD)ms);
    }
}
#elif !defined(__wasm__)
#include <time.h>
#ifdef __APPLE__
#include <mach/mach.h>
#endif
long long __orion_time_now_ms(void) {
    struct timespec ts; clock_gettime(CLOCK_REALTIME, &ts);
    return (long long)ts.tv_sec * 1000 + ts.tv_nsec / 1000000;
}
long long __orion_monotonic_ms(void) {
    struct timespec ts; clock_gettime(CLOCK_MONOTONIC, &ts);
    return (long long)ts.tv_sec * 1000 + ts.tv_nsec / 1000000;
}
/* What programs may still take of the machine's memory, 0 when it is not known. */
long long host_free_kb(void) {
#ifdef __APPLE__
    vm_statistics64_data_t all;
    mach_msg_type_number_t n = HOST_VM_INFO64_COUNT;
    if (host_statistics64(mach_host_self(), HOST_VM_INFO64, (host_info64_t)&all, &n) != KERN_SUCCESS) return 0;
    return ((long long)all.free_count + all.inactive_count) * (sysconf(_SC_PAGESIZE) / 1024);
#else
    char line[128];
    long long kb = 0;
    FILE *f = fopen("/proc/meminfo", "r");
    if (!f) return 0;
    while (fgets(line, sizeof line, f)) if (sscanf(line, "MemAvailable: %lld", &kb) == 1) break;
    fclose(f);
    return kb;
#endif
}
/* POSIX twin of host_rss_kb - 0 on macOS, which has no /proc. */
long long host_rss_kb(void) {
    long long total = 0, resident = 0;
    FILE *f = fopen("/proc/self/statm", "r");
    if (!f) return 0;
    if (fscanf(f, "%lld %lld", &total, &resident) != 2) resident = 0;
    fclose(f);
    return resident * (sysconf(_SC_PAGESIZE) / 1024);
}
void __orion_sleep_ms(long long ms) {
    if (ms > 0) {
        struct timespec t = { ms / 1000, (ms % 1000) * 1000000 };
        nanosleep(&t, NULL);
    }
}
#include <dirent.h>
/* POSIX mirror of the Windows FindFirstFile version: newline-separated file
 * names (directories skipped), returned as a headered Text. */
const char *orion_dir_list(const char *dir) {
    DIR *d = opendir(dir);
    if (!d) return otx_empty.z;
    size_t cap = 4096, len = 0;
    char *out = (char *)malloc(cap);
    out[0] = 0;
    struct dirent *ent;
    while ((ent = readdir(d))) {
        char full[4096];
        struct stat st;
        snprintf(full, sizeof(full), "%s/%s", dir, ent->d_name);
        if (stat(full, &st) == 0 && S_ISDIR(st.st_mode)) continue;
        size_t n = strlen(ent->d_name);
        if (len + n + 2 > cap) { cap *= 2; out = (char *)realloc(out, cap); }
        if (len > 0) out[len++] = '\n';
        memcpy(out + len, ent->d_name, n + 1);
        len += n;
    }
    closedir(d);
    {
        char *evac = orion_text_alloc((long long)len);
        memcpy(evac, out, len + 1);
        free(out);
        return evac;
    }
}
/* Absolute path of the running executable (POSIX mirror). /proc/self/exe
 * is Linux-only; Darwin answers via _NSGetExecutablePath (CI showed orbit
 * on macOS falling back to a hard-coded engine path because this returned
 * "" there). */
#if defined(__APPLE__)
#include <mach-o/dyld.h>
#endif
static int self_exe(char *path, size_t room) {
#if defined(__APPLE__)
    /* As it was typed, `dir/../orbit.exe` too, and the folders beside it are sought from its name. */
    char typed[4096];
    uint32_t cap = (uint32_t)sizeof typed;
    char *whole = _NSGetExecutablePath(typed, &cap) == 0 ? realpath(typed, NULL) : NULL;
    int fits = whole && strlen(whole) < room;
    if (fits) strcpy(path, whole);
    free(whole);
    return fits;
#else
    ssize_t n = readlink("/proc/self/exe", path, room - 1);
    if (n <= 0) return 0;
    path[n] = 0;
    return 1;
#endif
}
const char *host_self_exe(void) {
    char path[4096];
    return self_exe(path, sizeof path) ? orion_text_from_c(path) : otx_empty.z;
}
/* Subdirectories of `dir` (newline-separated, excludes . and ..). Lets orbit
 * scan a workspace for orbs regardless of folder layout. */
const char *host_subdirs(const char *dir) {
    DIR *d = opendir(dir);
    if (!d) return otx_empty.z;
    size_t cap = 4096, len = 0;
    char *out = (char *)malloc(cap);
    out[0] = 0;
    struct dirent *ent;
    while ((ent = readdir(d))) {
        if (ent->d_name[0] == '.' &&
            (ent->d_name[1] == 0 || (ent->d_name[1] == '.' && ent->d_name[2] == 0)))
            continue;
        char full[4096];
        struct stat st;
        snprintf(full, sizeof(full), "%s/%s", dir, ent->d_name);
        if (!(stat(full, &st) == 0 && S_ISDIR(st.st_mode))) continue;
        size_t n = strlen(ent->d_name);
        if (len + n + 2 > cap) { cap *= 2; out = (char *)realloc(out, cap); }
        if (len > 0) out[len++] = '\n';
        memcpy(out + len, ent->d_name, n + 1);
        len += n;
    }
    closedir(d);
    {
        char *evac = orion_text_alloc((long long)len);
        memcpy(evac, out, len + 1);
        free(out);
        return evac;
    }
}

/* Same contract as the Windows one above it: newline-joined subdirectory
 * names, one level. It skips EVERY dot-entry, not just . and .. - the callers
 * are looking for project directories and have no use for .git or .vscode.
 *
 * This had no POSIX half at all, so the LSP referenced a symbol that only
 * existed on Windows and did not link on Linux. Nothing caught it, because
 * nothing built the LSP anywhere else. */
const char *orion_dir_subdirs(const char *dir) {
    DIR *d = opendir(dir);
    if (!d) return otx_empty.z;
    size_t cap = 1024, len = 0;
    char *out = (char *)malloc(cap);
    out[0] = 0;
    struct dirent *ent;
    while ((ent = readdir(d))) {
        if (ent->d_name[0] == '.') continue;
        char full[4096];
        struct stat st;
        snprintf(full, sizeof(full), "%s/%s", dir, ent->d_name);
        if (!(stat(full, &st) == 0 && S_ISDIR(st.st_mode))) continue;
        size_t n = strlen(ent->d_name);
        if (len + n + 2 > cap) { cap *= 2; out = (char *)realloc(out, cap); }
        if (len > 0) out[len++] = '\n';
        memcpy(out + len, ent->d_name, n + 1);
        len += n;
    }
    closedir(d);
    /* Evacuate into the scope allocator and free the growth buffer - the raw
     * malloc would leak one listing per call, the way the Windows half used
     * to before the soak ledger caught it. */
    {
        char *evac = orion_text_alloc((long long)len);
        memcpy(evac, out, len + 1);
        free(out);
        return evac;
    }
}

/* POSIX half of the console poll. Same contract as the Windows one: never
 * blocks, returns an empty text until a whole line has arrived.
 *
 * REDIRECTED stdin only - an agent or a script driving a running program
 * through a pipe, which is the case that matters and the case that can be
 * tested. On an interactive terminal this returns empty and does nothing,
 * deliberately: keystroke-at-a-time input needs raw termios, and a half-right
 * version of that leaves the user's shell in cbreak mode when the program
 * dies. Better a feature that plainly is not there yet than one that breaks
 * the terminal it was supposed to read.
 *
 * It exists at all because the compiler DECLARES this symbol in every module
 * it emits. Windows-only definition meant any program that actually called it
 * failed at the linker on Linux with no hint as to why. */
#include <unistd.h>
#include <sys/select.h>
const char *orion_console_readline(void) {
    static char buf[512];
    static size_t blen = 0;
    static char out_raw[512 + 16];
    char *out = out_raw + 16;
    if (isatty(0)) return otx_empty.z;
    for (;;) {
        fd_set r;
        struct timeval zero = {0, 0};
        FD_ZERO(&r);
        FD_SET(0, &r);
        if (select(1, &r, NULL, NULL, &zero) <= 0) break;
        char c;
        if (read(0, &c, 1) != 1) break;
        if (c == '\n') {
            buf[blen] = 0;
            memcpy(out, buf, blen + 1);
            blen = 0;
            if (out[0] != 0) return orion_text_seal(out);
            continue;
        }
        if (c != '\r' && blen < 511) buf[blen++] = c;
    }
    return otx_empty.z;
}
#endif

/* Host OS for the few places Orion code must branch on it (path separators,
 * clang target). 0 = Windows, 1 = Linux/other POSIX, 2 = macOS. */
#if defined(_WIN32)
long long host_os(void) { return 0; }
#elif defined(__APPLE__)
long long host_os(void) { return 2; }
#else
long long host_os(void) { return 1; }
#endif

/* PNG sprite loader (host_image_load) - see png_min.c */
#include "png_min.c"

/* --- Several threads for one loop ---
 * par_turns() runs `turn(what, from, end)` until all under `count` are taken and answers with
 * the sum of what the turns answered. The thread that asks takes turns like the
 * helpers do, so a short loop is over before anybody has to wake up. Which turn
 * runs where and when is not promised; at least two run at the same time where
 * the system has threads, so one turn may wait for another.
 *
 * A loop inside a turn runs in place. The program has one loop at a time, and so has each
 * worker (orion_aside.c). They share the helpers, and the program's goes first. */
typedef long long (*par_turn)(void *what, long long from, long long end);
static ORION_TLS int par_inside = 0;

static long long turns_in_place(par_turn turn, void *what, long long count) {
    long long sum = 0;
    int was = par_inside;
    par_inside = 1;
    if (count > 0) sum = turn(what, 0, count);
    par_inside = was;
    return sum;
}

#if defined(__wasm__)
#define par_turns turns_in_place
#else
#define PAR_HELPERS 63
#define PAR_STACK ((size_t)64 << 20) /* what orbit gives the main thread */
#if defined(_WIN32)
#include <windows.h>
typedef CONDITION_VARIABLE thread_signal;
#define THREAD_SIGNAL_NEW CONDITION_VARIABLE_INIT
static void signal_wait(thread_signal *s, thread_lock *lock) { SleepConditionVariableSRW(s, (PSRWLOCK)lock, INFINITE, 0); }
static void signal_send(thread_signal *s) { WakeConditionVariable(s); }
static void signals_send(thread_signal *s) { WakeAllConditionVariable(s); }
static void helper_main(void);
static DWORD WINAPI helper_entry(LPVOID none) { (void)none; helper_main(); return 0; }
static int thread_start(DWORD (WINAPI *entry)(LPVOID), void *with) {
    HANDLE thread = CreateThread(NULL, PAR_STACK, entry, with, STACK_SIZE_PARAM_IS_A_RESERVATION, NULL);
    if (thread) CloseHandle(thread);
    return thread != NULL;
}
static long long core_count(void) {
    SYSTEM_INFO si;
    GetSystemInfo(&si);
    return (long long)si.dwNumberOfProcessors;
}
#else
#include <unistd.h>
#if defined(__GLIBC__)
#if !__GLIBC_PREREQ(2, 34)
/* Threads are a library of their own here. Without it the turns run in place. */
#pragma weak pthread_create
#pragma weak pthread_attr_setstacksize
#define NO_THREADS (!pthread_create || !pthread_attr_setstacksize)
#endif
#endif
#if !defined(NO_THREADS)
#define NO_THREADS 0
#endif
typedef pthread_cond_t thread_signal;
#define THREAD_SIGNAL_NEW PTHREAD_COND_INITIALIZER
static void signal_wait(thread_signal *s, thread_lock *lock) { pthread_cond_wait(s, lock); }
static void signal_send(thread_signal *s) { pthread_cond_signal(s); }
static void signals_send(thread_signal *s) { pthread_cond_broadcast(s); }
static void helper_main(void);
static void *helper_entry(void *none) { helper_main(); return none; }
static int thread_start(void *(*entry)(void *), void *with) {
    pthread_t thread;
    pthread_attr_t how;
    if (NO_THREADS || pthread_attr_init(&how) != 0) return 0;
    pthread_attr_setstacksize(&how, PAR_STACK);
    pthread_attr_setdetachstate(&how, PTHREAD_CREATE_DETACHED);
    int ok = pthread_create(&thread, &how, entry, with) == 0;
    pthread_attr_destroy(&how);
    return ok;
}
static long long core_count(void) { return (long long)sysconf(_SC_NPROCESSORS_ONLN); }
#endif

static void look_at_me(void); /* orion_looks.c */
static long long nanoseconds(void) {
#if defined(_WIN32)
    static LARGE_INTEGER freq;
    LARGE_INTEGER c;
    if (!freq.QuadPart) QueryPerformanceFrequency(&freq);
    QueryPerformanceCounter(&c);
    return (long long)((double)c.QuadPart * 1e9 / (double)freq.QuadPart);
#else
    struct timespec ts;
    clock_gettime(CLOCK_MONOTONIC, &ts);
    return (long long)ts.tv_sec * 1000000000 + ts.tv_nsec;
#endif
}

/* Each thread has a stretch of the loop of its own, the same one every time, and only when
 * that is done does it help with those of the others. What a thread wrote in the loop before
 * is then still close to it. `next` is touched without the lock. */
typedef struct { long long next, end; char alone[48]; } par_stretch;
static par_stretch par_stretches[PAR_HELPERS + 1];

/* A loop that runs now. A helper joins by counting itself in `busy` and then looking whether
 * the loop is `open`; who asked shuts it first and then waits until nobody is busy. So none
 * of them needs the lock, which is only for falling asleep and waking. */
typedef struct {
    par_turn turn;
    void *what;
    long long step, sum;
    long long number;  /* which loop this is, of this asker's */
    int open;          /* a helper may still join */
    int busy;          /* helpers that have */
    int waited;        /* who asked sleeps until the helpers are done */
    unsigned short heap_number;
    heap_part *part;   /* what the asker lends to those that help */
    slot_store *slots;
    int job;
    par_stretch stretches[PAR_HELPERS + 1];
} par_loop;
static par_loop par_loops[LOOP_ASKERS];
static unsigned int par_open = 0; /* a bit for each that is open */
static thread_lock par_lock = THREAD_LOCK_NEW;
static thread_signal par_begun = THREAD_SIGNAL_NEW, par_ended = THREAD_SIGNAL_NEW;
static int par_helpers = -1; /* -1 until the first loop */
static int par_met = 0;      /* helpers that have come so far, each with its number */
static int par_asleep = 0;   /* helpers waiting for a loop */
static int par_called = 0;   /* one of them is on its way up */
static ORION_TLS int job_inside; /* orion_aside.c */

/* Loops often come close upon each other, and to fall asleep and be woken takes longer than
 * many of them do. So who waits looks out for a while before it sleeps: longer when that
 * was worth it the last time, and shorter each time that it was not. */
#define PAR_LOOKS 1000 /* some 40 microseconds */
#define PAR_MOST_LOOKS (PAR_LOOKS * 8)
static int loop_is_new(int asker, const long long *seen) {
    par_loop *loop = &par_loops[asker];
    return __atomic_load_n(&loop->open, __ATOMIC_SEQ_CST) && __atomic_load_n(&loop->number, __ATOMIC_RELAXED) != seen[asker];
}
/* Whose loop a helper is to join, or -1. */
static int loop_begun(const long long *seen) {
    unsigned int open = __atomic_load_n(&par_open, __ATOMIC_SEQ_CST);
    for (int asker = 0; open; asker++, open >>= 1)
        if (open & 1 && loop_is_new(asker, seen)) return asker;
    return -1;
}

/* Wake one helper, who wakes the next if there are turns left when it gets
 * here. Waking costs more than a short loop does. */
static void helper_call(void) {
    if (!__atomic_load_n(&par_asleep, __ATOMIC_SEQ_CST)) return;
    lock_take(&par_lock);
    if (par_asleep && !par_called) {
        par_called = 1;
        signal_send(&par_begun);
    }
    lock_give(&par_lock);
}

/* Is there a turn that nobody has taken? */
static int turns_left(par_loop *loop) {
    for (int k = 0; k <= par_helpers; k++)
        if (__atomic_load_n(&loop->stretches[k].next, __ATOMIC_RELAXED) < loop->stretches[k].end) return 1;
    return 0;
}

/* Take turns, a few at a time, until none is left. A helper goes from a worker's loop when the
 * program begins one that it has not `seen`, for the picture waits for that. */
static long long turns_take(par_loop *loop, int me, const long long *seen, int *called) {
    long long sum = 0;
    for (int k = 0; k <= par_helpers && !*called; k++) {
        par_stretch *s = &loop->stretches[(me + k) % (par_helpers + 1)];
        while (__atomic_load_n(&s->next, __ATOMIC_RELAXED) < s->end) {
            if (seen && loop_is_new(0, seen)) { *called = 1; break; }
            long long i = __atomic_fetch_add(&s->next, loop->step, __ATOMIC_RELAXED);
            if (i >= s->end) break;
            sum += loop->turn(loop->what, i, s->end - i < loop->step ? s->end : i + loop->step);
        }
    }
    heap_thread_done();
    return sum;
}

/* A helper is in the loop of `asker` as the asker itself is: its values, its slots. */
static void loop_enter(int asker) {
    par_loop *loop = &par_loops[asker];
    loop_asker = asker;
    heap_own = loop->part;
    slots_lent = loop->slots;
    aside_here = asker > 0;
    job_inside = loop->job;
    heap_loop = loop->heap_number;
    loop_inside = 1;
}
static void loop_leave(void) { loop_inside = 0; }

static void helper_main(void) {
    long long seen[LOOP_ASKERS] = {0};
    int me = __atomic_add_fetch(&par_met, 1, __ATOMIC_RELAXED), looks = PAR_LOOKS;
    orion_stack_guard();
    look_at_me();
    par_inside = 1;
    for (;;) {
        int look = 0, slept = 0, asker;
        while ((asker = loop_begun(seen)) < 0 && look < looks) { look_away(); look++; }
        looks = look < looks ? PAR_MOST_LOOKS : looks > PAR_LOOKS / 4 ? looks / 2 : looks;
        if (asker < 0) {
            lock_take(&par_lock);
            __atomic_add_fetch(&par_asleep, 1, __ATOMIC_SEQ_CST);
            while ((asker = loop_begun(seen)) < 0) {
                signal_wait(&par_begun, &par_lock);
                par_called = 0;
            }
            __atomic_sub_fetch(&par_asleep, 1, __ATOMIC_SEQ_CST);
            par_called = 0;
            lock_give(&par_lock);
            slept = 1;
        }
        par_loop *loop = &par_loops[asker];
        __atomic_add_fetch(&loop->busy, 1, __ATOMIC_SEQ_CST);
        if (loop_is_new(asker, seen)) {
            int called = 0;
            seen[asker] = loop->number;
            if (turns_left(loop)) {
                if (slept) helper_call();
                loop_enter(asker);
                long long sum = turns_take(loop, me, asker ? seen : NULL, &called);
                loop_leave();
                __atomic_add_fetch(&loop->sum, sum, __ATOMIC_RELAXED);
                if (called) seen[asker] = 0; /* it comes back */
            }
        }
        if (__atomic_sub_fetch(&loop->busy, 1, __ATOMIC_SEQ_CST) == 0 && __atomic_load_n(&loop->waited, __ATOMIC_SEQ_CST)) {
            lock_take(&par_lock);
            signals_send(&par_ended);
            lock_give(&par_lock);
        }
    }
}

/* The helpers there are, one for each core but the one that asks. */
static int helpers_there(void) {
    int there = __atomic_load_n(&par_helpers, __ATOMIC_ACQUIRE);
    if (there >= 0) return there;
    static thread_lock lock = THREAD_LOCK_NEW;
    lock_take(&lock);
    if (par_helpers < 0) {
        long long want = core_count() - 1;
        there = 0;
        while (there < PAR_HELPERS && (there < 1 || there < want) && thread_start(helper_entry, NULL)) there++;
        __atomic_store_n(&par_helpers, there, __ATOMIC_RELEASE);
    }
    lock_give(&lock);
    return par_helpers;
}

static long long par_turns(par_turn turn, void *what, long long count) {
    if (par_inside || count < 2) return turns_in_place(turn, what, count);
    int helpers = helpers_there();
    if (helpers == 0) return turns_in_place(turn, what, count);
    par_loop *loop = &par_loops[loop_asker];
    long long step = count / ((helpers + 1) * 8);
    loop->turn = turn;
    loop->what = what;
    loop->step = step > 1 ? step : 1;
    loop->sum = 0;
    loop->part = heap_own;
    loop->slots = aside_here ? slots_aside : NULL;
    loop->job = job_inside;
    heap_loop = loop->heap_number = heap_loop_begins();
    for (long long k = 0; k <= helpers; k++)
        loop->stretches[k] = (par_stretch){ .next = count * k / (helpers + 1), .end = count * (k + 1) / (helpers + 1) };
    __atomic_add_fetch(&orion_par_live, 1, __ATOMIC_SEQ_CST);
    loop_inside = par_inside = 1;
    __atomic_store_n(&loop->number, loop->number + 1, __ATOMIC_RELAXED);
    __atomic_store_n(&loop->open, 1, __ATOMIC_SEQ_CST);
    __atomic_or_fetch(&par_open, 1u << loop_asker, __ATOMIC_SEQ_CST);
    helper_call();
    int called = 0;
    long long sum = turns_take(loop, 0, NULL, &called);
    __atomic_and_fetch(&par_open, ~(1u << loop_asker), __ATOMIC_SEQ_CST);
    __atomic_store_n(&loop->open, 0, __ATOMIC_SEQ_CST);
    for (int look = 0; look < PAR_LOOKS && __atomic_load_n(&loop->busy, __ATOMIC_SEQ_CST); look++) look_away();
    if (__atomic_load_n(&loop->busy, __ATOMIC_SEQ_CST)) {
        lock_take(&par_lock);
        __atomic_store_n(&loop->waited, 1, __ATOMIC_SEQ_CST);
        while (__atomic_load_n(&loop->busy, __ATOMIC_SEQ_CST)) signal_wait(&par_ended, &par_lock);
        __atomic_store_n(&loop->waited, 0, __ATOMIC_SEQ_CST);
        lock_give(&par_lock);
    }
    sum += loop->sum;
    loop_inside = par_inside = 0;
    __atomic_sub_fetch(&orion_par_live, 1, __ATOMIC_SEQ_CST);
    heap_loop = 0;
    heap_loop_ended();
    return sum;
}
#endif

/* --- Files read in the background (orbs/assets) ---
 * A load is a number until it is taken: 0 on its way, 1 here, 2 no such file. Two
 * threads read, in the order that was asked; a page fetches. Nothing here is a value
 * of the program's until `load_take` makes the text, on the thread that asks. */
typedef struct { char *path, *bytes; long long size; int state, used; } file_load;
static file_load *loads;
static long long load_room_for;

static long long load_slot(const char *path) {
    long long at = 0;
    while (at < load_room_for && loads[at].used) at++;
    if (at == load_room_for) {
        long long room = load_room_for * 2 + 16;
        loads = (file_load *)realloc(loads, (size_t)room * sizeof *loads);
        if (!loads) { fprintf(stderr, "orion: out of memory\n"); exit(1); }
        memset(loads + at, 0, (size_t)(room - at) * sizeof *loads);
        load_room_for = room;
    }
    size_t n = strlen(path) + 1;
    char *own = (char *)malloc(n);
    memcpy(own, path, n);
    loads[at] = (file_load){own, NULL, 0, 0, 1};
    return at;
}

static FILE *file_to_read(const char *path) {
    FILE *file = fopen(path, "rb");
#if !defined(__wasm__)
    /* What `embed beside` names lies beside the program, wherever that was started. */
    if (!file && !strncmp(path, "beside/", 7)) {
        char at[4096 + 512];
        if (self_exe(at, 4096)) {
            size_t end = strlen(at);
            while (end > 0 && at[end - 1] != '/' && at[end - 1] != '\\') end--;
            snprintf(at + end, sizeof at - end, "%s", path);
            file = fopen(at, "rb");
#ifdef __APPLE__
            /* In an app the program is in Contents/MacOS, and what goes with it in Contents/Resources. */
            if (!file) {
                snprintf(at + end, sizeof at - end, "../Resources/%s", path);
                file = fopen(at, "rb");
            }
#endif
        }
    }
#endif
    return file;
}

/* The bytes of a file in memory of C's own, or NULL when there is none. */
static char *load_read(const char *path, long long *size) {
    FILE *file = file_to_read(path);
    if (!file) return NULL;
    size_t used = 0, room = 0;
    char *bytes = NULL;
    if (fseek(file, 0, SEEK_END) == 0) {
        long long all = (long long)ftell(file);
        fseek(file, 0, SEEK_SET);
        room = all > 0 && all < (1LL << 40) ? (size_t)all : 0;
        bytes = (char *)malloc(room + 1);
        if (bytes) used = fread(bytes, 1, room, file);
    }
    fclose(file);
    *size = (long long)used;
    return bytes;
}

#if !defined(__wasm__)
/* The large texts of a program that is handed out lie in files beside it, so that a new version of the code is not
 * all of it to fetch again (`with_large_beside` in tools/orbit.or). Each is read the first time it is used.
 * `text` has room for its hash, its size and its bytes, as every text that is written in a program. */
void orion_beside(char *text, long long hash, long long size, const char *path) {
    static thread_lock turn = THREAD_LOCK_NEW;
    long long *head = (long long *)text;
    if (__atomic_load_n(&head[1], __ATOMIC_ACQUIRE)) return;
    lock_take(&turn);
    if (!head[1]) {
        const long long begins = 13; /* "orion beside" and a line's end */
        FILE *file = file_to_read(path);
        int whole = file && !fseek(file, 0, SEEK_END) && ftell(file) == begins + size && !fseek(file, begins, SEEK_SET) && fread(text + 16, 1, (size_t)size, file) == (size_t)size;
        if (file) fclose(file);
        if (!whole) {
            fprintf(stderr, "orion: `%s` belongs beside this program and is %s. Put the program there again with all its files\n", path, file ? "not whole" : "not there");
            exit(1);
        }
        head[0] = hash;
        __atomic_store_n(&head[1], size, __ATOMIC_RELEASE);
    }
    lock_give(&turn);
}
#endif

static void load_here(long long at, char *bytes, long long size) {
    loads[at].bytes = bytes;
    loads[at].size = size;
    loads[at].state = bytes ? 1 : 2;
}

#if defined(__wasm__)
__attribute__((import_module("env"), import_name("host_fetch"))) void host_fetch(int at, const char *path, int size, char *(*room)(int, int));
/* The page has the file: room for its bytes, or for none when `size` is below zero.
 * Handed to the page with the question, so a page that asks for no file has none of this. */
static char *load_room(int at, int size) {
    if (at < 0 || at >= load_room_for || !loads[at].used) return NULL;
    load_here(at, size < 0 ? NULL : (char *)malloc((size_t)size + 1), size < 0 ? 0 : size);
    return loads[at].bytes;
}
long long load_begin(const char *path) {
    long long at = load_slot(path), size = 0;
    char *bytes = load_read(path, &size);
    if (bytes) load_here(at, bytes, size); else host_fetch((int)at, path, (int)strlen(path), load_room);
    return at;
}
long long load_state(long long at) { return loads[at].state; }
#else
#define LOAD_THREADS 2
typedef struct load_order { struct load_order *next; long long at; } load_order;
static load_order *load_first, *load_last;
static thread_lock load_lock = THREAD_LOCK_NEW;
static thread_signal load_asked = THREAD_SIGNAL_NEW;
static int load_threads = -1;

/* Reads the first of those that wait. Has the lock, and lets go of it to read. */
static void load_next(void) {
    load_order *order = load_first;
    load_first = order->next;
    if (!load_first) load_last = NULL;
    long long at = order->at, size = 0;
    char *path = loads[at].path;
    lock_give(&load_lock);
    char *bytes = load_read(path, &size);
    free(order);
    lock_take(&load_lock);
    load_here(at, bytes, size);
}
static void load_main(void) {
    lock_take(&load_lock);
    for (;;) {
        while (!load_first) signal_wait(&load_asked, &load_lock);
        load_next();
    }
}
#if defined(_WIN32)
static DWORD WINAPI load_entry(LPVOID none) { (void)none; load_main(); return 0; }
static int load_start(void) {
    HANDLE thread = CreateThread(NULL, 0, load_entry, NULL, 0, NULL);
    if (thread) CloseHandle(thread);
    return thread != NULL;
}
#else
static void *load_entry(void *none) { load_main(); return none; }
static int load_start(void) {
    pthread_t thread;
    pthread_attr_t how;
    if (NO_THREADS || pthread_attr_init(&how) != 0) return 0;
    pthread_attr_setdetachstate(&how, PTHREAD_CREATE_DETACHED);
    int ok = pthread_create(&thread, &how, load_entry, NULL) == 0;
    pthread_attr_destroy(&how);
    return ok;
}
#endif
long long load_begin(const char *path) {
    load_order *order = (load_order *)malloc(sizeof *order);
    lock_take(&load_lock);
    long long at = load_slot(path);
    *order = (load_order){NULL, at};
    if (load_last) load_last->next = order; else load_first = order;
    load_last = order;
    if (load_threads < 0) {
        load_threads = 0;
        while (load_threads < LOAD_THREADS && load_start()) load_threads++;
    }
    signal_send(&load_asked);
    lock_give(&load_lock);
    return at;
}
long long load_state(long long at) {
    lock_take(&load_lock);
    /* Without threads a file is read when somebody looks for it. */
    if (load_threads == 0 && load_first) load_next();
    int state = loads[at].state;
    lock_give(&load_lock);
    return state;
}
#endif

/* The bytes of a load that is here, "" for one that is not; its number is free again. */
const char *load_take(long long at) {
#if !defined(__wasm__)
    lock_take(&load_lock);
#endif
    file_load load = loads[at];
    loads[at] = (file_load){0};
#if !defined(__wasm__)
    lock_give(&load_lock);
#endif
    char *out = orion_text_alloc(load.size);
    if (load.size) memcpy(out, load.bytes, (size_t)load.size);
    out[load.size] = 0;
    free(load.bytes);
    free(load.path);
    return out;
}

/* A number that is another when the file has been written, 0 when there is none. */
long long file_stamp(const char *path) {
#if defined(__wasm__)
    return page_stamp(path);
#elif defined(_WIN32)
    WIN32_FILE_ATTRIBUTE_DATA is;
    if (!GetFileAttributesExA(path, GetFileExInfoStandard, &is)) return 0;
    return ((long long)is.ftLastWriteTime.dwHighDateTime << 32 | is.ftLastWriteTime.dwLowDateTime) ^ (long long)is.nFileSizeLow << 40;
#else
    struct stat is;
    if (stat(path, &is) != 0) return 0;
#if defined(__APPLE__)
    long long part = (long long)is.st_mtimespec.tv_nsec;
#else
    long long part = (long long)is.st_mtim.tv_nsec;
#endif
    return ((long long)is.st_mtime * 1000000000LL + part) ^ (long long)is.st_size << 40;
#endif
}

/* --- The door into a running program, for orbs/live_link ---
 * Shut here. live.c opens it, and is linked only while a program is being worked on. */
long long __orion_monotonic_ms(void);
__attribute__((weak)) long long live_on(void) { return 0; }
/* How much is kept on the graphics card, where there is one: runtime/gpu_*. */
#ifdef __wasm__
long long gpu_kept(void);
#else
__attribute__((weak)) long long gpu_kept(void) { return 0; }
#endif
__attribute__((weak)) const char *live_follow(void) { return orion_text_from_c(""); }
__attribute__((weak)) const char *live_folder(void) { return orion_text_from_c(""); }
__attribute__((weak)) long long live_open(long long port) { (void)port; return -1; }
__attribute__((weak)) long long live_shut(void) { return 0; }
__attribute__((weak)) long long live_hand(const char *path, const char *bytes) { (void)path; (void)bytes; return 0; }
__attribute__((weak)) long long live_wait(void) { return 0; }
__attribute__((weak)) long long live_leave(void) { return 0; }
__attribute__((weak)) long long live_tell_waits(void (*hands)(long long leaves)) { (void)hands; return 0; }
__attribute__((weak)) long long live_next(void) { return -1; }
__attribute__((weak)) const char *live_question(long long who) { (void)who; return orion_text_from_c(""); }
__attribute__((weak)) long long live_answer(long long who, const char *said) { (void)who; (void)said; return -1; }

/* --- Parallel multiply-add: dst[i] += src[i]*k, a stretch of the list a turn.
 * The multicore ECS system loop. The stretches are DISJOINT, so there are no
 * data races and the result is bit-identical to the serial one. List layout is
 * [i64 cap, i64 len, data...]. */
#define MADD_STRETCH 8192
typedef struct { long long *dst, *src, k, count; } madd_work;
static long long madd_turn(void *what, long long from, long long to) {
    const madd_work *work = (const madd_work *)what;
    long long i = from * MADD_STRETCH, end = to * MADD_STRETCH;
    if (end > work->count) end = work->count;
    for (; i < end; i++) work->dst[i] += work->src[i] * work->k;
    return 0;
}
void *orion_par_madd(void *dstp, void *srcp, long long k) {
    long long *dst = (long long *)dstp, *src = (long long *)srcp;
    if (dst[0] < 0 || src[0] < 0) return orion_items_madd(dstp, srcp, k);
    madd_work work = {dst + 2, src + 2, k, dst[1] < src[1] ? dst[1] : src[1]};
    par_turns(madd_turn, &work, (work.count + MADD_STRETCH - 1) / MADD_STRETCH);
    return dstp;
}

/* --- General parallel run, and what `loop parallel` becomes: call each
 * closure(arg) and return the SUM of their results, which does not depend on
 * the order they came in. Exposed to Orion via `extern fn`. */
static long long orion_call_one(void *clos, long long arg) {
    long long real = orion_rt_slot(clos, 0);
    long long lam = orion_rt_slot(clos, 1);
    if (lam == 1)
        return ((long long (*)(void *, long long))(void *)real)(clos, arg);
    return ((long long (*)(long long))(void *)real)(arg);
}
/* One turn of a window's loop: `turn` is a closure that the window has kept. */
long long orion_call_turn(void *turn, long long arg) { return value_let_go(orion_call_one(turn, arg)); }
#include "record.c"
#include "orion_looks.c"
#include "dials.c"
#include "orion_aside.c"

typedef struct { void *closures; long long arg; } run_work;
static long long run_turn(void *what, long long i, long long end) {
    const run_work *work = (const run_work *)what;
    long long sum = 0;
    for (; i < end; i++) sum += value_let_go(orion_call_one((void *)orion_rt_slot(work->closures, i), work->arg));
    return sum;
}
long long orion_par_run(void *closures, long long arg) {
    run_work work = {closures, arg};
    return par_turns(run_turn, &work, ((long long *)closures)[1]);
}
/* `loop parallel`: the closure walks the turns from one number until another. */
typedef struct { void *closure; long long low; } range_work;
static long long range_turn(void *what, long long from, long long end) {
    const range_work *work = (const range_work *)what;
    long long real = orion_rt_slot(work->closure, 0);
    return ((long long (*)(void *, long long, long long))(void *)real)(work->closure, work->low + from, work->low + end);
}
long long orion_par_range(void *closure, long long low, long long high) {
    range_work work = {closure, low};
    return par_turns(range_turn, &work, high > low ? high - low : 0);
}

/* How many of a stretch have what a column holds, for the systems of a game: 0 for none, 1 for some and 2 for all.
 * The stretch reaches past the end where the last is not whole. */
long long stretch_held(void *turns, void *now, long long from, long long until) {
    long long *mine = (long long *)turns, *all = (long long *)now;
    if (!mine || !all || from < 0) return 0;
    long long end = mine[1] < all[1] ? mine[1] : all[1];
    if (end > until) end = until;
    if (from >= end) return 0;
    if (list_shape(mine) != SHAPE_U32 || list_shape(all) != SHAPE_U32) { /* written out by hand, not packed */
        long long held = 0;
        for (long long i = from; i < end; i++) held += orion_list_item(mine, i) == orion_list_item(all, i);
        return held == 0 ? 0 : held == until - from ? 2 : 1;
    }
    const unsigned int *a = (const unsigned int *)(mine + 2) + from, *b = (const unsigned int *)(all + 2) + from;
    long long n = end - from;
    if (a[0] == b[0] && end == until && memcmp(a, b, (size_t)n * sizeof *a) == 0) return 2;
    unsigned int same = 0;
    for (long long i = 0; i < n; i++) same += a[i] == b[i];
    return same > 0;
}

/* The turns one after another, here, as a plain loop. */
long long orion_par_in_place(void *closure, long long low, long long high) {
    range_work work = {closure, low};
    return high > low ? range_turn(&work, 0, high - low) : 0;
}

/* The same for turns that wait for nobody. Waking the other threads and counting for
 * several takes longer than a short loop does, so a loop that had little to do the
 * last time takes its turns one by one, here. The answer is the same. */
#if defined(__wasm__)
long long orion_par_short(void *closure, long long low, long long high) { return orion_par_range(closure, low, high); }
#else
#define PAR_LITTLE 50000.0 /* nanoseconds. Shared by four, a loop of 60 takes 36 */
long long orion_par_short(void *closure, long long low, long long high) {
    /* By the code of the turn: how long one of them took. */
    static ORION_TLS struct { long long code; double turn; } known[256];
    long long count = high > low ? high - low : 0;
    if (par_inside || count < 2) return orion_par_range(closure, low, high);
    long long code = orion_rt_slot(closure, 0);
    unsigned int at_code = (unsigned int)((unsigned long long)code * 0x9E3779B97F4A7C15ULL >> 56);
    int here = known[at_code].code == code && known[at_code].turn * (double)count < PAR_LITTLE;
    long long begun = nanoseconds(), sum;
    if (here) {
        /* It may have more to do this time: then the others take what is left. */
        range_work work = {closure, low};
        long long at = 0, step = count / 8 > 1 ? count / 8 : 1;
        sum = 0;
        while (at < count && (at == 0 || nanoseconds() - begun < PAR_LITTLE)) {
            work.low = low + at;
            long long some = count - at < step ? count - at : step;
            sum += turns_in_place(range_turn, &work, some);
            at += some;
        }
        if (at < count) {
            known[at_code].turn = (double)(nanoseconds() - begun) / (double)at;
            return sum + orion_par_range(closure, low + at, high);
        }
    } else sum = orion_par_range(closure, low, high);
    double took = (double)(nanoseconds() - begun);
    if (here || known[at_code].code != code) known[at_code].turn = took / (double)count;
    /* What several threads took does not say how much there was to do. If it went fast,
     * one is tried now and then: it cannot take long. */
    if (!here && took < PAR_LITTLE * 2) known[at_code].turn = known[at_code].code == code ? known[at_code].turn * 0.8 : 0;
    known[at_code].code = code;
    return sum;
}
#endif

/* ---- Blocking stdio: what a language server needs -------------------
 * `orion_console_readline` above is the opposite of this: non-blocking,
 * interactive, keystroke-echoing, for a dev console polled once a frame.
 * A Language Server speaks a framed protocol over a pipe and must BLOCK
 * until the next header line / the exact body length arrives, and must
 * write bytes with no newline appended (`print_line` uses puts).
 */
/* One line, terminator stripped. A BLANK line comes back as "\n" and "" means
 * end of stream: the caller has to tell those apart, because in a framed
 * protocol the blank line is what ends the header block. (Returning "" for both
 * made the server read the end of the headers as EOF and answer nothing.) */
/* What has come and nobody has read lies here and not in `stdin`, so that orion_stdin_waits can tell. */
static char in_held[1 << 16];
static long long in_at = 0, in_end = 0;
static long long in_more(void) {
#if defined(__wasm__)
    in_end = (long long)fread(in_held, 1, 1, stdin);
#elif defined(_WIN32)
    in_end = _read(0, in_held, sizeof in_held);
#else
    in_end = (long long)read(0, in_held, sizeof in_held);
#endif
    in_at = 0;
    if (in_end < 0) in_end = 0;
    return in_end;
}

/* Is there something to read within `ms` milliseconds? Yes at the end of the stream too, which is then what is read. */
long long orion_stdin_waits(long long ms) {
    if (in_at < in_end) return 1;
#if defined(__wasm__)
    return 1;
#elif defined(_WIN32)
    HANDLE h = GetStdHandle((DWORD)-10); /* STD_INPUT_HANDLE */
    for (DWORD there = 0; PeekNamedPipe(h, NULL, 0, NULL, &there, NULL) && !there; ms -= 5) {
        if (ms <= 0) return 0;
        Sleep(5);
    }
    return 1;
#else
    struct pollfd one = {0, POLLIN, 0};
    return poll(&one, 1, (int)ms) != 0;
#endif
}

const char *orion_stdin_line(void) {
    size_t room = 1024, n = 0;
    char *buf = (char *)malloc(room);
    while (buf && (in_at < in_end || in_more())) {
        while (in_at < in_end && n + 1 < room && (!n || buf[n - 1] != '\n')) buf[n++] = in_held[in_at++];
        if (n && buf[n - 1] == '\n') break;
        if (n + 1 < room) continue;
        char *more = (char *)realloc(buf, room *= 2);
        if (!more) break;
        buf = more;
    }
    if (!n) {
        free(buf);
        return orion_text_empty();
    }
    while (n > 0 && (buf[n - 1] == '\n' || buf[n - 1] == '\r')) n--;
    if (n == 0) {
        free(buf);
        char *nl = orion_text_alloc(1);
        nl[0] = '\n';
        nl[1] = 0;
        return nl;
    }
    char *out = orion_text_alloc((long long)n);
    memcpy(out, buf, n);
    out[n] = 0;
    free(buf);
    return out;
}

const char *orion_stdin_read(long long want) {
    if (want <= 0) return orion_text_empty();
    char *out = orion_text_alloc(want);
    long long got = 0;
    while (got < want) {
        if (in_at >= in_end && !in_more()) break;
        long long some = in_end - in_at < want - got ? in_end - in_at : want - got;
        memcpy(out + got, in_held + in_at, (size_t)some);
        in_at += some;
        got += some;
    }
    out[got] = 0;
    ((long long *)out)[-1] = got;
    return out;
}

/* Raw bytes to stdout, EXACTLY as given. On Windows a stream opened in
 * text mode rewrites every \n into \r\n, so an LSP header written as
 * "...\r\n\r\n" left the process as "...\r\r\n\r\r\n" and no client
 * that searches for the four-byte separator could find it. The stream
 * is switched to binary once, on first use, so this stays a property of
 * THIS function rather than a flag someone has to remember to set. */
long long orion_stdout_write(const char *s) {
#ifdef _WIN32
    static int binary_mode = 0;
    if (!binary_mode) {
        binary_mode = 1;
        fflush(stdout);
        _setmode(_fileno(stdout), _O_BINARY);
    }
#endif
    long long n = orion_tlen_c(s);
    if (n > 0) fwrite(s, 1, (size_t)n, stdout);
    fflush(stdout);
    return n;
}

/* stderr, for server-side logging that must not corrupt the protocol
 * stream on stdout. */
long long orion_stderr_line(const char *s) {
    fprintf(stderr, "%s\n", s);
    fflush(stderr);
    return 0;
}

/* ---- Async: stackful coroutines + a cooperative scheduler ------------
 *
 * `orbs/tasks` and `orbs/scheduler` both said the same thing in a comment: a
 * real scheduler needs "libco (or Windows fibers) for stack switching" and that
 * was "future work". Until then a task could not SUSPEND: the effect machinery
 * is a plain call to the handler, which cannot park a continuation and come
 * back to it later. So `async` was timers and `scheduler` was a
 * deadline queue that ran each task to completion - cooperative in name only.
 *
 * This is the missing layer. Every task gets its own stack (a Windows fiber, or
 * a ucontext elsewhere), so `orion_task_yield()` parks mid-computation and the
 * scheduler picks it up where it left off. Cooperative and single-threaded on
 * purpose: `par_run` / `loop parallel:` is the parallel primitive, this is the
 * concurrency one, and keeping them separate keeps both explainable.
 *
 * A web page has no second stack to switch to. There a task runs on the stack of
 * whoever waits for it, from its beginning to its end. One that has yielded many
 * times seems to wait for another, and lets the next one run on top of it. Not at
 * once: the one on top may need the answer of the one beneath.
 */
/* Slots, not stacks: a stack is created on spawn and released on finish, so
 * this bounds how many tasks are LIVE at once, and the cost of a spare slot
 * is one small struct. 256 was too tight for the obvious server shape (one
 * task per connection, plus one per client in a self-driving test) - it ran
 * out at 130 connections and spawn started returning -1. */
#define ORION_MAX_TASKS 1024
#if defined(_WIN32)
#define ORION_TASK_STACK (256 * 1024)         /* at first; it may grow like main's */
#else
#define ORION_TASK_STACK (64 * 1024 * 1024)   /* room to grow into, not memory taken */
#define TASK_STACK_TOP (64 * 1024)
#endif

/* 0 = free, 1 = ready, 2 = running, 3 = done, 4 = sleeping until `wake_ms`,
 * 5 = parked until `wait_fd` is readable or `wake_ms` passes,
 * 6 = parked until child process `wait_fd` (a proc-table id) exits or
 *     `wake_ms` passes
 * 7 = parked until task `wait_fd` is done */
typedef struct {
    void *stack_ctx;
    void *clos;
    long long arg;
    long long result, result_held, held; /* what of `result` and `arg` is held */
    long long wake_ms;
    long long wait_fd;
    int wait_write;     /* 0 = waiting to read, 1 = waiting to write/connect */
    int wait_ok;
    int state;
    int begun;          /* its function has started, so its stack holds values */
    long long turn;     /* how many tasks have had this place before */
} orion_task_slot;

static orion_task_slot orion_tasks[ORION_MAX_TASKS];
static int orion_task_current = -1;
static int orion_task_live = 0;

static void orion_task_wake_waiters(void) {
    for (int i = 0; i < ORION_MAX_TASKS; i++)
        if (orion_tasks[i].state == 7 && orion_tasks[orion_tasks[i].wait_fd].state == 3)
            orion_tasks[i].state = 1;
}

static void orion_task_stuck(const char *why) {
    trap_enter();
    fflush(stdout);
    fprintf(stderr, "orion: %s\n", why);
    orion_trail_note_trap();
    exit(70);
}

/* The task that runs here, or -1. The scheduler belongs to one thread, so the
 * turns of a parallel loop are outside it: they wait by standing still. */
static int task_here(void) { return par_inside ? -1 : orion_task_current; }
static void task_not_in_turn(void) {
    if (par_inside) orion_task_stuck("a turn of loop parallel cannot start tasks or wait for them; do that before or after the loop");
}

static int orion_task_alloc(void *clos, long long arg) {
    task_not_in_turn();
    for (int i = 0; i < ORION_MAX_TASKS; i++) {
        if (orion_tasks[i].state == 0) {
            orion_tasks[i].clos = clos;
            orion_tasks[i].arg = arg;
            orion_hold((long long)(uintptr_t)clos);
            orion_tasks[i].held = orion_hold_sure(arg);
            orion_tasks[i].result = 0;
            orion_tasks[i].result_held = 0;
            orion_tasks[i].begun = 0;
            orion_tasks[i].state = 1;
            orion_tasks[i].wake_ms = 0;
            orion_tasks[i].wait_fd = -1;
            orion_tasks[i].wait_write = 0;
            orion_tasks[i].wait_ok = 0;
            orion_tasks[i].stack_ctx = NULL;
            orion_task_live++;
            return i;
        }
    }
    orion_task_stuck("1024 tasks are under way already; `await` some of them before the next is started");
    return -1;
}

/* A task's number tells which one it is of all that have had its place. */
static long long task_number(int idx) { return orion_tasks[idx].turn * ORION_MAX_TASKS + idx; }
static int task_at(long long number) {
    int idx = number < 0 ? 0 : (int)(number % ORION_MAX_TASKS);
    return number >= 0 && orion_tasks[idx].state != 0 && orion_tasks[idx].turn == number / ORION_MAX_TASKS ? idx : -1;
}

/* The slot is free again, and holds nothing. */
static void orion_task_clear(int idx) {
    orion_tasks[idx].state = 0;
    orion_tasks[idx].turn++;
    orion_task_live--;
    orion_drop((long long)(uintptr_t)orion_tasks[idx].clos);
    orion_drop(orion_tasks[idx].held);
    orion_drop(orion_tasks[idx].result_held);
}

/* A web page has no child processes and no sockets either. The compiler refuses
 * programs that need them. */
#if !defined(__wasm__)
/* ---- Waiting on a SOCKET without holding the scheduler ---------------------
 * `sleep_task` fixed waiting on time. This fixes waiting on IO, which is the
 * same bug one level down: without it, a task that wants to read has exactly
 * one move - give `recv` a small timeout and try again - and every attempt
 * parks the WHOLE process for that timeout. A round then costs
 * (live tasks x timeout). Measured on the httpd demo: 80 connections at 5 ms
 * per recv spent 400 ms per round doing nothing, and the 2-second client
 * deadline expired before the server had accepted them all.
 *
 * State 5 is "parked until this fd is readable, or the deadline passes". The
 * scheduler waits for all of them in ONE select/poll, so a round costs one
 * wait no matter how many tasks are in it. */
static long long orion_sched_io_soonest(void) {
    long long now = __orion_monotonic_ms();
    long long soonest = -1;
    for (int i = 0; i < ORION_MAX_TASKS; i++) {
        if (orion_tasks[i].state != 5) continue;
        long long left = orion_tasks[i].wake_ms - now;
        if (left < 0) left = 0;
        if (soonest < 0 || left < soonest) soonest = left;
    }
    return soonest;
}

/* Wait up to `budget` ms for any parked socket. Tasks whose fd became
 * readable wake with wait_ok = 1; tasks past their deadline wake with 0. */
static void orion_sched_poll_io(long long budget) {
    int idxs[ORION_MAX_TASKS];
    int n = 0;
    for (int i = 0; i < ORION_MAX_TASKS; i++)
        if (orion_tasks[i].state == 5) idxs[n++] = i;
    if (n == 0) return;
    if (budget < 0) budget = 0;
#ifdef _WIN32
    fd_set rd, wr;
    FD_ZERO(&rd);
    FD_ZERO(&wr);
    int highest = 0;
    int watched = n < FD_SETSIZE ? n : FD_SETSIZE;
    for (int k = 0; k < watched; k++) {
        SOCKET s = (SOCKET)orion_tasks[idxs[k]].wait_fd;
        if (orion_tasks[idxs[k]].wait_write) FD_SET(s, &wr); else FD_SET(s, &rd);
        if ((int)s > highest) highest = (int)s;
    }
    struct timeval tv;
    tv.tv_sec = (long)(budget / 1000);
    tv.tv_usec = (long)((budget % 1000) * 1000);
    select(highest + 1, &rd, &wr, NULL, &tv);
    long long now = __orion_monotonic_ms();
    for (int k = 0; k < n; k++) {
        int i = idxs[k];
        SOCKET s = (SOCKET)orion_tasks[i].wait_fd;
        int ready = k < watched &&
                    (orion_tasks[i].wait_write ? FD_ISSET(s, &wr) : FD_ISSET(s, &rd));
        if (ready || orion_tasks[i].wake_ms <= now) {
            orion_tasks[i].wait_ok = ready ? 1 : 0;
            orion_tasks[i].state = 1;
        }
    }
#else
    struct pollfd *pf = (struct pollfd *)malloc(sizeof(struct pollfd) * (size_t)n);
    if (!pf) return;
    for (int k = 0; k < n; k++) {
        pf[k].fd = (int)orion_tasks[idxs[k]].wait_fd;
        pf[k].events = orion_tasks[idxs[k]].wait_write ? POLLOUT : POLLIN;
        pf[k].revents = 0;
    }
    poll(pf, (nfds_t)n, (int)budget);
    long long now = __orion_monotonic_ms();
    for (int k = 0; k < n; k++) {
        int i = idxs[k];
        int ready = pf[k].revents != 0;
        if (ready || orion_tasks[i].wake_ms <= now) {
            orion_tasks[i].wait_ok = ready ? 1 : 0;
            orion_tasks[i].state = 1;
        }
    }
    free(pf);
#endif
}

/* ---- Waiting on a CHILD PROCESS without holding the scheduler --------------
 * `sock_wait_ready` fixed waiting on sockets; this is the same bargain for
 * `run_command`, whose WaitForSingleObject/system() parks the WHOLE process.
 * With it, one slow compile serializes every task - a "parallel" build runner
 * gains nothing. Here a command is STARTED without waiting, and a task parks
 * (state 6) until the child exits or a deadline passes. Children run OS-truly
 * in parallel; the single-threaded scheduler only coordinates the waiting.
 *
 * A child process has no fd select() can watch alongside the sockets, so while
 * one is parked on, the scheduler wakes every 10 ms and asks the OS (a 0 ms
 * WaitForSingleObject / WNOHANG waitpid). Builds run for hundreds of ms; 10 ms
 * of wake granularity is noise, and one shared poll interval keeps Windows and
 * POSIX behaviour identical. */
#define ORION_MAX_PROCS 256

/* 0 = free, 1 = running, 2 = exited (code not yet taken) */
typedef struct {
    int state;
    long long exit_code;
#ifdef _WIN32
    HANDLE handle;
    HANDLE stdin_w;   /* write end of the child's stdin pipe, or NULL */
    HANDLE out_r;     /* read end of the child's pty output, or NULL */
    void *pty;        /* HPCON when the child runs under a pseudoconsole */
#else
    long long pid;
    int stdin_fd;     /* write end of the child's stdin pipe, or -1 */
#endif
} orion_proc_slot;

static orion_proc_slot orion_procs[ORION_MAX_PROCS];

#if !defined(_WIN32)
#include <sys/wait.h>
#include <unistd.h>
#include <fcntl.h>
#include <signal.h>

/* SIGPIPE's default action TERMINATES the process. Any Orion program that
 * writes to a pipe whose read end has closed - a server talking to a child
 * that died, a language server that was never installed - would vanish
 * mid-request with no message, no exit code you can read, nothing in the
 * log. We want write() to return EPIPE instead, so the code can see the
 * failure and answer for it.
 *
 * A constructor rather than a call in main: it covers every binary without
 * the emitter, or anyone's main, having to know. */
__attribute__((constructor))
static void orion_ignore_sigpipe(void) { signal(SIGPIPE, SIG_IGN); }
#endif

/* Start `cmd`; stdout+stderr go to `outfile` when given (truncated), else they
 * are inherited. With `want_stdin` the child gets a piped stdin whose write end
 * stays in the slot (proc_write feeds it, proc_stdin_close sends EOF) - the
 * seam interactive terminals and language servers stand on.
 * Returns a job id, or -1 (table full / spawn failed). */
static long long proc_spawn_held(const char *cmd, const char *outfile, int want_stdin) {
    int id = -1;
    for (int i = 0; i < ORION_MAX_PROCS; i++)
        if (orion_procs[i].state == 0) { id = i; break; }
    if (id < 0) return -1;
#ifdef _WIN32
    STARTUPINFOA si;
    PROCESS_INFORMATION pi;
    char buf[32768];   /* CreateProcessA needs a mutable command buffer */
    size_t n = 0;
    while (cmd[n] && n < sizeof(buf) - 1) { buf[n] = cmd[n]; n++; }
    buf[n] = 0;
    ZeroMemory(&si, sizeof(si));
    si.cb = sizeof(si);
    ZeroMemory(&pi, sizeof(pi));
    HANDLE out = INVALID_HANDLE_VALUE;
    HANDLE in_r = NULL, in_w = NULL;
    if (outfile && outfile[0]) {
        SECURITY_ATTRIBUTES sa;
        sa.nLength = sizeof(sa);
        sa.lpSecurityDescriptor = NULL;
        sa.bInheritHandle = TRUE;
        out = CreateFileA(outfile, GENERIC_WRITE, FILE_SHARE_READ, &sa,
                          CREATE_ALWAYS, FILE_ATTRIBUTE_NORMAL, NULL);
        if (out == INVALID_HANDLE_VALUE) return -1;
        si.dwFlags = STARTF_USESTDHANDLES;
        si.hStdInput = GetStdHandle(STD_INPUT_HANDLE);
        si.hStdOutput = out;
        si.hStdError = out;
    }
    if (want_stdin) {
        SECURITY_ATTRIBUTES psa;
        psa.nLength = sizeof(psa);
        psa.lpSecurityDescriptor = NULL;
        psa.bInheritHandle = TRUE;
        if (!CreatePipe(&in_r, &in_w, &psa, 0)) {
            if (out != INVALID_HANDLE_VALUE) CloseHandle(out);
            return -1;
        }
        SetHandleInformation(in_w, HANDLE_FLAG_INHERIT, 0); /* only the read end follows */
        si.dwFlags = STARTF_USESTDHANDLES;
        si.hStdInput = in_r;
        if (out == INVALID_HANDLE_VALUE) {
            si.hStdOutput = GetStdHandle(STD_OUTPUT_HANDLE);
            si.hStdError = GetStdHandle(STD_ERROR_HANDLE);
        }
    }
    /* From a program with no console at all, as a finished game or the launcher, a command would
     * open an empty one of its own. Without it what the command says goes nowhere, unless it is
     * handed the places to say it. */
    DWORD how = GetConsoleCP() == 0 ? CREATE_NO_WINDOW : 0;
    if (how && !(si.dwFlags & STARTF_USESTDHANDLES)) {
        si.dwFlags = STARTF_USESTDHANDLES;
        si.hStdInput = GetStdHandle(STD_INPUT_HANDLE);
        si.hStdOutput = GetStdHandle(STD_OUTPUT_HANDLE);
        si.hStdError = GetStdHandle(STD_ERROR_HANDLE);
    }
    /* A child is handed all that can be inherited, also our own ways in and out when it has others.
     * It would then keep them open after us, and who reads what we say waits for the child to end. */
    HANDLE ours[3] = { GetStdHandle(STD_INPUT_HANDLE), GetStdHandle(STD_OUTPUT_HANDLE), GetStdHandle(STD_ERROR_HANDLE) };
    DWORD was[3] = { 0, 0, 0 };
    for (int i = 0; i < 3 && (si.dwFlags & STARTF_USESTDHANDLES); i++) {
        if (ours[i] == si.hStdInput || ours[i] == si.hStdOutput || ours[i] == si.hStdError) continue;
        if (!GetHandleInformation(ours[i], &was[i])) was[i] = 0;
        if (was[i] & HANDLE_FLAG_INHERIT) SetHandleInformation(ours[i], HANDLE_FLAG_INHERIT, 0);
    }
    BOOL ok = CreateProcessA(NULL, buf, NULL, NULL, TRUE, how, NULL, NULL, &si, &pi);
    for (int i = 0; i < 3; i++)
        if (was[i] & HANDLE_FLAG_INHERIT) SetHandleInformation(ours[i], HANDLE_FLAG_INHERIT, HANDLE_FLAG_INHERIT);
    if (out != INVALID_HANDLE_VALUE) CloseHandle(out);
    if (in_r) CloseHandle(in_r);
    if (!ok) { if (in_w) CloseHandle(in_w); return -1; }
    CloseHandle(pi.hThread);
    orion_procs[id].handle = pi.hProcess;
    orion_procs[id].stdin_w = want_stdin ? in_w : NULL;
    orion_procs[id].out_r = NULL;
    orion_procs[id].pty = NULL;
#else
    int inpipe[2] = { -1, -1 };
    if (want_stdin && pipe(inpipe) != 0) return -1;
    pid_t pid = fork();
    if (pid < 0) {
        if (want_stdin) { close(inpipe[0]); close(inpipe[1]); }
        return -1;
    }
    if (pid == 0) {
        if (outfile && outfile[0]) {
            int fd = open(outfile, O_WRONLY | O_CREAT | O_TRUNC, 0644);
            /* What it says is never mixed into what we say ourselves. */
            if (fd < 0) fd = open("/dev/null", O_WRONLY);
            if (fd >= 0) { dup2(fd, 1); dup2(fd, 2); close(fd); }
        }
        if (want_stdin) { dup2(inpipe[0], 0); close(inpipe[0]); close(inpipe[1]); }
        execl("/bin/sh", "sh", "-c", cmd, (char *)NULL);
        _exit(127);
    }
    if (want_stdin) {
        close(inpipe[0]);
        /* The next program that is started does not hold this one's line in open. */
        fcntl(inpipe[1], F_SETFD, FD_CLOEXEC);
    }
    orion_procs[id].pid = (long long)pid;
    orion_procs[id].stdin_fd = want_stdin ? inpipe[1] : -1;
#endif
    orion_procs[id].exit_code = -1;
    orion_procs[id].state = 1;
    return id;
}

static long long orion_proc_spawn(const char *cmd, const char *outfile, int want_stdin) {
    lock_take(&handle_lock);
    long long id = proc_spawn_held(cmd, outfile, want_stdin);
    lock_give(&handle_lock);
    return id;
}

/* Start `cmd` under a PSEUDOCONSOLE (Windows ConPTY): the child believes it
 * has a real terminal - prompts, colors, cursor addressing, full-screen TUIs.
 * We hold the input write end (proc_write) and the output read end
 * (proc_read_out); the pty translates to VT sequences. -1 where unsupported. */
long long proc_start_pty(const char *cmd, const char *dir, long long cols, long long rows) {
#ifdef _WIN32
    int id = -1;
    for (int i = 0; i < ORION_MAX_PROCS; i++)
        if (orion_procs[i].state == 0) { id = i; break; }
    if (id < 0) return -1;
    HANDLE in_r = NULL, in_w = NULL, out_r = NULL, out_w = NULL;
    if (!CreatePipe(&in_r, &in_w, NULL, 0)) return -1;
    if (!CreatePipe(&out_r, &out_w, NULL, 0)) {
        CloseHandle(in_r); CloseHandle(in_w);
        return -1;
    }
    COORD size;
    size.X = (SHORT)(cols > 0 ? cols : 120);
    size.Y = (SHORT)(rows > 0 ? rows : 32);
    HPCON pc = NULL;
    if (CreatePseudoConsole(size, in_r, out_w, 0, &pc) != S_OK) {
        CloseHandle(in_r); CloseHandle(in_w); CloseHandle(out_r); CloseHandle(out_w);
        return -1;
    }
    SIZE_T attr_size = 0;
    InitializeProcThreadAttributeList(NULL, 1, 0, &attr_size);
    LPPROC_THREAD_ATTRIBUTE_LIST attrs = (LPPROC_THREAD_ATTRIBUTE_LIST)malloc(attr_size);
    if (!attrs || !InitializeProcThreadAttributeList(attrs, 1, 0, &attr_size) ||
        !UpdateProcThreadAttribute(attrs, 0, PROC_THREAD_ATTRIBUTE_PSEUDOCONSOLE, pc, sizeof(pc), NULL, NULL)) {
        if (attrs) free(attrs);
        ClosePseudoConsole(pc); CloseHandle(in_w); CloseHandle(out_r);
        return -1;
    }
    STARTUPINFOEXA si;
    ZeroMemory(&si, sizeof(si));
    si.StartupInfo.cb = sizeof(si);
    si.lpAttributeList = attrs;
    PROCESS_INFORMATION pi;
    ZeroMemory(&pi, sizeof(pi));
    char buf[32768];
    size_t n = 0;
    while (cmd[n] && n < sizeof(buf) - 1) { buf[n] = cmd[n]; n++; }
    buf[n] = 0;
    BOOL ok = CreateProcessA(NULL, buf, NULL, NULL, FALSE,
                             EXTENDED_STARTUPINFO_PRESENT, NULL,
                             (dir && dir[0]) ? dir : NULL, &si.StartupInfo, &pi);
    DeleteProcThreadAttributeList(attrs);
    free(attrs);
    /* pty-sidans handtag stängs EFTER spawnen - barnet ska hinna ärva. */
    CloseHandle(in_r);
    CloseHandle(out_w);
    if (!ok) {
        ClosePseudoConsole(pc); CloseHandle(in_w); CloseHandle(out_r);
        return -1;
    }
    CloseHandle(pi.hThread);
    orion_procs[id].handle = pi.hProcess;
    orion_procs[id].stdin_w = in_w;
    orion_procs[id].out_r = out_r;
    orion_procs[id].pty = pc;
    orion_procs[id].exit_code = -1;
    orion_procs[id].state = 1;
    return id;
#else
    (void)cmd; (void)dir; (void)cols; (void)rows;
    return -1;
#endif
}

/* Read whatever pty output is available right now (never blocks; "" when
 * nothing waits). Raw VT bytes - the terminal view interprets them. */
const char *proc_read_out(long long id, long long max) {
    if (id < 0 || id >= ORION_MAX_PROCS || orion_procs[id].state == 0) return orion_text_from_c("");
#ifdef _WIN32
    HANDLE h = orion_procs[id].out_r;
    if (!h) return orion_text_from_c("");
    DWORD avail = 0;
    if (!PeekNamedPipe(h, NULL, 0, NULL, &avail, NULL) || avail == 0) return orion_text_from_c("");
    if (max > 0 && (long long)avail > max) avail = (DWORD)max;
    char *out = (char *)malloc((size_t)avail + 1);
    if (!out) return orion_text_from_c("");
    DWORD got = 0;
    if (!ReadFile(h, out, avail, &got, NULL)) { free(out); return orion_text_from_c(""); }
    out[got] = 0;
    const char *res = orion_text_from_c(out);
    free(out);
    return res;
#else
    (void)max;
    return orion_text_from_c("");
#endif
}

/* Tell the pty the view changed size (no-op without a pty). */
long long proc_pty_resize(long long id, long long cols, long long rows) {
    if (id < 0 || id >= ORION_MAX_PROCS || orion_procs[id].state == 0) return 0;
#ifdef _WIN32
    if (!orion_procs[id].pty) return 0;
    COORD size;
    size.X = (SHORT)(cols > 0 ? cols : 120);
    size.Y = (SHORT)(rows > 0 ? rows : 32);
    return ResizePseudoConsole((HPCON)orion_procs[id].pty, size) == S_OK ? 1 : 0;
#else
    (void)cols; (void)rows;
    return 0;
#endif
}

/* Send EOF to the child's stdin (idempotent; no-op without a pipe). */
long long proc_stdin_close(long long id) {
    if (id < 0 || id >= ORION_MAX_PROCS || orion_procs[id].state == 0) return 0;
#ifdef _WIN32
    if (orion_procs[id].stdin_w) { CloseHandle(orion_procs[id].stdin_w); orion_procs[id].stdin_w = NULL; }
#else
    if (orion_procs[id].stdin_fd >= 0) { close(orion_procs[id].stdin_fd); orion_procs[id].stdin_fd = -1; }
#endif
    return 1;
}

/* Write `data` to the child's stdin pipe. Bytes written, -1 = no pipe/error. */
long long proc_write(long long id, const char *data) {
    if (id < 0 || id >= ORION_MAX_PROCS || orion_procs[id].state != 1 || !data) return -1;
    size_t len = strlen(data);
#ifdef _WIN32
    if (!orion_procs[id].stdin_w) return -1;
    DWORD wrote = 0;
    if (!WriteFile(orion_procs[id].stdin_w, data, (DWORD)len, &wrote, NULL)) return -1;
    return (long long)wrote;
#else
    if (orion_procs[id].stdin_fd < 0) return -1;
    ssize_t wrote = write(orion_procs[id].stdin_fd, data, len);
    return (long long)wrote;
#endif
}

/* Has job `id` exited? Non-blocking; reaps (and remembers the exit code) the
 * first time it sees the exit. 1 = exited, 0 = still running / no such job. */
static int orion_proc_poll(int id) {
    if (id < 0 || id >= ORION_MAX_PROCS || orion_procs[id].state == 0) return 0;
    if (orion_procs[id].state == 2) return 1;
#ifdef _WIN32
    if (WaitForSingleObject(orion_procs[id].handle, 0) != WAIT_OBJECT_0) return 0;
    DWORD code = 0;
    GetExitCodeProcess(orion_procs[id].handle, &code);
    CloseHandle(orion_procs[id].handle);
    orion_procs[id].exit_code = (long long)(int)code;
#else
    int st = 0;
    pid_t r = waitpid((pid_t)orion_procs[id].pid, &st, WNOHANG);
    if (r == 0) return 0;
    orion_procs[id].exit_code = (r < 0) ? -1 : (WIFEXITED(st) ? WEXITSTATUS(st) : -1);
#endif
    orion_procs[id].state = 2;
    return 1;
}

/* How many hardware threads the host has - what a build runner sizes its
 * worker pool by. */
long long host_cpus(void) {
#ifdef _WIN32
    SYSTEM_INFO si;
    GetSystemInfo(&si);
    long long n = (long long)si.dwNumberOfProcessors;
    return n > 0 ? n : 1;
#else
    long n = sysconf(_SC_NPROCESSORS_ONLN);
    return n > 0 ? (long long)n : 1;
#endif
}

long long proc_start(const char *cmd) { return orion_proc_spawn(cmd, NULL, 0); }
long long proc_start_to_file(const char *cmd, const char *path) { return orion_proc_spawn(cmd, path, 0); }
long long proc_start_pipe_to_file(const char *cmd, const char *path) { return orion_proc_spawn(cmd, path, 1); }

/* Exit code of a finished job, freeing its slot - taken ONCE, like a task
 * result. -1 while it still runs (or for an unknown id). */
long long proc_result(long long id) {
    if (id < 0 || id >= ORION_MAX_PROCS) return -1;
    if (!orion_proc_poll((int)id)) return -1;
    long long code = orion_procs[id].exit_code;
    proc_stdin_close(id); /* the pipe dies with the job */
#ifdef _WIN32
    if (orion_procs[id].pty) { ClosePseudoConsole((HPCON)orion_procs[id].pty); orion_procs[id].pty = NULL; }
    if (orion_procs[id].out_r) { CloseHandle(orion_procs[id].out_r); orion_procs[id].out_r = NULL; }
#endif
    orion_procs[id].state = 0;
    return code;
}

/* A job of a program that somebody else started, or -1. Only Windows needs it: there one that begins
 * anew is another process, and elsewhere it stays the same. */
long long proc_adopt(long long pid) {
#ifdef _WIN32
    long long id = -1;
    lock_take(&handle_lock);
    for (int i = 0; i < ORION_MAX_PROCS && id < 0; i++) if (orion_procs[i].state == 0) id = i;
    HANDLE it = id < 0 ? NULL : OpenProcess(SYNCHRONIZE | PROCESS_TERMINATE | PROCESS_QUERY_LIMITED_INFORMATION, FALSE, (DWORD)pid);
    if (!it) id = -1;
    else {
        memset(&orion_procs[id], 0, sizeof orion_procs[id]);
        orion_procs[id].handle = it;
        orion_procs[id].exit_code = -1;
        orion_procs[id].state = 1;
    }
    lock_give(&handle_lock);
    return id;
#else
    (void)pid;
    return -1;
#endif
}

/* Kill a running job. Its exit code (taken via proc_result) becomes the
 * kill status the OS reports, not the program's own. */
long long proc_stop(long long id) {
    if (id < 0 || id >= ORION_MAX_PROCS || orion_procs[id].state != 1) return 0;
    proc_stdin_close(id);
#ifdef _WIN32
    TerminateProcess(orion_procs[id].handle, 137);
#else
    kill((pid_t)orion_procs[id].pid, SIGKILL);
#endif
    return 1;
}

/* Soonest deadline among tasks parked on a process, or -1 when none are. */
static long long orion_sched_proc_soonest(void) {
    long long now = __orion_monotonic_ms();
    long long soonest = -1;
    for (int i = 0; i < ORION_MAX_TASKS; i++) {
        if (orion_tasks[i].state != 6) continue;
        long long left = orion_tasks[i].wake_ms - now;
        if (left < 0) left = 0;
        if (soonest < 0 || left < soonest) soonest = left;
    }
    return soonest;
}

/* Wake tasks whose process exited (wait_ok = 1) or whose deadline passed. */
static void orion_sched_poll_procs(void) {
    long long now = __orion_monotonic_ms();
    for (int i = 0; i < ORION_MAX_TASKS; i++) {
        if (orion_tasks[i].state != 6) continue;
        if (orion_proc_poll((int)orion_tasks[i].wait_fd)) {
            orion_tasks[i].wait_ok = 1;
            orion_tasks[i].state = 1;
        } else if (orion_tasks[i].wake_ms <= now) {
            orion_tasks[i].wait_ok = 0;
            orion_tasks[i].state = 1;
        }
    }
}

/* Outside a task there is nobody else to run: slice-poll until exit/deadline. */
static long long orion_proc_wait_blocking(long long id, long long ms) {
    long long deadline = __orion_monotonic_ms() + (ms > 0 ? ms : 0), nap = 0;
    for (;;) {
        if (orion_proc_poll((int)id)) return 1;
        if (nap < 10) nap++;
        long long left = deadline - __orion_monotonic_ms();
        if (left <= 0) return 0;
        __orion_sleep_ms(left < nap ? left : nap);
    }
}

/* Outside a task there is nobody else to run, so this is an ordinary wait -
 * which is what makes the same call correct in both places. */
static long long orion_io_wait_blocking(long long fd, long long ms, int want_write) {
#ifdef _WIN32
    fd_set s;
    FD_ZERO(&s);
    FD_SET((SOCKET)fd, &s);
    struct timeval tv;
    tv.tv_sec = (long)(ms / 1000);
    tv.tv_usec = (long)((ms % 1000) * 1000);
    int r = want_write ? select((int)fd + 1, NULL, &s, NULL, &tv)
                       : select((int)fd + 1, &s, NULL, NULL, &tv);
    return r > 0 ? 1 : 0;
#else
    struct pollfd pf;
    pf.fd = (int)fd;
    pf.events = want_write ? POLLOUT : POLLIN;
    pf.revents = 0;
    return poll(&pf, 1, (int)ms) > 0 ? 1 : 0;
#endif
}

#if defined(_WIN32)
static void *orion_sched_fiber = NULL;

/* Forward decls: the multi-shot machinery lives further down but the task entry
 * is where a replay has to land. */
typedef struct orion_ms_slot_s orion_ms_slot_fwd;
long long orion_ms_replay_wanted(int idx);
void orion_ms_do_replay(int idx);
void *orion_ms_handler_of(int idx);
void orion_ms_set_base(int idx, char *base);

static void __stdcall orion_task_entry(void *param) {
    int idx = (int)(long long)param;
    /* The high end of this task's live stack, remembered for the multi-shot
     * snapshot: everything the task pushes lives below it. */
    orion_ms_set_base(idx, (char *)&idx);
    orion_stack_guard();
    orion_tasks[idx].begun = 1;
    orion_tasks[idx].result = orion_call_one(orion_tasks[idx].clos, orion_tasks[idx].arg);
    orion_tasks[idx].result_held = orion_held(orion_tasks[idx].result);
    orion_tasks[idx].state = 3;
    /* A fiber must never return. Park, and give control to whoever is owed it:
     * a handler waiting for this continuation's result, otherwise the
     * scheduler. A REPLAY request jumps back to the captured perform point -
     * the stack has already been restored under us. */
    for (;;) {
        void *back = orion_ms_handler_of(idx);
        if (back) SwitchToFiber(back); else SwitchToFiber(orion_sched_fiber);
        if (orion_ms_replay_wanted(idx)) orion_ms_do_replay(idx);
    }
}

long long orion_task_spawn(void *clos, long long arg) {
    if (!orion_sched_fiber) {
        orion_sched_fiber = ConvertThreadToFiber(NULL);
        if (!orion_sched_fiber) orion_sched_fiber = GetCurrentFiber();
    }
    int idx = orion_task_alloc(clos, arg);
    orion_tasks[idx].stack_ctx = CreateFiber(ORION_TASK_STACK, orion_task_entry, (void *)(long long)idx);
    if (!orion_tasks[idx].stack_ctx) {
        orion_task_clear(idx);
        orion_task_stuck("there is no memory for one more task");
    }
    return task_number(idx);
}

long long orion_task_yield(void) {
    int me = task_here();
    if (me < 0) return 0;              /* not inside a task: nothing to park */
    orion_tasks[me].state = 1;
    SwitchToFiber(orion_sched_fiber);
    return 1;
}

/* Wake every sleeper whose deadline has passed. Returns the shortest remaining
 * wait in ms, or -1 when nobody is sleeping. */
static long long orion_sched_wake_due(void) {
    long long now = __orion_monotonic_ms();
    long long soonest = -1;
    orion_task_wake_waiters();
    for (int i = 0; i < ORION_MAX_TASKS; i++) {
        if (orion_tasks[i].state != 4) continue;
        if (orion_tasks[i].wake_ms <= now) {
            orion_tasks[i].state = 1;
        } else {
            long long left = orion_tasks[i].wake_ms - now;
            if (soonest < 0 || left < soonest) soonest = left;
        }
    }
    return soonest;
}

/* Run ready tasks round-robin until `until_idx` is done (or, with -1, until
 * nothing is ready). Returns the number of switches performed.
 *
 * A SLEEPING task does not hold the scheduler: when nothing is runnable but a
 * timer is pending, this sleeps ONCE for the shortest remaining wait and then
 * wakes whoever is due. That is what makes N tasks each waiting 100ms finish in
 * ~100ms instead of N*100ms - with plain `sleep_ms` inside a task, the whole
 * scheduler was parked in the OS. */
static long long orion_sched_drive(int until_idx) {
    long long switches = 0;
    for (;;) {
        if (until_idx >= 0 && orion_tasks[until_idx].state == 3) break;
        /* Asked once a round: asked again below, one that became due just then was ready
         * and nobody knew, and it stood until a socket's whole wait was out. */
        long long wait = orion_sched_wake_due();
        int ran = 0;
        for (int i = 0; i < ORION_MAX_TASKS; i++) {
            if (orion_tasks[i].state != 1) continue;
            orion_task_current = i;
            orion_tasks[i].state = 2;
            SwitchToFiber(orion_tasks[i].stack_ctx);
            orion_task_current = -1;
            ran = 1;
            switches++;
            if (until_idx >= 0 && orion_tasks[until_idx].state == 3) break;
        }
        if (!ran) {
            long long io = orion_sched_io_soonest();
            long long pr = orion_sched_proc_soonest();
            /* nothing runnable, no timers, nothing parked on: stop */
            if (wait <= 0 && io < 0 && pr < 0) break;
            long long budget = wait;
            if (budget <= 0 || (io >= 0 && io < budget)) budget = io;
            if (budget <= 0 || (pr >= 0 && pr < budget)) budget = pr;
            /* a child process has no fd to select on - while one is
             * watched, wake every 10 ms and ask the OS about it */
            if (pr >= 0 && budget > 10) budget = 10;
            if (io >= 0) orion_sched_poll_io(budget); else __orion_sleep_ms(budget);
            if (pr >= 0) orion_sched_poll_procs();
        }
    }
    return switches;
}

/* Park the current task until `ms` from now. Outside a task this is an ordinary
 * blocking sleep, so the same call is correct in both places. */
long long orion_task_sleep(long long ms) {
    int me = task_here();
    if (me < 0) {
        __orion_sleep_ms(ms);
        return 0;
    }
    orion_tasks[me].wake_ms = __orion_monotonic_ms() + (ms > 0 ? ms : 0);
    orion_tasks[me].state = 4;
    SwitchToFiber(orion_sched_fiber);
    return 1;
}

/* Park until `fd` is ready (readable, or writable when `want_write`), or `ms`
 * passes. 1 = ready, 0 = timed out. */
long long sock_wait_ready(long long fd, long long ms, long long want_write) {
    int me = task_here();
    if (me < 0) return orion_io_wait_blocking(fd, ms, (int)want_write);
    orion_tasks[me].wait_fd = fd;
    orion_tasks[me].wait_write = want_write ? 1 : 0;
    orion_tasks[me].wake_ms = __orion_monotonic_ms() + (ms > 0 ? ms : 0);
    orion_tasks[me].wait_ok = 0;
    orion_tasks[me].state = 5;
    SwitchToFiber(orion_sched_fiber);
    return orion_tasks[me].wait_ok;
}

/* Park until job `id` exits, or `ms` passes. 1 = exited, 0 = timed out. */
long long proc_wait_ready(long long id, long long ms) {
    if (orion_proc_poll((int)id)) return 1;
    int me = task_here();
    if (me < 0) return orion_proc_wait_blocking(id, ms);
    orion_tasks[me].wait_fd = id;
    orion_tasks[me].wake_ms = __orion_monotonic_ms() + (ms > 0 ? ms : 0);
    orion_tasks[me].wait_ok = 0;
    orion_tasks[me].state = 6;
    SwitchToFiber(orion_sched_fiber);
    return orion_tasks[me].wait_ok;
}

static void orion_task_release(int idx) {
    if (orion_tasks[idx].stack_ctx) DeleteFiber(orion_tasks[idx].stack_ctx);
    orion_tasks[idx].stack_ctx = NULL;
    orion_task_clear(idx);
}

#else
#include "orion_switch.c"
static task_place orion_sched_ctx;
static task_place orion_task_ctx[ORION_MAX_TASKS];
static char *orion_task_stack[ORION_MAX_TASKS];

/* The index arrives as makecontext's argument, the way CreateFiber passes it
 * on Windows. It used to be read from a global set in spawn - but makecontext
 * only PREPARES the context; the entry does not run until the scheduler
 * switches into it. Spawn several tasks before running any (a worker pool
 * does exactly that) and every one of them woke up believing it was the last
 * index spawned. They fought over one slot, and the pool went quiet after a
 * single round with nothing to show and nothing to report. */
static void orion_task_entry(int idx) {
    orion_tasks[idx].begun = 1;
    orion_tasks[idx].result = orion_call_one(orion_tasks[idx].clos, orion_tasks[idx].arg);
    orion_tasks[idx].result_held = orion_held(orion_tasks[idx].result);
    orion_tasks[idx].state = 3;
    task_switch(&orion_task_ctx[idx], &orion_sched_ctx);
}

long long orion_task_spawn(void *clos, long long arg) {
    int idx = orion_task_alloc(clos, arg);
    orion_task_stack[idx] = task_stack_new(ORION_TASK_STACK);
    if (!orion_task_stack[idx]) {
        orion_task_clear(idx);
        orion_task_stuck("there is no memory for one more task");
    }
    task_ready(&orion_task_ctx[idx], orion_task_stack[idx] + ORION_TASK_STACK, TASK_STACK_TOP, orion_task_entry, idx);
    return task_number(idx);
}

long long orion_task_yield(void) {
    int me = task_here();
    if (me < 0) return 0;
    orion_tasks[me].state = 1;
    task_switch(&orion_task_ctx[me], &orion_sched_ctx);
    return 1;
}

static long long orion_sched_wake_due(void) {
    long long now = __orion_monotonic_ms();
    long long soonest = -1;
    orion_task_wake_waiters();
    for (int i = 0; i < ORION_MAX_TASKS; i++) {
        if (orion_tasks[i].state != 4) continue;
        if (orion_tasks[i].wake_ms <= now) {
            orion_tasks[i].state = 1;
        } else {
            long long left = orion_tasks[i].wake_ms - now;
            if (soonest < 0 || left < soonest) soonest = left;
        }
    }
    return soonest;
}

static long long orion_sched_drive(int until_idx) {
    long long switches = 0;
    for (;;) {
        if (until_idx >= 0 && orion_tasks[until_idx].state == 3) break;
        /* Asked once a round: asked again below, one that became due just then was ready
         * and nobody knew, and it stood until a socket's whole wait was out. */
        long long wait = orion_sched_wake_due();
        int ran = 0;
        for (int i = 0; i < ORION_MAX_TASKS; i++) {
            if (orion_tasks[i].state != 1) continue;
            orion_task_current = i;
            orion_tasks[i].state = 2;
            task_switch(&orion_sched_ctx, &orion_task_ctx[i]);
            orion_task_current = -1;
            ran = 1;
            switches++;
            if (until_idx >= 0 && orion_tasks[until_idx].state == 3) break;
        }
        if (!ran) {
            long long io = orion_sched_io_soonest();
            long long pr = orion_sched_proc_soonest();
            /* nothing runnable, no timers, nothing parked on: stop.
             *
             * `pr` used to be missing here, and with it every task parked on
             * a CHILD PROCESS was invisible to this loop. finished_within()
             * put the task in state 6, the scheduler asked only about timers
             * and fds, heard nothing, and broke - abandoning every worker
             * mid-flight. A pool of eight started eight children, went quiet,
             * and reported nothing at all. The Windows branch had this right;
             * this one had never been made to match. */
            if (wait <= 0 && io < 0 && pr < 0) break;
            long long budget = wait;
            if (budget <= 0 || (io >= 0 && io < budget)) budget = io;
            if (budget <= 0 || (pr >= 0 && pr < budget)) budget = pr;
            /* a child process has no fd to select on - while one is
             * watched, wake every 10 ms and ask the OS about it */
            if (pr >= 0 && budget > 10) budget = 10;
            if (io >= 0) orion_sched_poll_io(budget); else __orion_sleep_ms(budget);
            if (pr >= 0) orion_sched_poll_procs();
        }
    }
    return switches;
}

long long orion_task_sleep(long long ms) {
    int me = task_here();
    if (me < 0) {
        __orion_sleep_ms(ms);
        return 0;
    }
    orion_tasks[me].wake_ms = __orion_monotonic_ms() + (ms > 0 ? ms : 0);
    orion_tasks[me].state = 4;
    task_switch(&orion_task_ctx[me], &orion_sched_ctx);
    return 1;
}

/* Park until `fd` is ready (readable, or writable when `want_write`), or `ms`
 * passes. 1 = ready, 0 = timed out. */
long long sock_wait_ready(long long fd, long long ms, long long want_write) {
    int me = task_here();
    if (me < 0) return orion_io_wait_blocking(fd, ms, (int)want_write);
    orion_tasks[me].wait_fd = fd;
    orion_tasks[me].wait_write = want_write ? 1 : 0;
    orion_tasks[me].wake_ms = __orion_monotonic_ms() + (ms > 0 ? ms : 0);
    orion_tasks[me].wait_ok = 0;
    orion_tasks[me].state = 5;
    task_switch(&orion_task_ctx[me], &orion_sched_ctx);
    return orion_tasks[me].wait_ok;
}

/* Park until job `id` exits, or `ms` passes. 1 = exited, 0 = timed out. */
long long proc_wait_ready(long long id, long long ms) {
    if (orion_proc_poll((int)id)) return 1;
    int me = task_here();
    if (me < 0) return orion_proc_wait_blocking(id, ms);
    orion_tasks[me].wait_fd = id;
    orion_tasks[me].wake_ms = __orion_monotonic_ms() + (ms > 0 ? ms : 0);
    orion_tasks[me].wait_ok = 0;
    orion_tasks[me].state = 6;
    task_switch(&orion_task_ctx[me], &orion_sched_ctx);
    return orion_tasks[me].wait_ok;
}

static void orion_task_release(int idx) {
    munmap(orion_task_stack[idx], ORION_TASK_STACK);
    orion_task_stack[idx] = NULL;
    orion_task_clear(idx);
}
#endif

#else
static void orion_task_release(int idx) { orion_task_clear(idx); }

/* The next task that has not begun, from its beginning to its end. 0 = there is none. */
static int orion_task_turn(void) {
    for (int i = 0; i < ORION_MAX_TASKS; i++) {
        if (orion_tasks[i].state != 1) continue;
        int under = orion_task_current;
        orion_task_current = i;
        orion_tasks[i].state = 2;
        orion_tasks[i].begun = 1;
        orion_tasks[i].result = orion_call_one(orion_tasks[i].clos, orion_tasks[i].arg);
        orion_tasks[i].result_held = orion_held(orion_tasks[i].result);
        orion_tasks[i].state = 3;
        orion_task_current = under;
        return 1;
    }
    return 0;
}

long long orion_task_spawn(void *clos, long long arg) { return task_number(orion_task_alloc(clos, arg)); }
#define TURNS_BEFORE_ANOTHER 1000
long long orion_task_yield(void) {
    int me = task_here();
    if (me < 0) return 0;
    if (orion_tasks[me].wake_ms < TURNS_BEFORE_ANOTHER) { orion_tasks[me].wake_ms++; return 0; }
    return orion_task_turn();
}
long long orion_task_pump(void) {
    task_not_in_turn();
    return orion_task_turn();
}
static void orion_sched_drive(int until_idx) {
    while ((until_idx < 0 || orion_tasks[until_idx].state != 3) && orion_task_turn()) {}
}
#endif

/* Drive until this task finishes, then take its result. A task is awaited
 * exactly once. */
long long orion_task_await(long long id) {
    task_not_in_turn();
    int idx = task_at(id);
    if (idx < 0) orion_task_stuck("this task has been awaited before, and its answer is given once; keep the answer in a name");
#ifdef __wasm__
    orion_sched_drive(idx);
#else
    int me = task_here();
    if (me < 0) {
        orion_sched_drive(idx);
    } else if (orion_tasks[idx].state != 3) {
        /* Only the scheduler's own stack may drive, so a task waits its turn. */
        orion_tasks[me].wait_fd = idx;
        orion_tasks[me].state = 7;
#ifdef _WIN32
        SwitchToFiber(orion_sched_fiber);
#else
        task_switch(&orion_task_ctx[me], &orion_sched_ctx);
#endif
    }
#endif
    if (orion_tasks[idx].state != 3) orion_task_stuck("this task can never finish: the tasks left all wait for each other");
    long long r = orion_tasks[idx].result;
    value_hand_over(orion_tasks[idx].result_held);
    orion_tasks[idx].result = orion_tasks[idx].result_held = 0;
    orion_task_release(idx);
    return r;
}

/* The same, and the answer lies in a slot, where `await` in orbs/tasks/async.or takes it as what it is. */
static struct { long long hash, size; char bytes[16]; } task_key = {0, 11, "task:answer"};
long long task_take(long long id) {
    orion_slot_store(task_key.bytes, orion_task_await(id), SLOT_POINTER);
    return 0;
}

/* Run every ready task to completion; returns how many finished. Results are
 * still collected with await. */
long long orion_task_run_all(void) {
    task_not_in_turn();
    if (orion_task_current >= 0) orion_task_stuck("run_all() inside a task would wait for the task itself; await the tasks you need");
    orion_sched_drive(-1);
    long long done = 0;
    for (int i = 0; i < ORION_MAX_TASKS; i++)
        if (orion_tasks[i].state == 3) done++;
    return done;
}

#ifndef __wasm__
/* One scheduler turn, never sleeping: wake what is due, give every ready
 * task one slice, poll io- and proc-parked tasks so they become ready for
 * the NEXT turn. This is the heartbeat for a loop that must keep doing its
 * own work (accepting connections) while detached tasks run - run_all()
 * would block it until every task finished. Returns tasks given a slice. */
long long orion_task_pump(void) {
    task_not_in_turn();
    if (orion_task_current >= 0) return orion_task_yield();
    orion_sched_wake_due();
    long long ran = 0;
    for (int i = 0; i < ORION_MAX_TASKS; i++) {
        if (orion_tasks[i].state != 1) continue;
        orion_task_current = i;
        orion_tasks[i].state = 2;
        /* This function sits below the #endif that closes the two scheduler
         * implementations, so the switch has to name both. It did not, and
         * `SwitchToFiber` is a Windows API: Linux and macOS could not build
         * the runtime at all. Each branch is the one its own driver uses. */
#ifdef _WIN32
        SwitchToFiber(orion_tasks[i].stack_ctx);
#else
        task_switch(&orion_sched_ctx, &orion_task_ctx[i]);
#endif
        orion_task_current = -1;
        ran++;
    }
    if (orion_sched_io_soonest() >= 0) orion_sched_poll_io(0);
    orion_sched_poll_procs();
    return ran;
}
#endif

long long orion_task_state(long long id) {
    int idx = task_at(id);
    return idx < 0 ? 0 : orion_tasks[idx].state;
}

/* Release every finished task nobody has awaited - the serve loop's
 * reaper for fire-and-forget connection tasks (their stacks and table
 * slots lived forever otherwise). ONLY for a loop that never awaits:
 * a finished task someone still intends to await would lose its
 * result here. */
long long orion_task_reap_finished(void) {
    task_not_in_turn();
    long long n = 0;
    for (int i = 0; i < ORION_MAX_TASKS; i++)
        if (orion_tasks[i].state == 3) { orion_task_release(i); n++; }
    return n;
}

/* Tasks nobody awaited hold their answers, and one that never began holds what
 * it was given. */
static void orion_tasks_let_go(void) {
    for (int i = 0; i < ORION_MAX_TASKS; i++)
        if (orion_tasks[i].state == 3 || (orion_tasks[i].state && !orion_tasks[i].begun)) orion_task_release(i);
}

long long orion_task_live_count(void) { return orion_task_live; }

#ifndef __wasm__
/* Requests IN FLIGHT - the serve loop's arena sweep waits for zero.
 * Task-live alone stopped meaning "quiet" with keep-alive: an idle
 * connection task parks between requests holding nothing alive (its
 * per-request locals are all assigned before read on the next turn),
 * so it must not block the sweep. The handler brackets each request
 * with inc/dec; cooperative scheduling makes the check race-free. */
static long long busy_reqs = 0;
long long orion_busy_inc(void) { return ++busy_reqs; }
long long orion_busy_dec(void) { if (busy_reqs > 0) busy_reqs--; return busy_reqs; }
long long orion_busy_count(void) { return busy_reqs; }

/* ---- Delimited continuations: the handler survives the resume --------
 *
 * `resume(v)` in an ordinary `handle` block is a return: control goes back
 * to the perform site and the handler's frame is GONE. So a handler can never do
 * anything after the continuation runs - not clean up, not inspect the result,
 * and certainly not resume a second time.
 *
 * Here the handler runs on ITS OWN FIBER, so it survives:
 *
 *   1. capture - snapshot the task's live stack from the perform point up to
 *                its base, and setjmp;
 *   2. handle  - switch to a fresh fiber and run the handler there;
 *   3. resume  - hand control back to the task and RETURN ITS RESULT to the
 *                handler when the rest of the task finishes.
 *
 * `resume_with(v)` therefore returns a value, which one-shot `resume` cannot.
 * The continuation is delimited by the TASK.
 *
 * A SECOND resume is refused, loudly. Replaying would mean putting the task's
 * stack back as it was at the perform point, and that invalidates the context
 * the OS parked the fiber at: the switch then lands on a stack whose saved
 * frame no longer describes it. That was measured, not assumed - the first
 * resume returns correctly, the second faulted at the switch. Getting past it
 * needs a context switcher of our own or per-resume stack copies with full
 * pointer relocation, and neither belongs in a half-built state.
 *
 * WINDOWS ONLY for now (fibers). Elsewhere this reports -1 rather than
 * pretending: an untested ucontext version of something this delicate would be
 * worse than an honest refusal.
 */
typedef struct {
    jmp_buf ctx;
    char *lo;
    size_t len;
    char *snap;
    size_t snap_cap;
    void *handler_fiber;
    void *handler_clos;
    long long handler_arg;
    long long handler_result, handler_held;
    long long resume_in;
    int resume_pending;
    int ran_once;
    int replay;
    int active;
} orion_ms_slot;

static orion_ms_slot orion_ms[ORION_MAX_TASKS];
static char *orion_task_base[ORION_MAX_TASKS];
static int orion_ms_serving = -1;   /* which task the running handler serves */

#if defined(_WIN32)
/* `spawn` in orbs/tasks/async.or has a task answer with a list of one, so that it may answer with anything. Here
 * the one in it is a number, which is all a handler knows of. */
static long long *orion_ms_answer(int idx) {
    long long *one = (long long *)(uintptr_t)orion_tasks[idx].result + 2;
    if (orion_held(*one)) orion_task_stuck("a task that asks a handler answers with a number");
    return one;
}

static void __stdcall orion_ms_handler_entry(void *param) {
    int idx = (int)(long long)param;
    orion_ms_serving = idx;
    orion_ms[idx].handler_result = orion_call_one(orion_ms[idx].handler_clos, orion_ms[idx].handler_arg);
    orion_ms[idx].handler_held = orion_held(orion_ms[idx].handler_result);
    orion_ms_serving = -1;
    /* The handler is done. If it never resumed, the task is still parked at the
     * perform point and must come back with the handler's own value. If it did
     * resume, the task already finished, so hand control to the scheduler. */
    int resumed = orion_ms[idx].ran_once;
    orion_ms[idx].handler_fiber = NULL;
    orion_ms[idx].active = 0;
    if (!resumed) {
        /* Never resumed: the task is still parked at the perform point and the
         * handler's value is what that point yields. */
        SwitchToFiber(orion_tasks[idx].stack_ctx);
    } else {
        /* It resumed, so the continuation already ran and the task is done. In
         * a delimited handler the HANDLER's value is the value of the handled
         * computation, so it replaces the continuation's own result: the
         * handler is the outer expression, not a callback. */
        *orion_ms_answer(idx) = orion_ms[idx].handler_result;
    }
    for (;;) SwitchToFiber(orion_sched_fiber);
}

/* Called from INSIDE a task: run `handler` with `arg`, letting it resume this
 * point any number of times. Returns whatever the perform site should see. */
long long orion_ms_perform(void *handler_clos, long long arg) {
    int idx = task_here();
    if (idx < 0) return value_hand_over(orion_call_one(handler_clos, arg));   /* not in a task */
    volatile char marker = 0;
    orion_ms_slot *m = &orion_ms[idx];
    m->lo = (char *)&marker;
    if (orion_task_base[idx] <= m->lo) return value_hand_over(orion_call_one(handler_clos, arg));
    m->len = (size_t)(orion_task_base[idx] - m->lo);
    if (m->len > m->snap_cap) {
        free(m->snap);
        m->snap = (char *)malloc(m->len);
        m->snap_cap = m->snap ? m->len : 0;
        if (!m->snap) return value_hand_over(orion_call_one(handler_clos, arg));
    }
    memcpy(m->snap, m->lo, m->len);
    m->handler_clos = handler_clos;
    m->handler_arg = arg;
    m->ran_once = 0;
    m->replay = 0;
    m->resume_pending = 0;
    m->active = 1;
    if (setjmp(m->ctx) == 0) {
        m->handler_fiber = CreateFiber(ORION_TASK_STACK, orion_ms_handler_entry, (void *)(long long)idx);
        if (!m->handler_fiber) { m->active = 0; return value_hand_over(orion_call_one(handler_clos, arg)); }
        SwitchToFiber(m->handler_fiber);
        /* Back without a longjmp: either the first resume, or the handler
         * finished without resuming at all. */
        if (m->resume_pending) { m->resume_pending = 0; return m->resume_in; }
        value_hand_over(m->handler_held);
        return m->handler_result;
    }
    /* Back via longjmp: a LATER resume replayed the snapshot. */
    m->resume_pending = 0;
    return m->resume_in;
}

/* Called from inside a handler started by orion_ms_perform. Runs the rest of
 * the task with `v` and returns what the task produced. */
long long orion_ms_resume(long long v) {
    int idx = orion_ms_serving;
    if (idx < 0 || !orion_ms[idx].active) return 0;
    orion_ms_slot *m = &orion_ms[idx];
    if (m->ran_once) {
        /* ONE resume per capture. A second one would have to put the task's
         * stack back the way it was at the perform point - and restoring it
         * invalidates the very context the OS parked that fiber at, so the
         * switch lands on a stack whose saved frame no longer describes it.
         * (Measured, not assumed: the first resume works and returns the
         * continuation's result; the second faulted at the switch.)
         *
         * Doing better needs a context switcher of our own, or per-resume stack
         * COPIES with every frame pointer relocated. Neither is something to
         * half-build, so this says no instead of corrupting the process. */
        fprintf(stderr, "orion: resume_with called twice for one `ask` - the continuation is one-shot (see orbs/tasks)\n");
        return -1;
    }
    m->resume_in = v;
    m->resume_pending = 1;
    m->ran_once = 1;
    orion_tasks[idx].state = 2;
    SwitchToFiber(orion_tasks[idx].stack_ctx);
    orion_ms_serving = idx;
    return *orion_ms_answer(idx);
}

long long orion_ms_supported(void) { return 1; }
#else
long long orion_ms_perform(void *handler_clos, long long arg) {
    (void)handler_clos; (void)arg;
    return -1;
}
long long orion_ms_resume(long long v) { (void)v; return -1; }
long long orion_ms_supported(void) { return 0; }
#endif

/* Accessors the task entry needs (it is defined above this block). */
void orion_ms_set_base(int idx, char *base) { orion_task_base[idx] = base; }
void *orion_ms_handler_of(int idx) { return orion_ms[idx].handler_fiber; }
long long orion_ms_replay_wanted(int idx) { return orion_ms[idx].replay ? 1 : 0; }
void orion_ms_do_replay(int idx) {
    orion_ms[idx].replay = 0;
    longjmp(orion_ms[idx].ctx, 1);
}

/* ---- TCP: the `net` orb's floor. ------------------------------------------
 * Plain synchronous sockets, handles as i64. The ORB carries the `uses net`
 * contracts; the scoped-resource story (a handler owning the socket's
 * lifetime) is language-level sugar on top of these. POSIX half mirrors the
 * Windows half; both return -1 for failure, and tcp_recv returns "" at EOF. */
#ifdef _WIN32
static int orion_net_up = 0;
static void orion_net_init(void) {
    if (orion_net_up) return;
    WSADATA w; WSAStartup(MAKEWORD(2, 2), &w);
    /* Ask Windows for a millisecond clock. Without it the scheduler tick
     * is 15.6 ms, and EVERY wait shorter than that is 15.6 ms - so a
     * server polling its listener for "one millisecond" spends a whole
     * frame not looking at the connections it already has. It measured
     * exactly that: 5 ms of real work per request and a 15.6 ms floor.
     *
     * The window layer already does this for games; a headless server
     * never opens a window and was left on the slow clock. Loaded at run
     * time so a build that never touches sockets never touches winmm. */
    {
        HMODULE mm = LoadLibraryA("winmm.dll");
        if (mm) {
            typedef unsigned int (WINAPI *OrTbpFn)(unsigned int);
            OrTbpFn tbp = (OrTbpFn)GetProcAddress(mm, "timeBeginPeriod");
            if (tbp) tbp(1);
        }
    }
    orion_net_up = 1;
}
#define ORION_BADSOCK INVALID_SOCKET
#define orion_closesock closesocket
typedef SOCKET orion_sock_t;
static void orion_sock_nonblock(orion_sock_t s, int on) {
    u_long m = on ? 1 : 0;
    ioctlsocket(s, FIONBIO, &m);
}
#else
#include <sys/socket.h>
#include <netinet/in.h>
#include <arpa/inet.h>
#include <netdb.h>
#include <unistd.h>
#include <fcntl.h>
#include <errno.h>
static void orion_net_init(void) {}
#define ORION_BADSOCK (-1)
#define orion_closesock close
typedef int orion_sock_t;
static void orion_sock_nonblock(orion_sock_t s, int on) {
    int f = fcntl(s, F_GETFL, 0);
    if (f < 0) return;
    fcntl(s, F_SETFL, on ? (f | O_NONBLOCK) : (f & ~O_NONBLOCK));
}
#endif
/* A line is for the program that opened it. One it starts would keep it open, and the port taken, after it. */
static orion_sock_t orion_sock_own(orion_sock_t s) {
    if (s == ORION_BADSOCK) return s;
#ifdef _WIN32
    SetHandleInformation((HANDLE)s, HANDLE_FLAG_INHERIT, 0);
#else
    fcntl(s, F_SETFD, FD_CLOEXEC);
#endif
    return s;
}

static long long tcp_listen_at(long long port, unsigned long from) {
    orion_net_init();
    orion_sock_t s = orion_sock_own(socket(AF_INET, SOCK_STREAM, 0));
    if (s == ORION_BADSOCK) return -1;
#ifndef _WIN32
    /* On Windows this lets two programs listen on one port, and neither knows. There a port
     * that was just let go can be taken again without it. */
    int yes = 1;
    setsockopt(s, SOL_SOCKET, SO_REUSEADDR, (const char *)&yes, sizeof(yes));
#endif
    struct sockaddr_in a;
    memset(&a, 0, sizeof(a));
    a.sin_family = AF_INET;
    a.sin_addr.s_addr = htonl(from);
    a.sin_port = htons((unsigned short)port);
    if (bind(s, (struct sockaddr *)&a, sizeof(a)) != 0) { orion_closesock(s); return -1; }
    /* Backlog 8 deadlocked a single-process demo the moment ten clients
     * connected before the acceptor got a turn: the ninth connect() blocked,
     * and a blocked connect holds the whole scheduler. 128 is what a server
     * that means it asks for. */
    if (listen(s, 128) != 0) { orion_closesock(s); return -1; }
    return (long long)s;
}
long long tcp_listen(long long port) { return tcp_listen_at(port, INADDR_LOOPBACK); }

long long tcp_accept(long long listener) {
    orion_sock_t c = orion_sock_own(accept((orion_sock_t)listener, NULL, NULL));
    if (c == ORION_BADSOCK) return -1;
    return (long long)c;
}

long long tcp_connect(const char *host, long long port) {
    orion_net_init();
    orion_sock_t s = orion_sock_own(socket(AF_INET, SOCK_STREAM, 0));
    if (s == ORION_BADSOCK) return -1;
    struct sockaddr_in a;
    memset(&a, 0, sizeof(a));
    a.sin_family = AF_INET;
    a.sin_port = htons((unsigned short)port);
    inet_pton(AF_INET, host && host[0] ? host : "127.0.0.1", &a.sin_addr);
    if (connect(s, (struct sockaddr *)&a, sizeof(a)) != 0) { orion_closesock(s); return -1; }
    return (long long)s;
}

/* connect() with a deadline. `accept` and `recv` could already give up, but
 * connect could not - and a blocking connect parks the whole PROCESS, so one
 * task waiting on a full listen backlog froze every other task with it. This
 * one goes non-blocking, waits for writability, and returns -1 on timeout so
 * the caller can sleep_task and try again. The socket is put back into
 * blocking mode on success, so everything downstream is unchanged. */
long long tcp_connect_wait(const char *host, long long port, long long ms) {
    if (ms <= 0) return tcp_connect(host, port);
    orion_net_init();
    orion_sock_t s = orion_sock_own(socket(AF_INET, SOCK_STREAM, 0));
    if (s == ORION_BADSOCK) return -1;
    struct sockaddr_in a;
    memset(&a, 0, sizeof(a));
    a.sin_family = AF_INET;
    a.sin_port = htons((unsigned short)port);
    inet_pton(AF_INET, host && host[0] ? host : "127.0.0.1", &a.sin_addr);
    orion_sock_nonblock(s, 1);
    if (connect(s, (struct sockaddr *)&a, sizeof(a)) == 0) {
        orion_sock_nonblock(s, 0);
        return (long long)s;
    }
#ifdef _WIN32
    if (WSAGetLastError() != WSAEWOULDBLOCK) { orion_closesock(s); return -1; }
#else
    if (errno != EINPROGRESS) { orion_closesock(s); return -1; }
#endif
    /* Wait for writability THROUGH the scheduler: inside a task this parks
     * only that task. Waiting here with a plain select is what turned 300
     * clients into a twenty-minute serial queue. */
    if (!sock_wait_ready((long long)s, ms, 1)) { orion_closesock(s); return -1; }
    int err = 0;
#ifdef _WIN32
    int elen = (int)sizeof(err);
#else
    socklen_t elen = sizeof(err);
#endif
    if (getsockopt(s, SOL_SOCKET, SO_ERROR, (char *)&err, &elen) != 0 || err != 0) {
        orion_closesock(s);
        return -1;
    }
    orion_sock_nonblock(s, 0);
    return (long long)s;
}

/* Binary-safe send: the length comes from the orion text HEADER, not
 * strlen, so a JPEG's null bytes survive. What a file server sends with. */
long long tcp_send_len(long long conn, const char *data) {
    if (!data) return 0;
    long long n = ((const long long *)data)[-1];
    long long sent = 0;
    while (sent < n) {
        int r = send((orion_sock_t)conn, data + sent, (int)(n - sent), 0);
        if (r <= 0) return -1;
        sent += r;
    }
    return sent;
}

long long tcp_send(long long conn, const char *data) {
    if (!data) return 0;
    long long n = (long long)strlen(data);
    long long sent = 0;
    while (sent < n) {
        int r = send((orion_sock_t)conn, data + sent, (int)(n - sent), 0);
        if (r <= 0) return -1;
        sent += r;
    }
    return sent;
}

const char *tcp_recv(long long conn, long long maxlen) {
    if (maxlen <= 0) maxlen = 4096;
    if (maxlen > 1 << 20) maxlen = 1 << 20;
    char *buf = (char *)malloc((size_t)maxlen);
    if (!buf) return orion_text_empty();
    int r = recv((orion_sock_t)conn, buf, (int)maxlen, 0);
    if (r <= 0) { free(buf); return orion_text_empty(); }
    char *out = orion_text_alloc((long long)r);
    memcpy(out, buf, (size_t)r);
    out[r] = 0;
    free(buf);
    return out;
}

/* What has come, straight into `to`: how much, or 0 at the end and at a fault. */
long long tcp_recv_into(long long conn, char *to, long long most) {
    int r = recv((orion_sock_t)conn, to, (int)most, 0);
    return r > 0 ? r : 0;
}

long long tcp_close(long long h) {
    if (h >= 0) orion_closesock((orion_sock_t)h);
    return 0;
}

/* ---- UDP: the datagram floor a game's netcode stands on --------------------
 * Connectionless: one socket per side, no accept. A UDP socket is a socket -
 * sock_wait_ready parks a task on it exactly like TCP. A datagram is a text of
 * any bytes, zeros too. */

/* udp_open(port) -> a bound UDP socket, or -1. Port 0 picks an ephemeral
 * one (read it back with sock_local_port). */
long long udp_open(long long port) {
    orion_net_init();
    orion_sock_t s = orion_sock_own(socket(AF_INET, SOCK_DGRAM, 0));
    if (s == (orion_sock_t)-1) return -1;
    struct sockaddr_in a;
    memset(&a, 0, sizeof a);
    a.sin_family = AF_INET;
    a.sin_addr.s_addr = htonl(INADDR_ANY);
    a.sin_port = htons((unsigned short)port);
    if (bind(s, (struct sockaddr *)&a, sizeof a) != 0) { orion_closesock(s); return -1; }
    return (long long)s;
}

/* udp_send_to(sock, host, port, data) -> bytes sent, or -1. */
long long udp_send_to(long long sock, const char *host, long long port, const char *data) {
    struct sockaddr_in a;
    memset(&a, 0, sizeof a);
    a.sin_family = AF_INET;
    a.sin_port = htons((unsigned short)port);
    if (inet_pton(AF_INET, host, &a.sin_addr) != 1) return -1;
    size_t n = (size_t)orion_tlen_c(data);
    return (long long)sendto((orion_sock_t)sock, data, (int)n, 0,
                             (struct sockaddr *)&a, sizeof a);
}

/* One datagram as text ("" when nothing there). The sender's "ip:port" is
 * readable right after via udp_last_sender - what a server keys clients by. */
static ORION_TLS char orion_udp_sender[64];
const char *udp_recv_from(long long sock, long long maxlen) {
    if (maxlen <= 0) maxlen = 4096;
    if (maxlen > 1 << 16) maxlen = 1 << 16;
    char *buf = (char *)malloc((size_t)maxlen);
    if (!buf) return orion_text_empty();
    struct sockaddr_in a;
    socklen_t alen = sizeof a;
    int r = recvfrom((orion_sock_t)sock, buf, (int)maxlen, 0,
                     (struct sockaddr *)&a, &alen);
    if (r <= 0) { free(buf); orion_udp_sender[0] = 0; return orion_text_empty(); }
    char ip[46];
    if (!inet_ntop(AF_INET, &a.sin_addr, ip, sizeof ip)) ip[0] = 0;
    snprintf(orion_udp_sender, sizeof orion_udp_sender, "%s:%d", ip, (int)ntohs(a.sin_port));
    char *out = orion_text_alloc((long long)r);
    memcpy(out, buf, (size_t)r);
    out[r] = 0;
    free(buf);
    return out;
}

const char *udp_last_sender(void) {
    char *out = orion_text_alloc((long long)strlen(orion_udp_sender));
    strcpy(out, orion_udp_sender);
    return out;
}

/* The port a socket actually bound to - what listen(0)/udp_open(0) picked. */
long long sock_local_port(long long sock) {
    struct sockaddr_in a;
    socklen_t len = sizeof a;
    if (getsockname((orion_sock_t)sock, (struct sockaddr *)&a, &len) != 0) return -1;
    return (long long)ntohs(a.sin_port);
}

/* What orbs/net stands on. A page has these too, there with nothing behind the sockets,
 * while a program that uses `net` is refused when it is built for one. `wire_door` is for
 * whoever can reach this computer. */
long long tcp_set_timeout(long long sock, long long ms);
long long wire_door(long long port) { return tcp_listen_at(port, INADDR_ANY); }
long long wire_accept(long long door) { return tcp_accept(door); }
long long wire_say(long long sock, const char *data) { return tcp_send_len(sock, data); }
const char *wire_hear(long long sock, long long most) { return tcp_recv(sock, most); }
long long wire_close(long long sock) { return tcp_close(sock); }
long long wire_patience(long long sock, long long ms) { return tcp_set_timeout(sock, ms); }
long long wire_ready(long long sock, long long ms, long long to_send) { return sock_wait_ready(sock, ms, to_send); }
long long wire_open(long long port) { return udp_open(port); }
long long wire_post(long long sock, const char *host, long long port, const char *data) { return udp_send_to(sock, host, port, data); }
const char *wire_next(long long sock, long long most) { return udp_recv_from(sock, most); }
const char *wire_sender(void) { return udp_last_sender(); }
long long wire_port(long long sock) { return sock_local_port(sock); }

/* A name is looked up, and a line opened to it, while the program goes on. Port 0 only looks
 * up. Whoever comes last of the two, the thread and the program, lets go of it. */
typedef struct { char host[256]; long long port, answer; int state; } wire_call_t; /* 0 on its way, 1 done, 2 given up */
static void wire_call_ends(wire_call_t *call) {
    int was = 0;
    if (__atomic_compare_exchange_n(&call->state, &was, 1, 0, __ATOMIC_ACQ_REL, __ATOMIC_ACQUIRE)) return;
    if (call->port && call->answer >= 0) tcp_close(call->answer);
    free(call);
}
static void wire_call_runs(wire_call_t *call) {
    struct addrinfo how, *found = NULL;
    memset(&how, 0, sizeof how);
    how.ai_family = AF_INET;
    call->answer = -2;
    if (getaddrinfo(call->host, NULL, &how, &found) == 0 && found) {
        struct sockaddr_in to = *(struct sockaddr_in *)found->ai_addr;
        if (!call->port) call->answer = (long long)ntohl(to.sin_addr.s_addr);
        else {
            orion_sock_t s = orion_sock_own(socket(AF_INET, SOCK_STREAM, 0));
            to.sin_port = htons((unsigned short)call->port);
            if (s != ORION_BADSOCK && connect(s, (struct sockaddr *)&to, sizeof to) == 0) call->answer = (long long)s;
            else if (s != ORION_BADSOCK) orion_closesock(s);
        }
    }
    if (found) freeaddrinfo(found);
    wire_call_ends(call);
}
#if defined(_WIN32)
static DWORD WINAPI wire_call_entry(LPVOID call) { wire_call_runs((wire_call_t *)call); return 0; }
static int wire_call_start(wire_call_t *call) {
    HANDLE thread = CreateThread(NULL, 0, wire_call_entry, call, 0, NULL);
    if (thread) CloseHandle(thread);
    return thread != NULL;
}
#else
static void *wire_call_entry(void *call) { wire_call_runs((wire_call_t *)call); return NULL; }
static int wire_call_start(wire_call_t *call) {
    pthread_t thread;
    if (NO_THREADS || pthread_create(&thread, NULL, wire_call_entry, call) != 0) return 0;
    pthread_detach(thread);
    return 1;
}
#endif
long long wire_call(const char *host, long long port) {
    wire_call_t *call = (wire_call_t *)calloc(1, sizeof *call);
    if (!call) return 0;
    orion_net_init();
    snprintf(call->host, sizeof call->host, "%s", host);
    call->port = port;
    if (!wire_call_start(call)) wire_call_runs(call);
    return (long long)(intptr_t)call;
}
/* The line, or the address as a number; -1 while it is on its way, and -2 if there is none.
 * After anything but -1 the call is no more. */
long long wire_called(long long it) {
    wire_call_t *call = (wire_call_t *)(intptr_t)it;
    if (__atomic_load_n(&call->state, __ATOMIC_ACQUIRE) == 0) return -1;
    long long answer = call->answer;
    free(call);
    return answer;
}
void wire_give_up(long long it) {
    wire_call_t *call = (wire_call_t *)(intptr_t)it;
    int was = 0;
    if (__atomic_compare_exchange_n(&call->state, &was, 2, 0, __ATOMIC_ACQ_REL, __ATOMIC_ACQUIRE)) return;
    if (call->port && call->answer >= 0) tcp_close(call->answer);
    free(call);
}
/* This computer's own address on the net it goes out by, as a number, or -1. Nothing is sent. */
long long wire_home(void) {
    orion_net_init();
    orion_sock_t s = orion_sock_own(socket(AF_INET, SOCK_DGRAM, 0));
    if (s == ORION_BADSOCK) return -1;
    struct sockaddr_in a;
    socklen_t len = sizeof a;
    memset(&a, 0, sizeof a);
    a.sin_family = AF_INET;
    a.sin_port = htons(9);
    inet_pton(AF_INET, "192.0.2.1", &a.sin_addr);
    long long home = -1;
    if (connect(s, (struct sockaddr *)&a, sizeof a) == 0 && getsockname(s, (struct sockaddr *)&a, &len) == 0) home = (long long)ntohl(a.sin_addr.s_addr);
    orion_closesock(s);
    return home;
}
long long page_wire_open(const char *address) { (void)address; return -1; }
long long page_wire_state(long long line) { (void)line; return 2; }
long long page_wire_send(long long line, long long place, const char *data) { (void)line; (void)place; (void)data; return -1; }
long long page_wire_from(long long line) { (void)line; return 0; }
const char *page_wire_next(long long line) { (void)line; return orion_text_empty(); }

#endif

/* ---- Values as bytes (orbs/data) ------------------------------------------
 * A packed value is a text of bytes: the mark, a hash of the shape of its type, a
 * hash of what follows, and then the fields one after the other, least byte first
 * and with nothing between. The compiler writes a function for each type that puts
 * and takes the fields in order. A reader that comes to the end stops giving, so
 * bytes from anywhere can be read: `config_done` says whether all was as it should. */
#define PACK_MARK "\2OrionP1"
#define PACK_HEAD 24
static ORION_TLS struct { char *bytes; size_t used, room; } packing;
static ORION_TLS struct { const unsigned char *at, *end; int broken; long long held; } unpacking;
/* While a text is read `as result Game`, a field that is not what its type asks for is an error and no stop. */
static ORION_TLS struct { int on; char *why; } softly;
static int config_refused(const char *asked, const char *given) {
    if (!softly.on) return 0;
    if (!softly.why) {
        size_t n = strlen(asked) + strlen(given) + 8;
        softly.why = malloc(n);
        if (softly.why) snprintf(softly.why, n, "%s is no %s", given, asked);
    }
    unpacking.broken = 1;
    return 1;
}
long long config_softly(void) {
    if (!softly.on) {
        free(softly.why);
        softly.why = NULL;
    }
    softly.on++;
    return 0;
}
const char *config_why(void) {
    const char *said = orion_text_from_c(softly.why ? softly.why : "this was packed, and does not hold what it should");
    free(softly.why);
    softly.why = NULL;
    return said;
}
/* What was refused since `config_softly`, for orbs/data, or "". */
const char *config_refusal(void) {
    if (softly.on) softly.on--;
    return softly.why ? config_why() : orion_text_empty();
}

static unsigned long long pack_hash(const char *bytes, size_t n) {
    unsigned long long hash = 14695981039346656037ULL, word;
    for (; n >= 8; bytes += 8, n -= 8) {
        memcpy(&word, bytes, 8);
        hash = (hash ^ word) * 1099511628211ULL;
        hash ^= hash >> 29;
    }
    for (; n > 0; bytes++, n--) hash = (hash ^ (unsigned char)*bytes) * 1099511628211ULL;
    return hash ^ hash >> 32;
}

static void pack_room(size_t n) {
    if (packing.room - packing.used < n) {
        size_t room = (packing.room + n) * 2 + 256;
        char *wider = (char *)realloc(packing.bytes, room);
        if (!wider) { fprintf(stderr, "orion: out of memory\n"); exit(1); }
        packing.bytes = wider;
        packing.room = room;
    }
}

static void pack_bytes(const void *from, size_t n) {
    pack_room(n);
    memcpy(packing.bytes + packing.used, from, n);
    packing.used += n;
}

/* `source` with `now` in the place of what stands from `from` until `upto`, copied once. */
const char *text_with(const char *source, long long from, long long upto, const char *now) {
    long long n = orion_tlen_c(source), more = orion_tlen_c(now);
    char *out = orion_text_alloc(from + more + n - upto);
    memcpy(out, source, (size_t)from);
    memcpy(out + from, now, (size_t)more);
    memcpy(out + from + more, source + upto, (size_t)(n - upto));
    return out;
}

/* How far two texts are the same from the first, and from the last down to `from`. Large steps first: memcmp reads many bytes at a time. */
long long text_same_first(const char *a, const char *b) {
    long long na = orion_tlen_c(a), nb = orion_tlen_c(b), least = na < nb ? na : nb, same = 0;
    for (long long step = 4096; step; step /= 8)
        while (same + step <= least && memcmp(a + same, b + same, (size_t)step) == 0) same += step;
    return same;
}
long long text_same_last(const char *a, const char *b, long long from) {
    long long na = orion_tlen_c(a), nb = orion_tlen_c(b), least = (na < nb ? na : nb) - from, same = 0;
    for (long long step = 4096; step; step /= 8)
        while (same + step <= least && memcmp(a + na - same - step, b + nb - same - step, (size_t)step) == 0) same += step;
    return same;
}

long long config_begin(const char *shape) {
    unsigned long long head[2] = {pack_hash(shape, (size_t)orion_tlen_c(shape)), 0};
    packing.used = 0;
    pack_bytes(PACK_MARK, 8);
    pack_bytes(head, 16);
    return 0;
}
/* Most of what is packed is one number after another, so each is written as a whole word and the next begins inside it. */
long long config_put(long long word, long long width) {
    pack_room(8);
    memcpy(packing.bytes + packing.used, &word, 8);
    packing.used += (size_t)width;
    return 0;
}
long long config_put_real(double value, long long width) {
    float narrow = (float)value;
    pack_room(8);
    if (width == 4) memcpy(packing.bytes + packing.used, &narrow, 4); else memcpy(packing.bytes + packing.used, &value, 8);
    packing.used += width == 4 ? 4 : 8;
    return 0;
}
long long config_put_text(const char *text) {
    long long n = orion_tlen_c(text);
    pack_bytes(&n, 4);
    pack_bytes(text, (size_t)n);
    return 0;
}
/* A list whose items are numbers, or records of nothing else, in one go where it lies as `widths` says (flat_widths in
 * orbs/orion_ast_to_ir): the same bytes as one by one. 0 when it does not, and then nothing is written. */
typedef struct { int from, bytes; } pack_run;
static int pack_lies(long long shape, int at, const char **widths, pack_run *runs, int n) {
    if (shape >= SHAPE_RECORD) {
        const long long *fields = record_shape(shape) + 2;
        for (long long i = 0; i < fields[-1] && n >= 0; i++) n = pack_lies(fields[i * 2], at + (int)fields[i * 2 + 1], widths, runs, n);
        return n;
    }
    char wants = *(*widths);
    if (!wants) return -1;
    (*widths)++;
    int bytes = wants == 'r' ? 4 : wants - '0';
    if ((wants == 'r') != (shape == SHAPE_F32) || bytes > shape_bytes(shape)) return -1;
    if (n && runs[n - 1].from + runs[n - 1].bytes == at) runs[n - 1].bytes += bytes;
    else runs[n++] = (pack_run){at, bytes};
    return n;
}
long long config_put_list(void *items, const char *widths) {
    const long long *list = (const long long *)items;
    long long shape = list_shape(list), n = list[1], step = shape_bytes(shape), each = 0;
    pack_run runs[40];
    int many = 0;
    if (n) {
        if ((*widths == ':') != (shape >= SHAPE_RECORD)) return 0;
        if (*widths == ':') widths++;
        many = pack_lies(shape, 0, &widths, runs, 0);
        if (many < 0 || *widths) return 0;
    }
    for (int k = 0; k < many; k++) each += runs[k].bytes;
    config_put(n, 4);
    const char *from = (const char *)(list + 2);
    if (many == 1 && each == step) { pack_bytes(from, (size_t)(n * step)); return 1; }
    pack_room((size_t)(n * each));
    char *to = packing.bytes + packing.used;
    for (long long i = 0; i < n; i++, from += step)
        for (int k = 0; k < many; k++) { memcpy(to, from + runs[k].from, (size_t)runs[k].bytes); to += runs[k].bytes; }
    packing.used += (size_t)(n * each);
    return 1;
}
const char *config_end(void) {
    unsigned long long hash = pack_hash(packing.bytes + PACK_HEAD, packing.used - PACK_HEAD);
    memcpy(packing.bytes + 16, &hash, 8);
    char *out = orion_text_alloc((long long)packing.used);
    memcpy(out, packing.bytes, packing.used);
    out[packing.used] = 0;
    free(packing.bytes);
    memset(&packing, 0, sizeof packing);
    return out;
}

static void pack_let_go(void) {
    long long held = unpacking.held;
    unpacking.held = 0;
    if (held) orion_drop(held);
}

/* The text is held until `config_done`, for the program may be through with it.
 * 0 when the bytes were packed for the shape, 1 when they are no packed value, 2
 * when they were packed for another type and 3 when they have been changed. */
long long config_open(const char *packed, const char *shape) {
    size_t n = (size_t)orion_tlen_c(packed);
    unsigned long long head[2];
    if (n < PACK_HEAD || memcmp(packed, PACK_MARK, 8) != 0) return 1;
    memcpy(head, packed + 8, 16);
    if (head[0] != pack_hash(shape, (size_t)orion_tlen_c(shape))) return 2;
    if (head[1] != pack_hash(packed + PACK_HEAD, n - PACK_HEAD)) return 3;
    pack_let_go();
    unpacking.held = (long long)(uintptr_t)packed;
    orion_hold(unpacking.held);
    unpacking.at = (const unsigned char *)packed + PACK_HEAD;
    unpacking.end = (const unsigned char *)packed + n;
    unpacking.broken = 0;
    return 0;
}
static int pack_take(void *to, long long n) {
    if (n > unpacking.end - unpacking.at) { unpacking.broken = 1; unpacking.at = unpacking.end; return 0; }
    memcpy(to, unpacking.at, (size_t)n);
    unpacking.at += n;
    return 1;
}
/* ---- Values that are made up, for a test that takes something (`orbit test`) ----
 * `define test_pay(h: Hero, price: number)` is called a hundred times. What would unpack a
 * value is given numbers by chance instead, the smallest first. All that was drawn is told
 * before the call: with a shorter or smaller row of it in ORION_TRIES the same test is
 * called once more, and so `orbit test` finds the simplest value that it falls for. */
#define TRIES_MOST 4096
#define TRIES_WANTED 100
static struct {
    int on, is_given;
    long long begun, made, size, at, count, drawn[TRIES_MOST];
    unsigned long long chance;
} tries;
static unsigned long long tries_chance(void) {
    unsigned long long x = tries.chance += 0x9E3779B97F4A7C15ULL;
    x = (x ^ x >> 30) * 0xBF58476D1CE4E5B9ULL;
    x = (x ^ x >> 27) * 0x94D049BB133111EBULL;
    return x ^ x >> 31;
}
/* A number below `most`; 0 is the simplest there is. */
static long long tries_draw(long long most) {
    long long drawn = 0;
    if (tries.is_given) return tries.at < tries.count ? tries.drawn[tries.at++] % most : 0;
    if (tries.count >= TRIES_MOST) return 0;
    /* Past this the rest is as small as can be, so that a tree of trees has an end. */
    if (tries.count < 40 + tries.size * 10) drawn = (long long)(tries_chance() % (unsigned long long)most);
    return tries.drawn[tries.count++] = drawn;
}
/* 0, 1, -1, 2, -2 ..: small ones mostly, and now and then a large one. */
static long long tries_whole(long long width) {
    long long bytes = width < 0 ? -width : width, both = width < 0 || bytes == 8, last = 2000000;
    if (bytes < 4) last = (1LL << (bytes * 8)) - 1;
    long long most = !tries.is_given && tries_chance() % 8 ? 2 + tries.size * 2 : last + 1;
    long long drawn = tries_draw(most > last ? last + 1 : most);
    return !both ? drawn : drawn & 1 ? drawn / 2 + 1 : -(drawn / 2);
}
static double tries_real(void) {
    static const double rest[] = {0, 0.5, 0.25, 0.1, 0.999};
    double whole = (double)tries_whole(8);
    return whole + rest[tries_draw(5)];
}
static const char *tries_text(void) {
    static const char *letters[] = {"a", "b", "Z", "0", " ", "_", ".", "-", "\"", "\n", "\\", "{", "}", ",", "\xC3\xA5", "\xE2\x82\xAC", "\xF0\x9F\x98\x80"};
    char said[4 * 32 + 1];
    size_t used = 0;
    long long most = tries.is_given || tries.size > 30 ? 32 : 2 + tries.size;
    for (long long n = tries_draw(most); n > 0; n--) {
        const char *one = letters[tries_draw((long long)(sizeof letters / sizeof *letters))];
        memcpy(said + used, one, strlen(one));
        used += strlen(one);
    }
    said[used] = 0;
    return orion_text_from_c(said);
}
/* Is there one more to try? Those that a type does not allow, as 13 for a `1 to 12`, are passed over. */
long long tries_more(void) {
    if (tries.begun == 0) {
        const char *way = getenv("ORION_TRIES");
        tries.is_given = way && way[0];
        if (tries.is_given) for (char *next; tries.count < TRIES_MOST && *way; way = *next ? next + 1 : next) {
            tries.drawn[tries.count++] = strtoll(way, &next, 10);
            if (next == way) break;
        }
    }
    if (tries.made >= TRIES_WANTED || tries.begun >= TRIES_WANTED * 20 || (tries.is_given && tries.begun)) {
        if (!tries.made && !tries.is_given) { fprintf(stderr, "orion: no value was found that its types allow\n"); exit(70); }
        tries.begun = tries.made = tries.count = 0;
        return 0;
    }
    tries.begun++;
    tries.size = tries.made;
    tries.chance = (unsigned long long)tries.begun * 1000003ULL;
    tries.at = 0;
    if (!tries.is_given) tries.count = 0;
    tries.on = 1;
    unpacking.broken = 0;
    config_softly();
    return 1;
}
/* All are drawn: may the test have them? */
long long tries_fits(void) {
    tries.on = 0;
    if (softly.on) softly.on--;
    if (unpacking.broken) return 0;
    tries.made++;
    printf("\n@@drew ");
    for (long long i = 0; i < tries.count; i++) printf("%s%lld", i ? "," : "", tries.drawn[i]);
    printf("\n");
    fflush(stdout);
    return 1;
}
/* What they are is only written out for the one that is shown. */
long long tries_shown(void) { return tries.is_given; }

/* `orbit test` begins again after a test that fell: from ORION_TEST, and that one alone when it is told what to try.
 * The marks say in the output which test it is, and that it held. */
long long tests_ask(long long at) {
    const char *from = getenv("ORION_TEST"), *way = getenv("ORION_TRIES");
    long long first = from ? strtoll(from, NULL, 10) : 0;
    if (at < first || (way && way[0] && at > first)) return 0;
    printf("\n@@test %lld\n", at);
    fflush(stdout);
    return 1;
}
long long tests_held(void) { printf("\n@@held\n"); return 0; }

/* A width below zero is one of a number that can be below zero too. */
long long config_take(long long width) {
    if (tries.on) return tries_whole(width);
    long long word = 0, bytes = width < 0 ? -width : width;
    if (!pack_take(&word, bytes)) return 0;
    if (width < 0 && bytes < 8 && word >> (bytes * 8 - 1)) word -= 1LL << (bytes * 8);
    return word;
}
/* Which of `count` choices, 0 and broken when the bytes say one there is not. */
long long config_take_choice(long long count) {
    if (tries.on) return tries_draw(count);
    long long at = config_take(4);
    if (at < count) return at;
    unpacking.broken = 1;
    return 0;
}
/* The same for a type that may hold another of its own, where `least` holds none. */
long long config_take_choice_of(long long least, long long count) {
    if (!tries.on) return config_take_choice(count);
    long long drawn = tries_draw(count);
    return drawn == 0 ? least : drawn <= least ? drawn - 1 : drawn;
}
long long config_take_truth(long long width) { return tries.on ? tries_draw(2) : config_take(width); }
double config_take_real(long long width) {
    if (tries.on) return tries_real();
    float narrow = 0;
    double value = 0;
    if (width == 4) { pack_take(&narrow, 4); return narrow; }
    pack_take(&value, 8);
    return value;
}
/* How many follow. Each takes a byte at least, so no count can ask for more than is there. */
long long config_take_count(void) {
    if (tries.on) return tries_draw(tries.is_given || tries.size > 40 ? 12 : 2 + tries.size / 4);
    long long n = config_take(4);
    if (n > unpacking.end - unpacking.at) { unpacking.broken = 1; return 0; }
    return n;
}
const char *config_take_text(void) {
    if (tries.on) return tries_text();
    long long n = config_take_count();
    char *out = orion_text_alloc(n);
    pack_take(out, n);
    out[n] = 0;
    return out;
}
long long config_done(void) {
    if (softly.on) softly.on--;
    pack_let_go();
    return !unpacking.broken && unpacking.at == unpacking.end;
}

/* The language the computer is set to, as orbs/language asks: `sv-SE`, `sv_SE.UTF-8`, or ""
 * when it does not say. A Mac says it only to programs begun in a terminal. */
#if defined(__wasm__)
__attribute__((import_module("env"), import_name("host_language"))) int host_language(char *out, int room);
const char *language_of_computer(void) {
    char tag[64];
    int n = host_language(tag, sizeof tag - 1);
    tag[n] = 0;
    return orion_text_from_c(tag);
}
#elif defined(_WIN32)
const char *language_of_computer(void) {
    char tag[32] = "", place[16] = "";
    LCID set = MAKELCID(GetUserDefaultUILanguage(), SORT_DEFAULT);
    if (!GetLocaleInfoA(set, LOCALE_SISO639LANGNAME, tag, 16)) return orion_text_empty();
    if (GetLocaleInfoA(set, LOCALE_SISO3166CTRYNAME, place, sizeof place) && place[0]) {
        strcat(tag, "-");
        strcat(tag, place);
    }
    return orion_text_from_c(tag);
}
#else
const char *language_of_computer(void) {
    const char *names[] = {"LC_ALL", "LC_MESSAGES", "LANG"};
    for (int i = 0; i < 3; i++) {
        const char *said = getenv(names[i]);
        if (said && *said) return strcmp(said, "C") && strncmp(said, "C.", 2) && strcmp(said, "POSIX") ? orion_text_from_c(said) : orion_text_empty();
    }
    return orion_text_empty();
}
#endif

/* ---- Saved games (orbs/save) -------------------------------------------------
 * A name is `game/save`, already without anything a file system minds. It is a file in
 * the folder the system keeps for such things, or in ORION_SAVES, and in a page what the
 * browser keeps for it. A file is written beside the old one and then takes its place,
 * so that there is always a whole one, whenever the power goes. */
#if defined(__wasm__)
#define PAGE(answer, name, params) __attribute__((import_module("env"), import_name(#name))) answer name params;
PAGE(int, host_save_put, (const char *name, int n, const char *bytes, int size))
PAGE(int, host_save_size, (const char *name, int n))
PAGE(void, host_save_get, (char *to))
PAGE(int, host_save_names, (const char *game, int n))
PAGE(void, host_save_drop, (const char *name, int n))
PAGE(int, host_given_size, (void))
PAGE(int, host_jpg, (const char *bytes, int n, unsigned *to, int width, int height))
#undef PAGE
long long save_put(const char *name, const char *bytes) {
    return host_save_put(name, (int)strlen(name), bytes, (int)orion_tlen_c(bytes));
}
/* A page only hands it to the browser, which writes it on its own time. */
long long save_put_late(const char *name, const char *bytes) { return save_put(name, bytes); }
/* Nothing waits here, so each save has told of itself. */
long long save_fell(const char *name) { (void)name; return 0; }
const char *save_get_old(const char *name) { (void)name; return orion_text_empty(); }
long long save_has(const char *name) { return host_save_size(name, (int)strlen(name)) >= 0; }
/* The page holds what it was asked the size of until it is fetched. */
static const char *save_fetch(int size) {
    char *out = orion_text_alloc(size > 0 ? size : 0);
    if (size > 0) host_save_get(out);
    out[size > 0 ? size : 0] = 0;
    return out;
}
const char *save_get(const char *name) { return save_fetch(host_save_size(name, (int)strlen(name))); }
const char *save_names(const char *game) { return save_fetch(host_save_names(game, (int)strlen(game))); }
long long save_drop(const char *name) { host_save_drop(name, (int)strlen(name)); return 0; }
const char *save_folder(void) { return orion_text_empty(); }
/* A page has no folders. What its reader drops on it comes one file at a time, as the
 * path, a new line and the bytes, for orbs/assets. */
const char *folder_files(const char *folder) { (void)folder; return orion_text_empty(); }
const char *folder_beside(const char *name) { (void)name; return orion_text_empty(); }
const char *given_next(void) { return save_fetch(host_given_size()); }
/* A browser reads a .jpg ten times as fast as a page's program can. Nothing where it cannot,
 * and then orbs/images reads it. */
void *jpg_by_browser(const char *bytes, long long width, long long height) {
    if (width * height > 1 << 26) return orion_list_make_shaped(0, SHAPE_U32); /* a broken file may say any size */
    void *list = orion_list_make_shaped(width * height, SHAPE_U32);
    if (host_jpg(bytes, (int)orion_tlen_c(bytes), (unsigned *)((long long *)list + 2), (int)width, (int)height)) return list;
    orion_drop((long long)(uintptr_t)list);
    return orion_list_make_shaped(0, SHAPE_U32);
}
#else
void *jpg_by_browser(const char *bytes, long long width, long long height) {
    (void)bytes; (void)width; (void)height;
    return orion_list_make_shaped(0, SHAPE_U32);
}
#if defined(_WIN32)
#include <direct.h>
#define save_mkdir(path) _mkdir(path)
#define save_sync(file) _commit(_fileno(file))
/* What was there is kept beside it, as `old`: a disk or a cloud can hurt a file that was written whole. */
static int save_replace(const char *fresh, const char *path, const char *old) {
    if (ReplaceFileA(path, fresh, old, REPLACEFILE_WRITE_THROUGH | REPLACEFILE_IGNORE_MERGE_ERRORS, NULL, NULL)) return 1;
    return MoveFileExA(fresh, path, MOVEFILE_REPLACE_EXISTING | MOVEFILE_WRITE_THROUGH) != 0;
}
#else
#define save_mkdir(path) mkdir(path, 0755)
#define save_sync(file) fsync(fileno(file))
/* What was there is kept beside it, as `old`: a disk or a cloud can hurt a file that was written whole.
 * There is never a moment without one of them. */
static int save_replace(const char *fresh, const char *path, const char *old) {
    remove(old);
    if (link(path, old) != 0) { /* the first there is, or a disk that knows no links */ }
    return rename(fresh, path) == 0;
}
#endif
#define SAVE_PATH 4096

static const char *save_env(const char *name) { const char *v = getenv(name); return v && v[0] ? v : NULL; }
static void save_root(char *out) {
    const char *said = save_env("ORION_SAVES"), *home = save_env("HOME");
    if (said) { snprintf(out, SAVE_PATH, "%s", said); return; }
#if defined(_WIN32)
    const char *data = save_env("APPDATA");
    (void)home;
    snprintf(out, SAVE_PATH, "%s", data ? data : ".");
#elif defined(__APPLE__)
    snprintf(out, SAVE_PATH, "%s/Library/Application Support", home ? home : ".");
#else
    const char *data = save_env("XDG_DATA_HOME");
    if (data) snprintf(out, SAVE_PATH, "%s", data);
    else snprintf(out, SAVE_PATH, "%s/.local/share", home ? home : ".");
#endif
}
/* 0 when the path is too long to be one. */
static int save_path(char *out, const char *name, const char *end) {
    char root[SAVE_PATH];
    save_root(root);
    int n = snprintf(out, SAVE_PATH, "%s/%s%s", root, name, end);
    return n > 0 && n < SAVE_PATH;
}
static int save_write(const char *name, const char *bytes, size_t size) {
    char path[SAVE_PATH], fresh[SAVE_PATH], old[SAVE_PATH];
    if (!save_path(path, name, ".save") || !save_path(fresh, name, ".new") || !save_path(old, name, ".old")) return 0;
    for (char *p = path + 1; *p; p++)
        if (*p == '/' || *p == '\\') { char was = *p; *p = 0; (void)save_mkdir(path); *p = was; }
    FILE *file = fopen(fresh, "wb");
    if (!file) return 0;
    int whole = fwrite(bytes, 1, size, file) == size && fflush(file) == 0 && save_sync(file) == 0;
    whole = fclose(file) == 0 && whole;
    if (whole && save_replace(fresh, path, old)) return 1;
    remove(fresh);
    return 0;
}

static void file_flush_now(char *path) {
#if defined(_WIN32)
    HANDLE file = CreateFileA(path, GENERIC_WRITE, FILE_SHARE_READ | FILE_SHARE_WRITE | FILE_SHARE_DELETE, NULL, OPEN_EXISTING, 0, NULL);
    if (file != INVALID_HANDLE_VALUE) { FlushFileBuffers(file); CloseHandle(file); }
#else
    int file = open(path, O_RDONLY | O_CLOEXEC);
    if (file >= 0) { fsync(file); close(file); }
#endif
    free(path);
}
#if defined(_WIN32)
static DWORD WINAPI file_flush_entry(LPVOID path) { file_flush_now((char *)path); return 0; }
#else
static void *file_flush_entry(void *path) { file_flush_now((char *)path); return NULL; }
#endif
static void file_onto_disk(const char *path) {
    char *mine = strdup(path);
    if (!mine) return;
#if defined(_WIN32)
    HANDLE thread = CreateThread(NULL, 0, file_flush_entry, mine, 0, NULL);
    if (thread) CloseHandle(thread);
    else file_flush_now(mine);
#else
    pthread_t thread;
    if (NO_THREADS || pthread_create(&thread, NULL, file_flush_entry, mine) != 0) file_flush_now(mine);
    else pthread_detach(thread);
#endif
}

/* Saves on their way to the disk while the game goes on: a slow disk takes many pictures to say that it has them.
 * One that did not come there is remembered by its name until it does, so that no other save hides it or is told of it.
 * They are written one at a time in the order they came, and one that waits is taken over by the next under its name.
 * Whoever asks for anything else of the saves waits until all are there, and so does the end of the program. */
typedef struct save_late { struct save_late *next; char *bytes; size_t size; char name[]; } save_late;
static save_late *late_first;
static save_late *late_fell;   /* only their names */
static int late_busy, late_threads;
static thread_lock late_lock = THREAD_LOCK_NEW;
static thread_signal late_asked = THREAD_SIGNAL_NEW, late_done = THREAD_SIGNAL_NEW;
/* Where the one of that name is, or would be. Under the lock, as all that looks at them. */
static save_late **late_at(save_late **at, const char *name) {
    while (*at && strcmp((*at)->name, name)) at = &(*at)->next;
    return at;
}
static void late_forget(const char *name) {
    save_late **fell = late_at(&late_fell, name), *was = *fell;
    if (!was) return;
    *fell = was->next;
    free(was);
}
static void late_main(void) {
    lock_take(&late_lock);
    for (;;) {
        while (!late_first) signal_wait(&late_asked, &late_lock);
        save_late *one = late_first;
        late_first = one->next;
        late_busy = 1;
        lock_give(&late_lock);
        int is_kept = save_write(one->name, one->bytes, one->size);
        free(one->bytes);
        one->bytes = NULL;
        lock_take(&late_lock);
        late_forget(one->name);
        if (is_kept) free(one);
        else {
            one->next = late_fell;
            late_fell = one;
        }
        late_busy = 0;
        if (!late_first) signal_send(&late_done);
    }
}
#if defined(_WIN32)
static DWORD WINAPI late_entry(LPVOID none) { (void)none; late_main(); return 0; }
#else
static void *late_entry(void *none) { late_main(); return none; }
#endif
static void save_settle(void) {
    if (!late_threads) return;
    lock_take(&late_lock);
    while (late_first || late_busy) signal_wait(&late_done, &late_lock);
    lock_give(&late_lock);
}
long long save_put(const char *name, const char *bytes) {
    save_settle();
    if (!save_write(name, bytes, (size_t)orion_tlen_c(bytes))) return 0;
    lock_take(&late_lock);
    late_forget(name);
    lock_give(&late_lock);
    return 1;
}
/* Did the last one of that name not come to the disk? Waits for nothing, so one on its way has not fallen yet. */
long long save_fell(const char *name) {
    if (!late_threads) return 0;
    lock_take(&late_lock);
    int fell = *late_at(&late_fell, name) != NULL;
    lock_give(&late_lock);
    return fell;
}
/* 0 when the one before it under that name did not come to the disk; this one is tried all the same. */
long long save_put_late(const char *name, const char *bytes) {
    size_t size = (size_t)orion_tlen_c(bytes), n = strlen(name) + 1;
    char *copy = (char *)malloc(size + 1);
    save_late *one = copy ? (save_late *)malloc(sizeof *one + n) : NULL;
    if (!late_threads && one && thread_start(late_entry, NULL)) {
        late_threads = 1;
        atexit(save_settle);
    }
    if (!one || !late_threads) {
        free(copy);
        free(one);
        return save_put(name, bytes);
    }
    memcpy(copy, bytes, size);
    memcpy(one->name, name, n);
    one->next = NULL;
    one->bytes = copy;
    one->size = size;
    lock_take(&late_lock);
    int was_kept = !*late_at(&late_fell, name);
    save_late **at = late_at(&late_first, name);
    if (*at) {
        free((*at)->bytes);
        (*at)->bytes = copy;
        (*at)->size = size;
        free(one);
    } else *at = one;
    signal_send(&late_asked);
    lock_give(&late_lock);
    return was_kept;
}
static int save_is_there(const char *name, const char *end) {
    char path[SAVE_PATH];
    FILE *file = save_path(path, name, end) ? fopen(path, "rb") : NULL;
    if (file) fclose(file);
    return file != NULL;
}
long long save_has(const char *name) {
    save_settle();
    return save_is_there(name, ".save") || save_is_there(name, ".old");
}
const char *save_get(const char *name) {
    char path[SAVE_PATH];
    save_settle();
    return save_path(path, name, ".save") ? orion_file_read(path) : orion_text_empty();
}
/* The one before the last, for when that is hurt. */
const char *save_get_old(const char *name) {
    char path[SAVE_PATH];
    save_settle();
    return save_path(path, name, ".old") ? orion_file_read(path) : orion_text_empty();
}
const char *save_names(const char *game) {
    char path[SAVE_PATH];
    save_settle();
    return save_path(path, game, "") ? orion_dir_list(path) : orion_text_empty();
}
long long save_drop(const char *name) {
    char path[SAVE_PATH];
    save_settle();
    if (save_path(path, name, ".save")) remove(path);
    if (save_path(path, name, ".old")) remove(path);
    return 0;
}
const char *save_folder(void) {
    char root[SAVE_PATH];
    save_root(root);
    return orion_text_from_c(root);
}

/* ---- A folder from somebody else (orbs/assets) -------------------------------
 * Every plain file in it and in the folders under it, with `/` between the parts and a
 * new line after each. A link is passed over, so that what comes out lies in the folder. */
#define FOLDER_DEEP 8
#define FOLDER_FILES 4096
typedef struct { char *out; size_t len, cap; int count; } folder_found;
static void folder_add(folder_found *f, const char *path) {
    size_t n = strlen(path);
    if (f->count >= FOLDER_FILES || strchr(path, '\n')) return;
    if (f->len + n + 2 > f->cap) {
        char *more = (char *)realloc(f->out, (f->cap + n) * 2);
        if (!more) return;
        f->out = more;
        f->cap = (f->cap + n) * 2;
    }
    memcpy(f->out + f->len, path, n);
    f->len += n;
    f->out[f->len++] = '\n';
    f->count++;
}
static void folder_walk(folder_found *f, const char *folder, const char *inside, int deep) {
    char full[SAVE_PATH], path[SAVE_PATH];
    if (deep > FOLDER_DEEP || f->count >= FOLDER_FILES) return;
#if defined(_WIN32)
    WIN32_FIND_DATAA it;
    if (snprintf(full, sizeof full, "%s/%s*", folder, inside) >= (int)sizeof full) return;
    HANDLE all = FindFirstFileA(full, &it);
    if (all == INVALID_HANDLE_VALUE) return;
    do {
        const char *name = it.cFileName;
        int is_folder = (it.dwFileAttributes & FILE_ATTRIBUTE_DIRECTORY) != 0;
        int is_file = !is_folder;
        if (it.dwFileAttributes & FILE_ATTRIBUTE_REPARSE_POINT) continue;
#else
    if (snprintf(full, sizeof full, "%s/%s", folder, inside) >= (int)sizeof full) return;
    DIR *all = opendir(full);
    struct dirent *it;
    if (!all) return;
    while ((it = readdir(all))) {
        const char *name = it->d_name;
        struct stat st;
        if (snprintf(full, sizeof full, "%s/%s%s", folder, inside, name) >= (int)sizeof full || lstat(full, &st) != 0) continue;
        int is_folder = S_ISDIR(st.st_mode), is_file = S_ISREG(st.st_mode);
#endif
        if (name[0] == '.' || snprintf(path, sizeof path, "%s%s%s", inside, name, is_folder ? "/" : "") >= (int)sizeof path) continue;
        if (is_folder) folder_walk(f, folder, path, deep + 1);
        else if (is_file) folder_add(f, path);
#if defined(_WIN32)
    } while (FindNextFileA(all, &it));
    FindClose(all);
#else
    }
    closedir(all);
#endif
}
const char *folder_files(const char *folder) {
    folder_found f = { (char *)malloc(1024), 0, 1024, 0 };
    if (!f.out) return orion_text_empty();
    folder_walk(&f, folder, "", 0);
    char *out = orion_text_alloc((long long)f.len);
    memcpy(out, f.out, f.len);
    out[f.len] = 0;
    free(f.out);
    return out;
}

static int folder_is_there(const char *path) {
    struct stat st;
    return stat(path, &st) == 0 && (st.st_mode & S_IFMT) == S_IFDIR;
}
/* The folder of that name beside the program, or where it was started, or "". */
const char *folder_beside(const char *name) {
    char path[SAVE_PATH];
    if (!self_exe(path, sizeof path)) path[0] = 0;
    int n = (int)strlen(path);
    while (n > 0 && n < SAVE_PATH && path[n - 1] != '/' && path[n - 1] != '\\') n--;
    if (n > 0 && n < SAVE_PATH && snprintf(path + n, sizeof path - (size_t)n, "%s", name) < SAVE_PATH - n && folder_is_there(path)) return orion_text_from_c(path);
    return folder_is_there(name) ? orion_text_from_c(name) : orion_text_empty();
}
/* What was let go of over the window, as the window tells it (window_win.c), told as a page tells it. */
typedef struct given_file { struct given_file *next; char path[]; } given_file;
static given_file *given_first, *given_last;
void orion_given(const char *path) {
    given_file *one = (given_file *)malloc(sizeof *one + strlen(path) + 1);
    if (!one) return;
    one->next = NULL;
    strcpy(one->path, path);
    if (given_last) given_last->next = one; else given_first = one;
    given_last = one;
}
const char *given_next(void) {
    while (given_first) {
        given_file *one = given_first;
        given_first = one->next;
        if (!given_first) given_last = NULL;
        const char *name = one->path;
        for (const char *c = name; *c; c++) if (*c == '/' || *c == '\\') name = c + 1;
        long long size = 0;
        /* A folder cannot be read, and is passed over. */
        char *bytes = load_read(one->path, &size), *out = NULL;
        if (bytes) {
            size_t n = strlen(name);
            out = orion_text_alloc((long long)n + 1 + size);
            memcpy(out, name, n);
            out[n] = '\n';
            memcpy(out + n + 1, bytes, (size_t)size);
            out[n + 1 + (size_t)size] = 0;
            free(bytes);
        }
        free(one);
        if (out) return out;
    }
    return orion_text_empty();
}
#endif

/* Numbers and bytes at a place in a text, for a value that is moved from one shape to
 * another. The orb has seen to it that they are there. */
long long save_whole(const char *from, long long at, long long width) {
    long long word = 0, bytes = width < 0 ? -width : width;
    memcpy(&word, from + at, (size_t)bytes);
    if (width < 0 && bytes < 8 && word >> (bytes * 8 - 1)) word -= 1LL << (bytes * 8);
    return word;
}
double save_real(const char *from, long long at, long long width) {
    float narrow;
    double value;
    if (width == 4) { memcpy(&narrow, from + at, 4); return narrow; }
    memcpy(&value, from + at, 8);
    return value;
}
/* What `config` packs with, under names of the orb's own. */
long long save_begin(const char *shape) { return config_begin(shape); }
long long save_number_put(long long word, long long width) { return config_put(word, width); }
long long save_real_put(double value, long long width) { return config_put_real(value, width); }
const char *save_end(void) { return config_end(); }
/* Was the value packed for the shape, and is it as it was? */
long long save_check(const char *packed, const char *shape) {
    int whole = config_open(packed, shape) == 0;
    config_done();
    return whole;
}
long long save_copy(const char *from, long long at, long long n) { pack_bytes(from + at, (size_t)n); return 0; }

/* ---- Streaming file IO -----------------------------------------------------
 * Whole-file read/write cannot process anything larger than memory, and a
 * socket reply had to fit one recv. These are the missing primitives: open a
 * handle, move bytes a chunk at a time, close it. Handles are i64 (>= 0 is
 * open, -1 is failure); a read at end-of-stream returns "" - the same
 * convention tcp_recv uses, so both streams read the same way. */
#define ORION_MAX_FILES 64
static FILE *orion_files[ORION_MAX_FILES];

/* mode: 0 read, 1 write (truncate), 2 append. */
long long file_open(const char *path, long long mode) {
    if (!path || !path[0]) return -1;
    const char *m = (mode == 1) ? "wb" : (mode == 2) ? "ab" : "rb";
    FILE *f = mode == 1 || mode == 2 ? fopen(path, m) : file_to_read(path);
    if (!f) return -1;
    int at = 0;
    lock_take(&handle_lock);
    while (at < ORION_MAX_FILES && orion_files[at]) at++;
    if (at < ORION_MAX_FILES) orion_files[at] = f;
    lock_give(&handle_lock);
    if (at < ORION_MAX_FILES) return at;
    fclose(f);
    return -1;
}

/* Move the read point. A storage layer that keeps many objects in one file
 * has to reach the middle of it; reading and discarding everything before
 * is the difference between a lookup and a scan. 0 on success. */
long long file_seek(long long h, long long offset) {
    if (h < 0 || h >= ORION_MAX_FILES || !orion_files[h]) return -1;
    return fseek(orion_files[h], offset, SEEK_SET) == 0 ? 0 : -1;
}

const char *file_read_chunk(long long h, long long maxlen) {
    if (h < 0 || h >= ORION_MAX_FILES || !orion_files[h]) return orion_text_empty();
    if (maxlen <= 0) maxlen = 4096;
    if (maxlen > (1 << 22)) maxlen = 1 << 22;
    char *buf = (char *)malloc((size_t)maxlen);
    if (!buf) return orion_text_empty();
    size_t n = fread(buf, 1, (size_t)maxlen, orion_files[h]);
    if (n == 0) { free(buf); return orion_text_empty(); }
    char *out = orion_text_alloc((long long)n);
    memcpy(out, buf, n);
    out[n] = 0;
    free(buf);
    return out;
}

long long file_write_chunk(long long h, const char *data) {
    if (h < 0 || h >= ORION_MAX_FILES || !orion_files[h] || !data) return -1;
    /* the text's OWN length, not strlen: a chunk read from a file or built
       from bytes carries NULs (every PNG does by byte 9), and write must be
       the mirror of read_chunk - byte-true both ways */
    long long n = orion_tlen_c(data);
    size_t w = fwrite(data, 1, (size_t)n, orion_files[h]);
    return (long long)w;
}

long long file_close(long long h) {
    if (h < 0 || h >= ORION_MAX_FILES || !orion_files[h]) return -1;
    fclose(orion_files[h]);
    orion_files[h] = NULL;
    return 0;
}

/* Bytes in a file without reading it - sizing a buffer, or just reporting. */
long long file_bytes(const char *path) {
    if (!path) return -1;
    FILE *f = file_to_read(path);
    if (!f) return -1;
    fseek(f, 0, SEEK_END);
    long long n = (long long)ftell(f);
    fclose(f);
    return n;
}

#if !defined(__wasm__)
/* Read/write deadline on a socket, in milliseconds (0 = block forever).
 * Without it a server blocks in accept/recv until someone shows up, which is
 * the reason "serve N requests and exit" was the only shape a demo could
 * take. With it, accept returns -1 and recv returns "" when the deadline
 * passes - the same two failure signals those calls already use. */
long long tcp_set_timeout(long long sock, long long ms) {
#ifdef _WIN32
    DWORD tv = (DWORD)ms;
    int r1 = setsockopt((orion_sock_t)sock, SOL_SOCKET, SO_RCVTIMEO, (const char *)&tv, sizeof(tv));
    int r2 = setsockopt((orion_sock_t)sock, SOL_SOCKET, SO_SNDTIMEO, (const char *)&tv, sizeof(tv));
#else
    struct timeval tv;
    tv.tv_sec = (long)(ms / 1000);
    tv.tv_usec = (long)((ms % 1000) * 1000);
    int r1 = setsockopt((orion_sock_t)sock, SOL_SOCKET, SO_RCVTIMEO, &tv, sizeof(tv));
    int r2 = setsockopt((orion_sock_t)sock, SOL_SOCKET, SO_SNDTIMEO, &tv, sizeof(tv));
#endif
    return (r1 == 0 && r2 == 0) ? 0 : -1;
}

/* accept() with a deadline. SO_RCVTIMEO does NOT apply to accept on Windows,
 * so waiting for a connection needs select(): block up to `ms`, then accept
 * only if one is pending. -1 means "nobody came" (or the wait failed), the
 * same signal a failed accept already gives. ms <= 0 blocks forever. */
long long tcp_accept_wait(long long listener, long long ms) {
    if (ms <= 0) return tcp_accept(listener);
    fd_set rd;
    FD_ZERO(&rd);
    FD_SET((orion_sock_t)listener, &rd);
    struct timeval tv;
    tv.tv_sec = (long)(ms / 1000);
    tv.tv_usec = (long)((ms % 1000) * 1000);
    int r = select((int)listener + 1, &rd, NULL, NULL, &tv);
    if (r <= 0) return -1;
    return tcp_accept(listener);
}
#endif

/* Value of an environment variable, "" when unset. Here rather than in
 * orion_cli.c because GUI builds link only this file and still need it. */
const char *env_get(const char *name) {
    const char *v = getenv(name);
    return orion_text_from_c(v ? v : "");
}

/* The last thing a program does; `answer` is what its main returned. With
 * ORION_LEAKS set, a value that is still there although nothing can reach it is
 * a fault in the counting, and the program ends with 71. */
int orion_end(long long answer) {
#if !defined(__wasm__) /* a web page only calls this when built to look */
    if (!getenv("ORION_LEAKS")) return (int)answer;
#endif
    orion_tasks_let_go();
#if !defined(__wasm__)
    aside_end();
#endif
    sheets_tidy(sheets.turn + 1, 1);
    fflush(stdout);
    orion_drop(answer);
    slots_let_go();
    return heap_left() ? 71 : (int)answer;
}

/* Numbers in a game's code that are changed while it goes on (`live_place` in orbs/orion_ast_to_ir): which place, and
 * what stands there now. The main thread writes, all may read, and what is not full yet reads as not there. */
#define ORION_LIVE_N 4096
static long long orion_live_at[ORION_LIVE_N];
static double orion_live_is[ORION_LIVE_N];
static volatile long long orion_live_count;

double orion_live_number(long long place, double written) {
    if (!orion_live_count) return written;
    for (unsigned long long i = ((unsigned long long)place * 0x9E3779B97F4A7C15ull) >> 52;; i = (i + 1) % ORION_LIVE_N) {
        long long there = orion_live_at[i];
        if (there == place) return orion_live_is[i];
        if (!there) return written;
    }
}

/* 0 when there is room for no more. */
long long live_number_set(long long place, double now) {
    unsigned long long i = ((unsigned long long)place * 0x9E3779B97F4A7C15ull) >> 52;
    while (orion_live_at[i] && orion_live_at[i] != place) i = (i + 1) % ORION_LIVE_N;
    if (!orion_live_at[i]) {
        if (orion_live_count >= ORION_LIVE_N / 2) return 0;
        orion_live_is[i] = now;
        __sync_synchronize();
        orion_live_at[i] = place;
        orion_live_count++;
    }
    orion_live_is[i] = now;
    return 1;
}
