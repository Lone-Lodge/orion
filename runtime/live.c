/* live.c - the door into a running program that `orbs/bridge` answers through.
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

#if !defined(__wasm__) /* a page asks its own program */
#include <stdlib.h>
#include <string.h>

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
