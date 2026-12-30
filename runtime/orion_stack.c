/* orion_stack.c - a function that calls itself too deep stops with a message.
 * Part of orion_rt.c. In a page the browser counts, see orion_host.js.
 *
 * Nothing is counted: the page below every stack may not be touched, and the
 * fault it gives is caught on a stack of its own. */

/* The functions that can end up in themselves, in no order, and a last one
 * without a name that starts after them all. Filled in by the compiler. */
typedef struct { const char *start; const char *name; } orion_function;
static const orion_function *orion_recursive = NULL;

/* What repeats up the stack is where the function came back to itself. The
 * search is short, so it costs no more on a big stack. */
static const char *stack_culprit(const uintptr_t *sp) {
    enum { WORDS = 4096, KINDS = 64 };
    uintptr_t seen[KINDS];
    int times[KINDS], kinds = 0, best = -1;
    if (!orion_recursive) return NULL;
    uintptr_t low = UINTPTR_MAX, end = 0;
    const orion_function *f;
    for (f = orion_recursive; f->name; f++)
        if ((uintptr_t)f->start < low) low = (uintptr_t)f->start;
    end = (uintptr_t)f->start;
    for (int i = 0; i < WORDS; i++) {
        uintptr_t word = sp[i];
        if (word <= low || word >= end) continue;
        int k = 0;
        while (k < kinds && seen[k] != word) k++;
        if (k == KINDS) continue;
        if (k == kinds) { seen[kinds] = word; times[kinds++] = 0; }
        if (++times[k] > 7 && (best < 0 || times[k] > times[best])) best = k;
    }
    if (best < 0) return NULL;
    const orion_function *at = NULL;
    for (f = orion_recursive; f->name; f++)
        if ((uintptr_t)f->start < seen[best] && (!at || f->start > at->start)) at = f;
    return at ? at->name : NULL;
}

static void stack_say(const uintptr_t *sp, char *out, size_t room) {
    const char *who = stack_culprit(sp);
    snprintf(out, room, "orion: too deep recursion%s%s - it never ends, or needs a loop instead\n",
             who ? " in " : "", who ? who : "");
    snprintf(stop_words, sizeof stop_words, "%s", out);
}

#if defined(_WIN32)
/* Room to say it in, on the stack that ran out. Asked for by every thread and
 * every task. */
void orion_stack_guard(void) {
    ULONG room = 64 * 1024;
    SetThreadStackGuarantee(&room);
}

static LONG WINAPI orion_too_deep(EXCEPTION_POINTERS *info) {
    static char said[600];   /* there may be no more than a page or two left */
    DWORD n;
    if (info->ExceptionRecord->ExceptionCode != 0xC00000FDUL)
        return EXCEPTION_CONTINUE_SEARCH;
    trap_enter();
    stack_say((const uintptr_t *)info->ContextRecord->Rsp, said, sizeof said);
    WriteFile(GetStdHandle(STD_OUTPUT_HANDLE), said, (DWORD)strlen(said), &n, NULL);
    orion_trail_note_trap();
    if (orion_stopping) orion_stopping();
    TerminateProcess(GetCurrentProcess(), 70);
    return EXCEPTION_CONTINUE_SEARCH;
}

void orion_begin(const void *recursive) {
    orion_recursive = (const orion_function *)recursive;
    orion_stack_guard();
    AddVectoredExceptionHandler(1, orion_too_deep);
}

#else
#include <signal.h>
#include <sys/mman.h>
#include <sys/resource.h>
#include <ucontext.h>
#include <unistd.h>

#define FAULT_STACK (64 * 1024)

static uintptr_t fault_sp(void *context) {
    ucontext_t *c = (ucontext_t *)context;
#if defined(__APPLE__) && defined(__arm64__)
    return (uintptr_t)__darwin_arm_thread_state64_get_sp(c->uc_mcontext->__ss);
#elif defined(__APPLE__)
    return (uintptr_t)c->uc_mcontext->__ss.__rsp;
#elif defined(__x86_64__)
    return (uintptr_t)c->uc_mcontext.gregs[REG_RSP];
#elif defined(__aarch64__)
    return (uintptr_t)c->uc_mcontext.sp;
#else
    (void)c;
    return 0;
#endif
}

/* A fault beside the stack pointer is a stack that ran out. Any other keeps
 * its own way to die: the instruction runs again with nobody listening. */
static void orion_fault(int sig, siginfo_t *info, void *context) {
    if (way_lost) siglongjmp(*way_lost, 1);
    uintptr_t at = (uintptr_t)info->si_addr, sp = fault_sp(context);
    if (sp && at < sp + 65536 && at + 65536 > sp) {
        char said[600];
        trap_enter();
        stack_say((const uintptr_t *)((sp + 65536 + 7) & ~(uintptr_t)7), said, sizeof said);
        if (write(1, said, strlen(said)) < 0) _exit(70);
        orion_trail_note_trap();
        _exit(70);
    }
    /* It may have stopped inside of malloc, and then this would wait for ever. */
    signal(SIGALRM, SIG_DFL);
    alarm(3);
    snprintf(stop_words, sizeof stop_words, "the program reached for memory that is not its own");
    fprintf(stderr, "orion: %s\n", stop_words);
    way_note(context);
    has_failed();
    alarm(0);
    signal(sig, SIG_DFL);
}

/* Every thread that runs Orion code asks for this once. */
void orion_stack_guard(void) {
    stack_t own = {0};
    own.ss_sp = malloc(FAULT_STACK);
    own.ss_size = FAULT_STACK;
    if (own.ss_sp) sigaltstack(&own, NULL);
}

/* As deep on every system: what a Windows program is linked with. Without a
 * limit an endless recursion would take all the memory there is first. */
static void stack_limit(void) {
    struct rlimit r;
    rlim_t least = 64 * 1024 * 1024, most = 1024 * 1024 * 1024;
    if (getrlimit(RLIMIT_STACK, &r) != 0) return;
    if (r.rlim_cur == RLIM_INFINITY || r.rlim_cur > most) r.rlim_cur = most;
    else if (r.rlim_cur < least)
        r.rlim_cur = r.rlim_max == RLIM_INFINITY || r.rlim_max > least ? least : r.rlim_max;
    setrlimit(RLIMIT_STACK, &r);
}

void orion_begin(const void *recursive) {
    struct sigaction act;
    orion_recursive = (const orion_function *)recursive;
    stack_limit();
    orion_stack_guard();
    memset(&act, 0, sizeof act);
    act.sa_sigaction = orion_fault;
    act.sa_flags = SA_SIGINFO | SA_ONSTACK;
    sigaction(SIGSEGV, &act, NULL);
    sigaction(SIGBUS, &act, NULL);
}

/* A task's stack: pages are taken as they are touched, and the lowest is the
 * one that may not be. NULL when there is no room. */
static char *task_stack_new(size_t size) {
    char *low = (char *)mmap(NULL, size, PROT_READ | PROT_WRITE,
                             MAP_PRIVATE | MAP_ANON | MAP_NORESERVE, -1, 0);
    if (low == (char *)MAP_FAILED) return NULL;
    mprotect(low, (size_t)sysconf(_SC_PAGESIZE), PROT_NONE);
    return low;
}
#endif
