/* orion_heap.c - where texts, lists, tables and records live, and how each one
 * is given back when nothing holds it any more. Included by orion_rt.c.
 *
 * Every value counts its holders: variables, and the lists, tables, records,
 * functions and slots it lies in. The compiler writes the counting into the
 * program (orbs/orion_count). A value nobody holds goes back at once, and what
 * it held loses a holder in turn. A large one is taken apart a piece at a time,
 * so giving it back never makes the program wait. A value can only hold values
 * that existed before it, so no ring of values can keep itself alive.
 *
 * A value fresh from orion_new() has no holder yet: whoever receives it holds
 * it. So C may answer with a new value or an old one alike, but a value C makes
 * and does not answer with must be held and dropped here.
 *
 * Orion's words carry no type at run time. A word is a value of ours when it is
 * the exact address of one; constants, numbers and C's own memory are not, and
 * holding those does nothing.
 *
 * A number may equal the address a value gets later, in a web page often. So
 * whoever holds something writes down that it does, and drops only that: a record
 * has a bit for each field, a table two for each entry, a list `holds`, and a
 * variable the compiler cannot vouch for a word beside it.
 *
 * The heap is one stretch of reserved addresses cut into 64 KB blocks. A small
 * block has cells of one size; anything over HEAP_SMALL takes whole blocks. */

#define BLOCK_SHIFT 16
#define BLOCK_SIZE ((size_t)1 << BLOCK_SHIFT)
#define HEAP_SMALL 32768u
#define HEAP_CLASSES 48
#define HEAP_KEEP 16 /* free blocks kept for the next request */

enum { BLOCK_FREE, BLOCK_SMALL, BLOCK_LARGE, BLOCK_REST };
/* The emitter passes these numbers to orion_new. */
enum { KIND_NONE, KIND_TEXT, KIND_LIST, KIND_TABLE, KIND_RECORD, KIND_PLAIN, KIND_C, KIND_FIELDS, KIND_WIDE, KIND_ENDS };
/* KIND_FIELDS is a record, and KIND_WIDE one of more than eight fields. KIND_RECORD
 * is one made by code from an older compiler, as the seed is: any word in it may
 * be a value, and nothing says which. KIND_ENDS stands for something outside the heap:
 * a number for it, a value it leans on, and the next of those that nobody holds. */
/* `holds` of a list: nothing, every item that is a value, or the words in a list
 * apart, whose address lies behind the last item there is room for. */
enum { HOLDS_NONE, HOLDS_ALL, HOLDS_APART };

typedef struct {
    unsigned char state;
    unsigned char class;
    unsigned char committed; /* the system has lent us its pages */
    unsigned char listed;    /* in heap_roomy */
    unsigned int live;       /* SMALL: cells in use. LARGE: blocks filled */
    unsigned int free;       /* SMALL: the first freed cell's offset, plus one */
    unsigned int fresh;      /* SMALL: offset of the first cell never used */
    unsigned int next;       /* SMALL: in heap_roomy, plus one. LARGE: blocks
                                held. REST: steps back to the first */
    unsigned int prev;
} heap_block;

/* In front of every value. While a value waits to be taken apart, `count` and
 * `far` say which one waits behind it. Before that `far` says in which parallel
 * loop the value was made, if any. */
typedef struct {
    unsigned int count;
    unsigned char kind;
    unsigned char holds; /* a record: a bit for each field that holds a value.
                            KIND_WIDE has them in its last words. A table: 1 when
                            any entry does. A list: see HOLDS_NONE */
    unsigned short far;
} heap_head;

static unsigned char *heap_base = NULL;
static int heap_ready = 0;     /* the heap is open, and nobody asks where memory goes */
static size_t heap_blocks = 0; /* reserved */
static size_t heap_used = 0;   /* no block at or past this one is in use */
/* Where values lie, for the program itself: a word that is not among the `orion_heap_span` bytes
 * from `orion_heap_low` on is no value, and most numbers are passed over so without a call. In a
 * page that is what is in use, for a number may well be as small as an address is there. */
unsigned long long orion_heap_low = 0, orion_heap_span = 0;
#if defined(__wasm__)
#define heap_reach() ((void)(orion_heap_span = (unsigned long long)heap_used << BLOCK_SHIFT))
#else
#define heap_reach() ((void)0)
#endif
static size_t heap_first = 0;  /* no block before this one is free */
static size_t heap_idle = 0;   /* free blocks with pages */
static size_t heap_lent = 0;   /* blocks with pages */
static heap_block *heap_info = NULL;

static unsigned int class_size[HEAP_CLASSES];
static unsigned int class_inverse[HEAP_CLASSES]; /* 2^32 / size, rounded up */
static int class_count = 0;
static unsigned char class_of[HEAP_SMALL / 16 + 1];

static heap_block heap_shut = {BLOCK_FREE, 0, 0, 0, 0, 0, BLOCK_SIZE, 0, 0};
/* Whose the blocks with small cells are. The program has one of these, and so has each
 * helper that does work aside (orion_aside.c): it makes values that only it reaches, so
 * neither has to wait for the other but when a whole block is taken or given back.
 * What is after `waiting` is for the parallel loops of whoever has the part. */
typedef struct {
    heap_block *open[HEAP_CLASSES];   /* where cells are taken */
    unsigned int roomy[HEAP_CLASSES]; /* others with free cells */
    heap_head *waiting;               /* values to be taken apart */
    thread_lock lock;
    heap_head **lapsed;               /* from before the loop, and perhaps not held any more */
    size_t lapsed_count, lapsed_room;
    long long *records;               /* see record_for_loop */
    size_t records_count, records_room;
} heap_part;
static heap_part heap_program = {.lock = THREAD_LOCK_NEW};
static heap_head *heap_ended = NULL; /* see orion_ended */
static void worker_gone(long long number); /* orion_aside.c */
#if defined(__wasm__)
#define HERE (&heap_program)
#else
static int volatile heap_parts = 0; /* there are helpers */
static ORION_TLS heap_part *heap_own = NULL;
#define HERE (heap_parts && heap_own ? heap_own : &heap_program)
#endif
#define heap_open_block (HERE->open)
#define heap_roomy (HERE->roomy)
#define heap_waiting (HERE->waiting)

static void heap_out_of_memory(void) {
    fflush(stdout);
    fprintf(stderr, "orion: out of memory\n");
    exit(70);
}

/* Blocks and counts are shared only while the turns of a parallel loop run on
 * several threads, and then only by those that are in that loop. Another may run at
 * the same time, for a worker (orion_aside.c): it has another part of the heap.
 *
 * A value made in the loop is counted in one atomic step, or a plain one where
 * a single thread can reach it. A value from before the loop is often read by
 * every turn, and threads that all count on one place wait for each other. So
 * each thread notes what it added and took away by itself, the counts are
 * settled when the thread is done, and such a value is given back after the
 * loop at the earliest. */
static void heap_enter(void) { if (THREADS_LIVE) lock_take(&HERE->lock); }
static void heap_leave(void) { if (THREADS_LIVE) lock_give(&HERE->lock); }

/* Whole blocks are taken by one at a time, helpers and all. */
#if defined(__wasm__)
#define blocks_enter() ((void)0)
#define blocks_leave() ((void)0)
#else
static thread_lock blocks_lock = THREAD_LOCK_NEW;
#define blocks_enter() int several = heap_parts; if (several) lock_take(&blocks_lock)
#define blocks_leave() if (several) lock_give(&blocks_lock)
#endif

#define HEAP_LAPSED 0xffff      /* `far` of a value that is in `lapsed` */
#define OWN_NOTES 4096
static ORION_TLS unsigned short heap_loop = 0; /* the number of the loop this thread is in, or 0 */
static ORION_TLS struct { heap_head *cell; long long change; } own_notes[OWN_NOTES];
static ORION_TLS unsigned short own_noted[OWN_NOTES]; /* the places that have been used */
static ORION_TLS int own_noted_count = 0;

static void note_settle(int at) {
    heap_head *cell = own_notes[at].cell;
    long long change = own_notes[at].change;
    own_notes[at].cell = NULL;
    own_notes[at].change = 0;
    if (!change) return;
    __atomic_add_fetch(&cell->count, (unsigned int)change, __ATOMIC_RELAXED);
    if (change > 0 || __atomic_exchange_n(&cell->far, HEAP_LAPSED, __ATOMIC_RELAXED) == HEAP_LAPSED) return;
    heap_enter();
    heap_part *part = HERE;
    if (part->lapsed_count == part->lapsed_room) {
        part->lapsed_room = part->lapsed_room ? part->lapsed_room * 2 : 64;
        part->lapsed = (heap_head **)realloc(part->lapsed, part->lapsed_room * sizeof *part->lapsed);
        if (!part->lapsed) heap_out_of_memory();
    }
    part->lapsed[part->lapsed_count++] = cell;
    heap_leave();
}

/* Where the note of `cell` is: at one of two places, or -1. */
static inline int note_place(const heap_head *cell) {
    return (int)(((uintptr_t)cell >> 4) * 2654435769u >> 16) & (OWN_NOTES - 1);
}
static inline int note_find(const heap_head *cell) {
    int at = note_place(cell);
    return own_notes[at].cell == cell ? at : own_notes[at ^ 1].cell == cell ? at ^ 1 : -1;
}

static void note_change(heap_head *cell, int change) {
    int at = note_find(cell);
    if (at < 0) {
        /* One that has nothing to tell gives way first: what all threads hold for long is not settled over and over. */
        at = note_place(cell);
        if (own_notes[at].change) at ^= 1;
        if (own_notes[at].cell) note_settle(at);
        else if (own_noted_count < OWN_NOTES) own_noted[own_noted_count++] = (unsigned short)at;
        own_notes[at].cell = cell;
    }
    own_notes[at].change += change;
}

static inline int from_before(const heap_head *h) {
    return THREADS_LIVE && __atomic_load_n(&h->far, __ATOMIC_RELAXED) != heap_loop;
}
/* Apart, so that a program without threads need not make room for what they take. */
__attribute__((noinline)) static void count_up_shared(heap_head *h) {
    if (from_before(h)) note_change(h, 1);
    else if (!__atomic_load_n(&h->count, __ATOMIC_RELAXED)) h->count = 1;
    else __atomic_add_fetch(&h->count, 1, __ATOMIC_RELAXED);
}
static inline void count_up(heap_head *h) { if (THREADS_LIVE) count_up_shared(h); else h->count++; }
__attribute__((noinline)) static unsigned int count_down_shared(heap_head *h) {
    if (from_before(h)) {
        note_change(h, -1);
        return 1;
    }
    if (__atomic_load_n(&h->count, __ATOMIC_ACQUIRE) == 1) return h->count = 0;
    return __atomic_sub_fetch(&h->count, 1, __ATOMIC_ACQ_REL);
}
static inline unsigned int count_down(heap_head *h) { return THREADS_LIVE ? count_down_shared(h) : --h->count; }

/* Where orion_takes.c is there it sets the first, and is told of what large values do. */
#if !defined(__wasm__) && !defined(__APPLE__) && !defined(__ANDROID__) && (defined(__x86_64__) || defined(__aarch64__))
#define HAS_TAKES 1
static heap_head *(*heap_asks)(size_t size, size_t room) = NULL;
static void take_given(size_t block);
static int take_looks;               /* they are noted now, and not only what becomes of those that were */
static ORION_TLS int take_copies;    /* what is taken now is for a copy of a value that somebody else holds too */
static void take_grew(size_t block, long long size);
#define TOLD(of) do { if (heap_asks) of; } while (0)
#define A_COPY(of) do { take_copies++; of; take_copies--; } while (0)
#else
#define TOLD(of) ((void)0)
#define A_COPY(of) do { of; } while (0)
#endif

/* ---- What the system lends us ---- */
#if defined(__wasm__)
#define HEAP_PAGE 1 /* every address costs memory in a web page */
static int os_commit(void *at, size_t size) {
    size_t want = ((size_t)at + size + BLOCK_SIZE - 1) >> BLOCK_SHIFT;
    size_t have = __builtin_wasm_memory_size(0);
    if (want <= have) return 1;
    size_t more = want - have > have / 8 ? want - have : have / 8;
    return __builtin_wasm_memory_grow(0, more) != (size_t)-1 ||
           __builtin_wasm_memory_grow(0, want - have) != (size_t)-1;
}
static void os_give_back(void *at, size_t size) { (void)at; (void)size; }
#elif defined(_WIN32)
#define HEAP_PAGE 0
__declspec(dllimport) void *__stdcall VirtualAlloc(void *at, size_t size, unsigned long type, unsigned long protect);
__declspec(dllimport) int __stdcall VirtualFree(void *at, size_t size, unsigned long type);
static void *os_reserve(size_t size) { return VirtualAlloc(NULL, size, 0x2000 /* MEM_RESERVE */, 0x04); }
static int os_commit(void *at, size_t size) { return VirtualAlloc(at, size, 0x1000 /* MEM_COMMIT */, 0x04) != NULL; }
static void os_give_back(void *at, size_t size) { VirtualFree(at, size, 0x4000 /* MEM_DECOMMIT */); }
#else
#define HEAP_PAGE 0
#include <sys/mman.h>
#if !defined(MAP_NORESERVE)
#define MAP_NORESERVE 0
#endif
static void *os_reserve(size_t size) {
    void *p = mmap(NULL, size, PROT_READ | PROT_WRITE,
                   MAP_PRIVATE | MAP_ANON | MAP_NORESERVE, -1, 0);
    return p == MAP_FAILED ? NULL : p;
}
static int os_commit(void *at, size_t size) { (void)at; (void)size; return 1; }
#if defined(__APPLE__)
#define HEAP_DISCARD MADV_FREE
#else
#define HEAP_DISCARD MADV_DONTNEED
#endif
static void os_give_back(void *at, size_t size) { madvise(at, size, HEAP_DISCARD); }
#endif

/* ---- Blocks ---- */
#if defined(__wasm__)
/* A page cannot reserve addresses, so the blocks start where C's own data ends
 * and the table over them lies among them, moving when it is outgrown. */
extern unsigned char __heap_base;
static size_t info_room = 0;
static void info_grow(size_t want) {
    size_t room = info_room ? info_room * 2 : 256;
    while (room < want + (room * sizeof(heap_block) >> BLOCK_SHIFT) + 1) room *= 2;
    size_t count = (sizeof(heap_head) + room * sizeof(heap_block) + BLOCK_SIZE - 1) >> BLOCK_SHIFT;
    size_t at = heap_used;
    heap_head *front = (heap_head *)(heap_base + (at << BLOCK_SHIFT));
    heap_block *moved = (heap_block *)(front + 1);
    if (!os_commit(front, count << BLOCK_SHIFT)) heap_out_of_memory();
    *front = (heap_head){1, KIND_C, 0, 0};
    memset(moved, 0, room * sizeof *moved);
    if (heap_info) {
        memcpy(moved, heap_info, heap_used * sizeof *moved);
        size_t old = (size_t)((unsigned char *)heap_info - heap_base) >> BLOCK_SHIFT;
        for (int c = 0; c < class_count; c++)
            if (heap_open_block[c] != &heap_shut)
                heap_open_block[c] = moved + (heap_open_block[c] - heap_info);
        for (size_t i = moved[old].live; i-- > 0;) { moved[old + i].state = BLOCK_FREE; heap_idle++; }
        if (old < heap_first) heap_first = old;
    }
    heap_info = moved;
    info_room = room;
    heap_used = at + count;
    heap_reach();
    moved[at].state = BLOCK_LARGE;
    moved[at].live = moved[at].next = (unsigned int)count;
    for (size_t i = 0; i < count; i++) {
        moved[at + i].committed = 1;
        if (i) { moved[at + i].state = BLOCK_REST; moved[at + i].next = (unsigned int)i; }
    }
}
#endif

static void heap_open(void) {
    size_t size = 0;
    while (class_count < HEAP_CLASSES && size < HEAP_SMALL) {
        size += size < 128 ? 16 : ((size_t)1 << (63 - __builtin_clzll(size))) / 4;
        class_size[class_count] = (unsigned int)size;
        class_inverse[class_count] = (unsigned int)(((1ull << 32) + size - 1) / size);
        heap_open_block[class_count++] = &heap_shut;
    }
    for (size_t i = 0, c = 0; i <= HEAP_SMALL / 16; i++) {
        while (class_size[c] < i * 16) c++;
        class_of[i] = (unsigned char)c;
    }
#if defined(__wasm__)
    heap_base = (unsigned char *)(((size_t)&__heap_base + BLOCK_SIZE - 1) & ~(BLOCK_SIZE - 1));
    heap_blocks = 65536 - ((size_t)heap_base >> BLOCK_SHIFT);
    orion_heap_low = (unsigned long long)(uintptr_t)heap_base;
    info_grow(1);
#else
    size_t reserve = (size_t)1 << 40, table = 0;
    unsigned char *all = NULL;
    for (; reserve >= ((size_t)1 << 26); reserve /= 2) {
        heap_blocks = reserve >> BLOCK_SHIFT;
        table = (heap_blocks * sizeof(heap_block) + BLOCK_SIZE - 1) & ~(BLOCK_SIZE - 1);
        all = (unsigned char *)os_reserve(reserve + table + BLOCK_SIZE);
        if (all) break;
    }
    if (!all) heap_out_of_memory();
    heap_info = (heap_block *)all;
    heap_base = (unsigned char *)(((uintptr_t)all + table + BLOCK_SIZE - 1) & ~(uintptr_t)(BLOCK_SIZE - 1));
    orion_heap_low = (unsigned long long)(uintptr_t)heap_base;
    orion_heap_span = (unsigned long long)heap_blocks << BLOCK_SHIFT;
#endif
}

/* What was given back to the system and is asked for again was given back too soon: a game
 * takes and leaves the same lists in every step. So many blocks more are kept. `heap_least` is
 * how many have lain idle all the time since `heap_round` began: half of those go back when
 * it ends. */
#define HEAP_ROUND 4096
static size_t heap_again = 0, heap_furthest = 0, heap_least = 0, heap_round = 0;

/* Blocks that are taken get the pages they lack. */
static void blocks_lend(size_t b, size_t count) {
    for (size_t i = b; i < b + count;) {
        size_t from = i;
        while (i < b + count && !heap_info[i].committed) heap_info[i++].committed = 1;
        heap_lent += i - from;
        if (from < heap_furthest) heap_again += i - from;
        if (i > heap_furthest) heap_furthest = i;
        if (i == from) i++;
        else if (!os_commit(heap_base + (from << BLOCK_SHIFT), (i - from) << BLOCK_SHIFT)) heap_out_of_memory();
    }
}

/* The first of `count` free blocks in a row, with pages for `fill` of them. */
static size_t blocks_take(size_t count, size_t fill) {
    while (heap_first < heap_used && heap_info[heap_first].state != BLOCK_FREE) heap_first++;
    size_t b = heap_first, found = 0;
    for (; b < heap_blocks && found < count; b++)
        found = b >= heap_used || heap_info[b].state == BLOCK_FREE ? found + 1 : 0;
    if (found < count) return heap_blocks;
    size_t end = b;
    b -= count;
    if (end > heap_used) {
#if defined(__wasm__)
        if (end > info_room) {
            info_grow(end);
            return blocks_take(count, fill);
        }
#else
        if (!os_commit(heap_info + heap_used, (end - heap_used) * sizeof *heap_info)) heap_out_of_memory();
#endif
        heap_used = end;
        heap_reach();
    }
    for (size_t i = b; i < end; i++)
        if (heap_info[i].committed) heap_idle--;
    if (heap_idle < heap_least) heap_least = heap_idle;
    blocks_lend(b, fill);
    return b;
}

/* How many bytes are in use now, for whoever measures: what is taken and not given back. */
long long orion_heap_held(void) {
    long long held = 0;
    for (size_t b = 0; b < heap_used; b++) {
        const heap_block *info = &heap_info[b];
        if (info->state == BLOCK_SMALL) held += (long long)info->live * class_size[info->class];
        if (info->state == BLOCK_LARGE) held += (long long)info->live << BLOCK_SHIFT;
    }
    return held;
}

/* Gives the pages of idle blocks back, from `to` down to `from`, until only `limit` are left. */
static void blocks_let_go(size_t from, size_t to, size_t limit) {
#if !defined(__wasm__)
    for (size_t i = to; i > from && heap_idle > limit;) {
        size_t end = i;
        while (i > from && heap_idle > limit && heap_info[i - 1].committed && heap_info[i - 1].state == BLOCK_FREE) {
            heap_info[--i].committed = 0;
            heap_idle--;
            heap_lent--;
        }
        if (end > i) os_give_back(heap_base + (i << BLOCK_SHIFT), (end - i) << BLOCK_SHIFT);
        else i--;
    }
    while (heap_used && heap_info[heap_used - 1].state == BLOCK_FREE && !heap_info[heap_used - 1].committed)
        heap_used--;
#else
    (void)from; (void)to; (void)limit;
#endif
}

static size_t blocks_kept(void) { return HEAP_KEEP + heap_lent / 32 + heap_again; }

static void blocks_release(size_t b, size_t count) {
    if (heap_again > heap_lent) heap_again = heap_lent;
    for (size_t i = b; i < b + count; i++) {
        heap_info[i].state = BLOCK_FREE;
        if (heap_info[i].committed) heap_idle++;
    }
    if (b < heap_first) heap_first = b;
    blocks_let_go(b, b + count, blocks_kept());
    if (++heap_round < HEAP_ROUND) return;
    heap_round = 0;
    heap_again -= heap_least / 2 < heap_again ? heap_least / 2 : heap_again;
    heap_least = heap_idle;
    blocks_let_go(0, heap_used, blocks_kept());
}

/* ---- Cells ---- */
static void roomy_add(size_t b) {
    heap_block *info = &heap_info[b];
    info->listed = 1;
    info->prev = 0;
    info->next = heap_roomy[info->class];
    if (info->next) heap_info[info->next - 1].prev = (unsigned int)b + 1;
    heap_roomy[info->class] = (unsigned int)b + 1;
}

static void roomy_remove(heap_block *info) {
    info->listed = 0;
    if (info->prev) heap_info[info->prev - 1].next = info->next;
    else heap_roomy[info->class] = info->next;
    if (info->next) heap_info[info->next - 1].prev = info->prev;
}

static inline heap_head *cell_take(heap_block *info) {
    unsigned char *block = heap_base + ((size_t)(info - heap_info) << BLOCK_SHIFT);
    unsigned int at = info->free;
    if (at) {
        heap_head *cell = (heap_head *)(block + at - 1);
        info->free = *(unsigned int *)(cell + 1);
        info->live++;
        return cell;
    }
    at = info->fresh;
    if (at + class_size[info->class] > BLOCK_SIZE) return NULL;
    info->fresh = at + class_size[info->class];
    info->live++;
    return (heap_head *)(block + at);
}

__attribute__((noinline)) static heap_head *cell_refill(int class) {
    size_t b = heap_roomy[class];
    if (b) {
        roomy_remove(&heap_info[--b]);
    } else {
        blocks_enter();
        b = blocks_take(1, 1);
        if (b == heap_blocks) heap_out_of_memory();
        heap_block fresh = {BLOCK_SMALL, (unsigned char)class, 1, 0, 0, 0, 0, 0, 0};
        heap_info[b] = fresh;
        blocks_leave();
    }
    heap_open_block[class] = &heap_info[b];
    return cell_take(&heap_info[b]);
}

/* Pages of 2 MB, where the system has them: far fewer faults for a large value. */
static void os_large_pages(void *at, size_t size) {
#if defined(MADV_HUGEPAGE)
    if (size >= (size_t)1 << 22) madvise(at, size, MADV_HUGEPAGE);
#else
    (void)at; (void)size;
#endif
}

static heap_head *large_take(size_t size, size_t room) {
    size_t fill = (size + BLOCK_SIZE - 1) >> BLOCK_SHIFT;
    size_t span = (room + BLOCK_SIZE - 1) >> BLOCK_SHIFT;
    if (size > heap_blocks << BLOCK_SHIFT) heap_out_of_memory();
    blocks_enter();
    size_t b = blocks_take(span, fill);
    if (b == heap_blocks && span > fill) b = blocks_take(span = fill, fill);
    if (b == heap_blocks) heap_out_of_memory();
    heap_info[b].state = BLOCK_LARGE;
    heap_info[b].live = (unsigned int)fill;
    heap_info[b].next = (unsigned int)span;
    for (size_t i = 1; i < span; i++) {
        heap_info[b + i].state = BLOCK_REST;
        heap_info[b + i].next = (unsigned int)i;
    }
    blocks_leave();
    os_large_pages(heap_base + (b << BLOCK_SHIFT), span << BLOCK_SHIFT);
    return (heap_head *)(heap_base + (b << BLOCK_SHIFT));
}

/* Can a large cell take the blocks after it too, so that it has `span`? */
static int large_stretch(size_t b, size_t span) {
    heap_block *info = &heap_info[b];
    size_t end = b + span, had = b + info->next;
    if (end > heap_blocks) return 0;
    for (size_t i = had; i < end && i < heap_used; i++)
        if (heap_info[i].state != BLOCK_FREE) return 0;
    if (end > heap_used) {
#if defined(__wasm__)
        if (end > info_room) return 0;
#else
        if (!os_commit(heap_info + heap_used, (end - heap_used) * sizeof *heap_info)) return 0;
#endif
        heap_used = end;
        heap_reach();
    }
    for (size_t i = had; i < end; i++) {
        if (heap_info[i].committed) heap_idle--;
        heap_info[i].state = BLOCK_REST;
        heap_info[i].next = (unsigned int)(i - b);
    }
    if (heap_idle < heap_least) heap_least = heap_idle;
    info->next = (unsigned int)span;
    os_large_pages(heap_base + (had << BLOCK_SHIFT), (end - had) << BLOCK_SHIFT);
    return 1;
}

/* Is there room for `size` bytes where the large cell already lies? */
static int large_widen(heap_head *cell, size_t size) {
    size_t b = (size_t)((unsigned char *)cell - heap_base) >> BLOCK_SHIFT;
    size_t fill = (size + BLOCK_SIZE - 1) >> BLOCK_SHIFT;
    heap_block *info = &heap_info[b];
    if (info->state != BLOCK_LARGE) return 0;
    blocks_enter();
    int fits = fill <= info->next || large_stretch(b, fill);
    if (fits && fill > info->live) {
        blocks_lend(b + info->live, fill - info->live);
        info->live = (unsigned int)fill;
    }
    blocks_leave();
    if (fits) TOLD(take_grew(b, (long long)size));
    return fits;
}

static void blocks_back(size_t b, size_t count) {
    blocks_enter();
    blocks_release(b, count);
    blocks_leave();
}

static void cell_give(heap_head *cell) {
    size_t off = (size_t)((unsigned char *)cell - heap_base), b = off >> BLOCK_SHIFT;
    heap_block *info = &heap_info[b];
    cell->kind = KIND_NONE;
#if defined(ORION_HEAP_CHECK)
    /* For tests: what is given back is never used again, and reads as nonsense. */
    memset(cell + 1, 0xDD, (info->state == BLOCK_LARGE ? (size_t)info->live << BLOCK_SHIFT
                                                       : class_size[info->class]) - sizeof *cell);
    info->live -= info->state == BLOCK_SMALL;
#else
    if (info->state == BLOCK_LARGE) {
        TOLD(take_given(b));
        blocks_back(b, info->next);
        return;
    }
    *(unsigned int *)(cell + 1) = info->free;
    info->free = (unsigned int)(off & (BLOCK_SIZE - 1)) + 1;
    info->live--;
    if (info == heap_open_block[info->class]) return;
    if (info->live == 0) {
        if (info->listed) roomy_remove(info);
        blocks_back(b, 1);
    } else if (!info->listed) {
        roomy_add(b);
    }
#endif
}

/* While several threads run, each keeps a few free cells of every size and its
 * own chain of waiting values, so that it seldom has to stand in line for the
 * lock. */
static ORION_TLS heap_head *own_waiting = NULL;
/* Of each part by itself: a cell goes back where it came from. */
static ORION_TLS struct { heap_head *first; int count, took; } own_cells_of[LOOP_ASKERS][HEAP_CLASSES];
#define own_cells (own_cells_of[loop_asker])

static heap_head **own_next(heap_head *cell) { return (heap_head **)(cell + 1); }
static int own_batch(int class) { int n = (int)(65536 / class_size[class]); return n > 256 ? 256 : n; }

static heap_head *own_pop(int class) {
    heap_head *cell = own_cells[class].first;
    own_cells[class].first = *own_next(cell);
    own_cells[class].count--;
    return cell;
}

static void own_push(int class, heap_head *cell) {
    cell->kind = KIND_NONE;
    *own_next(cell) = own_cells[class].first;
    own_cells[class].first = cell;
    own_cells[class].count++;
}

/* A whole block for this thread alone, when it takes many: then no other writes beside its values, and
 * nobody stands in line for each of them. */
static int own_block(int class) {
    size_t size = class_size[class], end = BLOCK_SIZE / size * size;
    heap_enter();
    blocks_enter();
    size_t b = blocks_take(1, 1);
    if (b == heap_blocks) heap_out_of_memory();
    heap_block mine = {BLOCK_SMALL, (unsigned char)class, 1, 0, (unsigned int)(end / size), 0, (unsigned int)end, 0, 0};
    heap_info[b] = mine;
    blocks_leave();
    heap_leave();
    for (size_t at = end; at > 0; at -= size) own_push(class, (heap_head *)(heap_base + (b << BLOCK_SHIFT) + at - size));
    return 1;
}

/* Down to `keep` cells of this size. */
static void own_shrink(int class, int keep) {
    heap_enter();
    while (own_cells[class].count > keep) cell_give(own_pop(class));
    heap_leave();
}

__attribute__((noinline)) static void own_free(heap_head *cell) {
    const heap_block *info = &heap_info[(size_t)((unsigned char *)cell - heap_base) >> BLOCK_SHIFT];
#if !defined(ORION_HEAP_CHECK)
    if (info->state == BLOCK_SMALL) {
        int class = info->class;
        own_push(class, cell);
        if (own_cells[class].count > own_batch(class) * 2 + (int)(BLOCK_SIZE / class_size[class])) own_shrink(class, own_batch(class));
        return;
    }
#endif
    (void)info;
    heap_enter();
    cell_give(cell);
    heap_leave();
}

static inline void cell_free(heap_head *cell) { if (THREADS_LIVE) own_free(cell); else cell_give(cell); }

static size_t cell_size(const heap_head *cell) {
    const heap_block *info = &heap_info[(size_t)((const unsigned char *)cell - heap_base) >> BLOCK_SHIFT];
    return info->state == BLOCK_LARGE ? (size_t)info->live << BLOCK_SHIFT : class_size[info->class];
}

/* The value `word` is the address of, or NULL. A text's address is that of its
 * first byte, past its hash and length. */
static inline heap_head *value_at(long long word) {
    size_t off = (size_t)((unsigned long long)word - (unsigned long long)(uintptr_t)heap_base);
    if ((unsigned long long)word - (unsigned long long)(uintptr_t)heap_base >= (unsigned long long)heap_used << BLOCK_SHIFT) return NULL;
    size_t in = off & (BLOCK_SIZE - 1);
    const heap_block *info = &heap_info[off >> BLOCK_SHIFT];
    size_t start = 0;
    if (info->state == BLOCK_SMALL)
        start = (size_t)((in * (unsigned long long)class_inverse[info->class]) >> 32) * class_size[info->class];
    else if (info->state != BLOCK_LARGE)
        return NULL;
    size_t past = in - start;
    if (past != 8 && past != 24) return NULL;
    heap_head *cell = (heap_head *)(heap_base + (off - past));
    if (info->state == BLOCK_SMALL && start >= info->fresh) return NULL;
#if defined(ORION_HEAP_CHECK)
    if (cell->kind == KIND_NONE) {
        fflush(stdout);
        fprintf(stderr, "orion: a value was used after it was given back\n");
        abort();
    }
#endif
    if (cell->kind == KIND_NONE || (cell->kind == KIND_TEXT) != (past == 24)) return NULL;
    return cell;
}

/* The same for a word that is surely an address: of a value, of something constant, or 0. Then
 * where it lies says which, and no size has to be looked up. In front of a text lies its length,
 * so what would be its kind there is 0, or 1 past 4 GB. In a page C's own memory lies among the
 * values, and an address may point into the middle of it. */
#if defined(__wasm__)
#define value_known value_at
#else
static inline heap_head *value_known(long long word) {
    if ((unsigned long long)word - (unsigned long long)(uintptr_t)heap_base >= (unsigned long long)heap_used << BLOCK_SHIFT) return NULL;
    heap_head *cell = (heap_head *)(uintptr_t)word - 1;
    if (cell->kind <= KIND_TEXT) cell -= 2;
#if defined(ORION_HEAP_CHECK)
    if (cell != value_at(word)) {
        fflush(stdout);
        fprintf(stderr, "orion: what was taken for the address of a value is none\n");
        abort();
    }
#endif
    return cell;
}
#endif

/* ---- Giving back ---- */
static inline heap_head *waiting_after(const heap_head *cell) {
    size_t at = ((size_t)cell->count | (size_t)((unsigned long long)cell->far << 32)) << 4;
    return at ? (heap_head *)(heap_base + at - 16) : NULL;
}

/* `waiting` is the chain of the thread that asks in a parallel loop, or else heap_waiting. */
static inline void value_done(heap_head *cell, heap_head **waiting) {
    if (!cell->holds && cell->kind != KIND_TABLE) {
        if (waiting == &own_waiting) own_free(cell); else cell_give(cell);
        return;
    }
    size_t behind = *waiting ? ((size_t)((unsigned char *)*waiting - heap_base) >> 4) + 1 : 0;
    cell->count = (unsigned int)behind;
    cell->far = (unsigned short)((unsigned long long)behind >> 32);
    *waiting = cell;
}

static inline void value_drop(long long word, heap_head **waiting) {
    heap_head *cell = value_at(word);
    if (cell && count_down(cell) == 0) value_done(cell, waiting);
}
/* The same for one that is written down as held. */
static inline void value_drop_known(long long word, heap_head **waiting) {
    heap_head *cell = value_known(word);
    if (cell && count_down(cell) == 0) value_done(cell, waiting);
}

/* The bits of a record with more than eight fields. */
static inline unsigned long long *wide_bits(const heap_head *cell, long long *count) {
    size_t size = cell_size(cell);
    *count = (long long)((size - sizeof *cell) / 8 + 63) / 64;
    return (unsigned long long *)((char *)(uintptr_t)cell + size) - *count;
}
/* Field `at` of `home` holds a value, or no longer does. */
static void field_mark(void *home, long long at, int holds) {
    heap_head *cell = (heap_head *)home - 1;
    if (cell->kind != KIND_WIDE) {
        if (holds) cell->holds |= (unsigned char)(1u << at); else cell->holds &= (unsigned char)~(1u << at);
        return;
    }
    long long count;
    unsigned long long *bits = wide_bits(cell, &count) + at / 64, bit = 1ULL << (at & 63);
    if (holds) *bits |= bit, cell->holds = 1; else *bits &= ~bit;
}
static int field_holds(const void *home, long long at) {
    const heap_head *cell = (const heap_head *)home - 1;
    long long count;
    if (cell->kind != KIND_WIDE) return cell->holds >> at & 1;
    return (int)(wide_bits(cell, &count)[at / 64] >> (at & 63) & 1);
}

/* Behind a table's entries lies a byte for each: 1 when it holds its key, 2 its value, and above
 * them what the one who put the value there knew of it, one of TOLD_*. */
static inline unsigned char *table_bytes(const long long *table) {
    return (unsigned char *)((long long *)(uintptr_t)table[0] + table[1] * 2);
}
static inline int table_holds(const long long *table, long long at) { return table_bytes(table)[at / 2] >> (at & 1) & 1; }
static inline void table_mark(long long *table, long long at, int holds) {
    unsigned char bit = (unsigned char)(1u << (at & 1));
    if (holds) table_bytes(table)[at / 2] |= bit; else table_bytes(table)[at / 2] &= (unsigned char)~bit;
}

/* Where a list of words has the address of those it holds apart. */
static inline long long *list_apart(const long long *list) { return (long long *)(uintptr_t)list + 2 + list[0]; }

static void plain_free(long long word) {
    if (word) cell_free((heap_head *)(uintptr_t)word - 1);
}

/* How much to take apart when `size` bytes are asked for: twice as many words, so
 * what waits cannot grow faster than it goes. A list that was copied for every
 * item added to it left gigabytes waiting. */
#define TIDY_FOR(size) (64 + (long long)(size) / 4)

/* Take waiting values apart, at most about `words` words of them. */
static inline void heap_tidy(heap_head **waiting, long long words) {
    while (*waiting && words > 0) {
        heap_head *cell = *waiting;
        long long *at = (long long *)(cell + 1);
        if (cell->kind == KIND_LIST) {
            int apart = cell->holds == HOLDS_APART;
            const long long *held = apart ? (const long long *)(uintptr_t)*list_apart(at) : at + 2;
            while (at[1] > 0 && *waiting == cell && words-- > 0) {
                at[1]--;
                if (apart) value_drop_known(held[at[1]], waiting); else value_drop(held[at[1]], waiting);
            }
            if (at[1] > 0 || *waiting != cell) continue;
            if (cell->holds == HOLDS_APART) plain_free(*list_apart(at));
        } else if (cell->kind == KIND_TABLE) {
            long long *entries = (long long *)(uintptr_t)at[0];
            at[2] += at[5];
            at[5] = 0;
            while (cell->holds && at[2] > 0 && *waiting == cell && words > 0) {
                words -= 2;
                at[2]--;
                if (table_holds(at, at[2] * 2)) value_drop_known(entries[at[2] * 2], waiting);
                if (table_holds(at, at[2] * 2 + 1)) value_drop_known(entries[at[2] * 2 + 1], waiting);
            }
            if (*waiting != cell || (cell->holds && at[2] > 0)) continue;
            plain_free(at[0]);
            plain_free(at[3]);
            at[0] = at[3] = 0;
            cell->holds = 0;
            at[2] = 0;
        } else if (cell->kind == KIND_ENDS) {
            *waiting = waiting_after(cell);
            words--;
            if (at[0] < 0) {
                worker_gone(-at[0]);
                cell_free(cell);
                continue;
            }
            heap_enter();
            *(heap_head **)(at + 2) = heap_ended;
            heap_ended = cell;
            heap_leave();
            continue;
        } else if (cell->kind == KIND_RECORD) {
            long long n = (long long)(cell_size(cell) - sizeof *cell) / 8;
            *waiting = waiting_after(cell);
            words -= n;
            for (long long i = 0; i < n; i++) value_drop(at[i], waiting);
            cell_free(cell);
            continue;
        } else {
            unsigned long long few = cell->holds, *bits = &few;
            long long count = 1;
            if (cell->kind == KIND_WIDE) bits = wide_bits(cell, &count);
            *waiting = waiting_after(cell);
            for (long long k = 0; k < count; k++)
                for (unsigned long long left = bits[k]; left; left &= left - 1, words--)
                    value_drop_known(at[k * 64 + __builtin_ctzll(left)], waiting);
            words--;
            cell_free(cell);
            continue;
        }
        *waiting = waiting_after(cell);
        cell_free(cell);
    }
}

void orion_hold(long long word) {
    heap_head *cell = value_at(word);
    if (cell) count_up(cell);
}

/* The same for a word that may be a number: what is held now, to be dropped later. */
long long orion_hold_sure(long long word) {
    heap_head *cell = value_at(word);
    if (!cell) return 0;
    count_up(cell);
    return word;
}
/* The same for what is put in `home`. No value holds itself, so a word that says
 * where `home` lies is a number. */
static long long hold_in(const void *home, long long word) {
    return word == (long long)(uintptr_t)home ? 0 : orion_hold_sure(word);
}
/* The same for one that whoever puts it there has held, whose head is `cell`. */
static int taken_in(const void *home, long long word, heap_head *cell) {
    if (cell && word == (long long)(uintptr_t)home) count_down(cell);
    return cell && word != (long long)(uintptr_t)home;
}
/* The same for one that arrives held, if it is a value. */
long long orion_held(long long word) { return value_at(word) ? word : 0; }

void orion_drop_last(heap_head *cell);
/* The last holder of `cell` let go. */
static inline void value_end(heap_head *cell, heap_head **waiting) {
    value_done(cell, waiting);
    if (*waiting) heap_tidy(waiting, 1024);
}

/* The same while several threads run. */
void orion_drop_shared(heap_head *cell) { if (count_down(cell) == 0) value_end(cell, THREADS_LIVE ? &own_waiting : &heap_waiting); }

static void cell_drop(heap_head *cell) {
    if (!cell) return;
    if (THREADS_LIVE) orion_drop_shared(cell);
    else if (--cell->count == 0) orion_drop_last(cell);
}
void orion_drop(long long word) { cell_drop(value_at(word)); }
/* What the compiler calls for a word that it knows is an address, or 0. */
void orion_drop_known(long long word) { cell_drop(value_known(word)); }
void orion_hold_known(long long word) {
    heap_head *cell = value_known(word);
    if (cell) count_up(cell);
}

/* The same by its head, for a count that is 1. Of a value from before the loop
 * that says nothing: others may have noted that they hold it. */
void orion_drop_last(heap_head *cell) {
    if (!THREADS_LIVE) value_end(cell, &heap_waiting);
    else if (from_before(cell)) note_change(cell, -1);
    else value_end(cell, &own_waiting);
}

/* A holder hands its value on to whoever asked: it stays, with one less. */
static long long value_hand_over(long long word) {
    heap_head *cell = value_at(word);
    if (cell) count_down(cell);
    return word;
}

/* An answer nobody reads as a value. */
static long long value_let_go(long long word) {
    orion_drop(word);
    return word;
}

/* What code from an older compiler calls. */
void orion_keep_taken(void *home, long long word) { if (value_at(word)) ((heap_head *)home)[-1].holds = 1; }

/* Field `at` of `home`, a new record, is `word`. */
void orion_keep_field(void *home, long long at, long long word) {
    if (hold_in(home, word)) field_mark(home, at, 1);
}
/* The same where the one who held `word` puts it there and lets go. */
void orion_keep_field_taken(void *home, long long at, long long word) {
    if (taken_in(home, word, value_at(word))) field_mark(home, at, 1);
}

/* The same two for a word that is known to be an address. A field that is empty because its value
 * is out of the record for a while is marked too: `orion_part_in` puts it back and marks nothing. */
void orion_keep_field_known(void *home, long long at, long long word) {
    heap_head *cell = value_known(word);
    if (cell) count_up(cell);
    if (cell || !word) field_mark(home, at, 1);
}
void orion_keep_field_taken_known(void *home, long long at, long long word) {
    if (!word || taken_in(home, word, value_known(word))) field_mark(home, at, 1);
}

/* ---- New values ---- */
static inline heap_head *small_take(int class) {
    heap_block *info = heap_open_block[class];
    return info->free || info->fresh + class_size[class] <= BLOCK_SIZE ? cell_take(info) : cell_refill(class);
}

__attribute__((noinline)) static heap_head *own_take(size_t size, size_t room) {
    if (own_waiting) heap_tidy(&own_waiting, TIDY_FOR(size));
    if (size > HEAP_SMALL) {
        heap_enter();
        heap_head *cell = large_take(size, room);
        heap_leave();
        return cell;
    }
    int class = class_of[(size + 15) / 16];
    if (!own_cells[class].first) {
        /* A few at first, for what is not used is given back, and more for each time. */
        int all = own_batch(class), more = own_cells[class].took ? own_cells[class].took * 2 : 8;
        if (own_cells[class].took == all && own_block(class)) return own_pop(class);
        own_cells[class].took = more = more < all ? more : all;
        heap_enter();
        while (more-- > 0) own_push(class, small_take(class));
        heap_leave();
    }
    return own_pop(class);
}

static heap_head *heap_take(size_t size, size_t room) {
    if (THREADS_LIVE) return own_take(size, room);
    if (!heap_ready) {
        if (!heap_base) heap_open();
#if defined(HAS_TAKES)
        heap_ready = !take_looks;
        heap_head *noted = take_looks ? heap_asks(size, room) : NULL;
        if (noted) return noted;
#else
        heap_ready = 1;
#endif
    }
    if (heap_waiting) heap_tidy(&heap_waiting, TIDY_FOR(size));
    return size > HEAP_SMALL ? large_take(size, room) : small_take(class_of[(size + 15) / 16]);
}

/* This thread has run its last turn. The next loop is often near, so it keeps some of the
 * free cells for that and gives back the others. */
#define OWN_KEPT 16384 /* bytes of each size */
static void heap_thread_done(void) {
    if (own_waiting) heap_tidy(&own_waiting, 0x7fffffffffffffffLL);
    if (own_noted_count == OWN_NOTES)
        for (int i = 0; i < OWN_NOTES; i++) own_noted[i] = (unsigned short)i;
    for (int i = 0; i < own_noted_count; i++)
        if (own_notes[own_noted[i]].cell) note_settle(own_noted[i]);
    own_noted_count = 0;
    for (int c = 0; c < class_count; c++) {
        int keep = (int)(OWN_KEPT / class_size[c]) < own_batch(c) ? (int)(OWN_KEPT / class_size[c]) : own_batch(c);
        own_cells[c].took = 0;
        if (own_cells[c].count > keep) own_shrink(c, keep);
    }
}

/* Answers with the number of the loop: whoever takes turns in it has that in `heap_loop`. */
static unsigned short heap_loop_begins(void) {
    static unsigned int loops = 0;
    if (!heap_base) heap_open();
    return (unsigned short)(__atomic_fetch_add(&loops, 1, __ATOMIC_RELAXED) % (HEAP_LAPSED - 1) + 1);
}

static void loop_records_done(void);

/* Every thread is done, and the one that asked is alone again. */
static void heap_loop_ended(void) {
    heap_part *part = HERE;
    for (size_t i = 0; i < part->lapsed_count; i++) {
        part->lapsed[i]->far = 0;
        if (part->lapsed[i]->count == 0) value_done(part->lapsed[i], &part->waiting);
    }
    part->lapsed_count = 0;
    loop_records_done();
}

static void *value_new(long long size, long long room, long long kind) {
    if (kind == KIND_FIELDS && size > 64) {
        kind = KIND_WIDE;
        size += (size / 504 + 1) * 8;
        room = size;
    }
    heap_head *cell = heap_take((size_t)size + sizeof *cell, (size_t)room + sizeof *cell);
    heap_head head = {0, (unsigned char)kind, 0, THREADS_LIVE ? heap_loop : 0};
    *cell = head;
    if (kind == KIND_WIDE) {
        long long count;
        unsigned long long *bits = wide_bits(cell, &count);
        memset(bits, 0, (size_t)count * 8);
    }
    if (kind == KIND_RECORD) memset((char *)(cell + 1) + size, 0, cell_size(cell) - sizeof *cell - (size_t)size);
    return cell + 1;
}
void *orion_new(long long size, long long kind) { return value_new(size, size, kind); }

/* Room that belongs to something else, as a table's entries: that holds it from the start. Else a number that equals
 * its address would give it back, once whoever held the number lets go of it. */
static void *owned_new(long long size, long long kind) {
    heap_head *own = (heap_head *)orion_new(size, kind);
    own[-1].count = 1;
    return own;
}

/* A value that stands for `what`, a number for something outside the heap, as a list on the graphics
 * card, or one below 0 for a worker (orion_aside.c). When nobody holds it any longer `orion_ended` tells so, and the worker is told at once. `on` is a value it cannot do without, or 0. */
void *orion_stand_for(long long what, long long on) {
    long long *it = (long long *)orion_new(24, KIND_ENDS);
    it[0] = what;
    it[1] = orion_hold_sure(on);
    it[2] = 0;
    ((heap_head *)(uintptr_t)it)[-1].holds = 1;
    return it;
}

/* What one that nobody holds stood for, once for each, or 0. Not `but`, which is told another time. Any thread
 * may let go of the last, in the middle of anything, so they lie here until the program's own asks. */
long long orion_ended(long long but) {
    heap_head *cell = NULL;
    heap_enter();
    for (heap_head **at = &heap_ended; *at && !cell; ) {
        long long *it = (long long *)(*at + 1);
        if (it[0] == but) at = (heap_head **)(it + 2);
        else {
            cell = *at;
            *at = *(heap_head **)(it + 2);
        }
    }
    heap_leave();
    if (!cell) return 0;
    long long what = ((long long *)(cell + 1))[0], on = ((long long *)(cell + 1))[1];
    cell_free(cell);
    if (on) orion_drop(on);
    return what;
}

#if defined(__wasm__)
/* C's own memory in a web page comes from the same blocks. */
void *malloc(size_t n) { return owned_new((long long)n, KIND_C); }
void free(void *p) { if (p) cell_free((heap_head *)p - 1); }
static void *calloc(size_t count, size_t size) { return memset(malloc(count * size), 0, count * size); }
void *realloc(void *p, size_t n) {
    void *q = malloc(n);
    if (p) {
        size_t had = cell_size((heap_head *)p - 1) - sizeof(heap_head);
        memcpy(q, p, had < n ? had : n);
        free(p);
    }
    return q;
}
#endif

/* ---- Lists: [room, length, items] ----
 * An item is a word, or it has a shape and takes only what that needs: a list
 * that began as truths has a byte for each, one of `f32` four, and one of a
 * record of numbers the record itself. The items lie one after the other as C
 * lays out an array, which is also what a graphics card reads.
 *
 * The room of a shaped list is written as a negative number with the shape above
 * it. Whoever reads an item looks at that, so nobody has to know beforehand how a
 * list is kept. A record is a value of its own everywhere else: who reads one
 * without knowing its shape makes the list one of words first. */
#define SHAPE_SHIFT 40
enum { SHAPE_TRUTH, SHAPE_F32, SHAPE_I8, SHAPE_U8, SHAPE_I16, SHAPE_U16, SHAPE_I32, SHAPE_U32, SHAPE_WORD, SHAPE_RECORD = 16 };
/* What the compiler says about the records, from SHAPE_RECORD on: how many bytes,
 * how many fields, and for each its shape and where it lies. */
#if defined(__wasm__)
/* A page can call what the program exports without ever running its `main`. */
extern const long long *const orion_shape_rows[];
const long long *const *orion_shapes = orion_shape_rows;
#else
const long long *const *orion_shapes = NULL;
#endif

static inline long long list_shape(const long long *list) { return list[0] < 0 ? -list[0] >> SHAPE_SHIFT : SHAPE_WORD; }
static inline long long list_room(const long long *list) {
    return list[0] < 0 ? -list[0] & ((1LL << SHAPE_SHIFT) - 1) : list[0];
}
static inline long long room_word(long long room, long long shape) {
    return shape == SHAPE_WORD ? room : -(shape << SHAPE_SHIFT | room);
}
static const long long *record_shape(long long shape) { return orion_shapes[shape - SHAPE_RECORD]; }

static long long shape_bytes(long long shape) {
    static const unsigned char bytes[] = {1, 4, 1, 1, 2, 2, 4, 4, 8};
    return shape < SHAPE_RECORD ? bytes[shape] : record_shape(shape)[0];
}

static long long shape_read(long long shape, const char *at);

/* A new value with the fields of the record that lies at `at`. */
static long long record_out(long long shape, const char *at) {
    const long long *fields = record_shape(shape) + 2;
    long long n = fields[-1], *record = (long long *)orion_new(n * 8, KIND_FIELDS);
    memset(record, 0, (size_t)n * 8);
    for (long long i = 0; i < n; i++) {
        record[i] = shape_read(fields[i * 2], at + fields[i * 2 + 1]);
        if (fields[i * 2] >= SHAPE_RECORD) orion_keep_field(record, i, record[i]);
    }
    return (long long)(uintptr_t)record;
}

#define READ_AS(type) { type v; memcpy(&v, at, sizeof v); return (long long)v; }
#define WRITE_AS(type) { type v = (type)word; memcpy(at, &v, sizeof v); return; }
static long long shape_read(long long shape, const char *at) {
    float real;
    double wide;
    long long word;
    switch (shape) {
    case SHAPE_F32:
        memcpy(&real, at, 4);
        wide = real;
        memcpy(&word, &wide, 8);
        return word;
    case SHAPE_TRUTH: case SHAPE_U8: READ_AS(unsigned char)
    case SHAPE_I8: READ_AS(signed char)
    case SHAPE_I16: READ_AS(short)
    case SHAPE_U16: READ_AS(unsigned short)
    case SHAPE_I32: READ_AS(int)
    case SHAPE_U32: READ_AS(unsigned int)
    case SHAPE_WORD: READ_AS(long long)
    default: return record_out(shape, at);
    }
}

static void shape_write(long long shape, char *at, long long word) {
    double wide;
    switch (shape) {
    case SHAPE_F32: {
        memcpy(&wide, &word, 8);
        float real = (float)wide;
        memcpy(at, &real, 4);
        return;
    }
    case SHAPE_TRUTH: case SHAPE_I8: case SHAPE_U8: WRITE_AS(unsigned char)
    case SHAPE_I16: case SHAPE_U16: WRITE_AS(unsigned short)
    case SHAPE_I32: case SHAPE_U32: WRITE_AS(unsigned int)
    case SHAPE_WORD: WRITE_AS(long long)
    }
    const long long *fields = record_shape(shape) + 2, *record = (const long long *)(uintptr_t)word;
    if (!record) {
        memset(at, 0, (size_t)fields[-2]);
        return;
    }
    for (long long i = 0; i < fields[-1]; i++) shape_write(fields[i * 2], at + fields[i * 2 + 1], record[i]);
}

/* A record a list can hold is no larger, and there is no telling how much of
 * what lies here is read. */
#define RECORD_MOST 256
static ORION_TLS long long record_draft[RECORD_MOST / 8];

static inline char *list_place(const long long *list, long long at) {
    return (char *)(list + 2) + at * shape_bytes(list_shape(list));
}

/* A list of records has room for a word for each, however small they are, and one
 * of words for the address of those it holds apart. */
static size_t list_size(long long room, long long shape) {
    long long bytes = shape_bytes(shape), behind = shape >= SHAPE_WORD ? 8 : 0;
    if (shape >= SHAPE_RECORD && bytes < 8) bytes = 8;
    return (size_t)(16 + ((room * bytes + 7) & ~7LL) + behind);
}

/* ---- What a list holds ----
 * The compiler knows of most lists that their items are values, or that they are
 * not. Where it does not, each word that is one when it is put there is written
 * down in a list apart, and only those are let go of. */
static heap_head *head_of(const void *value) { return (heap_head *)(uintptr_t)value - 1; }

static void list_holds(long long *list, long long at, long long word);

/* `list`, a value of ours, now ends in `word`, and all its items are values. */
static void keep_cell(void *list, long long word, heap_head *cell) {
    if (!cell) return;
    count_up(cell);
    heap_head *head = head_of(list);
    if (head->holds == HOLDS_APART) list_holds((long long *)list, ((long long *)list)[1] - 1, word);
    else if (!head->holds) head->holds = HOLDS_ALL; /* written once: turns of a loop share it */
}

void orion_keep(void *list, long long word) { keep_cell(list, word, value_at(word)); }
void orion_keep_known(void *list, long long word) { keep_cell(list, word, value_known(word)); }

/* A list of words with room for `room` of those `list` holds apart. */
static long long *apart_new(const long long *list, long long room) {
    long long *held = (long long *)owned_new(room * 8, KIND_PLAIN);
    long long had = 0;
    if (__atomic_load_n(&head_of(list)->holds, __ATOMIC_ACQUIRE) == HOLDS_APART) {
        had = list[0] < room ? list[0] : room;
        memcpy(held, (void *)(uintptr_t)*list_apart(list), (size_t)had * 8);
    }
    memset(held + had, 0, (size_t)(room - had) * 8);
    return held;
}

/* Item `at` holds `word` from now on, or nothing when that is 0, and let go of
 * what it held. */
static void list_holds(long long *list, long long at, long long word) {
    heap_head *cell = head_of(list);
    if (__atomic_load_n(&cell->holds, __ATOMIC_ACQUIRE) != HOLDS_APART) {
        if (!word) return;
        long long *held = apart_new(list, list[0]);
        heap_enter();
        if (cell->holds != HOLDS_APART) {
            *list_apart(list) = (long long)(uintptr_t)held;
            held = NULL;
            __atomic_store_n(&cell->holds, HOLDS_APART, __ATOMIC_RELEASE);
        }
        heap_leave();
        if (held) plain_free((long long)(uintptr_t)held);
    }
    long long *place = (long long *)(uintptr_t)*list_apart(list) + at, was = *place;
    *place = word;
    if (was) orion_drop(was);
}

/* Item `at` is `word`, which may be a number. */
void orion_keep_word_at(void *at_list, long long at, long long word) {
    long long *list = (long long *)at_list;
    if (head_of(list)->holds == HOLDS_ALL) orion_hold(word);
    else if ((word = hold_in(list, word))) list_holds(list, at, word);
}
void orion_keep_word(void *list, long long word) { orion_keep_word_at(list, ((long long *)list)[1] - 1, word); }

/* The last item is `word`, and the one who held it lets go. `sure` when it is no number. */
static void keep_last(long long *list, long long word, long long sure, heap_head *value) {
    if (!taken_in(list, word, value)) return;
    heap_head *cell = head_of(list);
    if (cell->holds == HOLDS_ALL) return;
    if (sure && cell->holds == HOLDS_NONE) cell->holds = HOLDS_ALL;
    else list_holds(list, list[1] - 1, word);
}
void orion_keep_last(void *list, long long word, long long sure) { keep_last((long long *)list, word, sure, value_at(word)); }
void orion_keep_last_known(void *list, long long word, long long sure) { keep_last((long long *)list, word, sure, value_known(word)); }
/* The same for item `at` of a new list. */
void orion_keep_last_at(void *list, long long at, long long word) {
    if (taken_in(list, word, value_at(word))) list_holds((long long *)list, at, word);
}
void orion_keep_last_at_known(void *list, long long at, long long word) {
    if (taken_in(list, word, value_known(word))) list_holds((long long *)list, at, word);
}

/* While several threads run, another may be reading the list as it is. What is
 * read then is kept until they are done. */
static long long record_for_loop(long long word) {
    orion_hold(word);
    heap_enter();
    heap_part *part = HERE;
    if (part->records_count == part->records_room) {
        part->records_room = part->records_room ? part->records_room * 2 : 64;
        part->records = (long long *)realloc(part->records, part->records_room * sizeof *part->records);
        if (!part->records) heap_out_of_memory();
    }
    part->records[part->records_count++] = word;
    heap_leave();
    return word;
}
static void loop_records_done(void) {
    heap_part *part = HERE;
    while (part->records_count) orion_drop(part->records[--part->records_count]);
}

/* The list with a word for each item, where it lies. */
static void list_to_words(long long *list) {
    long long shape = list_shape(list), n = list[1], bytes = shape_bytes(shape), room = list_room(list);
    int down = bytes < 8; /* the words reach past what is not read yet */
    for (long long k = 0; k < n; k++) {
        long long i = down ? n - 1 - k : k;
        long long word = record_out(shape, (char *)(list + 2) + i * bytes);
        list[i + 2] = word;
        orion_keep(list, word);
    }
    list[0] = room;
}

static long long list_item(long long *list, long long at) {
    long long shape = list_shape(list);
    if (shape >= SHAPE_RECORD) {
        if (THREADS_LIVE) return record_for_loop(record_out(shape, list_place(list, at)));
        list_to_words(list);
        return list[at + 2];
    }
    return shape == SHAPE_WORD ? list[at + 2] : shape_read(shape, list_place(list, at));
}

static void list_write(long long *list, long long at, long long word) {
    long long shape = list_shape(list);
    if (shape == SHAPE_WORD) list[at + 2] = word;
    else shape_write(shape, list_place(list, at), word);
}

/* An item of a shaped list as a word, for who does not know the shape. */
long long orion_list_item(void *list, long long at) { return list_item((long long *)list, at); }
void orion_list_item_set(void *list, long long at, long long word) { list_write((long long *)list, at, word); }

/* How many bytes each item takes as it lies in the list. */
long long list_item_bytes(const void *list) { return (long long)shape_bytes(list_shape((const long long *)list)); }

/* dst[i] += src[i] * k where either is no list of words. */
void *orion_items_madd(void *dst, void *src, long long k) {
    long long *to = (long long *)dst, *from = (long long *)src;
    for (long long i = 0; i < to[1]; i++) list_write(to, i, list_item(to, i) + list_item(from, i) * k);
    return dst;
}

void *orion_list_make(long long n) {
    long long *list = (long long *)orion_new((long long)list_size(n, SHAPE_WORD), KIND_LIST);
    list[0] = list[1] = n;
    return list;
}

/* The same for items of a shape, which are written next. */
void *orion_list_make_shaped(long long n, long long shape) {
    long long *list = (long long *)orion_new((long long)list_size(n, shape), KIND_LIST);
    list[0] = room_word(n, shape);
    list[1] = n;
    return list;
}

static int list_way(const long long *list) {
    if (!list) return HOLDS_APART; /* an older compiler does not say */
    if (list[0] < 0 || list[1] == 0) return HOLDS_NONE;
    return value_at((long long)(uintptr_t)list) ? head_of(list)->holds : HOLDS_APART;
}

/* The items of `a`, and of `b` after them, were just copied into `list`. */
void orion_keep_joined(void *at_list, const void *a, const void *b) {
    long long *list = (long long *)at_list;
    int first = list_way((const long long *)a), second = list_way((const long long *)b);
    if (list[0] < 0 || (!first && !second)) return;
    if (first == HOLDS_APART || second == HOLDS_APART)
        for (long long i = 0; i < list[1]; i++) orion_keep_word_at(list, i, list[i + 2]);
    else
        for (long long i = 0; i < list[1]; i++) orion_keep(list, list[i + 2]);
}
void orion_keep_items(void *list, const void *from) { orion_keep_joined(list, from, from); }

/* A copy of `from` in this shape, with this much room and maybe addresses to
 * spare. The shape is that of `from`, or a word, or `from` is empty. */
static long long *list_copy(const long long *from, long long room, long long shape, int spare) {
    size_t size = list_size(room, shape);
    long long *list = (long long *)value_new((long long)size, (long long)(spare && size > HEAP_SMALL && !HEAP_PAGE ? size * 4 : size), KIND_LIST);
    list[0] = room_word(room, shape);
    list[1] = from[1];
    if (shape == list_shape(from)) {
        memcpy(list + 2, from + 2, (size_t)(from[1] * shape_bytes(shape)));
        orion_keep_items(list, from);
    } else {
        for (long long i = 0; i < from[1]; i++) list_write(list, i, shape_read(list_shape(from), list_place(from, i)));
    }
    return list;
}

/* Items `lo` up to `hi`, or as many of them as there are. */
void *orion_list_slice(const void *from, long long lo, long long hi) {
    const long long *old = (const long long *)from;
    if (hi < 0) hi = 0;
    if (hi > old[1]) hi = old[1];
    if (lo < 0) lo = 0;
    if (lo > hi) lo = hi;
    long long shape = list_shape(old);
    long long *list = (long long *)orion_list_make_shaped(hi - lo, shape);
    memcpy(list + 2, list_place(old, lo), (size_t)((hi - lo) * shape_bytes(shape)));
    orion_keep_items(list, from);
    return list;
}

char *orion_text_alloc(long long len);

/* The lines of a file whose first letter is one of `heads`, each up to its first `(`. The compiler
 * asks this of every orb there is before it reads a program, to know who declares what. */
static const char *lines_from(const char *text, long long n, const char *heads) {
    long long used = 0;
    for (int fill = 0; ; fill = 1) {
        char *out = fill ? orion_text_alloc(used) : NULL;
        used = 0;
        for (long long i = 0; i < n; i++) {
            int wanted = 0;
            for (const char *head = heads; *head; head++) wanted |= *head == text[i];
            if (wanted) {
                for (; i < n && text[i] != 10 && text[i] != '('; i++, used++)
                    if (fill) out[used] = text[i];
                if (fill) out[used] = 10;
                used++;
            }
            const char *end = i < n ? (const char *)memchr(text + i, 10, (size_t)(n - i)) : NULL;
            if (!end) break;
            i = end - text;
        }
        if (fill) return out;
    }
}

const char *host_lines_from(const char *text, const char *heads) {
    return lines_from(text, ((const long long *)text)[-1], heads);
}

/* ---- In order ----
 * What `sorted` does with numbers and texts. Each item is given a key, a number
 * that orders as the item does. */
typedef struct { unsigned long long key; const char *text; } sort_item;

/* Equal keys leave texts whose first eight letters are the same: the rest tells. */
static inline int sort_before(const sort_item *a, const sort_item *b) {
    if (a->key != b->key) return a->key < b->key;
    return (a->key & 255) && strcmp(a->text + 8, b->text + 8) < 0;
}

/* Merges `n` items, and answers which of the two places they ended up in. */
static sort_item *sort_texts(sort_item *from, sort_item *to, long long n) {
    for (long long width = 1; width < n; width *= 2) {
        for (long long lo = 0; lo < n; lo += width * 2) {
            long long mid = lo + width < n ? lo + width : n, hi = mid + width < n ? mid + width : n;
            long long i = lo, j = mid, k = lo;
            while (i < mid && j < hi) {
                int right = sort_before(&from[j], &from[i]);
                to[k++] = right ? from[j] : from[i];
                j += right;
                i += !right;
            }
            memcpy(to + k, from + i, (size_t)(mid - i) * sizeof *to);
            memcpy(to + k + (mid - i), from + j, (size_t)(hi - j) * sizeof *to);
        }
        sort_item *other = from;
        from = to;
        to = other;
    }
    return from;
}

/* Byte by byte from the last, and none where they all are the same. */
static unsigned long long *sort_keys(unsigned long long *from, unsigned long long *to, long long n) {
    if (n < 64) {
        for (long long i = 1; i < n; i++) {
            unsigned long long key = from[i];
            long long at = i;
            for (; at > 0 && from[at - 1] > key; at--) from[at] = from[at - 1];
            from[at] = key;
        }
        return from;
    }
    unsigned long long any = 0, all = ~0ULL;
    for (long long i = 0; i < n; i++) any |= from[i], all &= from[i];
    for (int shift = 0; shift < 64; shift += 8) {
        if (!((any ^ all) >> shift & 255)) continue;
        long long place[256] = {0}, sum = 0;
        for (long long i = 0; i < n; i++) place[from[i] >> shift & 255]++;
        for (int b = 0; b < 256; b++) {
            long long many = place[b];
            place[b] = sum;
            sum += many;
        }
        for (long long i = 0; i < n; i++) to[place[from[i] >> shift & 255]++] = from[i];
        unsigned long long *other = from;
        from = to;
        to = other;
    }
    return from;
}

/* The items of `from` in order: whole numbers, fractions (1) or texts (2). */
void *orion_list_sorted(const void *from, long long kind) {
    const long long *old = (const long long *)from;
    long long n = old[1], shape = list_shape(old);
    if (n < 2) return orion_list_slice(from, 0, n);
    long long *list = (long long *)orion_list_make_shaped(n, shape);
    const unsigned long long top = 1ULL << 63;
    if (kind == 2) {
        sort_item *items = (sort_item *)owned_new(n * 2 * (long long)sizeof(sort_item), KIND_PLAIN);
        for (long long i = 0; i < n; i++) {
            const unsigned char *text = (const unsigned char *)(uintptr_t)old[i + 2];
            unsigned long long key = 0;
            int at = 0;
            while (at < 8 && text[at]) key = key << 8 | text[at++];
            items[i] = (sort_item){at ? key << (8 - at) * 8 : 0, (const char *)text};
        }
        const sort_item *done = sort_texts(items, items + n, n);
        for (long long i = 0; i < n; i++) list[i + 2] = (long long)(uintptr_t)done[i].text;
        plain_free((long long)(uintptr_t)items);
        orion_keep_items(list, from);
        return list;
    }
    unsigned long long *keys = (unsigned long long *)owned_new(n * 16, KIND_PLAIN);
    for (long long i = 0; i < n; i++) {
        unsigned long long word = (unsigned long long)(shape == SHAPE_WORD ? old[i + 2] : shape_read(shape, list_place(old, i)));
        /* A fraction below nothing counts backwards. */
        keys[i] = kind && word & top ? ~word : word ^ top;
    }
    const unsigned long long *done = sort_keys(keys, keys + n, n);
    for (long long i = 0; i < n; i++) {
        unsigned long long word = kind && !(done[i] & top) ? ~done[i] : done[i] ^ top;
        if (shape == SHAPE_WORD) list[i + 2] = (long long)word;
        else list_write(list, i, (long long)word);
    }
    plain_free((long long)(uintptr_t)keys);
    orion_keep_items(list, from);
    return list;
}

/* A copy with room to grow. */
void *orion_list_wider(const void *from) {
    const long long *old = (const long long *)from;
    void *copy;
    if (old[1] < 1) return list_copy(old, 4, list_shape(old), 0);
    A_COPY(copy = list_copy(old, (old[1] + 1) * 2, list_shape(old), 0));
    return copy;
}

/* The same where an item of `shape` comes next: what is empty takes it on. */
void *orion_list_wider_shaped(const void *from, long long shape) {
    const long long *old = (const long long *)from;
    return old[1] ? orion_list_wider(from) : list_copy(old, 16, shape, 0);
}

/* A list that is written in place, with room for one more item in this shape. A
 * large one grows where it lies: it is made with addresses to spare, which cost
 * nothing. */
static long long *list_stretch(long long *list, long long shape) {
    long long n = list[1], room = list_room(list), was = list_shape(list);
    if (n < room && shape == was) return list;
    if (n >= room) room = n < 2 ? 4 : n * 2;
    size_t size = list_size(room, shape);
    int widened = 0;
    if (shape == was && list[0] && size > HEAP_SMALL) {
        heap_enter();
        widened = large_widen((heap_head *)list - 1, size + sizeof(heap_head));
        heap_leave();
    }
    if (!widened) return list_copy(list, room, shape, 1);
    if (head_of(list)->holds == HOLDS_APART) {
        long long *held = apart_new(list, room), *was = (long long *)(uintptr_t)*list_apart(list);
        plain_free((long long)(uintptr_t)was);
        list[room + 2] = (long long)(uintptr_t)held;
    }
    list[0] = room_word(room, shape);
    return list;
}

/* `word` too, whatever the list was made for. */
void *orion_list_more(long long *list, long long word) {
    long long shape = list_shape(list), back;
    if (shape >= SHAPE_RECORD) {
        list_to_words(list);
        shape = SHAPE_WORD;
    }
    if (shape != SHAPE_WORD) {
        char bytes[8];
        shape_write(shape, bytes, word);
        back = shape_read(shape, bytes);
        if (back != word || (shape == SHAPE_TRUTH && word & ~1LL)) shape = SHAPE_WORD;
    }
    list = list_stretch(list, shape);
    list_write(list, list[1]++, word);
    return list;
}

/* The same for what is known to be of `shape`. */
void *orion_list_more_scalar(long long *list, long long word, long long shape) {
    if (list[1] == 0 && list_shape(list) != shape) list = list_copy(list, 16, shape, 0);
    return orion_list_more(list, word);
}

/* One item more in a list that is written in place: the caller writes it, by
 * orion_item_set where the list turned out to be of words. */
void *orion_list_more_shaped(long long *list, long long shape) {
    long long n = list[1], was = list_shape(list);
    if (was != shape && n == 0) list = list_copy(list, 16, shape, 0);
    else list = list_stretch(list, was);
    if (list_shape(list) != shape) list_write(list, n, 0);
    list[1] = n + 1;
    return list;
}

/* Item `at` becomes `word`, which may be a number unless `sure`. */
void orion_list_swap_in(void *at_list, long long at, long long word, long long sure) {
    long long *list = (long long *)at_list, was = list_item(list, at);
    if (list[0] < 0) {
        list_write(list, at, word);
        return;
    }
    heap_head *head = head_of(list);
    long long held = hold_in(list, word);
    if (sure && head->holds == HOLDS_NONE && held) head->holds = HOLDS_ALL;
    list_write(list, at, word);
    if (head->holds == HOLDS_ALL) orion_drop(was);
    else list_holds(list, at, held);
}

void orion_no_item_at(long long idx, long long len, const char *where);

/* `xs = remove_at(xs, at)`: the list itself, which nobody else has, without its item `at`. */
void *orion_list_without(void *at_list, long long at, const char *where) {
    long long *list = (long long *)at_list, last = list[1] - 1, shape = list_shape(list), held = 0;
    if (at < 0 || at > last) orion_no_item_at(at, list[1], where);
    if (shape == SHAPE_WORD) {
        int holds = head_of(list)->holds;
        if (holds == HOLDS_ALL) held = list[at + 2];
        if (holds == HOLDS_APART) {
            long long *apart = (long long *)(uintptr_t)*list_apart(list);
            held = apart[at];
            memmove(apart + at, apart + at + 1, (size_t)(last - at) * 8);
            apart[last] = 0;
        }
    }
    memmove(list_place(list, at), list_place(list, at + 1), (size_t)((last - at) * shape_bytes(shape)));
    list[1] = last;
    if (held) orion_drop(held);
    return list;
}

void orion_list_put(void *list, long long at, long long word) { orion_list_swap_in(list, at, word, 1); }

/* The record at `from` in another shape: `(1.5, 2.5)` kept as two of 64 bits, read
 * as two `f32`. */
static void shape_recast(long long shape, char *at, long long was, const char *from) {
    if (shape < SHAPE_RECORD || was < SHAPE_RECORD) {
        shape_write(shape, at, shape_read(was, from));
        return;
    }
    const long long *to = record_shape(shape) + 2, *of = record_shape(was) + 2;
    for (long long i = 0; i < to[-1] && i < of[-1]; i++) shape_recast(to[i * 2], at + to[i * 2 + 1], of[i * 2], from + of[i * 2 + 1]);
}

/* Where a record can be read, when the list is not one of its shape: a draft of
 * what `at` holds, good until the next one. */
void *orion_item_out(const void *at_list, long long at, long long shape) {
    const long long *list = (const long long *)at_list;
    if (list_shape(list) >= SHAPE_RECORD) shape_recast(shape, (char *)record_draft, list_shape(list), list_place(list, at));
    else shape_write(shape, (char *)record_draft, list[at + 2]);
    return record_draft;
}
void *orion_item_draft(void) { return record_draft; }

/* The draft goes into such a list as a value of its own. */
void orion_item_put(void *list, long long at, long long shape) {
    orion_list_swap_in(list, at, record_out(shape, (const char *)record_draft), 1);
}

/* ---- Tables: [entries, room, length, index, mask, gaps, found, counts] ----
 * `entries` are key and value in turn, and `counts` is 1 when the keys are whole
 * numbers. Behind the entries lies a byte for each, see table_bytes. `index` finds a key's entry by its hash; without one the entries are searched in order. A word in it is the hash
 * above and the entry's place, from 1, below, so that a key is looked at only
 * when its hash is right. `found` is such a word too: the last one looked up,
 * since asking for a key, reading it and writing it come in a row. The keys keep the order they came in: where
 * one was taken away the entry is a gap, and when there are more gaps than keys they are closed. Only a table
 * with an index has any. */
#define TABLE_WORDS 8
long long orion_text_hash(const char *p);

static long long *table_entries(const long long *table) { return (long long *)(uintptr_t)table[0]; }

#define A_GAP 0xfc
static inline long long table_end(const long long *table) { return table[2] + table[5]; }
static inline int is_gap(const long long *table, long long at) { return table[5] && table_bytes(table)[at] == A_GAP; }

static long long *entries_new(long long room) {
    size_t bytes = (size_t)(room + 7) / 8 * 8;
    long long *entries = (long long *)owned_new(room * 16 + (long long)bytes, KIND_PLAIN);
    memset(entries + room * 2, 0, bytes);
    return entries;
}

void *orion_table_new(long long room) {
    long long *table = (long long *)orion_new(TABLE_WORDS * 8, KIND_TABLE);
    if (room < 4) room = 4;
    void *entries = entries_new(room);
    table[0] = (long long)(uintptr_t)entries;
    table[1] = room;
    table[2] = table[3] = table[4] = table[5] = table[6] = table[7] = 0;
    return table;
}

/* 31 bits, as a text's hash is: keys in a row must not land in a row of runs. */
static long long number_hash(long long key) {
    return (long long)((unsigned long long)key * 0x9E3779B97F4A7C15ULL >> 33);
}

static void table_index_place(long long *table, long long key, long long place) {
    long long *index = (long long *)(uintptr_t)table[3];
    long long hash = table[7] ? number_hash(key) : orion_text_hash((const char *)(uintptr_t)key), at = hash & table[4];
    while (index[at]) at = (at + 1) & table[4];
    index[at] = hash << 32 | place;
}

static void table_index(long long *table) {
    long long size = 16;
    while (size < table[2] * 2) size *= 2;
    void *index = owned_new(size * 8, KIND_PLAIN);
    memset(index, 0, (size_t)size * 8);
    plain_free(table[3]);
    table[3] = (long long)(uintptr_t)index;
    table[4] = size - 1;
    for (long long i = 0, end = table_end(table); i < end; i++)
        if (!is_gap(table, i)) table_index_place(table, table_entries(table)[i * 2], i + 1);
}

/* The gaps are closed, and every key has a new place. */
static void table_close_gaps(long long *table) {
    long long *entries = table_entries(table), to = 0;
    unsigned char *bytes = table_bytes(table);
    for (long long i = 0, end = table_end(table); i < end; i++) {
        if (bytes[i] == A_GAP) continue;
        entries[to * 2] = entries[i * 2];
        entries[to * 2 + 1] = entries[i * 2 + 1];
        bytes[to++] = bytes[i];
    }
    memset(bytes + to, 0, (size_t)table[5]);
    table[5] = table[6] = 0;
    table_index(table);
}

/* Entry `place` leaves the index, and those after it move up to where they are
 * looked for, so that no gap cuts a run short. */
static void table_index_cut(long long *table, long long place) {
    long long *index = (long long *)(uintptr_t)table[3], mask = table[4], key = table_entries(table)[(place - 1) * 2];
    long long gap = (table[7] ? number_hash(key) : orion_text_hash((const char *)(uintptr_t)key)) & mask;
    while ((index[gap] & 0xffffffff) != place) gap = (gap + 1) & mask;
    for (long long at = (gap + 1) & mask; index[at]; at = (at + 1) & mask) {
        if (((at - (index[at] >> 32)) & mask) < ((at - gap) & mask)) continue;
        index[gap] = index[at];
        gap = at;
    }
    index[gap] = 0;
}

/* Word `at` of the entries is `word`, and holds it when that is a value. Not
 * `counted`: the compiler knows that it is none. */
static void table_keep(long long *table, long long at, long long word, int counted) {
    int holds = counted && hold_in(table, word) != 0;
    table_mark(table, at, holds);
    if (holds) ((heap_head *)table)[-1].holds = 1;
}

void *orion_table_copy(const void *from) {
    const long long *old = (const long long *)from;
    long long *table;
    A_COPY(table = (long long *)orion_table_new(old[2]));
    table[2] = old[2];
    table[7] = old[7];
    int holds = ((const heap_head *)from)[-1].holds;
    if (!old[5]) memcpy(table_entries(table), table_entries(old), (size_t)old[2] * 16);
    for (long long i = 0, to = 0, end = table_end(old); i < end; i++) {
        if (is_gap(old, i)) continue;
        if (old[5]) memcpy(table_entries(table) + to * 2, table_entries(old) + i * 2, 16);
        table_bytes(table)[to] = table_bytes(old)[i] & (unsigned char)~3u;
        for (int side = 0; holds && side < 2; side++)
            if (table_holds(old, i * 2 + side)) table_keep(table, to * 2 + side, table_entries(table)[to * 2 + side], 1);
        to++;
    }
    if (old[3]) table_index(table);
    return table;
}

/* All of a list, for a name that is written to while another has the same. */
void *orion_list_own(const void *from, long long lo, long long hi) {
    void *copy;
    A_COPY(copy = orion_list_slice(from, lo, hi));
    return copy;
}

/* ---- A value that is changed where it lies ----
 * `f(edit xs)` and `p.xs[i] = v` write in what a name holds. The name lets go of
 * it for as long as that takes, so the count tells whether anyone else has it:
 * if so, the one who writes gets a copy. */
static int has_holders(const heap_head *cell, unsigned int count) {
    return cell && !from_before(cell) && __atomic_load_n(&cell->count, __ATOMIC_ACQUIRE) == count;
}

static long long value_copy(long long word) {
    void *value = (void *)(uintptr_t)word;
    heap_head *cell = value_at(word);
    if (cell && cell->kind == KIND_TABLE) return (long long)(uintptr_t)orion_table_copy(value);
    return (long long)(uintptr_t)orion_list_own(value, 0, ((long long *)value)[1]);
}

/* A name lets go of `word`, which the function called next takes over. */
void orion_lend(long long word) {
    heap_head *cell = value_at(word);
    if (cell) count_down(cell);
}
/* The same for one that is surely an address. */
void orion_lend_known(long long word) {
    heap_head *cell = value_known(word);
    if (cell) count_down(cell);
}

/* What came with `edit`, for the function alone. */
long long orion_own_given(long long word) { return has_holders(value_at(word), 0) ? word : value_copy(word); }

/* A list that lies in another, or in a table, which grows there: itself, or a copy with
 * room for more. */
long long orion_own_item(long long word) {
    return has_holders(value_at(word), 1) ? word : (long long)(uintptr_t)orion_list_wider((void *)(uintptr_t)word);
}

/* The same for a value held once by who asks, who then holds the answer. */
long long orion_own_held(long long word) {
    if (has_holders(value_at(word), 1)) return word;
    long long copy = value_copy(word);
    orion_hold(copy);
    orion_drop(word);
    return copy;
}
/* The same for one that is surely an address. */
long long orion_own_held_known(long long word) { return has_holders(value_known(word), 1) ? word : orion_own_held(word); }

/* The turn of a parallel loop that alone can reach `cell`, held once and from before the loop,
 * may write in it as in one that it made. */
static void take_over(heap_head *cell) {
    if (!cell || !from_before(cell) || __atomic_load_n(&cell->count, __ATOMIC_ACQUIRE) != 1) return;
    int at = note_find(cell);
    if (at >= 0) {
        if (own_notes[at].change) return;
        own_notes[at].cell = NULL;
    }
    __atomic_store_n(&cell->far, heap_loop, __ATOMIC_RELAXED);
}

/* Item `at` of a list, to be changed and put back. It leaves the list if only that has it, and
 * nobody holds it until who asks does. `alone`: no other can reach the item, as in a turn of a
 * parallel loop that writes in its own place. */
long long orion_item_take(void *at_list, long long at, long long alone) {
    long long *list = (long long *)at_list;
    if (list[0] < 0) return list_item(list, at);
    long long word = list_item(list, at);
    heap_head *head = head_of(list), *cell = value_at(word);
    if (!cell || head->holds != HOLDS_ALL || !(alone || has_holders(head, 1))) return word;
    if (alone) take_over(cell);
    if (!has_holders(cell, 1)) return word;
    list_write(list, at, 0);
    count_down(cell);
    return word;
}

/* The same where the asker keeps `word` as well. */
long long orion_own_other(long long word) {
    long long copy = value_copy(word);
    orion_hold(copy);
    return copy;
}

/* Field `at` of the record a name holds, held for who asks. It leaves the record
 * if only that name has it, and the name is given another value before it is read. */
long long orion_field_move(long long record, long long at) {
    long long *fields = (long long *)(uintptr_t)record, word = fields[at];
    if (has_holders(value_known(record), 1)) {
        fields[at] = 0;
        field_mark(fields, at, 1); /* `orion_part_in` puts a value there again and marks nothing */
        if (THREADS_LIVE) take_over(value_at(word));
    } else orion_hold(word);
    return word;
}

/* Is a record held by one name alone, and the list in field `at` by that record alone?
 * Then the list may be written in where it lies (orbs/orion_lanes). */
long long orion_lanes_own(void *record, long long at) {
    long long *fields = (long long *)record;
    return has_holders(value_at((long long)(uintptr_t)record), 1) && field_holds(fields, at) && has_holders(value_at(fields[at]), 1);
}

/* The record of `count` fields with `word` in field `at`: itself, if only the name
 * that is given the answer has it, and else a copy. */
static long long *field_copy(const long long *fields, long long at, long long word, long long count) {
    long long *made = (long long *)orion_new(count * 8, KIND_FIELDS);
    const heap_head *cell = (const heap_head *)fields - 1;
    for (long long i = 0; i < count; i++) made[i] = fields[i];
    made[at] = word;
    if (cell->kind != KIND_WIDE) {
        unsigned char held = cell->holds & (unsigned char)~(at < 8 ? 1u << at : 0u);
        for (unsigned int left = held; left; left &= left - 1) orion_hold(fields[__builtin_ctz(left)]);
        ((heap_head *)made)[-1].holds = held;
        return made;
    }
    for (long long i = 0; i < count; i++)
        if (i != at && field_holds(fields, i)) {
            orion_hold(fields[i]);
            field_mark(made, i, 1);
        }
    return made;
}

long long orion_field_back(long long record, long long at, long long word, long long count) {
    long long *fields = (long long *)(uintptr_t)record;
    if (word != record && has_holders(value_known(record), 1)) {
        long long was = field_holds(fields, at) ? fields[at] : 0;
        field_mark(fields, at, 0);
        orion_keep_field(fields, at, word);
        fields[at] = word;
        if (was) orion_drop(was);
        return record;
    }
    long long *made = field_copy(fields, at, word, count);
    orion_keep_field(made, at, word);
    return (long long)(uintptr_t)made;
}
/* The same for a `word` that is surely an address. */
long long orion_field_back_known(long long record, long long at, long long word, long long count) {
    long long *fields = (long long *)(uintptr_t)record;
    heap_head *cell = value_known(word);
    if (!cell || word == record || !has_holders(value_known(record), 1)) return orion_field_back(record, at, word, count);
    long long was = fields[at] && field_holds(fields, at) ? fields[at] : 0;
    count_up(cell);
    fields[at] = word;
    if (was) orion_drop(was); else field_mark(fields, at, 1);
    return record;
}

/* `p.xs = append(p.xs, v)` where the program could not see that the list may stay in its field:
 * others have it or the record, or it has to grow. */
long long orion_room_taken(long long record, long long at) { return orion_own_held_known(orion_field_move(record, at)); }
long long orion_room_given(long long record, long long at, long long word, long long count) {
    orion_lend_known(word);
    return orion_field_back_known(record, at, word, count);
}

/* The same with a word that holds nothing: a number, a truth. */
long long orion_field_put(long long record, long long at, long long word, long long count) {
    long long *fields = (long long *)(uintptr_t)record;
    if (!has_holders(value_known(record), 1)) return (long long)(uintptr_t)field_copy(fields, at, word, count);
    int held = field_holds(fields, at);
    long long was = held ? fields[at] : 0;
    fields[at] = word;
    if (held) field_mark(fields, at, 0);
    if (was) orion_drop(was);
    return record;
}

/* Texts of the same hash, which are all but always the same text. */
static inline int same_text(const char *a, const char *b) {
    if (a == b) return 1;
    long long n = ((const long long *)a)[-1], x, y;
    if (((const long long *)b)[-1] != n) return 0;
    if (n >= 8) {
        /* The last eight may overlap the eight before. */
        for (long long i = 0; i < n - 8; i += 8) {
            memcpy(&x, a + i, 8);
            memcpy(&y, b + i, 8);
            if (x != y) return 0;
        }
        memcpy(&x, a + n - 8, 8);
        memcpy(&y, b + n - 8, 8);
        return x == y;
    }
    if (n >= 4) {
        int v, w, last_v, last_w;
        memcpy(&v, a, 4);
        memcpy(&w, b, 4);
        memcpy(&last_v, a + n - 4, 4);
        memcpy(&last_w, b + n - 4, 4);
        return v == w && last_v == last_w;
    }
    return n == 0 || (a[0] == b[0] && a[n >> 1] == b[n >> 1] && a[n - 1] == b[n - 1]);
}

/* A key that is a whole number reads as text where texts are asked for: what walks a
 * table gets "5", and `t["5"]` is `t[5]`. */
static int number_key_digits(long long key, char *out) {
    char digits[24];
    int n = 0;
    unsigned long long left = key < 0 ? 0ULL - (unsigned long long)key : (unsigned long long)key;
    do digits[n++] = (char)('0' + left % 10); while (left /= 10);
    if (key < 0) digits[n++] = '-';
    for (int i = 0; i < n; i++) out[i] = digits[n - 1 - i];
    out[n] = 0;
    return n;
}
static char *number_key_text(long long key) {
    char digits[24];
    int n = number_key_digits(key, digits);
    char *text = orion_text_alloc(n);
    memcpy(text, digits, (size_t)n + 1);
    return text;
}

/* Is `text` just what `number_key_text` writes for some number? */
static int text_is_number_key(const char *text, long long *key) {
    long long n = ((const long long *)text)[-1], at = n > 1 && text[0] == '-', first = at;
    unsigned long long sum = 0, most = 0x7fffffffffffffffULL + (unsigned long long)first;
    if (n == first || n > 20 || (text[first] == '0' && n > 1)) return 0;
    for (; at < n; at++) {
        unsigned digit = (unsigned)(text[at] - '0');
        if (digit > 9 || sum > (most - digit) / 10) return 0;
        sum = sum * 10 + digit;
    }
    *key = (long long)(first ? 0ULL - sum : sum);
    return 1;
}

long long orion_table_find_number(const void *map, long long key);

/* The place of a text key among the entries, or -1. */
long long orion_table_find(void *map, const char *key) {
    long long *table = (long long *)map, *entries = table_entries(table);
    if (table[7]) {
        long long number;
        return table[2] && text_is_number_key(key, &number) ? orion_table_find_number(table, number) : -1;
    }
    /* A small table, as a node of the compiler's or a few settings: most often the key is the very text. */
    if (!table[3])
        for (long long i = 0; i < table[2]; i++)
            if (entries[i * 2] == (long long)(uintptr_t)key) return i;
    long long hash = orion_text_hash(key), found = table[6];
    if (found >> 32 == hash && found && same_text((const char *)(uintptr_t)entries[((found & 0xffffffff) - 1) * 2], key))
        return (found & 0xffffffff) - 1;
    long long *index = (long long *)(uintptr_t)table[3];
    if (!index) {
        for (long long i = 0; i < table[2]; i++) {
            const char *other = (const char *)(uintptr_t)entries[i * 2];
            if (orion_text_hash(other) == hash && same_text(other, key)) return i;
        }
        return -1;
    }
    for (long long at = hash & table[4]; (found = index[at]); at = (at + 1) & table[4]) {
        if (found >> 32 != hash) continue;
        long long place = (found & 0xffffffff) - 1;
        if (!same_text((const char *)(uintptr_t)entries[place * 2], key)) continue;
        if (!THREADS_LIVE) table[6] = found;
        return place;
    }
    return -1;
}

static inline void table_tell(long long *table, long long at, int counted) {
    table_bytes(table)[at] = (unsigned char)((table_bytes(table)[at] & 3) | (counted & ~3));
}

static void table_replace(long long *table, long long at, long long word, int counted) {
    long long *slot = table_entries(table) + at * 2 + 1, was = table_holds(table, at * 2 + 1) ? *slot : 0;
    table_keep(table, at * 2 + 1, word, counted & 1);
    table_tell(table, at, counted);
    *slot = word;
    if (was) orion_drop(was);
}

/* `counted`: 1 for the word and 2 for the key, and four times what the word is, see TOLD_*. */
static void table_add(long long *table, long long key, long long word, int counted) {
    if (table[5] * 4 > table[1] && table_end(table) == table[1]) table_close_gaps(table);
    long long n = table_end(table);
    if (n == table[1]) {
        long long *wider = entries_new(n * 2);
        memcpy(wider, table_entries(table), (size_t)n * 16);
        memcpy(wider + n * 4, table_bytes(table), (size_t)n);
        plain_free(table[0]);
        table[0] = (long long)(uintptr_t)wider;
        table[1] = n * 2;
    }
    table_keep(table, n * 2, key, counted & 2);
    table_keep(table, n * 2 + 1, word, counted & 1);
    table_tell(table, n, counted);
    table_entries(table)[n * 2] = key;
    table_entries(table)[n * 2 + 1] = word;
    table[2]++;
}

/* The last entry goes into the index, if there is one. */
static void table_index_added(long long *table) {
    if (!table[3]) return;
    if (table[2] * 2 > table[4] + 1) table_index(table);
    else table_index_place(table, table_entries(table)[(table_end(table) - 1) * 2], table_end(table));
}

/* The keys of a table of whole numbers turn into texts, since one that is none came. */
static void table_keys_to_text(long long *table) {
    for (long long i = 0, end = table_end(table); i < end; i++) {
        if (is_gap(table, i)) continue;
        long long key = (long long)(uintptr_t)number_key_text(table_entries(table)[i * 2]);
        table_entries(table)[i * 2] = key;
        table_keep(table, i * 2, key, 1);
    }
    table[7] = 0;
    if (table[3]) table_index(table);
}

void orion_table_put_number(void *map, long long key, long long word, long long counted);

void orion_table_put(void *map, const char *key, long long word, long long counted) {
    long long *table = (long long *)map, number;
    if (!table[2]) table[7] = 0;
    if (table[7]) {
        if (text_is_number_key(key, &number)) {
            orion_table_put_number(map, number, word, counted);
            return;
        }
        table_keys_to_text(table);
    }
    if (table[2] >= 8 && !table[3]) table_index(table);
    long long at = orion_table_find(table, key);
    if (at >= 0) {
        table_replace(table, at, word, (int)counted);
        return;
    }
    table_add(table, (long long)(uintptr_t)key, word, (int)counted | 2);
    table_index_added(table);
}
void orion_table_set(void *map, const char *key, long long word) { orion_table_put(map, key, word, 1); }

/* The same with whole numbers for keys. */
long long orion_table_find_number(const void *map, long long key) {
    const long long *table = (const long long *)map, *entries = table_entries(table);
    const long long *index = (const long long *)(uintptr_t)table[3];
    if (!table[7]) {
        if (!table[2]) return -1;
        long long text[5] = {0};
        text[1] = number_key_digits(key, (char *)(text + 2));
        return orion_table_find((void *)(uintptr_t)map, (const char *)(text + 2));
    }
    if (!index) {
        for (long long i = 0; i < table[2]; i++)
            if (entries[i * 2] == key) return i;
        return -1;
    }
    long long hash = number_hash(key), found = table[6];
    if (found && found >> 32 == hash && entries[((found & 0xffffffff) - 1) * 2] == key) return (found & 0xffffffff) - 1;
    for (long long at = hash & table[4]; (found = index[at]); at = (at + 1) & table[4])
        if (found >> 32 == hash && entries[((found & 0xffffffff) - 1) * 2] == key) {
            if (!THREADS_LIVE) ((long long *)(uintptr_t)table)[6] = found;
            return (found & 0xffffffff) - 1;
        }
    return -1;
}

void orion_table_put_number(void *map, long long key, long long word, long long counted) {
    long long *table = (long long *)map;
    if (!table[2]) table[7] = 1;
    if (!table[7]) {
        long long there = orion_table_find_number(table, key);
        if (there >= 0) table_replace(table, there, word, (int)counted);
        else orion_table_put(map, number_key_text(key), word, counted);
        return;
    }
    if (table[2] >= 8 && !table[3]) table_index(table);
    long long at = orion_table_find_number(table, key);
    if (at >= 0) {
        table_replace(table, at, word, (int)counted);
        return;
    }
    table_add(table, key, word, (int)counted);
    table_index_added(table);
}
void orion_table_set_number(void *map, long long key, long long word) { orion_table_put_number(map, key, word, 3); }

/* ---- What a table that does not say what it holds is read as ----
 * The emitter passes these numbers (`told_kind` in orion_ir): of what it puts there, and of what
 * is wanted out of it. TOLD_ANY says nothing. */
enum { TOLD_ANY, TOLD_WHOLE, TOLD_REAL, TOLD_TEXT, TOLD_LIST, TOLD_TABLE, TOLD_OTHER,
       TOLD_WHOLES = 8, TOLD_REALS, TOLD_TEXTS, TOLD_LISTED };
static const char *told_said(int told) {
    static const char *const said[] = {"something else", "a whole number", "a number with a fraction", "a text", "a list", "a table",
        "a value of a type", "", "a list of whole numbers", "a list of numbers with a fraction", "a list of texts", "a list of other things"};
    return said[told];
}

/* What the heap knows a value to be. */
static int told_of(const heap_head *cell) {
    return cell->kind == KIND_TEXT ? TOLD_TEXT : cell->kind == KIND_LIST ? TOLD_LIST : cell->kind == KIND_TABLE ? TOLD_TABLE : TOLD_OTHER;
}

/* Is entry `at` something else than `want`? Then `*is` is what it is. A 0 is read as nothing of any kind:
 * a null out of a file, and what was left out. */
__attribute__((noinline)) static int table_told_other(const long long *table, long long at, int want, int *is) {
    long long word = table_entries(table)[at * 2 + 1];
    int told = table_bytes(table)[at] >> 2;
    const heap_head *cell = table_holds(table, at * 2 + 1) ? value_at(word) : NULL;
    if (!word || !want) return 0;
    /* What lies there knows better than the one who put it there. */
    if (cell) {
        int seen = told_of(cell);
        if (seen != TOLD_LIST || told < TOLD_WHOLES) told = seen;
    }
    *is = told;
    if (told == TOLD_ANY || told == want || (told == TOLD_LIST && want >= TOLD_WHOLES) || (told >= TOLD_WHOLES && want == TOLD_LIST)) return 0;
    /* Two kinds of lists: an empty one is any. */
    if (told >= TOLD_WHOLES && want >= TOLD_WHOLES) return cell && ((const long long *)(cell + 1))[1] > 0;
    return 1;
}

/* What entry `at` holds, to be changed and put back: orion_item_take for a table. */
static long long table_take(long long *table, long long at) {
    long long word = table_entries(table)[at * 2 + 1];
    heap_head *cell = value_at(word);
    if (!cell || !table_holds(table, at * 2 + 1)) return word;
    if (!has_holders(value_at((long long)(uintptr_t)table), 1) || !has_holders(cell, 1)) return word;
    table_entries(table)[at * 2 + 1] = 0;
    table_mark(table, at * 2 + 1, 0);
    count_down(cell);
    return word;
}

/* The key is there: the table has been read with it just before. */
long long orion_table_take(void *map, const char *key) { return table_take((long long *)map, orion_table_find(map, key)); }
long long orion_table_take_number(void *map, long long key) { return table_take((long long *)map, orion_table_find_number(map, key)); }

static void table_remove_at(long long *table, long long at) {
    if (at < 0) return;
    long long *entries = table_entries(table), last = table_end(table) - 1;
    unsigned char *bytes = table_bytes(table);
    if (table[3]) table_index_cut(table, at + 1);
    long long key = table_holds(table, at * 2) ? entries[at * 2] : 0;
    long long word = table_holds(table, at * 2 + 1) ? entries[at * 2 + 1] : 0;
    table[2]--;
    table[6] = 0;
    if (!table[3]) {
        memmove(entries + at * 2, entries + at * 2 + 2, (size_t)(last - at) * 16);
        memmove(bytes + at, bytes + at + 1, (size_t)(last - at));
        bytes[last] = 0;
    } else if (at == last) {
        bytes[last] = 0;
    } else {
        entries[at * 2] = entries[at * 2 + 1] = 0;
        bytes[at] = A_GAP;
        if (++table[5] > table[2] + 8) table_close_gaps(table);
    }
    if (key) orion_drop(key);
    if (word) orion_drop(word);
}

void orion_table_remove(void *map, const char *key) {
    table_remove_at((long long *)map, orion_table_find(map, key));
}

void orion_table_remove_number(void *map, long long key) {
    table_remove_at((long long *)map, orion_table_find_number(map, key));
}

/* The characters of a text as a list of texts. A byte that begins none is one by itself. */
void *orion_text_letters(const char *text) {
    long long bytes = ((const long long *)text)[-1], n = 0;
    for (long long i = 0; i < bytes; i++) n += (text[i] & 0xC0) != 0x80 || i == 0;
    long long *list = (long long *)orion_list_make(n);
    for (long long i = 0, at = 0; i < n; i++) {
        long long from = at++;
        while (at < bytes && (text[at] & 0xC0) == 0x80) at++;
        char *letter = orion_text_alloc(at - from);
        memcpy(letter, text + from, (size_t)(at - from));
        list[i + 2] = (long long)(uintptr_t)letter;
        orion_keep(list, list[i + 2]);
    }
    return list;
}

/* The keys (`which` 0) or the values (1) as a list. With 2 the values are texts,
 * and a 0 among them is the empty one. */
void *orion_table_list(const void *map, long long which) {
    static const long long no_text[3] = {5381, 0, 0};
    const long long *table = (const long long *)map;
    long long n = table[2];
    long long *list = (long long *)orion_list_make(n), held = 0;
    if (!which && table[7]) {
        for (long long i = 0, at = 0; i < n; at++) {
            if (is_gap(table, at)) continue;
            list[i + 2] = (long long)(uintptr_t)number_key_text(table_entries(table)[at * 2]);
            orion_keep(list, list[i++ + 2]);
        }
        return list;
    }
    for (long long i = 0, at = 0; i < n; at++) {
        if (is_gap(table, at)) continue;
        long long word = table_entries(table)[at * 2 + (which > 0)];
        list[i++ + 2] = which == 2 && !word ? (long long)(uintptr_t)(no_text + 2) : word;
        held += table_holds(table, at * 2 + (which > 0));
    }
    for (long long i = 0, at = 0; held && i < n; at++) {
        if (is_gap(table, at)) continue;
        if (held == n) orion_keep(list, list[i + 2]);
        else if (table_holds(table, at * 2 + (which > 0))) orion_keep_word_at(list, i, list[i + 2]);
        i++;
    }
    return list;
}

/* The next place `sep` stands in `at` up to `end`, or NULL. */
static const char *next_sep(const char *at, const char *end, const char *sep, long long size) {
    for (; end - at >= size; at++) {
        at = (const char *)memchr(at, sep[0], (size_t)(end - at - size + 1));
        if (!at || memcmp(at, sep, (size_t)size) == 0) return at;
    }
    return NULL;
}

/* What `split` in the orb `text` does. `sep` is not empty. */
void *host_text_pieces(const char *text, const char *sep) {
    long long size = ((const long long *)sep)[-1], n = 1;
    const char *end = text + ((const long long *)text)[-1], *at, *next;
    for (at = text; (next = next_sep(at, end, sep, size)); at = next + size) n++;
    long long *list = (long long *)orion_list_make(n);
    at = text;
    for (long long i = 0; i < n; i++, at = next + size) {
        next = i + 1 < n ? next_sep(at, end, sep, size) : end;
        char *piece = orion_text_alloc(next - at);
        memcpy(piece, at, (size_t)(next - at));
        list[i + 2] = (long long)(uintptr_t)piece;
        orion_keep(list, list[i + 2]);
    }
    return list;
}

/* How many values are left, said on stderr. */
static long long heap_left(void) {
    static const char *const names[] = {"", "texts", "lists", "tables", "records", "parts", "", "records", "records", "things outside"};
    long long left[KIND_ENDS + 1] = {0}, all = 0;
    if (heap_base) heap_tidy(&heap_waiting, 0x7fffffffffffffffLL);
    for (size_t b = 0; b < heap_used; b++) {
        const heap_block *info = &heap_info[b];
        unsigned char *block = heap_base + (b << BLOCK_SHIFT);
        if (info->state == BLOCK_LARGE) left[((heap_head *)block)->kind]++;
        if (info->state != BLOCK_SMALL) continue;
        for (size_t at = 0; at < info->fresh; at += class_size[info->class]) {
            heap_head *cell = (heap_head *)(block + at);
            left[cell->kind]++;
            if (cell->kind == KIND_TEXT && left[KIND_TEXT] <= 5)
                fprintf(stderr, "orion: left behind, held %u times: \"%.60s\"\n", cell->count, (char *)(cell + 3));
        }
    }
    for (int k = KIND_TEXT; k <= KIND_ENDS; k++) {
        if (k == KIND_C) continue;
        if (left[k]) fprintf(stderr, "orion: left behind: %lld %s\n", left[k], names[k]);
        all += left[k];
    }
    return all;
}
