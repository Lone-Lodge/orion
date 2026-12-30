/* orion_takes.c - which line in the program takes its memory. Part of orion_rt.c.
 *
 * With `orbit run --record` one small value in each half megabyte is noted, and every large one, with the way there (orion_way.c).
 * A noted small value gets a block of its own, so that the heap knows it when it is given back, and nothing is asked of the others.
 * For each way is kept what it has taken in all, what it holds now, and what it held long before, for what only grows. */
#if !defined(__wasm__) && !defined(__APPLE__) && !defined(__ANDROID__) && (defined(__x86_64__) || defined(__aarch64__))
enum { TAKE_DEEP = 24, TAKE_WAYS = 1 << 13, TAKE_LIVE = 1 << 17, TAKE_EACH = (1 << 19) + 8 }; /* never as large as whole blocks are */
typedef struct { unsigned long long key; long long now, seen, mid, early, taken; unsigned at[TAKE_DEEP]; int count; } take_way;
typedef struct { size_t block; long long size; int way; } take_live;
static take_way *take_ways;
static take_live *take_lives; /* by block, plus one; 0 is an empty place */
static int take_count, take_full;
static long long take_left = TAKE_EACH, take_small, take_early_at, take_mid_at, take_next_at = 64, take_all_now;
static thread_lock take_lock = THREAD_LOCK_NEW;
static ORION_TLS int take_busy;

#if !defined(_WIN32)
typedef struct { unsigned *at; int count; } take_walk;
static _Unwind_Reason_Code take_step(struct _Unwind_Context *c, void *into) {
    take_walk *w = (take_walk *)into;
    uintptr_t at = _Unwind_GetIP(c);
    if (at > looks_base && at < WAY_ENDS) w->at[w->count++] = (unsigned)(at - looks_base - 1);
    return w->count < TAKE_DEEP ? _URC_NO_REASON : _URC_END_OF_STACK;
}
#endif
static int take_from_here(unsigned *at) {
#if defined(_WIN32)
    void *all[TAKE_DEEP + 8];
    int n = CaptureStackBackTrace(0, TAKE_DEEP + 8, all, NULL), count = 0;
    IMAGE_NT_HEADERS *head = (IMAGE_NT_HEADERS *)(looks_base + (uintptr_t)((IMAGE_DOS_HEADER *)looks_base)->e_lfanew);
    for (int i = 0; i < n && count < TAKE_DEEP; i++) {
        uintptr_t off = (uintptr_t)all[i] - looks_base;
        if (off < head->OptionalHeader.SizeOfImage) at[count++] = (unsigned)(off - 1);
    }
    return count;
#else
    take_walk w = {at, 0};
    _Unwind_Backtrace(take_step, &w);
    return w.count;
#endif
}

static size_t take_place(size_t block) {
    size_t at = block * 11400714819323198485ull >> 47;
    while (take_lives[at].block && take_lives[at].block != block + 1) at = (at + 1) & (TAKE_LIVE - 1);
    return at;
}
static void take_change(int way, long long by) { take_ways[way].now += by; take_all_now += by; }

/* `size` bytes were taken at `block`, and stand for `weight`. */
static void take_noted(size_t block, long long size, long long weight) {
    unsigned at[TAKE_DEEP];
    int count = take_from_here(at);
    unsigned long long key = 14695981039346656037ull;
    for (int i = 0; i < count; i++) key = (key ^ at[i]) * 1099511628211ull;
    lock_take(&take_lock);
    int way = (int)(key % TAKE_WAYS);
    while (take_ways[way].count && take_ways[way].key != key) way = (way + 1) % TAKE_WAYS;
    if (count && (take_ways[way].count || take_full < TAKE_WAYS * 3 / 4)) {
        take_way *w = &take_ways[way];
        if (!w->count) w->key = key, w->count = count, memcpy(w->at, at, sizeof at), take_full++;
        w->taken += weight;
        if (take_count < TAKE_LIVE / 2) {
            take_live *it = &take_lives[take_place(block)];
            *it = (take_live){block + 1, weight, way};
            take_count++;
            take_small += weight == TAKE_EACH;
            take_change(way, weight);
        }
    }
    lock_give(&take_lock);
}

/* The heap asks here for every value while this is on, see heap_take. */
static heap_head *take_asked(size_t size, size_t room) {
    if (take_busy) return NULL;
    int large = size > HEAP_SMALL;
    if (!large) {
        /* Helpers count here too, and what they lose of each other does not matter. */
        if ((take_left -= (long long)size) > 0) return NULL;
        static unsigned dice = 1;
        dice = dice * 1103515245u + 12345u;
        take_left = TAKE_EACH / 2 + (dice >> 8) % TAKE_EACH;
        if (take_small > 4096) return NULL;
    }
    take_busy = 1;
    heap_head *cell = large_take(size, room);
    size_t block = (size_t)((unsigned char *)cell - heap_base) >> BLOCK_SHIFT;
    /* A large value has whole blocks, and that is what it costs. */
    take_noted(block, (long long)size, large ? (long long)heap_info[block].live << BLOCK_SHIFT : TAKE_EACH);
    take_busy = 0;
    return cell;
}
/* The large value at `block` was given back. */
static void take_given(size_t block) {
    lock_take(&take_lock);
    size_t at = take_place(block);
    if (take_lives[at].block) {
        take_change(take_lives[at].way, -take_lives[at].size);
        take_small -= take_lives[at].size == TAKE_EACH;
        take_count--;
        /* Those behind it move up, so that none is lost. */
        for (size_t hole = at, k = (at + 1) & (TAKE_LIVE - 1);; k = (k + 1) & (TAKE_LIVE - 1)) {
            if (!take_lives[k].block) { take_lives[hole].block = 0; break; }
            size_t home = (take_lives[k].block - 1) * 11400714819323198485ull >> 47;
            if (((k - home) & (TAKE_LIVE - 1)) >= ((k - hole) & (TAKE_LIVE - 1))) take_lives[hole] = take_lives[k], hole = k;
        }
    }
    lock_give(&take_lock);
}
/* It grew where it lay, or shrank. */
static void take_grew(size_t block, long long size) {
    if (size > (long long)HEAP_SMALL) size = (size + (long long)BLOCK_SIZE - 1) & ~((long long)BLOCK_SIZE - 1);
    lock_take(&take_lock);
    take_live *it = &take_lives[take_place(block)];
    /* A small one that became large counts as what it is from then on. */
    if (it->block && it->size == TAKE_EACH && size > (long long)HEAP_SMALL) {
        take_small--;
        take_change(it->way, size - it->size);
        it->size = size;
    } else if (it->block && it->size != TAKE_EACH && size > it->size) {
        take_ways[it->way].taken += size - it->size;
        take_change(it->way, size - it->size);
        it->size = size;
    }
    lock_give(&take_lock);
}

static void take_looked(void) { for (int i = 0; i < TAKE_WAYS; i++) take_ways[i].seen = take_ways[i].now; }
/* After a picture. What is held is seen now and then, for when the program ends it has let go of it. */
static void takes_picture(long long turn) {
    if (!heap_asks || (turn > 30 && turn % 30)) return;
    lock_take(&take_lock);
    take_looked();
    /* What it takes to begin is not what a picture takes. */
    if (turn == 30) for (int i = 0; i < TAKE_WAYS; i++) take_ways[i].taken = take_ways[i].now;
    if (turn >= take_next_at) {
        for (int i = 0; i < TAKE_WAYS; i++) take_ways[i].early = take_ways[i].mid, take_ways[i].mid = take_ways[i].seen;
        take_early_at = take_mid_at;
        take_mid_at = turn;
        take_next_at = turn * 2;
    }
    lock_give(&take_lock);
}
static void takes_write(FILE *f) {
    if (!take_ways) return;
    if (!turns_recorded) take_looked();
    fprintf(f, "held %lld %lld\n", turns_recorded > 30 ? turns_recorded - 30 : 0, take_early_at);
    for (int i = 0; i < TAKE_WAYS; i++) {
        const take_way *w = &take_ways[i];
        if (!w->count) continue;
        fprintf(f, "memory %lld %lld %lld", w->seen, take_early_at ? w->seen - w->early : 0, w->taken);
        for (int k = 0; k < w->count; k++) fprintf(f, " %x", w->at[k]);
        fputc('\n', f);
    }
}
static void takes_begin(void) {
    take_ways = (take_way *)calloc(TAKE_WAYS, sizeof *take_ways);
    take_lives = (take_live *)calloc(TAKE_LIVE, sizeof *take_lives);
    if (take_ways && take_lives) heap_asks = take_asked, heap_ready = 0;
}
#endif
