/* orion_aside.c - work done aside, on another core, while the program goes on
 * (orbs/tasks). Included by orion_rt.c.
 *
 * Counts are plain numbers, so no two threads may hold the same value. What a job
 * needs is therefore copied into a letter, and so is what comes of it. The helper has
 * a part of the heap and slots of its own, and cannot touch the program's. That makes
 * it the same thing in a web page, where a helper is a worker with a memory of its
 * own, and a letter is what can be sent there.
 *
 * A letter is a row of words: the number of values, the root, and then each value as
 *
 *     kind, words, what is needed to make one, its words as they lie, links, [word, value] ...
 *
 * A link says which of its words is another value in the letter, counted from 1. A
 * constant is no value: it lies at the same address for whoever reads the letter, since
 * that is the same program.
 *
 * A large list or table is written like that only the first time. When it is seen again it
 * becomes a sheet: the program holds it, so that nothing in it can change any more, it gets
 * a number, and each helper keeps it by that number. One that holds other values has a
 * letter of its own, where what is large is a sheet again. A land with a million places
 * drawn on goes with every job, and one stroke of a brush sends a few sheets of it anew. */

#if defined(__wasm__)
#define IN_PAGE 1
__attribute__((import_module("env"), import_name("host_aside_begin"))) int host_aside_begin(int at, int turn, int own, const long long *words, int count, const long long *sheets, int sheet_count);
__attribute__((import_module("env"), import_name("host_aside_forget"))) void host_aside_forget(int number);
#else
#define IN_PAGE 0
#endif

typedef struct { long long *words; long long count, room; } letter;

static void letter_room(letter *l, long long more) {
    if (l->count + more <= l->room) return;
    while (l->room < l->count + more) l->room = l->room ? l->room * 2 : 256;
    l->words = (long long *)realloc(l->words, (size_t)l->room * 8);
    if (!l->words) heap_out_of_memory();
}
static void letter_add(letter *l, long long word) {
    letter_room(l, 1);
    l->words[l->count++] = word;
}
/* `bytes` of `from`, in whole words. */
static void letter_copy(letter *l, const void *from, long long bytes) {
    long long n = (bytes + 7) / 8;
    letter_room(l, n);
    if (n) l->words[l->count + n - 1] = 0;
    memcpy(l->words + l->count, from, (size_t)bytes);
    l->count += n;
}

/* Numbers by number: what has been looked up is found again at once. */
typedef struct { long long *cells; long long count, mask; } number_map;

static long long *map_place(const number_map *map, long long key) {
    long long at = (long long)((unsigned long long)key * 0x9E3779B97F4A7C15ULL >> 20) & map->mask;
    while (map->cells[at * 2] && map->cells[at * 2] != key) at = (at + 1) & map->mask;
    return map->cells + at * 2;
}
/* What `key` has, or -1. */
static long long map_get(const number_map *map, long long key) {
    const long long *place = map->mask ? map_place(map, key) : NULL;
    return place && place[0] ? place[1] : -1;
}
static void map_set(number_map *map, long long key, long long value) {
    if (map->count * 2 >= map->mask) {
        number_map old = *map;
        map->mask = old.mask ? old.mask * 2 + 1 : 63;
        map->cells = (long long *)malloc((size_t)(map->mask + 1) * 16);
        if (!map->cells) heap_out_of_memory();
        memset(map->cells, 0, (size_t)(map->mask + 1) * 16);
        for (long long i = 0; old.mask && i <= old.mask; i++)
            if (old.cells[i * 2]) memcpy(map_place(map, old.cells[i * 2]), old.cells + i * 2, 16);
        free(old.cells);
    }
    long long *place = map_place(map, key);
    if (!place[0]) map->count++;
    place[0] = key;
    place[1] = value;
}
static void map_empty(number_map *map) {
    free(map->cells);
    *map = (number_map){NULL, 0, 0};
}

/* The sheets: those the program has numbered, and in a helper those it has been given.
 * `used` is the turn of the last job that had it. One that holds other values has a letter
 * on the program's side, and `kids` are the numbers of the sheets in it. */
#define SHEET_LEAST 1024
#define TREE_LEAST 256
#define SHEET_REST 64
#define KIND_SHEET -1
#define KIND_TREE -2
typedef struct { long long number, value, used; letter *asked, kids; } sheet;
typedef struct { sheet *all; long long count, room, turn; number_map by; } sheet_box;
static ORION_TLS sheet_box sheets;
static long long sheet_numbers = 0;

static long long sheet_put(long long key, long long number, long long value) {
    if (sheets.count == sheets.room) {
        sheets.room = sheets.room ? sheets.room * 2 : 64;
        sheets.all = (sheet *)realloc(sheets.all, (size_t)sheets.room * sizeof *sheets.all);
        if (!sheets.all) heap_out_of_memory();
    }
    orion_hold(value);
    map_set(&sheets.by, key, sheets.count);
    sheets.all[sheets.count] = (sheet){number, value, sheets.turn, NULL, {NULL, 0, 0}};
    return sheets.count++;
}

/* Lets go of those that no job has had for a while. The program finds them by where they lie,
 * and a helper by their numbers. */
static void sheets_tidy(long long before, int by_value) {
    long long kept = 0;
    number_map by_number = {NULL, 0, 0};
    for (long long i = 0; i < sheets.count; i++) map_set(&by_number, sheets.all[i].number, i);
    /* What lies in one that is kept is kept with it. */
    for (int more = 1; more;) {
        more = 0;
        for (long long i = 0; i < sheets.count; i++)
            for (long long k = 0; k < sheets.all[i].kids.count; k++) {
                long long at = map_get(&by_number, sheets.all[i].kids.words[k]);
                if (at >= 0 && sheets.all[at].used < sheets.all[i].used) sheets.all[at].used = sheets.all[i].used, more = 1;
            }
    }
    map_empty(&by_number);
    for (long long i = 0; i < sheets.count; i++) {
        sheet one = sheets.all[i];
        if (one.used >= before) {
            sheets.all[kept++] = one;
            continue;
        }
#if defined(__wasm__)
        if (by_value) host_aside_forget((int)one.number);
#endif
        if (one.asked) free(one.asked->words);
        free(one.asked);
        free(one.kids.words);
        orion_drop(one.value);
    }
    if (kept == sheets.count) return;
    sheets.count = kept;
    map_empty(&sheets.by);
    for (long long i = 0; i < kept; i++) map_set(&sheets.by, by_value ? sheets.all[i].value : sheets.all[i].number, i);
    if (!kept) {
        free(sheets.all);
        sheets = (sheet_box){NULL, 0, 0, sheets.turn, {NULL, 0, 0}};
    }
}

static letter letter_write(long long word, int is_value, letter *sheets_in);

/* Where among the sheets this value is, or -1. The first time it is only remembered that it
 * was seen: most of what is large is made for one job. */
static long long sheet_of(heap_head *cell) {
    static long long seen[4096];
    const long long *value = (const long long *)(cell + 1);
    long long word = (long long)(uintptr_t)value, at, *before;
    if (cell->kind == KIND_LIST) {
        if (value[1] * shape_bytes(list_shape(value)) < (cell->holds == HOLDS_NONE ? SHEET_LEAST : TREE_LEAST)) return -1;
    } else if (cell->kind != KIND_TABLE || value[2] * 16 < TREE_LEAST) return -1;
    at = map_get(&sheets.by, word);
    if (at < 0) {
        before = &seen[(unsigned long long)word * 0x9E3779B97F4A7C15ULL >> 52];
        if (*before != word) {
            *before = word;
            return -1;
        }
        *before = 0;
        at = sheet_put(word, ++sheet_numbers, word);
        if (cell->kind == KIND_TABLE || cell->holds != HOLDS_NONE) {
            letter kids = {NULL, 0, 0}, *asked = (letter *)malloc(sizeof *asked);
            if (!asked) heap_out_of_memory();
            *asked = letter_write(word, 1, &kids);
            sheets.all[at].asked = asked;
            sheets.all[at].kids = kids;
        }
    }
    sheets.all[at].used = sheets.turn;
    return at;
}

/* What a helper makes for the graphics card lies there first when the program puts it there (orbs/gpu). Its number is known
 * at once, and a value like this stands for it: the program's copy of that is the one that gives it back. */
#define STANDS_LATER 0x5AFE5AFE5AFE5AFFLL
static int stands_later(const heap_head *cell) {
    return cell->kind == KIND_PLAIN && cell_size(cell) >= sizeof *cell + 16 && ((const long long *)(cell + 1))[1] == STANDS_LATER;
}
void *aside_stand_for(long long number) {
    long long *it = (long long *)orion_new(16, KIND_PLAIN);
    it[0] = number;
    it[1] = STANDS_LATER;
    return it;
}
/* Is this work done aside, for a letter? */
static ORION_TLS int job_inside = 0;
long long aside_inside(void) { return job_inside; }
/* A number of 41 bits that says which text it is. */
long long aside_number(const char *text) {
    unsigned long long sum = 0xCBF29CE484222325ULL;
    long long n = ((const long long *)text)[-1];
    for (long long i = 0; i < n; i++) sum = (sum ^ (unsigned char)text[i]) * 0x100000001B3ULL;
    return (long long)((sum ^ sum >> 41) & ((1ULL << 41) - 1));
}
/* Work that `soon` does begins with no slots, whoever does it, and what it remembers there is handed over with its answer: what
 * is worked out once for each program, as the people a face is mixed from, is not worked out again by the program.
 * After this the slots are those from before. */
static ORION_TLS slot_store slots_before;
long long aside_slots_begin(void) {
    slots_before = (slot_store){orion_slots, slot_kinds, slot_kinds_cap};
    orion_slots = NULL, slot_kinds = NULL, slot_kinds_cap = 0;
    return 0;
}
/* The card's, the answer's and what chance has come to are the work's own. */
static int slot_stays(const char *key) { return !strncmp(key, "gpu:", 4) || !strncmp(key, "aside:", 6) || !strncmp(key, "rand:", 5); }
void *aside_slots_end(void) {
    long long n = orion_slots ? ((long long *)orion_slots)[2] : 0, used = 0;
    long long *out;
    for (long long i = 0; i < n; i++) used += !slot_stays((const char *)(uintptr_t)table_entries(orion_slots)[i * 2]);
    out = (long long *)orion_list_make(used * 3);
    for (long long i = 0, at = 0; i < n; i++) {
        long long key = table_entries(orion_slots)[i * 2];
        if (slot_stays((const char *)(uintptr_t)key)) continue;
        out[at + 2] = key;
        orion_keep_word_at(out, at, key);
        out[at + 3] = *slot_word(i);
        if (slot_kinds[i] & SLOT_HELD) orion_keep_word_at(out, at + 1, out[at + 3]);
        out[at + 4] = slot_kinds[i] & (SLOT_HELD - 1);
        at += 3;
    }
    slots_let_go();
    free(slot_kinds);
    orion_slots = slots_before.table, slot_kinds = slots_before.kinds, slot_kinds_cap = slots_before.cap;
    return out;
}
/* What the program has in a slot already stays. */
long long aside_slots_take(const void *list) {
    const long long *from = (const long long *)list;
    for (long long i = 0; i < from[1]; i += 3) {
        const char *key = (const char *)(uintptr_t)from[i + 2];
        if (!orion_slot_holds(key)) orion_slot_store(key, from[i + 3], from[i + 4]);
    }
    return 0;
}

/* What a helper made for the card is a crate: the bytes as the card is to have them, by the number that stands for it. The program
 * never looks in one, so it is no value and in no letter: a tree is 90 MB, and to read that would hold up a picture. In a page the
 * crates of a worker are sent beside its letter and stay with the page, outside of the program's memory. */
typedef struct crate { struct crate *next; long long number, bytes; } crate;
static crate *crates = NULL;
#if defined(__wasm__)
__attribute__((import_module("env"), import_name("host_crate_gone"))) void host_crate_gone(double number);
#define crates_take() ((void)0)
#define crates_give() ((void)0)
#else
static thread_lock crates_lock = THREAD_LOCK_NEW;
#define crates_take() lock_take(&crates_lock)
#define crates_give() lock_give(&crates_lock)
#endif

/* The items of a list in a crate, and how many bytes it has: whole numbers of 32 bits. */
long long aside_crate(long long number, const void *list) {
    const long long *from = (const long long *)list;
    long long bytes = from[1] * shape_bytes(list_shape(from)), room = (bytes + 3) / 4 * 4;
    if (!room) return 0;
    crate *one = (crate *)malloc(sizeof *one + (size_t)room);
    if (!one) heap_out_of_memory();
    memset((char *)(one + 1) + room - 4, 0, 4);
    memcpy(one + 1, from + 2, (size_t)bytes);
    one->number = number;
    one->bytes = room;
    crates_take();
    one->next = crates;
    crates = one;
    crates_give();
    return room;
}
/* Where the bytes of a crate lie, or NULL when they are not in this memory. */
const void *aside_crate_at(long long number) {
    crates_take();
    const crate *one = crates;
    while (one && one->number != number) one = one->next;
    crates_give();
    return one ? one + 1 : NULL;
}
/* It lies on the card, or nobody wants it there any more. */
long long aside_crate_gone(long long number) {
    crates_take();
    crate **at = &crates;
    while (*at && (*at)->number != number) at = &(*at)->next;
    crate *one = *at;
    if (one) *at = one->next;
    crates_give();
#if defined(__wasm__)
    if (!one) host_crate_gone((double)number);
#endif
    free(one);
    return 0;
}

/* The values that are in the letter so far, and by address which number each has. */
typedef struct { heap_head **cells; long long count, room; long long *index; long long mask; letter *sheets_in; } letter_values;

static long long values_place(const letter_values *all, const heap_head *cell) {
    long long at = (long long)((unsigned long long)(uintptr_t)cell * 0x9E3779B97F4A7C15ULL >> 20) & all->mask;
    while (all->index[at] && all->cells[all->index[at] - 1] != cell) at = (at + 1) & all->mask;
    return at;
}
static long long value_number(letter_values *all, heap_head *cell) {
    if (all->count * 2 >= all->mask) {
        long long size = all->mask ? (all->mask + 1) * 2 : 64;
        free(all->index);
        all->index = (long long *)malloc((size_t)size * 8);
        if (!all->index) heap_out_of_memory();
        memset(all->index, 0, (size_t)size * 8);
        all->mask = size - 1;
        for (long long i = 0; i < all->count; i++) all->index[values_place(all, all->cells[i])] = i + 1;
    }
    long long at = values_place(all, cell);
    if (all->index[at]) return all->index[at];
    if (all->count == all->room) {
        all->room = all->room ? all->room * 2 : 64;
        all->cells = (heap_head **)realloc(all->cells, (size_t)all->room * sizeof *all->cells);
        if (!all->cells) heap_out_of_memory();
    }
    all->cells[all->count++] = cell;
    return all->index[at] = all->count;
}

static void link_add(letter *l, letter_values *all, long long at, long long word) {
    heap_head *cell = value_at(word);
    if (!cell) return;
    letter_add(l, at);
    letter_add(l, value_number(all, cell));
}

static void letter_value(letter *l, letter_values *all, heap_head *cell) {
    const long long *at = (const long long *)(cell + 1);
    /* The root of a letter is what it is about, and no sheet in it. */
    long long links, bits, mine = all->sheets_in && cell != all->cells[0] ? sheet_of(cell) : -1;
    if (mine >= 0) {
        const letter *asked = sheets.all[mine].asked;
        letter_add(all->sheets_in, sheets.all[mine].number);
        letter_add(l, asked ? KIND_TREE : KIND_SHEET);
        letter_add(l, sheets.all[mine].number);
        letter_add(l, (long long)(uintptr_t)at);
        letter_add(l, (long long)(uintptr_t)asked);
        letter_add(l, 0);
        return;
    }
    /* A copy of what stands for something outside is only its number: the one it is a copy of gives it back. */
    int stands = cell->kind == KIND_ENDS, later = stands_later(cell);
    letter_add(l, later ? KIND_ENDS : stands ? KIND_FIELDS : cell->kind);
    if (cell->kind == KIND_TEXT) {
        letter_add(l, at[1]);
        letter_copy(l, at, at[1] + 16);
        letter_add(l, 0);
        return;
    }
    if (cell->kind == KIND_LIST) {
        long long shape = list_shape(at), n = at[1];
        letter_add(l, n);
        letter_add(l, shape);
        letter_add(l, cell->holds);
        letter_copy(l, at + 2, n * shape_bytes(shape));
        letter_add(l, 0);
        links = l->count;
        if (cell->holds == HOLDS_ALL)
            for (long long i = 0; i < n; i++) link_add(l, all, i, at[i + 2]);
        if (cell->holds == HOLDS_APART) {
            const long long *held = (const long long *)(uintptr_t)*list_apart(at);
            for (long long i = 0; i < n; i++) if (held[i]) link_add(l, all, i, held[i]);
        }
    } else if (cell->kind == KIND_TABLE) {
        letter_add(l, at[2]);
        letter_add(l, at[7]);
        letter_add(l, at[3] != 0);
        if (!at[5]) {
            letter_copy(l, table_entries(at), at[2] * 16);
            letter_copy(l, table_bytes(at), at[2]);
        } else {
            unsigned char *bytes = (unsigned char *)malloc((size_t)at[2] + 1);
            if (!bytes) heap_out_of_memory();
            for (long long i = 0, to = 0; i < table_end(at); i++) {
                if (is_gap(at, i)) continue;
                letter_copy(l, table_entries(at) + i * 2, 16);
                bytes[to++] = table_bytes(at)[i];
            }
            letter_copy(l, bytes, at[2]);
            free(bytes);
        }
        letter_add(l, 0);
        links = l->count;
        for (long long i = 0, to = 0; i < table_end(at); i++) {
            if (is_gap(at, i)) continue;
            for (int side = 0; side < 2; side++)
                if (table_holds(at, i * 2 + side)) link_add(l, all, to * 2 + side, table_entries(at)[i * 2 + side]);
            to++;
        }
    } else {
        /* A record, or a function with what it took along. */
        long long n = (long long)(cell_size(cell) - sizeof *cell) / 8;
        bits = 1;
        if (cell->kind == KIND_WIDE) wide_bits(cell, &bits), n -= bits;
        if (cell->kind == KIND_FIELDS && n > 8) n = 8;
        if (stands || later) n = 1;
        letter_add(l, n);
        letter_copy(l, at, n * 8);
        letter_add(l, 0);
        links = l->count;
        for (long long i = 0; i < n && !stands; i++)
            if (cell->kind == KIND_RECORD || ((cell->kind == KIND_WIDE || i < 8) && field_holds(at, i))) link_add(l, all, i, at[i]);
    }
    l->words[links - 1] = (l->count - links) / 2;
}

/* `word`, which is a value if `is_value`, and all that it holds. The numbers of its sheets
 * come in `sheets_in`, and without that it has none. */
static letter letter_write(long long word, int is_value, letter *sheets_in) {
    letter l = {NULL, 0, 0};
    letter_values all = {NULL, 0, 0, NULL, 0, sheets_in};
    heap_head *cell = is_value ? value_at(word) : NULL;
    letter_add(&l, 0);
    letter_add(&l, cell ? value_number(&all, cell) : word);
    letter_add(&l, cell != NULL);
    for (long long i = 0; i < all.count; i++) letter_value(&l, &all, all.cells[i]);
    l.words[0] = all.count;
    free(all.cells);
    free(all.index);
    return l;
}

static long long letter_read(const long long *from, letter *kids);

/* A sheet as the reader has it. Natively a helper makes it from what the program holds, and in
 * a page it has been given it before the letter. */
static long long sheet_value(long long number, const long long *there, const letter *asked) {
    if (!aside_here) return (long long)(uintptr_t)there;
    long long at = map_get(&sheets.by, number);
    if (at < 0) {
        letter kids = {NULL, 0, 0};
        long long value;
        if (asked) value = letter_read(asked->words, &kids);
        else {
            value = (long long)(uintptr_t)orion_list_make_shaped(there[1], list_shape(there));
            memcpy((long long *)(uintptr_t)value + 2, there + 2, (size_t)(there[1] * shape_bytes(list_shape(there))));
        }
        at = sheet_put(number, number, value);
        sheets.all[at].kids = kids;
    }
    sheets.all[at].used = sheets.turn;
    return sheets.all[at].value;
}

/* What the letter is about: a value nobody holds yet, or a plain word. The numbers of the
 * sheets in it come in `kids`, if somebody asks. */
static long long letter_read(const long long *from, letter *kids) {
    long long count = from[0], root = from[1], is_value = from[2], *made = NULL;
    if (!is_value) return root;
    made = (long long *)malloc((size_t)count * 8);
    if (!made) heap_out_of_memory();
    /* First all of them, and then who holds whom. */
    for (int links = 0; links < 2; links++) {
        const long long *at = from + 3;
        for (long long i = 0; i < count; i++) {
            long long kind = *at++, n = *at++, shape = 0, holds = 0, words, *value = links ? (long long *)(uintptr_t)made[i] : NULL;
            if (kind == KIND_SHEET || kind == KIND_TREE) {
                if (!links) made[i] = sheet_value(n, (const long long *)(uintptr_t)at[0], (const letter *)(uintptr_t)at[1]);
                if (!links && kids) letter_add(kids, n);
                at += 3;
                continue;
            }
            if (kind == KIND_LIST || kind == KIND_TABLE) shape = *at++, holds = *at++;
            if (kind == KIND_TEXT) words = (n + 16 + 7) / 8;
            else if (kind == KIND_LIST) words = (n * shape_bytes(shape) + 7) / 8;
            else words = kind == KIND_TABLE ? n * 2 + (n + 7) / 8 : n;
            if (!links) {
                if (kind == KIND_TEXT) {
                    value = (long long *)orion_text_alloc(n);
                    memcpy((char *)value - 16, at, (size_t)n + 16);
                } else if (kind == KIND_LIST) {
                    value = (long long *)orion_list_make_shaped(n, shape);
                    memcpy(value + 2, at, (size_t)(n * shape_bytes(shape)));
                    if (holds == HOLDS_ALL) head_of(value)->holds = HOLDS_ALL;
                } else if (kind == KIND_TABLE) {
                    value = (long long *)orion_table_new(n);
                    memcpy(table_entries(value), at, (size_t)n * 16);
                    value[2] = n;
                    value[7] = shape;
                    for (long long k = 0; k < n; k++) table_bytes(value)[k] = ((const unsigned char *)(at + n * 2))[k] & (unsigned char)~3u;
                } else if (kind == KIND_ENDS) {
                    value = (long long *)orion_stand_for(at[0], 0);
                } else {
                    value = (long long *)orion_new(n * 8, kind == KIND_WIDE ? KIND_FIELDS : kind);
                    memcpy(value, at, (size_t)n * 8);
                }
                made[i] = (long long)(uintptr_t)value;
                at += words;
                at += 1 + *at * 2;
                continue;
            }
            at += words;
            for (long long k = *at++; k > 0; k--, at += 2) {
                long long place = at[0], word = made[at[1] - 1];
                if (kind == KIND_LIST) value[place + 2] = word;
                else if (kind == KIND_TABLE) table_entries(value)[place] = word;
                else value[place] = word;
                if (kind == KIND_LIST && holds == HOLDS_ALL) orion_hold(word);
                else if (kind == KIND_LIST) orion_keep_word_at(value, place, word);
                else if (kind == KIND_TABLE) table_keep(value, place, word, 1);
                else if (kind == KIND_RECORD) orion_hold(word);
                else orion_keep_field(value, place, word);
            }
        }
    }
    /* A table finds its keys by what they say, so they have to be there. */
    const long long *at = from + 3;
    for (long long i = 0; i < count; i++) {
        long long kind = *at++, n = *at++, words = n;
        if (kind == KIND_TEXT) words = (n + 16 + 7) / 8;
        else if (kind == KIND_SHEET || kind == KIND_TREE) words = 2;
        else if (kind == KIND_LIST) words = (n * shape_bytes(at[0]) + 7) / 8, at += 2;
        else if (kind == KIND_TABLE) {
            if (at[1]) table_index((long long *)(uintptr_t)made[i]);
            words = n * 2 + (n + 7) / 8, at += 2;
        }
        at += words;
        at += 1 + *at * 2;
    }
    root = made[root - 1];
    free(made);
    return root;
}

/* ---- Jobs ----
 * A job is a function that puts its answer in the slot ASIDE_ANSWER. */
static struct { long long hash, size; char bytes[16]; } aside_key = {0, 12, "aside:answer"};
#define ASIDE_ANSWER (aside_key.bytes)

/* Does the job in the letter, and answers with a letter: what lay in the slot, and
 * after it of which kind it was. */
static letter job_do(const long long *asked) {
    if (aside_here) {
        sheets.turn++;
        if (!IN_PAGE && sheets.turn % SHEET_REST == 0) sheets_tidy(sheets.turn - SHEET_REST, 0);
    }
    long long work = letter_read(asked, NULL);
    orion_hold(work);
    job_inside++;
    orion_call_turn((void *)(uintptr_t)work, 0);
    job_inside--;
    orion_drop(work);
    slot_seen seen = slot_find(ASIDE_ANSWER);
    letter answer = letter_write(seen.word, seen.at >= 0 && slot_kinds[seen.at] & SLOT_HELD, NULL);
    letter_add(&answer, seen.kind);
    orion_slot_store(ASIDE_ANSWER, 0, SLOT_WHOLE);
    return answer;
}

/* The answer goes in the program's own slot. */
static void job_take(const letter *answer) {
    orion_slot_store(ASIDE_ANSWER, letter_read(answer->words, NULL), answer->words[answer->count - 1]);
}

enum { JOB_NONE, JOB_ASKED, JOB_BEGUN, JOB_DONE };
/* `own` is for a helper that remembers: all jobs with the same `own` are done by the same, in the order they were asked for, and
 * what one leaves in its slots the next one finds there. 1 is for whoever asks (`aside_in_order`), and from 2 on they are workers.
 * Nobody waits for what comes of a `quiet` one. */
typedef struct { letter asked, answer; int state, own, quiet; long long turn; } job;
static job *jobs = NULL;
static long long jobs_room = 0, jobs_turn = 0;

/* Workers (`worker` in orbs/tasks): each keeps something of its own in a slot, and does what it is asked to with that. Their loops
 * run on all cores, beside those of the program. When there are more of them than threads some share one. A worker has the number
 * `n << WORKER_BITS | which thread`. */
#define WORKER_BITS 8
#define OWN_MOST (WORKERS_MOST + 2)
#define own_of(worker) ((int)((worker) & ((1 << WORKER_BITS) - 1)))
static int own_users[OWN_MOST];
static long long workers = 0;

static long long job_slot(int own) {
    long long at = 0;
    while (at < jobs_room && jobs[at].state != JOB_NONE) at++;
    if (at == jobs_room) {
        jobs_room = jobs_room ? jobs_room * 2 : 16;
        jobs = (job *)realloc(jobs, (size_t)jobs_room * sizeof *jobs);
        if (!jobs) heap_out_of_memory();
        memset(jobs + at, 0, (size_t)(jobs_room - at) * sizeof *jobs);
    }
    jobs[at].state = JOB_ASKED;
    jobs[at].own = own;
    jobs[at].quiet = 0;
    jobs[at].turn = jobs_turn++;
    return at;
}

/* The one that has waited longest, or -1. */
static long long job_next(int own) {
    long long found = -1;
    for (long long i = 0; i < jobs_room; i++)
        if (jobs[i].state == JOB_ASKED && jobs[i].own == own && (found < 0 || jobs[i].turn < jobs[found].turn)) found = i;
    return found;
}

static void job_came(long long at, letter answer) {
    if (jobs[at].quiet) {
        free(answer.words);
        memset(&jobs[at], 0, sizeof jobs[at]);
        return;
    }
    jobs[at].answer = answer;
    jobs[at].state = JOB_DONE;
}
static void job_do_here(long long at) {
    letter asked = jobs[at].asked;
    jobs[at].asked.words = NULL;
    letter answer = job_do(asked.words);
    free(asked.words);
    job_came(at, answer);
}

#if defined(__wasm__)
/* In a page a worker does it, with the same program and a memory of its own. */
#define aside_threads() 0
#else
#define ASIDE_MOST 4
static thread_lock aside_lock = THREAD_LOCK_NEW;
static thread_signal aside_asked = THREAD_SIGNAL_NEW, aside_done = THREAD_SIGNAL_NEW;
static int aside_helpers = -1, aside_closing = 0;
/* Those that remember, by `own`. */
static struct { int there, closing; thread_signal asked; } owns[OWN_MOST];

static void aside_main(int own) {
    static heap_part parts[ASIDE_MOST + OWN_MOST];
    static int taken = 0;
    orion_stack_guard();
    look_at_me();
    aside_here = 1;
    /* A worker has the other cores for its loops. The others do what can wait, on one. */
    par_inside = own < 2;
    if (own > 1) loop_asker = own - 1;
    lock_take(&aside_lock);
    heap_part *mine = &parts[own ? ASIDE_MOST + own - 1 : taken++];
    if (!mine->open[0]) {
        mine->lock = (thread_lock)THREAD_LOCK_NEW;
        for (int c = 0; c < HEAP_CLASSES; c++) mine->open[c] = &heap_shut;
    }
    heap_own = mine;
    for (;;) {
        long long at = job_next(own);
        if (at < 0) {
            if (aside_closing || owns[own].closing) break;
            signal_wait(own ? &owns[own].asked : &aside_asked, &aside_lock);
            continue;
        }
        jobs[at].state = JOB_BEGUN;
        letter asked = jobs[at].asked;
        lock_give(&aside_lock);
        letter answer = job_do(asked.words);
        free(asked.words);
        lock_take(&aside_lock);
        job_came(at, answer);
        signal_send(&aside_done);
    }
    sheets.turn++;
    sheets_tidy(sheets.turn, 0);
    slots_let_go();
    heap_tidy(&heap_waiting, 0x7fffffffffffffffLL);
    if (own) owns[own].there = owns[own].closing = 0;
    else aside_helpers--;
    signal_send(&aside_done);
    lock_give(&aside_lock);
}

#if defined(_WIN32)
static DWORD WINAPI aside_entry(LPVOID none) { (void)none; aside_main(0); return 0; }
static DWORD WINAPI aside_own_entry(LPVOID own) { aside_main((int)(intptr_t)own); return 0; }
#else
static void *aside_entry(void *none) { aside_main(0); return none; }
static void *aside_own_entry(void *own) { aside_main((int)(intptr_t)own); return NULL; }
#endif

/* How many helpers there are, after the first job. One core is left to the program. */
static int aside_threads(void) {
    if (aside_helpers < 0) {
        long long want = core_count() - 1;
        aside_helpers = 0;
        if (want < 1) want = 1;
        if (want > ASIDE_MOST) want = ASIDE_MOST;
        heap_parts = 1;
        while (aside_helpers < want && thread_start(aside_entry, NULL)) aside_helpers++;
    }
    return aside_helpers;
}
#endif

/* How many jobs can be done at the same time while the program goes on. 0 where it has to do
 * them itself. */
long long aside_most(void) {
#if defined(__wasm__)
    return host_aside_begin(-1, 0, 0, NULL, 0, NULL, 0);
#else
    return aside_here ? 0 : aside_threads();
#endif
}

long long aside_can_wait(void) {
#if defined(__wasm__)
    return 0;
#else
    return !aside_here && aside_threads() > 0;
#endif
}

/* The number of a job is its place among the jobs and its turn, so that a job whose answer has been taken is never mistaken
 * for one that got its place after it. */
#define JOB_BITS 20
static long long job_number(long long at) { return jobs[at].turn << JOB_BITS | at; }
static long long job_at(long long number) {
    long long at = number & ((1LL << JOB_BITS) - 1);
#if !defined(__wasm__)
    lock_take(&aside_lock);
#endif
    int is_there = number >= 0 && at < jobs_room && jobs[at].state != JOB_NONE && jobs[at].turn == number >> JOB_BITS;
#if !defined(__wasm__)
    lock_give(&aside_lock);
#endif
    if (!is_there)
        stop_with("aside: what came of this job has been taken already; keep the answer and let go of the job");
    return at;
}

/* The turn of the oldest job that somebody may still read the letter of. */
static long long jobs_oldest(void) {
    long long oldest = jobs_turn;
    for (long long i = 0; i < jobs_room; i++)
        if ((jobs[i].state == JOB_ASKED || jobs[i].state == JOB_BEGUN) && jobs[i].turn < oldest) oldest = jobs[i].turn;
    return oldest;
}

/* The letter of a job, on the program's side, and the numbers of the sheets in it. */
static letter job_letter(void *work, letter *sheets_in) {
    sheets.turn = jobs_turn;
    if (jobs_turn % SHEET_REST == 0 && sheets.count) {
#if !defined(__wasm__)
        lock_take(&aside_lock);
#endif
        long long before = jobs_oldest();
#if !defined(__wasm__)
        lock_give(&aside_lock);
#endif
        sheets_tidy(before < jobs_turn - SHEET_REST ? before : jobs_turn - SHEET_REST, 1);
    }
    return letter_write((long long)(uintptr_t)work, 1, sheets_in);
}

static long long job_begin(void *work, int own, int quiet) {
#if defined(__wasm__)
    letter had = {NULL, 0, 0}, asked = job_letter(work, &had);
    long long at = job_slot(own), number = job_number(at);
    jobs[at].asked = asked;
    jobs[at].quiet = quiet;
    if (host_aside_begin((int)at, (int)jobs[at].turn, own, asked.words, (int)asked.count, had.words, (int)had.count)) jobs[at].state = JOB_BEGUN;
    /* What a worker has is changed in the order that was asked for, also where the program is its own worker. */
    else if (own > 1) job_do_here(at);
    free(had.words);
#else
    if (aside_here) return -1;
    int helpers = aside_threads();
    letter had = {NULL, 0, 0}, asked = job_letter(work, &had);
    free(had.words);
    lock_take(&aside_lock);
    /* One that is on its way out is waited for, before it sees this job: the next has the same part of the heap. */
    while (owns[own].closing) signal_wait(&aside_done, &aside_lock);
    long long at = job_slot(own), number = job_number(at);
    jobs[at].asked = asked;
    jobs[at].quiet = quiet;
    if (own && helpers) {
        if (!owns[own].there) {
            owns[own].asked = (thread_signal)THREAD_SIGNAL_NEW;
            owns[own].there = thread_start(aside_own_entry, (void *)(intptr_t)own);
        }
        if (owns[own].there) signal_send(&owns[own].asked);
        else if (own == 1) jobs[at].own = 0;
        else stop_with("aside: there is no thread for one more worker");
    }
    if (helpers && !jobs[at].own) signal_send(&aside_asked);
    lock_give(&aside_lock);
    if (!helpers && own > 1) job_do_here(at);
#endif
    return number;
}

/* Begins the job `work`, and answers with its number. */
long long aside_begin(void *work) { return job_begin(work, 0, 0); }
long long aside_begin_own(void *work) { return job_begin(work, 1, 0); }
long long aside_worker_number(const void *worker) { return -*(const long long *)worker; }
/* The same by a worker, and what nobody waits for the answer of. */
long long aside_begin_by(const void *worker, void *work, long long quiet) {
    if (aside_here) stop_with("aside: only the program itself can ask a worker, and not work that is done aside");
    return job_begin(work, own_of(aside_worker_number(worker)), quiet != 0);
}

/* A value that stands for a new worker, whose number comes first in it. When nobody holds that any more, its thread ends when it
 * has done what it was asked to, and what it kept is let go of. So whoever asks holds it until it is asked. */
void *aside_worker(void) {
    int own = 2;
    if (aside_here) stop_with("aside: only the program itself can have workers, and not work that is done aside");
    for (int k = 3; k < OWN_MOST; k++) if (own_users[k] < own_users[own]) own = k;
    own_users[own]++;
    return orion_stand_for(-(++workers << WORKER_BITS | own), 0);
}
static void worker_gone(long long worker) {
    int own = own_of(worker), last = --own_users[own] == 0;
#if defined(__wasm__)
    if (last) host_aside_forget(-own);
#else
    lock_take(&aside_lock);
    if (last && owns[own].there) {
        owns[own].closing = 1;
        signal_send(&owns[own].asked);
    }
    lock_give(&aside_lock);
#endif
}

/* Is the job done? Without helpers it is done here, when somebody asks. */
long long aside_is_done(long long number) {
    long long at = job_at(number);
#if !defined(__wasm__)
    if (aside_threads()) {
        lock_take(&aside_lock);
        int state = jobs[at].state;
        lock_give(&aside_lock);
        return state == JOB_DONE;
    }
#endif
    if (jobs[at].state == JOB_ASKED) job_do_here(at);
    return jobs[at].state == JOB_DONE;
}

/* After this the job is done. Answers with a number, as all that Orion calls does. */
long long aside_finish(long long number) {
    long long at = job_at(number);
#if !defined(__wasm__)
    if (aside_threads()) {
        lock_take(&aside_lock);
        while (jobs[at].state != JOB_DONE) signal_wait(&aside_done, &aside_lock);
        lock_give(&aside_lock);
        return at;
    }
#endif
    if (jobs[at].state != JOB_DONE) {
        if (jobs[at].own > 1) stop_with("aside: a page cannot wait for a worker; ask with `brought` in a later picture");
        job_do_here(at);
    }
    return at;
}

/* The same as `aside_take`, and the answer is there to be taken all the same. */
long long aside_look(long long number) {
    long long at = job_at(number);
#if !defined(__wasm__)
    lock_take(&aside_lock);
#endif
    letter answer = jobs[at].answer;
#if !defined(__wasm__)
    lock_give(&aside_lock);
#endif
    job_take(&answer);
    return at;
}

/* Puts the answer of a job that is done in the slot. */
long long aside_take(long long number) {
    long long at = job_at(number);
#if !defined(__wasm__)
    lock_take(&aside_lock);
#endif
    letter answer = jobs[at].answer;
    memset(&jobs[at], 0, sizeof jobs[at]);
#if !defined(__wasm__)
    lock_give(&aside_lock);
#endif
    job_take(&answer);
    free(answer.words);
    return at;
}

#if defined(__wasm__)
/* What the page calls: room for the words of a letter, a job done in a worker, which
 * answers with where its letter lies (its length comes first), and an answer that came. */
long long *aside_room(int count) { return (long long *)malloc((size_t)count * 8); }
/* A sheet for a worker that has not got it: length and shape, or -1 if it comes as a letter,
 * how many words and where, and how many sheets there are in it and where their numbers are. */
const long long *aside_sheet(int number) {
    static long long told[6];
    for (long long i = sheets.count - 1; i >= 0; i--) {
        const sheet *one = &sheets.all[i];
        const long long *list = (const long long *)(uintptr_t)one->value;
        if (one->number != number) continue;
        told[0] = one->asked ? -1 : list[1];
        told[1] = one->asked ? 0 : list_shape(list);
        told[2] = one->asked ? one->asked->count : (list[1] * shape_bytes(told[1]) + 7) / 8;
        told[3] = (long long)(uintptr_t)(one->asked ? one->asked->words : list + 2);
        told[4] = one->kids.count;
        told[5] = (long long)(uintptr_t)one->kids.words;
        return told;
    }
    return NULL;
}
/* In a worker: a sheet comes, before the letter that has it, and goes when it is not used. */
void aside_sheet_came(int number, long long *words, int length, int shape) {
    long long value;
    aside_here = 1;
    if (length < 0) value = letter_read(words, NULL);
    else {
        value = (long long)(uintptr_t)orion_list_make_shaped(length, shape);
        memcpy((long long *)(uintptr_t)value + 2, words, (size_t)(length * shape_bytes(shape)));
    }
    free(words);
    sheet_put(number, number, value);
}
void aside_forget(int number) {
    long long at = map_get(&sheets.by, number);
    if (at < 0) return;
    for (long long i = 0; i < sheets.count; i++) sheets.all[i].used = i != at;
    sheets_tidy(1, 0);
}
long long *aside_work(long long *asked) {
    aside_here = 1;
    letter answer = job_do(asked);
    free(asked);
    letter_room(&answer, 1);
    for (long long i = answer.count; i > 0; i--) answer.words[i] = answer.words[i - 1];
    answer.words[0] = answer.count;
    return answer.words;
}
void aside_free(void *words) { free(words); }
/* In a worker: the number of the next crate that goes with the letter, how many bytes and where, or NULL. The one before is let go of. */
const long long *aside_crate_next(void) {
    static long long told[3];
    static crate *sent = NULL;
    free(sent);
    sent = crates;
    if (!sent) return NULL;
    crates = sent->next;
    told[0] = sent->number;
    told[1] = sent->bytes;
    told[2] = (long long)(uintptr_t)(sent + 1);
    return told;
}
/* The worker did not manage it: it is done here, when somebody asks. */
void aside_lost(int at, int turn) {
    if (at >= jobs_room || jobs[at].state != JOB_BEGUN || jobs[at].turn != turn) return;
    jobs[at].state = JOB_ASKED;
    if (jobs[at].own > 1) job_do_here(at);
}
int aside_came(int at, int turn, long long *words, int count) {
    /* It may have been done here meanwhile. */
    if (at >= jobs_room || jobs[at].state != JOB_BEGUN || jobs[at].turn != turn) {
        free(words);
        return 0;
    }
    free(jobs[at].asked.words);
    job_came(at, (letter){words, count, count});
    return 1;
}
#else
/* The program is over: what the helpers hold is let go of, and jobs nobody asked about too. */
static void aside_end(void) {
    if (aside_helpers > 0) {
        lock_take(&aside_lock);
        aside_closing = 1;
        for (;;) {
            int there = aside_helpers;
            for (int own = 1; own < OWN_MOST; own++) {
                there += owns[own].there;
                if (owns[own].there) signal_send(&owns[own].asked);
            }
            if (!there) break;
            signal_send(&aside_asked);
            signal_wait(&aside_done, &aside_lock);
        }
        lock_give(&aside_lock);
    }
}
#endif
