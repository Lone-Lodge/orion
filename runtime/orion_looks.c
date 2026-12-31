/* orion_looks.c - where a program is, looked at a thousand times a second. Part of orion_rt.c.
 *
 * `orbit run --record` hands over ORION_LOOKS, a file. A thread of its own asks where the program's first thread is, with
 * the way there (orion_way.c), and nothing has to be written in the program for it. The same way seen again is counted, for all of the
 * time and for each picture that took too long (record.c). `orbit` reads the file and says functions and lines.
 * A thread that waits, for the card or a file, is asked once where it stands, and then left alone until it goes on. */
#if !defined(__wasm__) && !defined(__APPLE__) && !defined(__ANDROID__) && (defined(__x86_64__) || defined(__aarch64__))
enum { LOOK_DEEP = 40, LOOK_ROOM = 1 << 17 };
enum { LOOK_WORKS, LOOK_WAITS, LOOK_OTHER }; /* the last is a helper on another core */
typedef struct { unsigned at[LOOK_DEEP]; unsigned char count, how, stands_for; unsigned picture; } look_seen;
static look_seen *looks;
static unsigned long long volatile looks_count;
static int volatile looks_on, looks_ended;
static uintptr_t looks_base;

/* The helpers of `loop parallel` and `aside` are looked at in turn, one each time, so a look at one stands for them all. */
enum { LOOK_OTHERS = 70 };
static int volatile look_other_count;

static void look_noted(const unsigned *at, int count, int how) {
    look_seen *it = &looks[__atomic_fetch_add(&looks_count, 1, __ATOMIC_RELAXED) % LOOK_ROOM];
    it->count = (unsigned char)count;
    it->how = (unsigned char)how;
    it->stands_for = (unsigned char)(how == LOOK_OTHER ? look_other_count : 1);
    it->picture = (unsigned)turns_recorded + 1;
    if (count) memcpy(it->at, at, (size_t)count * sizeof *at);
}

#if defined(_WIN32)
typedef struct { HANDLE thread; DWORD64 ends; } look_one; /* `ends` is where its stack does */
static look_one looks_at, look_others[LOOK_OTHERS];
enum { LOOK_STACK = 1 << 20 }; /* the most of a stack that is copied */
static DWORD64 *look_copy;     /* and nothing but zeros after it, for a frame that is larger than what is left */
static DWORD64 look_copy_ends;

/* The thread that calls. */
static int look_is_me(look_one *it, DWORD64 *room) {
    ULONG_PTR low = 0, high = 0;
    HANDLE me;
    GetCurrentThreadStackLimits(&low, &high);
    *room = high - low;
    it->ends = high;
    if (!DuplicateHandle(GetCurrentProcess(), GetCurrentThread(), GetCurrentProcess(), &me, 0, FALSE, DUPLICATE_SAME_ACCESS)) return 0;
    __atomic_store_n(&it->thread, me, __ATOMIC_RELEASE);
    return 1;
}
/* A dll may be let go of while the way through it is followed, and what is read of it is not there any more. Then the look
 * ends where it was, and only for the thread that looks: a fault in the program is still the program's. */
static CONTEXT look_safe;
static DWORD look_thread;
static int volatile look_follows, look_fell, look_found;
static LONG WINAPI look_falls(EXCEPTION_POINTERS *info) {
    if (GetCurrentThreadId() != look_thread || !look_follows || info->ExceptionRecord->ExceptionCode != EXCEPTION_ACCESS_VIOLATION) return EXCEPTION_CONTINUE_SEARCH;
    look_follows = 0;
    look_fell = 1;
    *info->ContextRecord = look_safe;
    return EXCEPTION_CONTINUE_EXECUTION;
}
static __attribute__((noinline)) void look_follow(CONTEXT *c, DWORD64 size, unsigned *at) {
    int exact = 1;
    for (int i = 0; i < 256 && look_found < LOOK_DEEP && c->Rip; i++) {
        DWORD64 image = 0, frame = 0;
        void *data = NULL;
        if (c->Rsp < (DWORD64)look_copy || c->Rsp + 8 > look_copy_ends) break;
        if (c->Rip >= looks_base && c->Rip < looks_base + size) {
            at[look_found] = (unsigned)(c->Rip - looks_base - (exact ? 0 : 1));
            look_found = look_found + 1;
        }
        PRUNTIME_FUNCTION entry = RtlLookupFunctionEntry(c->Rip, &image, NULL);
        if (entry) RtlVirtualUnwind(0, image, c->Rip, entry, c, &data, &frame, NULL);
        else if (i == 0) { c->Rip = *(DWORD64 *)c->Rsp; c->Rsp += 8; }
        else break;
        exact = 0;
    }
}
/* Where a thread stands. While it stands still nothing may ask for memory or a lock, since it may be the one that holds it:
 * `RtlLookupFunctionEntry` waits for a lock that is taken while a dll is loaded, and then neither would ever go on. So its
 * stack is copied, it goes on, and the way is followed in the copy, where what pointed into the stack points into the copy. */
static int look_way_of(const look_one *of, DWORD64 size, unsigned *at) {
    CONTEXT c;
    size_t words = 0;
    c.ContextFlags = CONTEXT_FULL;
    if (SuspendThread(of->thread) == (DWORD)-1) return 0;
    if (GetThreadContext(of->thread, &c) && c.Rsp < of->ends) {
        words = (size_t)(of->ends - c.Rsp) / 8;
        if (words > LOOK_STACK / 8) words = LOOK_STACK / 8;
        memcpy(look_copy, (void *)c.Rsp, words * 8);
    }
    ResumeThread(of->thread);
    if (!words) return 0;
    DWORD64 from = c.Rsp, moved = (DWORD64)look_copy - from, *own = &c.Rax;
    for (size_t i = 0; i < words; i++) if (look_copy[i] - from < of->ends - from) look_copy[i] += moved;
    for (int i = 0; i < 16; i++) if (own[i] - from < of->ends - from) own[i] += moved; /* Rax to R15 */
    look_found = look_fell = 0;
    RtlCaptureContext(&look_safe); /* here it goes on after a fault */
    if (!look_fell) {
        look_follows = 1;
        look_follow(&c, size, at);
        look_follows = 0;
    }
    /* A shorter stack next time leaves what was here after it. */
    memset(look_copy, 0, words * 8);
    return look_found;
}
static DWORD WINAPI looks_go(LPVOID unused) {
    (void)unused;
    IMAGE_NT_HEADERS *head = (IMAGE_NT_HEADERS *)(looks_base + (uintptr_t)((IMAGE_DOS_HEADER *)looks_base)->e_lfanew);
    DWORD64 size = head->OptionalHeader.SizeOfImage;
    FILETIME a, b, kernel, user;
    unsigned long long was = 0;
    int still = 0, turn = 0;
    look_thread = GetCurrentThreadId();
    AddVectoredExceptionHandler(1, look_falls);
    HANDLE each = CreateWaitableTimerExW(NULL, NULL, 2 /* CREATE_WAITABLE_TIMER_HIGH_RESOLUTION */, TIMER_ALL_ACCESS);
    while (looks_on) {
        LARGE_INTEGER due;
        due.QuadPart = -10000;
        if (each && SetWaitableTimer(each, &due, 0, NULL, NULL, FALSE)) WaitForSingleObject(each, INFINITE);
        else Sleep(1);
        /* No time of its own since the last look: it waits. The clock for that is coarse, so only after some looks. */
        unsigned long long now = 0;
        if (GetThreadTimes(looks_at.thread, &a, &b, &kernel, &user))
            now = ((unsigned long long)kernel.dwHighDateTime << 32 | kernel.dwLowDateTime) + ((unsigned long long)user.dwHighDateTime << 32 | user.dwLowDateTime);
        still = now == was ? still + 1 : 0;
        was = now;
        unsigned at[LOOK_DEEP];
        int count = look_way_of(&looks_at, size, at);
        look_noted(at, count, still > 16 ? LOOK_WAITS : LOOK_WORKS);
        const look_one *other = &look_others[look_other_count ? turn++ % (look_other_count < LOOK_OTHERS ? look_other_count : LOOK_OTHERS) : 0];
        if (__atomic_load_n(&other->thread, __ATOMIC_ACQUIRE) && (count = look_way_of(other, size, at))) look_noted(at, count, LOOK_OTHER);
    }
    looks_ended = 1;
    return 0;
}
static void look_at_me(void) {
    DWORD64 room;
    if (!looks_on) return;
    int at = __atomic_fetch_add(&look_other_count, 1, __ATOMIC_RELAXED);
    if (at < LOOK_OTHERS) look_is_me(&look_others[at], &room);
}
static int looks_begin(void) {
    looks_base = (uintptr_t)GetModuleHandleW(NULL);
    DWORD64 room = 0;
    if (!look_is_me(&looks_at, &room)) return 0;
    /* What is never written to takes no memory, only the promise of it. */
    look_copy = (DWORD64 *)VirtualAlloc(NULL, LOOK_STACK + room, MEM_RESERVE | MEM_COMMIT, PAGE_READWRITE);
    if (!look_copy) return 0;
    look_copy_ends = (DWORD64)look_copy + LOOK_STACK + room;
    HANDLE t = CreateThread(NULL, 0, looks_go, NULL, 0, NULL);
    if (t) SetThreadPriority(t, THREAD_PRIORITY_TIME_CRITICAL);
    return t != NULL;
}
#else
#include <errno.h>
#include <sys/syscall.h>
#include <fcntl.h>
static pid_t looks_at, look_others[LOOK_OTHERS];
static ORION_TLS int look_is_other;
static int volatile look_asked;
typedef struct { unsigned at[LOOK_DEEP]; int count; } look_way;
static look_way volatile look_waits_at;
static _Unwind_Reason_Code look_step(struct _Unwind_Context *c, void *into) {
    look_way *w = (look_way *)into;
    int exact = 0;
    uintptr_t at = _Unwind_GetIPInfo(c, &exact);
    if (at > looks_base && at < WAY_ENDS) w->at[w->count++] = (unsigned)(at - looks_base - (exact ? 0 : 1));
    return w->count < LOOK_DEEP ? _URC_NO_REASON : _URC_END_OF_STACK;
}
static void look_here(int sig, siginfo_t *info, void *context) {
    (void)sig; (void)info; (void)context;
    int was = errno;
    look_way w = {{0}, 0};
    if (look_is_other) {
        way_follow(look_step, &w);
        if (w.count > 1) look_noted(w.at + 1, w.count - 1, LOOK_OTHER);
    } else if (look_asked) {
        way_follow(look_step, &w);
        /* The first is this function. */
        if (look_asked == 2) look_waits_at = w;
        else if (w.count > 1) look_noted(w.at + 1, w.count - 1, LOOK_WORKS);
        look_asked = 0;
    }
    errno = was;
}
static int look_file(pid_t of) {
    char path[64];
    snprintf(path, sizeof path, "/proc/self/task/%d/stat", (int)of);
    return open(path, O_RDONLY | O_CLOEXEC);
}
/* Whether that thread has a core now. */
static int look_runs(int file) {
    char said[512];
    ssize_t n = file < 0 ? 0 : pread(file, said, sizeof said - 1, 0);
    said[n > 0 ? n : 0] = 0;
    const char *state = strrchr(said, ')');
    return !state || state[1] != ' ' || state[2] == 'R';
}
static void look_at_me(void) {
    if (!looks_on) return;
    look_way w = {{0}, 0};
    _Unwind_Backtrace(look_step, &w);
    look_is_other = 1;
    int at = __atomic_fetch_add(&look_other_count, 1, __ATOMIC_RELAXED);
    if (at < LOOK_OTHERS) look_others[at] = (pid_t)syscall(SYS_gettid);
}
static void *looks_go(void *unused) {
    (void)unused;
    int file = look_file(looks_at), waited = 0, still = 0, turn = 0, files[LOOK_OTHERS] = {0};
    struct timespec each = {0, 1000000};
    while (looks_on) {
        nanosleep(&each, NULL);
        if (look_other_count) {
            int k = turn++ % (look_other_count < LOOK_OTHERS ? look_other_count : LOOK_OTHERS);
            if (look_others[k] && !files[k]) files[k] = look_file(look_others[k]);
            if (files[k] > 0 && look_runs(files[k])) syscall(SYS_tgkill, getpid(), look_others[k], SIGPROF);
        }
        if (look_asked && ++waited < 50) continue;
        waited = 0;
        if (!look_runs(file)) {
            look_way w = {{0}, 0};
            if (still > 3) w = look_waits_at;
            look_noted(w.at + 1, w.count > 1 ? w.count - 1 : 0, LOOK_WAITS);
            if (++still != 3) continue;
            look_waits_at.count = 0;
            look_asked = 2;
        } else {
            still = 0;
            look_asked = 1;
        }
        syscall(SYS_tgkill, getpid(), looks_at, SIGPROF);
    }
    if (file >= 0) close(file);
    looks_ended = 1;
    return NULL;
}
static int looks_begin(void) {
    struct sigaction act;
    pthread_t t;
    looks_base = way_base();
    looks_at = (pid_t)syscall(SYS_gettid);
    memset(&act, 0, sizeof act);
    act.sa_sigaction = look_here;
    act.sa_flags = SA_SIGINFO | SA_RESTART;
    sigaction(SIGPROF, &act, NULL);
    /* The first time it reads its tables, and asks for memory. */
    look_way w = {{0}, 0};
    _Unwind_Backtrace(look_step, &w);
    if (pthread_create(&t, NULL, looks_go, NULL)) return 0;
    pthread_detach(t);
    return 1;
}
#endif

#include "orion_takes.c"

typedef struct { unsigned long long key; const look_seen *is; unsigned picture; long long times; } look_way_seen;
static void looks_write(void) {
    const char *path = getenv("ORION_LOOKS");
    char exe[4096];
    if (!looks_on) return;
    looks_on = 0;
    for (int i = 0; i < 100 && !looks_ended; i++) __orion_sleep_ms(1);
    FILE *f = fopen(path, "wb");
    if (!f) return;
    enum { WAYS = 1 << 18 };
    look_way_seen *ways = (look_way_seen *)calloc(WAYS, sizeof *ways);
    long long waits = 0, all = 0;
    unsigned long long n = looks_count;
    for (unsigned long long i = n > LOOK_ROOM ? n - LOOK_ROOM : 0; i < n; i++) {
        const look_seen *it = &looks[i % LOOK_ROOM];
        unsigned slow = 0;
        all += it->how != LOOK_OTHER;
        waits += it->how == LOOK_WAITS;
        for (int k = 0; k < pictures_took.hitches; k++) if (pictures_took.worst[k].number == it->picture) slow = it->picture;
        unsigned long long key = 14695981039346656037ull + slow * 4 + it->how;
        for (int k = 0; k < it->count; k++) key = (key ^ it->at[k]) * 1099511628211ull;
        size_t cell = (size_t)(key % WAYS);
        for (int tries = 0; tries < 64 && ways[cell].times && ways[cell].key != key; tries++) cell = (cell + 1) % WAYS;
        if (ways[cell].times && ways[cell].key != key) continue;
        ways[cell].key = key;
        ways[cell].is = it;
        ways[cell].picture = slow;
        ways[cell].times += it->stands_for;
    }
    fprintf(f, "%s\n%lld %lld\n", self_exe(exe, sizeof exe) ? exe : "", all, waits);
    for (size_t i = 0; i < WAYS; i++) if (ways[i].times) {
        fprintf(f, "%u %lld %d", ways[i].picture, ways[i].times, ways[i].is->how);
        for (int k = 0; k < ways[i].is->count; k++) fprintf(f, " %x", ways[i].is->at[k]);
        fputc('\n', f);
    }
    takes_write(f);
    fclose(f);
    free(ways);
}
__attribute__((constructor)) static void looks_from_start(void) {
    const char *path = getenv("ORION_LOOKS");
    if (!path || !*path) return;
    looks = (look_seen *)calloc(LOOK_ROOM, sizeof *looks);
    if (!looks) return;
    looks_on = 1;
    if (!looks_begin()) looks_on = 0;
    takes_begin();
    atexit(looks_write);
}
#else
static void look_at_me(void) {}
#endif
/* For `orbit worst`: from now on it is noted, or no longer. Not while the whole run is recorded, for then it is already. */
long long rec_takes_look(long long on) {
#if defined(HAS_TAKES)
    static int asked;
    if (on && !take_looks) {
        if (!takes_begin()) return 0;
        lock_take(&take_lock);
        take_afresh();
        lock_give(&take_lock);
        asked = 1;
    } else if (!on && asked) take_looks = asked = 0, heap_ready = 0;
#endif
    (void)on;
    return 1;
}
/* What it was: the program's file, and a row for each way that took more than a thousandth, as above. */
const char *rec_takes_told(void) {
    static pile said;
    said.count = 0;
#if defined(HAS_TAKES)
    char exe[4096];
    if (take_ways && self_exe(exe, sizeof exe)) {
        long long all = 0;
        pile_say(&said, exe);
        for (int i = 0; i < TAKE_WAYS; i++) if (take_ways[i].count) all += take_ways[i].taken - take_ways[i].now;
        for (int i = 0; i < TAKE_WAYS; i++) {
            const take_way *w = &take_ways[i];
            if (!w->count || w->taken - w->now <= all / 1000) continue;
            char row[96];
            snprintf(row, sizeof row, "\nmemory %lld 0 %lld %d", w->now, w->taken - w->now, w->how);
            pile_say(&said, row);
            for (int k = 0; k < w->count; k++) {
                snprintf(row, sizeof row, " %x", w->at[k]);
                pile_say(&said, row);
            }
        }
    }
#endif
    return text_answer(said.all ? said.all : "");
}
