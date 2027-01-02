/* orion_drafts.c - many turns that read and write slots at once, with the answer they give one after another. Part of orion_rt.c.
 *
 * A turn between slots_draft_begins() and slots_draft_ends() writes in a draft of its own and
 * reads what it wrote there. All else it sees as it stood when the loop began, for nobody writes
 * in the slots themselves meanwhile, and so nobody waits. The draft remembers what the turn
 * read of theirs.
 *
 * When the loop is over the drafts are taken in the order of the turns, slots_draft_taken(). If nothing
 * that a turn read has been changed by one before it, then it did what it would have
 * done in its place, and what it wrote is written. If something has, the draft is thrown away, and who
 * asked does that turn over again, now with everything there. */

enum { DRAFT_MISSED = 8, DRAFT_WRITTEN = 16 }; /* beside the kind and SLOT_HELD */

typedef struct {
    void *table;          /* what was written, or asked for and not there */
    unsigned char *kinds; /* of each entry of it */
    int *makers;
    long long cap;
    int maker, faults, remembers;
    int *read;            /* the slots that were read, by where they lie */
    long long reads, room;
} slot_draft;
/* A bit for each slot that the draft of this thread has read. */
static ORION_TLS unsigned char *draft_seen = NULL;
static ORION_TLS long long draft_seen_size = 0;

static ORION_TLS slot_draft *draft_now = NULL;
static unsigned int *slot_changed = NULL; /* in which round of drafts it last became another */
static long long slot_changed_cap = 0;
static unsigned int draft_round = 0;
static int drafts_taken = 0; /* they are taken now */
static int volatile drafts_open = 0; /* how many turns write in one, so that a program without pays for a look */

static void *draft_room(void *was, size_t size) {
    void *now = realloc(was, size);
    if (!now) heap_out_of_memory();
    return now;
}

/* Do two values say the same? No for what is not known. */
static int says_the_same(long long a, long long b, int *left);
static int words_the_same(const long long *a, const long long *b, long long n, int *left) {
    for (long long i = 0; i < n; i++)
        if (a[i] != b[i] && !says_the_same(a[i], b[i], left)) return 0;
    return 1;
}
static int says_the_same(long long a, long long b, int *left) {
    if (a == b) return 1;
    heap_head *one = value_at(a), *two = value_at(b);
    if (!one || !two || one->kind != two->kind || --*left < 0) return 0;
    if (one->kind == KIND_TEXT) return same_text((const char *)(uintptr_t)a, (const char *)(uintptr_t)b);
    const long long *x = (const long long *)(uintptr_t)a, *y = (const long long *)(uintptr_t)b;
    if (one->kind == KIND_LIST) {
        if (x[1] != y[1] || list_shape(x) != list_shape(y)) return 0;
        if (list_shape(x) == SHAPE_WORD) return words_the_same(x + 2, y + 2, x[1], left);
        return memcmp(x + 2, y + 2, (size_t)x[1] * (size_t)shape_bytes(list_shape(x))) == 0;
    }
    if (one->kind == KIND_TABLE) return x[2] == y[2] && !x[5] && !y[5] && x[7] == y[7] && words_the_same(table_entries(x), table_entries(y), x[2] * 2, left);
    if (one->kind == KIND_FIELDS || one->kind == KIND_WIDE)
        return cell_size(one) == cell_size(two) && words_the_same(x, y, (long long)(cell_size(one) - sizeof *one) / 8, left);
    return 0;
}

/* The slot at `at` had `was` and gets `word` while drafts are taken. */
static void slot_has_changed(long long at, long long was, long long word, int same_kind) {
    int left = 1000;
    if (same_kind && (was == word || (slot_kinds[at] & SLOT_HELD && says_the_same(was, word, &left)))) return;
    if (at >= slot_changed_cap) {
        long long was = slot_changed_cap;
        slot_changed_cap = at * 2 + 1024;
        slot_changed = (unsigned int *)draft_room(slot_changed, (size_t)slot_changed_cap * sizeof *slot_changed);
        memset(slot_changed + was, 0, (size_t)(slot_changed_cap - was) * sizeof *slot_changed);
    }
    slot_changed[at] = draft_round;
}

static long long *draft_word(slot_draft *draft, long long at) { return table_entries((const long long *)draft->table) + at * 2 + 1; }

static long long draft_entry(slot_draft *draft, const char *key, unsigned char kind) {
    long long at = ((long long *)draft->table)[2];
    if (at == draft->cap) {
        draft->cap = at ? at * 2 : 64;
        draft->kinds = (unsigned char *)draft_room(draft->kinds, (size_t)draft->cap);
        draft->makers = (int *)draft_room(draft->makers, (size_t)draft->cap * sizeof *draft->makers);
    }
    orion_table_set(draft->table, key, 0);
    draft->kinds[at] = kind;
    draft->makers[at] = draft->maker;
    return at;
}

static slot_seen draft_find(slot_draft *draft, const char *key) {
    slot_seen seen = {-1, 0, SLOT_WHOLE};
    long long at = orion_table_find(draft->table, key);
    if (at >= 0) {
        if (draft->kinds[at] & DRAFT_WRITTEN) seen = (slot_seen){at, *draft_word(draft, at), draft->kinds[at] & (SLOT_HELD - 1)};
        return seen;
    }
    seen = slot_find(key);
    if (draft->remembers) return seen;
    if (seen.at < 0) {
        draft_entry(draft, key, DRAFT_MISSED);
        return seen;
    }
    unsigned char bit = (unsigned char)(1 << (seen.at & 7));
    if (draft_seen[seen.at >> 3] & bit) return seen;
    draft_seen[seen.at >> 3] |= bit;
    if (draft->reads == draft->room) {
        draft->room = draft->room ? draft->room * 2 : 256;
        draft->read = (int *)draft_room(draft->read, (size_t)draft->room * sizeof *draft->read);
    }
    draft->read[draft->reads++] = (int)seen.at;
    return seen;
}

/* As slot_write. */
static long long draft_write(slot_draft *draft, const char *key, long long word, long long kind, int held) {
    long long was = 0, at = orion_table_find(draft->table, key);
    if (at < 0) at = draft_entry(draft, key, 0);
    else if (draft->kinds[at] & SLOT_HELD) was = *draft_word(draft, at);
    if (!(draft->kinds[at] & DRAFT_WRITTEN)) draft->makers[at] = draft->maker;
    *draft_word(draft, at) = word;
    draft->kinds[at] = (unsigned char)((draft->kinds[at] & DRAFT_MISSED) | DRAFT_WRITTEN | kind | (held ? SLOT_HELD : 0));
    return was;
}

/* Is it worth it? Not where turns run one after another anyway. */
long long slots_draft_helps(void) { return !aside_here && !draft_now && helpers_there() > 0; }

long long slots_draft_begins(void) {
    slot_draft *draft = (slot_draft *)calloc(1, sizeof *draft);
    if (!draft) heap_out_of_memory();
    draft->table = orion_table_new(64);
    orion_hold((long long)(uintptr_t)draft->table);
    draft->maker = slot_maker;
    long long size = (orion_slots ? ((long long *)orion_slots)[2] : 0) / 8 + 1;
    if (size > draft_seen_size) {
        draft_seen = (unsigned char *)draft_room(draft_seen, (size_t)size * 2);
        memset(draft_seen + draft_seen_size, 0, (size_t)(size * 2 - draft_seen_size));
        draft_seen_size = size * 2;
    }
    __atomic_add_fetch(&drafts_open, 1, __ATOMIC_RELAXED);
    draft_now = draft;
    return 0;
}

/* Answers the draft, for slots_draft_taken. */
long long slots_draft_ends(void) {
    slot_draft *draft = draft_now;
    draft_now = NULL;
    __atomic_sub_fetch(&drafts_open, 1, __ATOMIC_RELAXED);
    for (long long i = 0; i < draft->reads; i++) draft_seen[draft->read[i] >> 3] = 0;
    return (long long)(uintptr_t)draft;
}

long long slots_drafting(void) { return draft_now != NULL; }

/* Something went wrong that must be told, and only where all is known: this turn is done over again. 0 when there is no draft. */
long long slots_draft_fault(void) { return draft_now ? ++draft_now->faults : 0; }
long long slots_draft_faults(void) { return draft_now ? draft_now->faults : 0; }

/* What is read from here until 0 is only something remembered, so that it need not be worked out again: the turn
 * answers the same whatever stands there. Answers what it was before. */
long long slots_draft_remembers(long long does) {
    if (!draft_now) return 0;
    long long was = draft_now->remembers;
    draft_now->remembers = (int)does;
    return was;
}

/* From here until slots_drafts_end() the drafts of one loop are taken, in order. */
long long slots_drafts_begin(void) {
    draft_round++;
    drafts_taken = 1;
    return 0;
}
long long slots_drafts_end(void) {
    drafts_taken = 0;
    return 0;
}

/* The slot that was another, of the draft that did not hold. */
static const char *draft_broke = NULL;
const char *slots_draft_broke(void) { return orion_text_from_c(draft_broke ? draft_broke : "a fault"); }

static int draft_holds(slot_draft *draft) {
    draft_broke = NULL;
    if (draft->faults) return 0;
    for (long long i = 0; i < draft->reads; i++)
        if (draft->read[i] < slot_changed_cap && slot_changed[draft->read[i]] == draft_round) {
            draft_broke = slot_key(draft->read[i]);
            return 0;
        }
    long long *entries = table_entries((const long long *)draft->table);
    for (long long i = 0; i < ((long long *)draft->table)[2]; i++) {
        if (!(draft->kinds[i] & DRAFT_MISSED)) continue;
        slot_seen now = slot_find((const char *)(uintptr_t)entries[i * 2]);
        if (now.at < 0) continue;
        /* One before it found out the same. */
        int left = 1000, kind = draft->kinds[i];
        draft_broke = slot_key(now.at);
        if (!(kind & DRAFT_WRITTEN) || (kind & (SLOT_HELD - 1)) != now.kind) return 0;
        if (kind & SLOT_HELD ? !says_the_same(entries[i * 2 + 1], now.word, &left) : entries[i * 2 + 1] != now.word) return 0;
    }
    return 1;
}

/* What the draft says is written if it still holds: 1, or 0 if its turn must be done over again. */
long long slots_draft_taken(long long word) {
    slot_draft *draft = (slot_draft *)(uintptr_t)word;
    int holds = draft_holds(draft), maker = slot_maker;
    for (long long i = 0; i < ((long long *)draft->table)[2]; i++) {
        unsigned char kind = draft->kinds[i];
        if (!(kind & DRAFT_WRITTEN)) continue;
        const char *key = (const char *)(uintptr_t)table_entries((const long long *)draft->table)[i * 2];
        long long was = *draft_word(draft, i);
        if (holds) {
            slot_maker = draft->makers[i];
            int held = (kind & SLOT_HELD) != 0;
            kind &= SLOT_HELD - 1;
            was = slot_write(key, was, kind, held);
        } else if (!(kind & SLOT_HELD)) was = 0;
        if (was) orion_drop(was);
    }
    slot_maker = maker;
    orion_drop((long long)(uintptr_t)draft->table);
    free(draft->kinds);
    free(draft->makers);
    free(draft->read);
    free(draft);
    return holds;
}
