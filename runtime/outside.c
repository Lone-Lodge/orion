/* outside.c - how orbs/net reaches other programs and services without the game waiting.
 *
 * Linked in only when a program uses it. A line is a stream of bytes: over TCP, or through the
 * pipe or socket another program on this computer has opened. Whatever may take time (looking
 * up a name, coming through, a whole request) is done by a thread of its own, and the program
 * asks how it went. HTTPS is curl's, which every desktop system has: what it is to do goes to
 * it through a pipe, since what stands on a command line can be read by every other program.
 * A page has WebSocket and fetch instead, in orion_host.js.
 */
#if defined(__wasm__)
typedef long long i64;
#define PAGE(name) __attribute__((import_module("env"), import_name(#name))) name
int PAGE(host_out_open)(const char *address, int n);
int PAGE(host_out_state)(int line);
int PAGE(host_out_size)(int line);
void PAGE(host_out_take)(int line, char *to);
void PAGE(host_out_say)(int line, const char *bytes, int n);
void PAGE(host_out_shut)(int line);
int PAGE(host_out_ask)(const char *way, int wn, const char *url, int un, const char *heads, int hn, const char *body, int bn, double most);
int PAGE(host_out_status)(int job);
int PAGE(host_out_answer_size)(int job);
void PAGE(host_out_answer)(int job, char *to);
char *orion_text_alloc(i64 len);
i64 orion_tlen_c(const char *p);
#define SIZE(t) ((int)orion_tlen_c(t))

i64 outw_in_page(void) { return 1; }
i64 outw_open(const char *address, i64 port) { (void)port; return host_out_open(address, SIZE(address)); }
i64 outw_state(i64 line) { return host_out_state((int)line); }
const char *outw_hear(i64 line) {
    int n = host_out_size((int)line);
    char *out = orion_text_alloc(n > 0 ? n : 0);
    if (n > 0) host_out_take((int)line, out);
    return out;
}
/* Whether there is a message at all, since one may be empty. */
i64 outw_waiting(i64 line) { return host_out_size((int)line) >= 0; }
i64 outw_say(i64 line, const char *bytes) { host_out_say((int)line, bytes, SIZE(bytes)); return 1; }
i64 outw_shut(i64 line) { host_out_shut((int)line); return 0; }
i64 outw_ask(const char *way, const char *url, const char *heads, const char *body, i64 most) {
    return host_out_ask(way, SIZE(way), url, SIZE(url), heads, SIZE(heads), body, SIZE(body), (double)most);
}
i64 outw_status(i64 job) { return host_out_status((int)job); }
const char *outw_answer(i64 job) {
    int n = host_out_answer_size((int)job);
    char *out = orion_text_alloc(n);
    host_out_answer((int)job, out);
    return out;
}
i64 outw_pid(void) { return 0; }

/* For orbs/streaming. */
int PAGE(host_out_share)(const char *name, int nn, const char *kind, int kn, const char *words, int wn, const char *bytes, int bn);
int PAGE(host_out_shared)(int job);
int PAGE(host_out_clip)(int seconds);
int PAGE(host_out_clip_end)(const char *name, int nn, const char *words, int wn);
i64 outw_share(const char *game, const char *name, const char *kind, const char *words, const char *bytes) {
    (void)game;
    return host_out_share(name, SIZE(name), kind, SIZE(kind), words, SIZE(words), bytes, SIZE(bytes));
}
const char *outw_shared_at(void) { return orion_text_alloc(0); }
i64 outw_shared(i64 job) { return host_out_shared((int)job); }
i64 outw_clip(i64 seconds) { return host_out_clip((int)seconds); }
i64 outw_clip_end(const char *name, const char *words) { return host_out_clip_end(name, SIZE(name), words, SIZE(words)); }

/* A page sends on by itself what was sent when it is closed. */
i64 outw_finish(i64 ms) { (void)ms; return 1; }

#else
#define _CRT_SECURE_NO_WARNINGS 1
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#ifdef _WIN32
#include <winsock2.h>
#include <ws2tcpip.h>
#include <windows.h>
#include <process.h>
#pragma comment(lib, "ws2_32.lib")
typedef SOCKET out_sock;
#define NO_SOCK INVALID_SOCKET
#define sock_close closesocket
#define WOULD_WAIT (WSAGetLastError() == WSAEWOULDBLOCK)
#define SEND_FLAGS 0
#else
#include <errno.h>
#include <fcntl.h>
#include <netdb.h>
#include <poll.h>
#include <pthread.h>
#include <signal.h>
#include <spawn.h>
#include <sys/socket.h>
#include <sys/stat.h>
#include <sys/un.h>
#include <sys/wait.h>
#include <unistd.h>
extern char **environ;
typedef int out_sock;
#define NO_SOCK (-1)
#define sock_close close
#define WOULD_WAIT (errno == EAGAIN || errno == EWOULDBLOCK || errno == EINTR)
#ifdef MSG_NOSIGNAL
#define SEND_FLAGS MSG_NOSIGNAL
#else
#define SEND_FLAGS 0
#endif
#endif

typedef long long i64;
char *orion_text_alloc(i64 len);
i64 orion_tlen_c(const char *p);
i64 __orion_monotonic_ms(void);
const char *orion_text_empty(void);

i64 outw_in_page(void) { return 0; }

/* A thread that nobody waits for. */
#ifdef _WIN32
#define THREAD static unsigned __stdcall
#define THREAD_END return 0
static int begin(unsigned(__stdcall *work)(void *), void *given) {
    HANDLE t = (HANDLE)_beginthreadex(NULL, 0, work, given, 0, NULL);
    if (t) CloseHandle(t);
    return t != NULL;
}
static void rest(int ms) { Sleep((DWORD)ms); }
#else
#define THREAD static void *
#define THREAD_END return NULL
static int begin(void *(*work)(void *), void *given) {
    pthread_t t;
    if (pthread_create(&t, NULL, work, given) != 0) return 0;
    pthread_detach(t);
    return 1;
}
static void rest(int ms) { usleep((useconds_t)ms * 1000); }
#endif

/* ---- lines ---- */
enum { FREE, COMING, OPEN, SHUT };
#define MOST_LINES 16
#define MOST_WAITING (1 << 20)
typedef struct {
    int state;          /* the thread that connects writes it last */
    int is_left;        /* hung up on while it was still coming through */
    out_sock sock;
    char *host, port[8];
    char *late;         /* what the other end has not taken yet */
    size_t late_n;
#ifdef _WIN32
    HANDLE pipe;
#endif
} out_line;
static out_line lines[MOST_LINES];
#define STATE(l) __atomic_load_n(&(l)->state, __ATOMIC_ACQUIRE)
#define SET(l, v) __atomic_store_n(&(l)->state, v, __ATOMIC_RELEASE)

static void no_waiting(out_sock s) {
#ifdef _WIN32
    u_long on = 1;
    ioctlsocket(s, FIONBIO, &on);
#else
    fcntl(s, F_SETFL, fcntl(s, F_GETFL, 0) | O_NONBLOCK);
    fcntl(s, F_SETFD, FD_CLOEXEC);
#ifdef SO_NOSIGPIPE
    int one = 1;
    setsockopt(s, SOL_SOCKET, SO_NOSIGPIPE, &one, sizeof one);
#endif
#endif
}

static void let_go(out_line *l) {
    if (l->sock != NO_SOCK) sock_close(l->sock);
#ifdef _WIN32
    if (l->pipe) CloseHandle(l->pipe);
    l->pipe = NULL;
#endif
    l->sock = NO_SOCK;
    free(l->host);
    free(l->late);
    l->host = l->late = NULL;
    l->late_n = 0;
}

static out_sock reach(const char *host, const char *port, const struct addrinfo *want) {
    struct addrinfo *all = NULL;
    out_sock s = NO_SOCK;
    if (getaddrinfo(host, port, want, &all) != 0) return NO_SOCK;
    for (struct addrinfo *a = all; a; a = a->ai_next) {
        s = socket(a->ai_family, a->ai_socktype, a->ai_protocol);
        if (s == NO_SOCK) continue;
        if (connect(s, a->ai_addr, (int)a->ai_addrlen) == 0) break;
        sock_close(s);
        s = NO_SOCK;
    }
    freeaddrinfo(all);
    return s;
}

/* It holds the line until it has said OPEN or SHUT. */
THREAD come_through(void *given) {
    out_line *l = (out_line *)given;
    struct addrinfo want;
    out_sock s = NO_SOCK;
    memset(&want, 0, sizeof want);
    want.ai_family = AF_UNSPEC;
    want.ai_socktype = SOCK_STREAM;
    /* `localhost` is two addresses, and Windows takes two seconds to say that nobody is at the
     * newer one, where few programs listen. So the old one is asked first there. */
    if (!strcmp(l->host, "localhost")) {
        want.ai_family = AF_INET;
        s = reach(l->host, l->port, &want);
        want.ai_family = AF_INET6;
    }
    if (s == NO_SOCK) s = reach(l->host, l->port, &want);
    if (s != NO_SOCK) no_waiting(s);
    l->sock = s;
    if (__atomic_exchange_n(&l->is_left, 2, __ATOMIC_ACQ_REL) == 1) {
        let_go(l);
        SET(l, FREE);
    } else SET(l, s == NO_SOCK ? SHUT : OPEN);
    THREAD_END;
}

/* `pipe:discord-ipc` is the first of `discord-ipc-0` to `-9` that somebody listens at. */
static int open_pipe(out_line *l, const char *name) {
#ifdef _WIN32
    char path[300];
    for (int i = 0; i < 10; i++) {
        snprintf(path, sizeof path, "\\\\.\\pipe\\%s-%d", name, i);
        HANDLE h = CreateFileA(path, GENERIC_READ | GENERIC_WRITE, 0, NULL, OPEN_EXISTING, SECURITY_SQOS_PRESENT | SECURITY_ANONYMOUS, NULL);
        if (h != INVALID_HANDLE_VALUE) { l->pipe = h; return 1; }
    }
#else
    static const char *const said[] = {"XDG_RUNTIME_DIR", "TMPDIR", "TMP", "TEMP", NULL};
    /* A Discord out of Flatpak or Snap has a folder of its own there. */
    static const char *const inside[] = {"", "app/com.discordapp.Discord/", "snap.discord/"};
    for (int k = 0; k < 5; k++) {
        const char *folder = said[k] ? getenv(said[k]) : "/tmp";
        if (!folder || !folder[0]) continue;
        for (int j = 0; j < 3; j++)
            for (int i = 0; i < 10; i++) {
                struct sockaddr_un a;
                memset(&a, 0, sizeof a);
                a.sun_family = AF_UNIX;
                int n = snprintf(a.sun_path, sizeof a.sun_path, "%s/%s%s-%d", folder, inside[j], name, i);
                if (n < 0 || n >= (int)sizeof a.sun_path || access(a.sun_path, F_OK) != 0) continue;
                out_sock s = socket(AF_UNIX, SOCK_STREAM, 0);
                if (s == NO_SOCK) return 0;
                no_waiting(s);
                if (connect(s, (struct sockaddr *)&a, sizeof a) == 0) { l->sock = s; return 1; }
                sock_close(s);
            }
    }
#endif
    return 0;
}

i64 outw_open(const char *address, i64 port) {
    out_line *l = NULL;
    int at = 0;
    for (; at < MOST_LINES; at++)
        if (STATE(&lines[at]) == FREE) { l = &lines[at]; break; }
    if (!l) return -1;
    memset(l, 0, sizeof *l);
    l->sock = NO_SOCK;
    if (!strncmp(address, "pipe:", 5)) {
        SET(l, open_pipe(l, address + 5) ? OPEN : SHUT);
        return at;
    }
#ifdef _WIN32
    static int is_up;
    WSADATA w;
    if (!is_up++) WSAStartup(MAKEWORD(2, 2), &w);
#endif
    size_t n = strlen(address);
    l->host = (char *)malloc(n + 1);
    if (!l->host) return -1;
    memcpy(l->host, address, n + 1);
    snprintf(l->port, sizeof l->port, "%d", (int)(port & 0xffff));
    SET(l, COMING);
    if (!begin(come_through, l)) { let_go(l); SET(l, FREE); return -1; }
    return at;
}

static out_line *line_of(i64 at) { return at >= 0 && at < MOST_LINES ? &lines[at] : NULL; }

/* 0 is on its way, 1 is open, 2 is closed. */
i64 outw_state(i64 at) {
    out_line *l = line_of(at);
    int state = l ? STATE(l) : SHUT;
    return state == COMING ? 0 : state == OPEN ? 1 : 2;
}

/* How much of it was taken, or -1 when the line is gone. */
static i64 hand_over(out_line *l, const char *bytes, size_t n) {
#ifdef _WIN32
    if (l->pipe) {
        DWORD wrote = 0;
        return WriteFile(l->pipe, bytes, (DWORD)n, &wrote, NULL) ? (i64)wrote : -1;
    }
#endif
    int r = (int)send(l->sock, bytes, (int)n, SEND_FLAGS);
    return r >= 0 ? r : WOULD_WAIT ? 0 : -1;
}

static void send_late(out_line *l) {
    if (!l->late_n) return;
    i64 r = hand_over(l, l->late, l->late_n);
    if (r < 0) { SET(l, SHUT); return; }
    l->late_n -= (size_t)r;
    memmove(l->late, l->late + r, l->late_n);
}

i64 outw_say(i64 at, const char *bytes) {
    out_line *l = line_of(at);
    size_t n = (size_t)orion_tlen_c(bytes), done = 0;
    if (!l || STATE(l) != OPEN) return 0;
    if (!l->late_n) {
        i64 r = hand_over(l, bytes, n);
        if (r < 0) { SET(l, SHUT); return 0; }
        done = (size_t)r;
    }
    if (done == n) return 1;
    /* One who does not listen for so long is not coming back. */
    char *more = l->late_n + n - done > MOST_WAITING ? NULL : (char *)realloc(l->late, l->late_n + n - done);
    if (!more) { SET(l, SHUT); return 0; }
    memcpy(more + l->late_n, bytes + done, n - done);
    l->late = more;
    l->late_n += n - done;
    return 1;
}

const char *outw_hear(i64 at) {
    static char room[65536];
    out_line *l = line_of(at);
    i64 n = 0;
    if (!l || STATE(l) != OPEN) return orion_text_empty();
    send_late(l);
#ifdef _WIN32
    if (l->pipe) {
        DWORD there = 0, got = 0;
        if (!PeekNamedPipe(l->pipe, NULL, 0, NULL, &there, NULL)) { SET(l, SHUT); return orion_text_empty(); }
        if (there && !ReadFile(l->pipe, room, there < sizeof room ? there : (DWORD)sizeof room, &got, NULL)) { SET(l, SHUT); return orion_text_empty(); }
        n = got;
    } else
#endif
    {
        n = recv(l->sock, room, sizeof room, 0);
        if (n == 0 || (n < 0 && !WOULD_WAIT)) SET(l, SHUT);
    }
    if (n <= 0) return orion_text_empty();
    char *out = orion_text_alloc(n);
    memcpy(out, room, (size_t)n);
    return out;
}
i64 outw_waiting(i64 at) { (void)at; return 0; }

i64 outw_shut(i64 at) {
    out_line *l = line_of(at);
    if (!l || STATE(l) == FREE) return 0;
    /* One that is still coming through is let go of by its thread. */
    if (STATE(l) == COMING && __atomic_exchange_n(&l->is_left, 1, __ATOMIC_ACQ_REL) == 0) return 0;
    while (STATE(l) == COMING) rest(1);
    let_go(l);
    SET(l, FREE);
    return 0;
}

/* ---- requests ---- */
#define MOST_JOBS 8
typedef struct {
    int state;              /* FREE, COMING, then SHUT when there is an answer */
    int code;
    char *told, *file;      /* what curl is told, and the file with what is sent */
    char *answer;
    size_t answer_n, room, most;
    int is_cut;
} out_job;
static out_job jobs[MOST_JOBS];

static void drop_job(out_job *j) {
    free(j->told);
    free(j->file);
    free(j->answer);
    j->told = j->file = j->answer = NULL;
    j->answer_n = j->room = 0;
}

static void keep_answer(out_job *j, const char *more, size_t n) {
    if (j->is_cut) return;
    /* 64 for the number that curl writes last. */
    if (j->answer_n + n > j->most + 64) { j->is_cut = 1; return; }
    if (j->answer_n + n + 1 > j->room) {
        size_t room = (j->answer_n + n + 1) * 2;
        char *all = (char *)realloc(j->answer, room);
        if (!all) { j->is_cut = 1; return; }
        j->answer = all;
        j->room = room;
    }
    memcpy(j->answer + j->answer_n, more, n);
    j->answer_n += n;
    j->answer[j->answer_n] = 0;
}

/* Runs curl to its end. 0 when there is none. */
static int run_curl(out_job *j) {
    char room[16384];
    size_t n = strlen(j->told), at = 0;
#ifdef _WIN32
    SECURITY_ATTRIBUTES sa = {sizeof sa, NULL, TRUE};
    STARTUPINFOA si;
    PROCESS_INFORMATION pi;
    HANDLE in_r, in_w, out_r, out_w;
    char line[] = "curl -q -K -";
    DWORD did;
    if (!CreatePipe(&in_r, &in_w, &sa, 0)) return 0;
    if (!CreatePipe(&out_r, &out_w, &sa, 0)) { CloseHandle(in_r); CloseHandle(in_w); return 0; }
    SetHandleInformation(in_w, HANDLE_FLAG_INHERIT, 0);
    SetHandleInformation(out_r, HANDLE_FLAG_INHERIT, 0);
    memset(&si, 0, sizeof si);
    si.cb = sizeof si;
    si.dwFlags = STARTF_USESTDHANDLES;
    si.hStdInput = in_r;
    si.hStdOutput = si.hStdError = out_w;
    /* Without a console of its own, or a black window would blink over the game. */
    BOOL ok = CreateProcessA(NULL, line, NULL, NULL, TRUE, CREATE_NO_WINDOW, NULL, NULL, &si, &pi);
    CloseHandle(in_r);
    CloseHandle(out_w);
    if (ok) {
        for (; at < n && WriteFile(in_w, j->told + at, (DWORD)(n - at), &did, NULL) && did; at += did) {}
        CloseHandle(in_w);
        while (ReadFile(out_r, room, sizeof room, &did, NULL) && did) keep_answer(j, room, did);
        WaitForSingleObject(pi.hProcess, INFINITE);
        CloseHandle(pi.hProcess);
        CloseHandle(pi.hThread);
    } else CloseHandle(in_w);
    CloseHandle(out_r);
    return ok;
#else
    int in[2], out[2];
    pid_t child = 0;
    char *words[] = {"curl", "-q", "-K", "-", NULL};
    posix_spawn_file_actions_t files;
    sigset_t broken;
    /* A curl that ends early would end the game too, by a signal. */
    sigemptyset(&broken);
    sigaddset(&broken, SIGPIPE);
    pthread_sigmask(SIG_BLOCK, &broken, NULL);
    if (pipe(in) != 0) return 0;
    if (pipe(out) != 0) { close(in[0]); close(in[1]); return 0; }
    fcntl(in[1], F_SETFD, FD_CLOEXEC);
    fcntl(out[0], F_SETFD, FD_CLOEXEC);
    posix_spawn_file_actions_init(&files);
    posix_spawn_file_actions_adddup2(&files, in[0], 0);
    posix_spawn_file_actions_adddup2(&files, out[1], 1);
    posix_spawn_file_actions_adddup2(&files, out[1], 2);
    if (in[0] > 2) posix_spawn_file_actions_addclose(&files, in[0]);
    if (out[1] > 2) posix_spawn_file_actions_addclose(&files, out[1]);
    int ok = posix_spawnp(&child, "curl", &files, NULL, words, environ) == 0;
    posix_spawn_file_actions_destroy(&files);
    close(in[0]);
    close(out[1]);
    if (ok) {
        while (at < n) {
            ssize_t r = write(in[1], j->told + at, n - at);
            if (r < 0 && errno == EINTR) continue;
            if (r <= 0) break;
            at += (size_t)r;
        }
        close(in[1]);
        for (;;) {
            ssize_t r = read(out[0], room, sizeof room);
            if (r < 0 && errno == EINTR) continue;
            if (r <= 0) break;
            keep_answer(j, room, (size_t)r);
        }
        while (waitpid(child, NULL, 0) < 0 && errno == EINTR) {}
    } else close(in[1]);
    close(out[0]);
    return ok;
#endif
}

THREAD ask_curl(void *given) {
    static const char none[] = "there is no curl on this computer, and it is what sends";
    out_job *j = (out_job *)given;
    static const char cut[] = "the answer is too large";
    if (run_curl(j) && j->is_cut) {
        j->answer_n = 0;
        j->is_cut = j->code = 0;
        keep_answer(j, cut, sizeof cut - 1);
    } else if (j->answer_n) {
        /* The last line is the number, 000 when nobody answered. */
        size_t end = j->answer_n;
        while (end && j->answer[end - 1] != '\n') end--;
        j->code = end ? atoi(j->answer + end) : 0;
        if (end) { j->answer_n = end - 1; j->answer[end - 1] = 0; }
    } else keep_answer(j, none, sizeof none - 1);
    if (j->file) remove(j->file);
    __atomic_store_n(&j->state, SHUT, __ATOMIC_RELEASE);
    THREAD_END;
}

/* A file only this user can read. NULL when it could not be made. */
static char *own_file(const char *bytes, size_t n) {
    char path[1024];
#ifdef _WIN32
    char folder[MAX_PATH + 1];
    if (!GetTempPathA(sizeof folder, folder) || !GetTempFileNameA(folder, "ori", 0, path)) return NULL;
    FILE *f = fopen(path, "wb");
    for (char *p = path; *p; p++) if (*p == '\\') *p = '/';
#else
    const char *folder = getenv("TMPDIR");
    snprintf(path, sizeof path, "%s/orion-XXXXXX", folder && folder[0] ? folder : "/tmp");
    int fd = mkstemp(path);
    if (fd < 0) return NULL;
    fcntl(fd, F_SETFD, FD_CLOEXEC);
    FILE *f = fdopen(fd, "wb");
#endif
    if (!f) return NULL;
    int whole = fwrite(bytes, 1, n, f) == n;
    whole = fclose(f) == 0 && whole;
    char *kept = whole ? (char *)malloc(strlen(path) + 1) : NULL;
    if (!kept) { remove(path); return NULL; }
    strcpy(kept, path);
    return kept;
}

/* Between quotes in what curl reads. */
static size_t quoted(char *to, const char *from, size_t n) {
    size_t at = 0;
    for (size_t i = 0; i < n; i++) {
        if (from[i] == '"' || from[i] == '\\') to[at++] = '\\';
        to[at++] = from[i];
    }
    return at;
}

/* `way` is GET, POST, PUT or DELETE, `heads` has a line for each header, and an answer longer than `most` is none. */
i64 outw_ask(const char *way, const char *url, const char *heads, const char *body, i64 most) {
    out_job *j = NULL;
    int at = 0;
    for (; at < MOST_JOBS; at++)
        if (__atomic_load_n(&jobs[at].state, __ATOMIC_ACQUIRE) == FREE) { j = &jobs[at]; break; }
    if (!j) return -1;
    memset(j, 0, sizeof *j);
    j->most = most > 0 ? (size_t)most : 0;
    size_t body_n = (size_t)orion_tlen_c(body), lines_n = 1;
    if (body_n && !(j->file = own_file(body, body_n))) return -1;
    for (const char *p = heads; *p; p++) lines_n += *p == '\n';
    size_t room = 600 + 2 * strlen(url) + 2 * strlen(heads) + 16 * lines_n + (j->file ? 2 * strlen(j->file) : 0);
    char *t = j->told = (char *)malloc(room);
    if (!t) { if (j->file) remove(j->file); drop_job(j); return -1; }
    /* What is large may take its time, as long as something goes or comes. */
    int is_large = body_n > 1000000 || j->most > 4 << 20, is_get = !strcmp(way, "GET");
    t += sprintf(t, "silent\nshow-error\nmax-time = %d\nspeed-limit = 1\nspeed-time = 45\nmax-filesize = %zu\nmax-redirs = 5\nproto = \"=http,https\"\nwrite-out = \"\\n%%{http_code}\"\n", is_large ? 1800 : 60, j->most ? j->most : 1);
    /* `way` is one of four words, and nothing else gets into what curl reads. */
    t += sprintf(t, "request = \"%s\"\nurl = \"", is_get ? "GET" : !strcmp(way, "PUT") ? "PUT" : !strcmp(way, "DELETE") ? "DELETE" : "POST");
    t += quoted(t, url, strcspn(url, "\r\n"));
    t += sprintf(t, "\"\n");
    for (const char *p = heads; *p;) {
        size_t n = strcspn(p, "\r\n");
        if (n) {
            t += sprintf(t, "header = \"");
            t += quoted(t, p, n);
            t += sprintf(t, "\"\n");
        }
        p += n + strspn(p + n, "\r\n");
    }
    if (j->file) {
        t += sprintf(t, "data-binary = \"@");
        t += quoted(t, j->file, strlen(j->file));
        t += sprintf(t, "\"\n");
    } else sprintf(t, is_get ? "location\n" : "data = \"\"\n");
    __atomic_store_n(&j->state, COMING, __ATOMIC_RELEASE);
    if (!begin(ask_curl, j)) {
        if (j->file) remove(j->file);
        drop_job(j);
        __atomic_store_n(&j->state, FREE, __ATOMIC_RELEASE);
        return -1;
    }
    return at;
}

/* -1 while it is on its way, 0 when nobody answered, or the number of the answer. */
i64 outw_status(i64 at) {
    if (at < 0 || at >= MOST_JOBS) return 0;
    int state = __atomic_load_n(&jobs[at].state, __ATOMIC_ACQUIRE);
    return state == COMING ? -1 : state == FREE ? 0 : jobs[at].code;
}

/* What was answered, once. */
const char *outw_answer(i64 at) {
    if (at < 0 || at >= MOST_JOBS || __atomic_load_n(&jobs[at].state, __ATOMIC_ACQUIRE) != SHUT) return orion_text_empty();
    out_job *j = &jobs[at];
    char *out = orion_text_alloc((i64)j->answer_n);
    if (j->answer_n) memcpy(out, j->answer, j->answer_n);
    drop_job(j);
    __atomic_store_n(&j->state, FREE, __ATOMIC_RELEASE);
    return out;
}

i64 outw_pid(void) {
#ifdef _WIN32
    return (i64)GetCurrentProcessId();
#else
    return (i64)getpid();
#endif
}

/* ---- for orbs/streaming ----
 * A program puts what is shared among the pictures of the one who plays. */
static char shared_at[1200];
static int make_folder(const char *path) {
#ifdef _WIN32
    return CreateDirectoryA(path, NULL) || GetLastError() == ERROR_ALREADY_EXISTS;
#else
    return mkdir(path, 0755) == 0 || errno == EEXIST;
#endif
}
i64 outw_share(const char *game, const char *name, const char *kind, const char *words, const char *bytes) {
    (void)kind;
    (void)words;
#ifdef _WIN32
    const char *home = getenv("USERPROFILE");
#else
    const char *home = getenv("HOME");
#endif
    const char *said = getenv("ORION_PICTURES");
    char folder[1000];
    shared_at[0] = 0;
    if (said && said[0]) snprintf(folder, sizeof folder, "%s", said);
    else snprintf(folder, sizeof folder, "%s/Pictures", home && home[0] ? home : ".");
    if (!make_folder(folder)) return -1;
    size_t n = strlen(folder);
    snprintf(folder + n, sizeof folder - n, "/%s", game);
    if (!make_folder(folder)) return -1;
    snprintf(shared_at, sizeof shared_at, "%s/%s", folder, name);
    FILE *f = fopen(shared_at, "wb");
    if (!f) { shared_at[0] = 0; return -1; }
    size_t size = (size_t)orion_tlen_c(bytes);
    int whole = fwrite(bytes, 1, size, f) == size;
    whole = fclose(f) == 0 && whole;
    if (!whole) { remove(shared_at); shared_at[0] = 0; return -1; }
    return 0;
}
i64 outw_shared(i64 job) { return job < 0 ? 3 : 2; }
const char *outw_shared_at(void) {
    size_t n = strlen(shared_at);
    char *out = orion_text_alloc((i64)n);
    memcpy(out, shared_at, n);
    return out;
}
i64 outw_clip(i64 seconds) { (void)seconds; return 0; }
i64 outw_clip_end(const char *name, const char *words) { (void)name; (void)words; return -1; }

/* For a program that is about to end: waits until all is sent, or for `ms`. */
i64 outw_finish(i64 ms) {
    i64 until = __orion_monotonic_ms() + ms;
    for (;;) {
        int left = 0;
        for (int i = 0; i < MOST_JOBS; i++) left += __atomic_load_n(&jobs[i].state, __ATOMIC_ACQUIRE) == COMING;
        if (!left) return 1;
        if (__orion_monotonic_ms() >= until) return 0;
        rest(5);
    }
}
#endif
