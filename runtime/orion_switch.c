/* orion_switch.c - how a task gives its turn to another. Part of orion_rt.c.
 *
 * Linux and Mac have `swapcontext` for it. Android has not, so there the few registers a
 * function must leave as they were are put on the stack that is left and taken from the one
 * that is gone to. ORION_OWN_SWITCH=1 uses that on Linux too, for the test. */
#if defined(__ANDROID__) || defined(ORION_OWN_SWITCH)
typedef struct { void *sp; } task_place;

void orion_switch(task_place *from, const task_place *to);
void orion_switch_first(void);
#if defined(__aarch64__)
#define SAVED 20
__asm__(".text\n.p2align 2\n.globl orion_switch\n.type orion_switch, %function\norion_switch:\n"
        "sub sp, sp, #160\nstp x19, x20, [sp]\nstp x21, x22, [sp, #16]\nstp x23, x24, [sp, #32]\nstp x25, x26, [sp, #48]\n"
        "stp x27, x28, [sp, #64]\nstp x29, x30, [sp, #80]\nstp d8, d9, [sp, #96]\nstp d10, d11, [sp, #112]\nstp d12, d13, [sp, #128]\nstp d14, d15, [sp, #144]\n"
        "mov x9, sp\nstr x9, [x0]\nldr x9, [x1]\nmov sp, x9\n"
        "ldp x19, x20, [sp]\nldp x21, x22, [sp, #16]\nldp x23, x24, [sp, #32]\nldp x25, x26, [sp, #48]\nldp x27, x28, [sp, #64]\n"
        "ldp x29, x30, [sp, #80]\nldp d8, d9, [sp, #96]\nldp d10, d11, [sp, #112]\nldp d12, d13, [sp, #128]\nldp d14, d15, [sp, #144]\nadd sp, sp, #160\nret\n"
        ".globl orion_switch_first\n.type orion_switch_first, %function\norion_switch_first:\nmov x0, x20\nblr x19\nbrk #1\n");
static void task_begins(void **at, void (*entry)(int), int which) {
    at[0] = (void *)entry;
    at[1] = (void *)(intptr_t)which;
    at[11] = (void *)orion_switch_first;
}
#elif defined(__x86_64__)
#define SAVED 8
__asm__(".text\n.p2align 4\n.globl orion_switch\n.type orion_switch, @function\norion_switch:\n"
        "pushq %rbp\npushq %rbx\npushq %r12\npushq %r13\npushq %r14\npushq %r15\nmovq %rsp, (%rdi)\nmovq (%rsi), %rsp\n"
        "popq %r15\npopq %r14\npopq %r13\npopq %r12\npopq %rbx\npopq %rbp\nret\n"
        ".globl orion_switch_first\n.type orion_switch_first, @function\norion_switch_first:\nmovq %r12, %rdi\ncallq *%rbx\nud2\n");
static void task_begins(void **at, void (*entry)(int), int which) {
    at[3] = (void *)(intptr_t)which;
    at[4] = (void *)entry;
    at[6] = (void *)orion_switch_first;
}
#else
#error "orion_switch.c does not know this processor"
#endif

static void task_switch(task_place *from, task_place *to) { orion_switch(from, to); }
/* `top` is the end of the task's stack. */
static void task_ready(task_place *it, char *top, size_t size, void (*entry)(int), int which) {
    void **at = (void **)((uintptr_t)top & ~(uintptr_t)15) - SAVED;
    (void)size;
    memset(at, 0, SAVED * sizeof *at);
    task_begins(at, entry, which);
    it->sp = at;
}
#else
#include <ucontext.h>
typedef ucontext_t task_place;
static void task_switch(task_place *from, task_place *to) { swapcontext(from, to); }
/* Only the high end is named, where the task begins: a Mac writes zeros over all it is told
 * of, which is 64 MB, and the page that may not be touched. */
static void task_ready(task_place *it, char *top, size_t size, void (*entry)(int), int which) {
    getcontext(it);
    it->uc_stack.ss_sp = top - size;
    it->uc_stack.ss_size = size;
    it->uc_link = NULL;
    makecontext(it, (void (*)(void))entry, 1, which);
}
#endif
