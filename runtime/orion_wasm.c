/* orion_wasm.c - the runtime for programs that run in a web page.
 *
 * The same orion_rt.c the native build links, on top of the little of C's
 * library it needs. What only the page can answer is imported; runtime/
 * orion_host.js is the other side. Files live in memory and vanish with the
 * page.
 */
#include <stdarg.h>
#include <stddef.h>
#include <stdint.h>

#define IMPORT(name) __attribute__((import_module("env"), import_name(#name))) name
void IMPORT(host_write)(int which, const void *bytes, size_t n);
_Noreturn void IMPORT(host_exit)(int code);
double IMPORT(host_now_ms)(void);
double IMPORT(host_monotonic_ms)(void);
/* `%.*g`, and strtod: both need every digit right, and the page has them. */
size_t IMPORT(host_real_text)(char *out, int precision, double v);
double IMPORT(host_text_real)(const char *digits, size_t n);

#define MATHS(name, params, args) \
    __attribute__((import_module("env"), import_name(#name))) double page_##name params; \
    double name params { return page_##name args; }
MATHS(sin, (double x), (x))
MATHS(cos, (double x), (x))
MATHS(tan, (double x), (x))
MATHS(asin, (double x), (x))
MATHS(acos, (double x), (x))
MATHS(atan, (double x), (x))
MATHS(exp, (double x), (x))
MATHS(log, (double x), (x))
MATHS(log2, (double x), (x))
MATHS(log10, (double x), (x))
MATHS(atan2, (double y, double x), (y, x))
MATHS(pow, (double x, double y), (x, y))
MATHS(fmod, (double x, double y), (x, y))
/* What clang makes of `pow` when the first number is known: 2, a half, 10. */
MATHS(exp2, (double x), (x))
MATHS(exp10, (double x), (x))
double ldexp(double x, int n) { return x * page_exp2(n); }

/* Every compiled program defines this one; a page calls it without arguments. A page that
 * writes its programs itself has another there (docs/learn/page_base.c). */
#ifndef PROGRAM_MAIN
#define PROGRAM_MAIN "main"
#endif
int program_main(int argc, char **argv) __asm__(PROGRAM_MAIN);
__attribute__((export_name("main"))) int web_main(void) {
    static char *argv[] = {"prog"};
    return program_main(1, argv);
}

/* The compiler emits these with 64-bit sizes, C has 32-bit ones here, and
 * wasm checks the types of every call. C's own go by another name. */
#define C_NAME(name) __asm__("c_" #name)
void *malloc(size_t n) C_NAME(malloc);
void *memcpy(void *to, const void *from, size_t n) C_NAME(memcpy);
void *memmove(void *to, const void *from, size_t n) C_NAME(memmove);
int memcmp(const void *a, const void *b, size_t n) C_NAME(memcmp);
size_t strlen(const char *s) C_NAME(strlen);

/* ---- text ---- */
void *memcpy(void *to, const void *from, size_t n) { return __builtin_memcpy(to, from, n); }
void *memmove(void *to, const void *from, size_t n) { return __builtin_memmove(to, from, n); }
void *memset(void *to, int byte, size_t n) { return __builtin_memset(to, byte, n); }
static size_t span_of(const char *s, const char *set, int inside) {
    size_t n = 0;
    for (; s[n]; n++) {
        const char *c = set;
        while (*c && *c != s[n]) c++;
        if ((*c != 0) != inside) break;
    }
    return n;
}
size_t strspn(const char *s, const char *set) { return span_of(s, set, 1); }
size_t strcspn(const char *s, const char *set) { return span_of(s, set, 0); }
char *strpbrk(const char *s, const char *set) { s += strcspn(s, set); return *s ? (char *)s : 0; }
int memcmp(const void *a, const void *b, size_t n) {
    const unsigned char *x = a, *y = b;
    /* Sixteen at a time as long as they are the same: a page may read from any place. */
    typedef long long wide __attribute__((vector_size(16), aligned(1), may_alias));
    for (; n >= 16; n -= 16, x += 16, y += 16) {
        wide other = *(const wide *)x ^ *(const wide *)y;
        if (other[0] | other[1]) break;
    }
    for (; n; n--, x++, y++)
        if (*x != *y) return *x - *y;
    return 0;
}
size_t strlen(const char *s) {
    const char *end = s;
    while (*end) end++;
    return (size_t)(end - s);
}
int strncmp(const char *a, const char *b, size_t n) {
    for (; n; n--, a++, b++) {
        if (*a != *b) return (unsigned char)*a - (unsigned char)*b;
        if (!*a) return 0;
    }
    return 0;
}
int strcmp(const char *a, const char *b) { return strncmp(a, b, (size_t)-1); }
/* Not static: clang makes a search for a text of one letter into this. */
char *strchr(const char *s, int c) {
    for (; *s != (char)c; s++)
        if (!*s) return NULL;
    return (char *)s;
}
void *memchr(const void *in, int byte, size_t n) {
    for (const unsigned char *at = in; n; n--, at++)
        if (*at == (unsigned char)byte) return (void *)at;
    return NULL;
}
char *strstr(const char *text, const char *part) {
    size_t n = strlen(part);
    for (; ; text++) {
        if (strncmp(text, part, n) == 0) return (char *)text;
        if (!*text) return NULL;
    }
}

void *ll_malloc(long long n) __asm__("malloc");
void *ll_malloc(long long n) { return malloc((size_t)n); }
void *ll_memcpy(void *to, const void *from, long long n) __asm__("memcpy");
void *ll_memcpy(void *to, const void *from, long long n) { return memcpy(to, from, (size_t)n); }
int ll_memcmp(const void *a, const void *b, long long n) __asm__("memcmp");
int ll_memcmp(const void *a, const void *b, long long n) { return memcmp(a, b, (size_t)n); }
long long ll_strlen(const char *s) __asm__("strlen");
long long ll_strlen(const char *s) { return (long long)strlen(s); }

/* ---- output and files ---- */
#define EOF (-1)
#define SEEK_SET 0
#define SEEK_END 2
typedef struct Stored { struct Stored *next; char *name; char *bytes; size_t len, cap; long long stamp; } Stored;
typedef struct { Stored *file; size_t at; int writes; } FILE;
static FILE std_streams[4];
#define stdin (&std_streams[0])
#define stdout (&std_streams[1])
#define stderr (&std_streams[2])
/* What `log` says: a page does not write it over the picture. */
#define the_log (&std_streams[3])
static Stored *stored;

void *realloc(void *p, size_t n);
void free(void *p);

_Noreturn void exit(int code) { host_exit(code); }
_Noreturn void abort(void) { host_exit(134); }
static int atexit(void (*f)(void)) { (void)f; return 0; }
static char *getenv(const char *name) { (void)name; return NULL; }
static int isatty(int fd) { (void)fd; return 0; }
static int fflush(FILE *f) { (void)f; return 0; }
static int fgetc(FILE *f) { (void)f; return EOF; }
static char *fgets(char *s, int n, FILE *f) { (void)s; (void)n; (void)f; return NULL; }

static size_t fwrite(const void *bytes, size_t size, size_t count, FILE *f) {
    size_t n = size * count;
    Stored *file = f->file;
    if (!file) {
        host_write(f == stderr ? 1 : f == the_log ? 2 : 0, bytes, n);
        return count;
    }
    if (f->at + n > file->cap) {
        file->cap = (f->at + n) * 2;
        file->bytes = realloc(file->bytes, file->cap);
    }
    memcpy(file->bytes + f->at, bytes, n);
    f->at += n;
    if (f->at > file->len) file->len = f->at;
    return count;
}
static size_t fread(void *to, size_t size, size_t count, FILE *f) {
    if (!f->file) return 0;
    size_t n = size * count, left = f->file->len - f->at;
    if (n > left) n = left;
    memcpy(to, f->file->bytes + f->at, n);
    f->at += n;
    return n / size;
}
static Stored *stored_called(const char *name) {
    Stored *file = stored;
    while (file && strcmp(file->name, name) != 0) file = file->next;
    return file;
}
static Stored *stored_new(const char *name) {
    Stored *file = malloc(sizeof *file);
    *file = (Stored){stored, malloc(strlen(name) + 1)};
    memcpy(file->name, name, strlen(name) + 1);
    return stored = file;
}
/* While a page is worked on, live.c has these, and its files are those of the computer. */
__attribute__((weak)) long long page_live_stamp(const char *name) { (void)name; return -1; }
__attribute__((weak)) void page_live_read(const char *name) { (void)name; }
__attribute__((weak)) void page_live_wrote(const char *name, const void *bytes, size_t len) { (void)name; (void)bytes; (void)len; }

/* Room for all that is in the file `name`. */
void *page_store(const char *name, size_t len) {
    Stored *file = stored_called(name);
    if (!file) file = stored_new(name);
    if (len > file->cap) {
        file->cap = len;
        file->bytes = realloc(file->bytes, len);
    }
    file->len = len;
    return file->bytes;
}
/* All that is in the file `name`, NULL when there is none. */
void *page_stored(const char *name, size_t *len) {
    Stored *file = stored_called(name);
    *len = file ? file->len : 0;
    return file ? file->bytes : NULL;
}
static long long page_stamp(const char *name) {
    long long live = page_live_stamp(name);
    if (live >= 0) return live;
    Stored *file = stored_called(name);
    return file ? file->stamp : 0;
}
static FILE *fopen(const char *name, const char *mode) {
    if (mode[0] != 'w') page_live_read(name);
    Stored *file = stored_called(name);
    if (!file) {
        if (mode[0] == 'r') return NULL;
        file = stored_new(name);
    }
    if (mode[0] == 'w') file->len = 0;
    FILE *f = malloc(sizeof *f);
    *f = (FILE){file, mode[0] == 'a' ? file->len : 0, mode[0] != 'r'};
    return f;
}
static int fclose(FILE *f) {
    static long long written;
    if (f->writes) {
        f->file->stamp = ++written;
        page_live_wrote(f->file->name, f->file->bytes, f->file->len);
    }
    free(f);
    return 0;
}
/* A page's files have no folders to stand in. */
long long mkdir_all(const char *path) { (void)path; return 1; }
long long fs_remove_tree(const char *path) { (void)path; return -1; }
long long fs_rename(const char *from, const char *to) { (void)from; (void)to; return -1; }
long long file_exists(const char *path) {
    for (Stored *at = stored; at; at = at->next)
        if (strcmp(at->name, path) == 0) return 1;
    return 0;
}
long long file_mtime(const char *path) {
    for (Stored *at = stored; at; at = at->next)
        if (strcmp(at->name, path) == 0) return at->stamp;
    return -1;
}
/* Nor is there another program to start: what starts one is told that it did not come. */
long long proc_start_to_file(const char *command, const char *path) { (void)command; (void)path; return -1; }
long long proc_stop(long long id) { (void)id; return 0; }
long long proc_wait_ready(long long id, long long ms) { (void)id; (void)ms; return 1; }
long long host_cpus(void) { return 1; }
long long remove_file(const char *path) {
    for (Stored **at = &stored; *at; at = &(*at)->next) {
        Stored *file = *at;
        if (strcmp(file->name, path) != 0) continue;
        *at = file->next;
        free(file->name);
        free(file->bytes);
        free(file);
        return 0;
    }
    return -1;
}
static int fseek(FILE *f, long long at, int from) {
    long long len = (long long)f->file->len, to = at + (from == SEEK_END ? len : 0);
    f->at = (size_t)(to > len ? len : to);
    return 0;
}
static long ftell(FILE *f) { return (long)f->at; }
static int fputs(const char *s, FILE *f) { return (int)fwrite(s, 1, strlen(s), f); }
static int fputc(int c, FILE *f) { char byte = (char)c; return (int)fwrite(&byte, 1, 1, f); }
int puts(const char *s) { fputs(s, stdout); return fputc('\n', stdout); }
int putchar(int c) { return fputc(c, stdout); }

/* The conversions the runtime and the compiler write: d u x X c s g, with
 * flags - and 0, a width and a precision. */
static int vsnprintf(char *out, size_t cap, const char *f, va_list ap) {
    size_t n = 0;
#define PUT(c) do { if (n + 1 < cap) out[n] = (c); n++; } while (0)
    for (; *f; f++) {
        if (*f != '%') { PUT(*f); continue; }
        int left = 0, zero = 0, width = 0, precision = -1, wide = 0;
        for (f++; *f == '-' || *f == '0'; f++) { if (*f == '-') left = 1; else zero = 1; }
        for (; *f >= '0' && *f <= '9'; f++) width = width * 10 + (*f - '0');
        if (*f == '.') {
            precision = 0;
            if (*++f == '*') { precision = va_arg(ap, int); f++; }
            for (; *f >= '0' && *f <= '9'; f++) precision = precision * 10 + (*f - '0');
        }
        for (; *f == 'l'; f++) wide++;
        char buf[48];
        const char *s = buf;
        size_t len = 0;
        if (*f == 's') {
            s = va_arg(ap, const char *);
            while (s[len] && (precision < 0 || len < (size_t)precision)) len++;
        } else if (*f == 'c') {
            buf[len++] = (char)va_arg(ap, int);
        } else if (*f == '%') {
            buf[len++] = '%';
        } else if (*f == 'g') {
            len = host_real_text(buf, precision < 0 ? 6 : precision, va_arg(ap, double));
        } else {
            int is_signed = *f == 'd';
            long long v = wide > 1 ? va_arg(ap, long long)
                        : is_signed ? va_arg(ap, int) : (long long)va_arg(ap, unsigned);
            unsigned long long u = is_signed && v < 0 ? 0 - (unsigned long long)v : (unsigned long long)v;
            unsigned base = *f == 'x' || *f == 'X' ? 16 : 10;
            char *p = buf + sizeof buf;
            do *--p = (*f == 'X' ? "0123456789ABCDEF" : "0123456789abcdef")[u % base]; while (u /= base);
            if (is_signed && v < 0) {
                if (zero) { PUT('-'); width--; } else *--p = '-';
            }
            s = p;
            len = (size_t)(buf + sizeof buf - p);
        }
        for (int i = (int)len; !left && i < width; i++) PUT(zero ? '0' : ' ');
        for (size_t i = 0; i < len; i++) PUT(s[i]);
        for (int i = (int)len; left && i < width; i++) PUT(' ');
    }
#undef PUT
    if (cap) out[n < cap ? n : cap - 1] = 0;
    return (int)n;
}
static int snprintf(char *out, size_t cap, const char *f, ...) {
    va_list ap;
    va_start(ap, f);
    int n = vsnprintf(out, cap, f, ap);
    va_end(ap);
    return n;
}
static int print_to(FILE *to, const char *f, va_list ap) {
    va_list again;
    va_copy(again, ap);
    size_t n = (size_t)vsnprintf(NULL, 0, f, again);
    va_end(again);
    char *line = malloc(n + 1);
    vsnprintf(line, n + 1, f, ap);
    fwrite(line, 1, n, to);
    free(line);
    return (int)n;
}
static int fprintf(FILE *to, const char *f, ...) {
    va_list ap;
    va_start(ap, f);
    int n = print_to(to, f, ap);
    va_end(ap);
    return n;
}
int printf(const char *f, ...) {
    va_list ap;
    va_start(ap, f);
    int n = print_to(stdout, f, ap);
    va_end(ap);
    return n;
}

/* ---- numbers ---- */
static size_t number_length(const char *s) {
    size_t n = 0;
    while (s[n] && n < 400) n++;
    return n;
}
static double strtod(const char *s, char **end) {
    (void)end;
    return host_text_real(s, number_length(s));
}
static long long strtoll(const char *s, char **end, int base) {
    (void)end;
    while (*s == ' ' || (*s >= '\t' && *s <= '\r')) s++;
    int negative = *s == '-';
    if (*s == '-' || *s == '+') s++;
    unsigned long long v = 0, most = (unsigned long long)INT64_MAX + (unsigned)negative;
    for (; *s >= '0' && *s <= '9'; s++) {
        unsigned digit = (unsigned)(*s - '0');
        v = v > (most - digit) / (unsigned)base ? most : v * (unsigned)base + digit;
    }
    return (long long)(negative ? 0 - v : v);
}
double sqrt(double v) { return __builtin_elementwise_sqrt(v); }
double floor(double v) { return __builtin_elementwise_floor(v); }
double ceil(double v) { return __builtin_elementwise_ceil(v); }
double round(double v) {
    double whole = __builtin_elementwise_trunc(v), rest = v - whole;
    return rest >= 0.5 ? whole + 1 : rest <= -0.5 ? whole - 1 : whole;
}
/* clang calls this one when both what goes in and what comes out is an f32. */
float roundf(float v) { return (float)round(v); }

/* What clang calls for a product of 128 bits. */
__int128 __multi3(__int128 a, __int128 b) {
    unsigned long long x = (unsigned long long)a, y = (unsigned long long)b;
    unsigned long long x0 = (unsigned)x, x1 = x >> 32, y0 = (unsigned)y, y1 = y >> 32;
    unsigned long long low = x0 * y0, mid = x1 * y0 + (low >> 32), mid2 = x0 * y1 + (unsigned)mid;
    unsigned long long high = x1 * y1 + (mid >> 32) + (mid2 >> 32)
        + (unsigned long long)(a >> 64) * y + x * (unsigned long long)(b >> 64);
    return (__int128)((unsigned __int128)high << 64 | (mid2 << 32 | (unsigned)low));
}

/* ---- clocks ---- */
long long __orion_time_now_ms(void) { return (long long)host_now_ms(); }
long long unix_now(void) { return (long long)(host_now_ms() / 1000); }
long long __orion_monotonic_ms(void) { return (long long)host_monotonic_ms(); }
/* The codes that are numbers: %Y %m %d %H %M %S. A page does not ask where on earth it is, so `local` is UTC as well. */
const char *orion_text_from_c(const char *s);
const char *time_format(long long unix_s, const char *fmt, long long local) {
    (void)local;
    long long days = unix_s / 86400, left = unix_s % 86400;
    if (left < 0) { left += 86400; days--; }
    /* Counted from the first of March in the year 0, so that the day that comes some years is the last. */
    long long z = days + 719468, era = (z >= 0 ? z : z - 146096) / 146097, doe = z - era * 146097;
    long long yoe = (doe - doe / 1460 + doe / 36524 - doe / 146096) / 365, doy = doe - (365 * yoe + yoe / 4 - yoe / 100);
    long long mp = (5 * doy + 2) / 153, day = doy - (153 * mp + 2) / 5 + 1, month = mp < 10 ? mp + 3 : mp - 9;
    long long year = yoe + era * 400 + (month <= 2);
    static char buf[256];
    int n = 0;
    for (; *fmt && n < 240; fmt++) {
        if (*fmt != '%' || !fmt[1]) { buf[n++] = *fmt; continue; }
        long long v; int wide = 2;
        switch (*++fmt) {
        case 'Y': v = year; wide = 4; break;
        case 'm': v = month; break;
        case 'd': v = day; break;
        case 'H': v = left / 3600; break;
        case 'M': v = left / 60 % 60; break;
        case 'S': v = left % 60; break;
        default: buf[n++] = *fmt; continue;
        }
        for (int i = wide - 1; i >= 0; i--) { buf[n + i] = (char)('0' + v % 10); v /= 10; }
        n += wide;
    }
    buf[n] = 0;
    return orion_text_from_c(buf);
}
/* A page's memory only grows, so what it holds is what it has asked for. */
long long host_free_kb(void) { return 0; }
long long host_rss_kb(void) { return (long long)__builtin_wasm_memory_size(0) * 64; }

#include "orion_rt.c"
#include "screen_web.c"

/* Bytes nobody can guess, as orion_cli.c has them. */
void IMPORT(host_entropy)(void *to, int n);
long long *entropy_bytes(long long n) {
    if (n < 0) n = 0;
    long long *out = (long long *)orion_list_make(n);
    unsigned char byte;
    for (long long i = 0; i < n; i++) {
        host_entropy(&byte, 1);
        out[2 + i] = byte;
    }
    return out;
}

/* ---- a line to a host (orbs/net) ----
 * A page has no sockets, only a WebSocket, or a way of its own to carry letters: that is
 * for the page. The sockets of a program answer that they could not. */
int IMPORT(host_wire_open)(const char *address, size_t n);
int IMPORT(host_wire_state)(int line);
void IMPORT(host_wire_send)(int line, double place, const char *bytes, size_t n);
double IMPORT(host_wire_from)(int line);
int IMPORT(host_wire_size)(int line);
void IMPORT(host_wire_take)(int line, char *to);
long long page_wire_open(const char *address) { return host_wire_open(address, (size_t)orion_tlen_c(address)); }
long long page_wire_state(long long line) { return host_wire_state((int)line); }
long long page_wire_send(long long line, long long place, const char *data) {
    long long n = orion_tlen_c(data);
    host_wire_send((int)line, (double)place, data, (size_t)n);
    return n;
}
/* Where the next letter is from, if there is one. */
long long page_wire_from(long long line) { return (long long)host_wire_from((int)line); }
const char *page_wire_next(long long line) {
    int n = host_wire_size((int)line);
    if (n <= 0) return orion_text_empty();
    char *out = orion_text_alloc(n);
    host_wire_take((int)line, out);
    out[n] = 0;
    return out;
}
long long wire_door(long long port) { (void)port; return -1; }
long long wire_accept(long long door) { (void)door; return -1; }
long long wire_say(long long sock, const char *data) { (void)sock; (void)data; return -1; }
const char *exe_path(void) { return orion_text_empty(); }
const char *wire_hear(long long sock, long long most) { (void)sock; (void)most; return orion_text_empty(); }
long long wire_close(long long sock) { (void)sock; return 0; }
long long wire_patience(long long sock, long long ms) { (void)sock; (void)ms; return -1; }
long long wire_ready(long long sock, long long ms, long long to_send) { (void)sock; (void)ms; (void)to_send; return 0; }
long long wire_open(long long port) { (void)port; return -1; }
long long wire_post(long long sock, const char *host, long long port, const char *data) { (void)sock; (void)host; (void)port; (void)data; return -1; }
const char *wire_next(long long sock, long long most) { (void)sock; (void)most; return orion_text_empty(); }
const char *wire_sender(void) { return orion_text_empty(); }
// Nothing lies beside a page, but the page that holds the compiler has files of its own.
__attribute__((weak)) const char *orion_dir_list(const char *dir) { (void)dir; return orion_text_empty(); }
long long wire_port(long long sock) { (void)sock; return -1; }
long long wire_call(const char *host, long long port) { (void)host; (void)port; return 0; }
long long wire_called(long long call) { (void)call; return -2; }
void wire_give_up(long long call) { (void)call; }
long long wire_home(void) { return -1; }

/* ---- speakers, for orbs/sound ---- */
int IMPORT(host_speakers_want)(void);
void IMPORT(host_speakers_play)(const void *samples, int frames);
/* The browser chooses where it is heard. */
const char *spk_outputs(void) { return orion_text_empty(); }
i64 spk_use(const char *name) { (void)name; return 0; }
i64 spk_wanted(void) { return host_speakers_want(); }
i64 spk_give(const void *list) { host_speakers_play(list_items(list), (int)(list_length(list) / 2)); return 0; }

/* What a public function answers the page with is held until the page's next
 * call, so a text can be read out of memory and nothing has to be given back. */
void orion_page_answer(long long word) {
    static long long answered = 0;
    long long was = answered;
    answered = orion_held(word);
    orion_drop(was);
}
