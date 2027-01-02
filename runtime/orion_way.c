/* orion_way.c - the way to where a program stopped: the addresses it was called from.
 * Part of orion_rt.c. What function and line each of them is stands in what the maker kept of the
 * program (orbs/orion_debug), so nothing of the source goes out with it. `orbit run` hands over
 * ORION_WAY, the file to write them in, and `orbit way` reads what a player sends. */
enum { WAY_MOST = 48 };
/* "1a2b3 4c5d6", nearest first, counted from where the program begins. One that `orbit package` made says
 * first which it is, "is-3f2a9c81d0e4", as the maker keeps it under. */
char orion_way[24 + WAY_MOST * 17 + 1];
#if defined(__APPLE__)
/* A Mac's linker wants every name to be somewhere, so an empty one gives way to that of `orbit package`. */
__attribute__((weak)) const char orion_build[13] = "";
#else
extern const char orion_build[] __attribute__((weak));
#endif
/* Asked for here alone: Windows lets a name that may be missing be looked for in one file only. */
const char *orion_build_name(void) { return orion_build ? orion_build : ""; }

#if defined(__APPLE__)
#include <mach-o/dyld.h>
#endif
#if !defined(_WIN32)
#include <unwind.h>
#include <setjmp.h>
#include <signal.h>
#endif

static int way_far;
static void way_add(uintptr_t at) {
    size_t n = strlen(orion_way);
    if (way_far++ < WAY_MOST) snprintf(orion_way + n, sizeof orion_way - n, "%s%llx", n ? " " : "", (unsigned long long)at);
}

#if defined(_WIN32)
/* `context` is where it was, or NULL for here. */
static void way_walk(void *context) {
    CONTEXT at;
    uintptr_t base = (uintptr_t)GetModuleHandleW(NULL);
    IMAGE_NT_HEADERS *head = (IMAGE_NT_HEADERS *)(base + (uintptr_t)((IMAGE_DOS_HEADER *)base)->e_lfanew);
    int exact = context != NULL;
    if (context) at = *(CONTEXT *)context; else RtlCaptureContext(&at);
    for (int i = 0; i < 4096 && way_far < WAY_MOST && at.Rip; i++) {
        DWORD64 image = 0;
        void *data = NULL;
        DWORD64 frame = 0;
        if (at.Rip >= base && at.Rip < base + head->OptionalHeader.SizeOfImage) way_add((uintptr_t)at.Rip - base - (exact ? 0 : 1));
        exact = 0;
        PRUNTIME_FUNCTION of = RtlLookupFunctionEntry(at.Rip, &image, NULL);
        if (of) RtlVirtualUnwind(0, image, at.Rip, of, &at, &data, &frame, NULL);
        /* One that calls nobody has kept nothing: what lies on top is where it goes back to. */
        else if (i == 0) { at.Rip = *(DWORD64 *)at.Rsp; at.Rsp += 8; }
        else break;
    }
}
#else
#if defined(__APPLE__)
#define WAY_ENDS UINTPTR_MAX
static uintptr_t way_base(void) { return (uintptr_t)_dyld_get_image_vmaddr_slide(0); }
#else
extern const unsigned char __ehdr_start[] __attribute__((visibility("hidden")));
extern const char _end[] __attribute__((visibility("hidden")));
#define WAY_ENDS (uintptr_t)_end
/* One that is loaded anywhere counts from its beginning, and one with a place of its own from 0. */
static uintptr_t way_base(void) { return __ehdr_start[16] == 2 ? 0 : (uintptr_t)__ehdr_start; }
#endif
static _Unwind_Reason_Code way_step(struct _Unwind_Context *c, void *base) {
    int exact = 0;
    uintptr_t at = _Unwind_GetIPInfo(c, &exact);
    if (at > (uintptr_t)base && at < WAY_ENDS) way_add(at - (uintptr_t)base - (exact ? 0 : 1));
    return way_far < WAY_MOST ? _URC_NO_REASON : _URC_END_OF_STACK;
}
/* Where a thread stands when it is stopped anywhere at all, what is written of its stack may not be true of just that
 * instruction, and then who follows it reaches for nothing. `orion_fault` comes back here from that, and what was seen is kept. */
static ORION_TLS sigjmp_buf *way_lost;
static void way_follow(_Unwind_Trace_Fn step, void *into) {
    sigjmp_buf here, *const before = way_lost;
    if (!sigsetjmp(here, 1)) {
        sigset_t faults, was;
        sigemptyset(&faults);
        sigaddset(&faults, SIGSEGV);
        sigaddset(&faults, SIGBUS);
        way_lost = &here;
        pthread_sigmask(SIG_UNBLOCK, &faults, &was);
        _Unwind_Backtrace(step, into);
        pthread_sigmask(SIG_SETMASK, &was, NULL);
    }
    way_lost = before;
}
static void way_walk(void *context) {
    (void)context;   /* it finds the way out of a signal by itself */
    way_follow(way_step, (void *)way_base());
}
#endif

/* Notes the way here, once: what stops while it stops says nothing new. */
static void way_note(void *context) {
    static int noted;
    if (noted++) return;
    if (orion_build && orion_build[0]) snprintf(orion_way, sizeof orion_way, "is-%.16s", orion_build);
    way_walk(context);
    const char *to = getenv("ORION_WAY");
    if (to && to[0]) {
        FILE *f = fopen(to, "wb");
        char exe[4096];
        if (!f) return;
        fprintf(f, "%s\n%s\n%s", self_exe(exe, sizeof exe) ? exe : "", orion_way, stop_words);
        fclose(f);
    }
#if defined(_WIN32)
    /* In the log of a game that was handed out. */
    else if (orion_stopping) fprintf(stderr, "[orion] way: %s\n", orion_way);
#endif
}
