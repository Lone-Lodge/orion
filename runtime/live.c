/* live.c - the door into a running program that `orbs/live_link` answers through.
 *
 * Linked in by `orbit run`, `debug`, `dev`, `test` and `--live`, and by nothing else:
 * orion_rt.c has weak answers of "no" in its place, so a program that is handed to
 * others has no door at all, and nothing in it can be set to open one.
 *
 * Only this computer can reach it. A question is `orion bridge <bytes>\n` and that many
 * bytes, and the answer `ok <bytes>\n` or `no <bytes>\n` and the bytes. The first line is
 * also what keeps web pages out: a browser begins with a word of its own, and is hung up on.
 */
long long live_on(void) { return 1; }

#if !defined(__wasm__)
extern const char *env_get(const char *name);
/* `<folder>|<version>` when `orbit run` follows the code of this program, or "". */
const char *live_follow(void) { return env_get("ORION_FOLLOW"); }
#endif

#if defined(__wasm__)
/* A page has no door of its own. `orbit run --page` has one, and hands on what comes in
 * through it to runtime/orion_live.js, which these ask. Without it nobody asks, and the
 * page's program can ask itself. */
#define PAGE(name) __attribute__((import_module("env"), import_name(#name))) name
int PAGE(host_live_version)(void);
double PAGE(host_live_stamp)(const char *name, int n);
void PAGE(host_live_read)(const char *name, int n, void *(*room)(int));
void PAGE(host_live_wrote)(const char *name, int n, const void *bytes, int len);
int PAGE(host_live_open)(int port);
int PAGE(host_live_next)(void);
void PAGE(host_live_question)(int who, void *(*room)(int));
void PAGE(host_live_answer)(int who, const char *said, int n);
char *orion_text_alloc(long long len);
const char *orion_text_from_c(const char *text);
long long orion_file_write(const char *path, const char *bytes);
void *page_store(const char *name, __SIZE_TYPE__ len);

static int bytes_in(const char *name) {
    int n = 0;
    while (name[n]) n++;
    return n;
}
static const char *asked_name;
static char *asked_text;
static void *room_in_file(int size) { return page_store(asked_name, (__SIZE_TYPE__)size); }
static void *room_in_text(int size) {
    asked_text = orion_text_alloc(size);
    asked_text[size] = 0;
    return asked_text;
}

long long page_live_stamp(const char *name) { return (long long)host_live_stamp(name, bytes_in(name)); }
void page_live_read(const char *name) {
    asked_name = name;
    host_live_read(name, bytes_in(name), room_in_file);
}
void page_live_wrote(const char *name, const void *bytes, __SIZE_TYPE__ len) {
    host_live_wrote(name, bytes_in(name), bytes, (int)len);
}

const char *live_follow(void) {
    char said[24] = "live|";
    int version = host_live_version(), at = 5, size = 1;
    if (version < 1) return orion_text_from_c("");
    while (version / size > 9) size *= 10;
    for (; size; size /= 10) said[at++] = (char)('0' + version / size % 10);
    said[at] = 0;
    return orion_text_from_c(said);
}
long long live_open(long long port) { return host_live_open((int)port); }
long long live_shut(void) { return 0; }
long long live_next(void) { return host_live_next(); }
const char *live_question(long long who) {
    host_live_question((int)who, room_in_text);
    return asked_text;
}
long long live_answer(long long who, const char *said) {
    host_live_answer((int)who, said, (int)((const long long *)said)[-1]);
    return 1;
}
long long live_hand(const char *path, const char *bytes) { return orion_file_write(path, bytes); }
long long live_wait(void) { return 0; }
const char *live_folder(void) { return orion_text_from_c(""); }
/* The page takes over between two turns, so this one is taken to its end. */
long long live_leave(void) { return 0; }

#else
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

void __orion_sleep_ms(long long ms);
extern int orion_write_lasts;
long long orion_file_write(const char *path, const char *bytes);

#if defined(_WIN32)
/* C's own rename does not take the place of a file that is there. */
__declspec(dllimport) int __stdcall MoveFileExA(const char *from, const char *to, unsigned long how);
#define REPLACE(from, to) (MoveFileExA(from, to, 1) != 0)
#else
#define REPLACE(from, to) (rename(from, to) == 0)
#endif

/* The file is there first when all of it is, and until then the one before it is whole. */
long long live_hand(const char *path, const char *bytes) {
    char part[1024];
    FILE *there = fopen(path, "rb");
    orion_write_lasts = 1;
    if (there) { /* `orion_file_write` does it for one that is there */
        fclose(there);
        return orion_file_write(path, bytes);
    }
    if ((size_t)snprintf(part, sizeof part, "%s.part", path) >= sizeof part) return 0;
    if (orion_file_write(part, bytes)) {
        /* On Windows who looks through new files for viruses may hold a large one for a while. */
        for (int tries = 0; tries < 200; tries++) {
            if (REPLACE(part, path)) return 1;
            __orion_sleep_ms(25);
        }
    }
    remove(part);
    return 0;
}
/* A window that has had a picture hears what is typed in it while it waits for the next version, and hands that on when it leaves. */
static void (*waits)(long long leaves);
long long live_tell_waits(void (*hands)(long long leaves)) { waits = hands; return 0; }
long long live_wait(void) {
    if (waits) waits(0);
    __orion_sleep_ms(2);
    return 1;
}
/* The folder that the program runs in, for whoever asks from another one. */
const char *orion_text_from_c(const char *text);
#ifdef _WIN32
__declspec(dllimport) unsigned long __stdcall GetCurrentDirectoryA(unsigned long size, char *to);
#else
#include <unistd.h>
#endif
const char *live_folder(void) {
    char at[4096] = "";
#ifdef _WIN32
    if (GetCurrentDirectoryA(sizeof at, at) >= sizeof at) at[0] = 0;
#else
    if (!getcwd(at, sizeof at)) at[0] = 0;
#endif
    return orion_text_from_c(at);
}
long long live_leave(void) {
    if (waits) waits(1);
    fflush(stdout);
    exit(0);
}

char *orion_text_alloc(long long len);
long long tcp_listen(long long port);
long long tcp_accept(long long listener);
long long tcp_connect_wait(const char *host, long long port, long long ms);
long long tcp_recv_into(long long conn, char *to, long long most);
long long tcp_send_len(long long conn, const char *data);
long long tcp_close(long long h);
long long tcp_set_timeout(long long sock, long long ms);
long long sock_wait_ready(long long fd, long long ms, long long want_write);

#define CALLERS 16
#define LONGEST (1 << 24)
#define HELLO "orion bridge "

/* `size` is how long the question is, -1 until its first line is here. */
typedef struct { long long sock, size, got, room; char *bytes; int used, taken; } caller;
static caller callers[CALLERS];
static long long door = -1;

static void hang_up(caller *c) {
    tcp_close(c->sock);
    free(c->bytes);
    *c = (caller){0};
}

long long live_open(long long port) {
    if (door >= 0) tcp_close(door);
    door = -1;
    for (int i = 0; i < CALLERS; i++) if (callers[i].used) hang_up(&callers[i]);
#ifdef _WIN32
    /* Windows lets two programs listen at the same port. */
    long long other = tcp_connect_wait("127.0.0.1", port, 50);
    if (other >= 0) { tcp_close(other); return -1; }
#endif
    door = tcp_listen(port);
    return door < 0 ? -1 : 0;
}

/* Another version of the program answers from now on. */
long long live_shut(void) {
    for (int i = 0; i < CALLERS; i++) if (callers[i].used) hang_up(&callers[i]);
    if (door >= 0) tcp_close(door);
    door = -1;
    return 0;
}

/* Takes what has come, and answers 0 if the caller should be hung up on. */
static int hear(caller *c) {
    if (c->got + 4096 > c->room) {
        long long room = c->room ? c->room * 2 : 8192;
        char *more = (char *)realloc(c->bytes, (size_t)room);
        if (!more) return 0;
        c->bytes = more;
        c->room = room;
    }
    long long n = tcp_recv_into(c->sock, c->bytes + c->got, c->room - c->got);
    if (n <= 0) return 0;
    c->got += n;
    if (c->size >= 0) return 1;
    long long hello = (long long)strlen(HELLO), same = c->got < hello ? c->got : hello;
    if (memcmp(c->bytes, HELLO, (size_t)same) != 0) return 0;
    long long size = 0, at = hello;
    for (; at < c->got && c->bytes[at] >= '0' && c->bytes[at] <= '9'; at++) {
        size = size * 10 + (c->bytes[at] - '0');
        if (size > LONGEST) return 0;
    }
    if (at >= c->got) return 1;
    if (c->bytes[at] != '\n') return 0;
    c->got -= at + 1;
    memmove(c->bytes, c->bytes + at + 1, (size_t)c->got);
    c->size = size;
    return 1;
}

/* Who has asked something that nobody has taken yet, or -1. Never waits. */
long long live_next(void) {
    if (door < 0) return -1;
    while (sock_wait_ready(door, 0, 0)) {
        int at = 0;
        while (at < CALLERS && callers[at].used) at++;
        long long sock = tcp_accept(door);
        if (sock < 0) break;
        if (at == CALLERS) { tcp_close(sock); continue; }
        tcp_set_timeout(sock, 2000);
        callers[at] = (caller){.sock = sock, .size = -1, .used = 1};
    }
    for (int i = 0; i < CALLERS; i++) {
        caller *c = &callers[i];
        if (!c->used || c->taken) continue;
        while ((c->size < 0 || c->got < c->size) && sock_wait_ready(c->sock, 0, 0))
            if (!hear(c)) { hang_up(c); break; }
        if (c->used && c->size >= 0 && c->got >= c->size) { c->taken = 1; return i; }
    }
    return -1;
}

const char *live_question(long long who) {
    int there = who >= 0 && who < CALLERS && callers[who].taken;
    long long size = there ? callers[who].size : 0;
    char *out = orion_text_alloc(size);
    if (size) memcpy(out, callers[who].bytes, (size_t)size);
    out[size] = 0;
    return out;
}

/* `said` holds the first line of the answer as well. */
long long live_answer(long long who, const char *said) {
    if (who < 0 || who >= CALLERS || !callers[who].taken) return -1;
    long long sent = tcp_send_len(callers[who].sock, said);
    hang_up(&callers[who]);
    return sent;
}
#endif
