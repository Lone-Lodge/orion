/* dials.c - values in the code that can be turned while the program runs (orbs/live_link). Included by
 * orion_rt.c. A dial is there from the first time its line is run, with what the code said. Whoever
 * turns it, the palette, a terminal or the page round the program, finds it by its layer and name.
 */
enum { DIAL_WANTED = -1, DIAL_NUMBER, DIAL_SWITCH, DIAL_CHOICE, DIAL_PRESS };
typedef struct { char layer[32], *name, *choices; int kind; double now, first, least, most; } a_dial;
#define DIALS 512
static a_dial dials[DIALS];
static int volatile dial_count;

/* -1 for one that nobody has met. */
static int dial_named(const char *layer, const char *name) {
    for (int i = 0; i < dial_count; i++)
        if (strcmp(dials[i].name, name) == 0 && (!*layer || strcmp(dials[i].layer, layer) == 0)) return i;
    return -1;
}
/* The line that asks is mostly one that has asked before. */
#define DIAL_CELLS 256
static ORION_TLS struct { const char *place, *name; int at; } dial_cells[DIAL_CELLS];
long long dl_at(const char *place, const char *name) {
    size_t cell = (((size_t)place >> 3) ^ ((size_t)name >> 4)) % DIAL_CELLS;
    if (dial_cells[cell].place == place && dial_cells[cell].name == name && strcmp(dials[dial_cells[cell].at].name, name) == 0) return dial_cells[cell].at;
    char layer[32];
    layer_of(place, layer, sizeof layer);
    int at = dial_named(layer, name);
    if (at < 0 || dials[at].kind == DIAL_WANTED) return -1;
    dial_cells[cell].place = place;
    dial_cells[cell].name = name;
    dial_cells[cell].at = at;
    return at;
}
static int dial_made(const char *layer, const char *name) {
    int at = dial_named(layer, name);
    if (at >= 0) return at;
    if (dial_count == DIALS) return -1;
    at = dial_count;
    snprintf(dials[at].layer, sizeof dials[at].layer, "%s", layer);
    dials[at].name = copy_of(name);
    dials[at].choices = copy_of("");
    dials[at].kind = DIAL_WANTED;
#ifdef __wasm__
    dial_count = at + 1;
#else
    __atomic_store_n(&dial_count, at + 1, __ATOMIC_RELEASE);
#endif
    return at;
}
static double dial_within(const a_dial *d, double v) { return v < d->least ? d->least : v > d->most ? d->most : v; }
long long dl_new(const char *place, const char *name, long long kind, double first, double least, double most, const char *choices) {
    char layer[32];
    layer_of(place, layer, sizeof layer);
    lock_take(&record_lock);
    int at = dial_made(layer, name);
    if (at >= 0 && dials[at].kind == DIAL_WANTED) {
        a_dial *d = &dials[at];
        double wanted = d->now;
        int is_wanted = d->first != 0;
        free(d->choices);
        *d = (a_dial){.name = d->name, .choices = copy_of(choices), .first = first, .least = least, .most = most, .now = first};
        memcpy(d->layer, layer, sizeof layer);
        if (is_wanted && kind != DIAL_PRESS) d->now = dial_within(d, wanted);
        d->kind = (int)kind;
    }
    lock_give(&record_lock);
    return at;
}
double dl_now(long long at) { return dials[at].now; }
/* A press is told once. */
long long dl_pressed(long long at) {
    int was = dials[at].now != 0;
    if (was) dials[at].now = 0;
    return was;
}
/* 1 when there is such a dial. One that is not there yet is remembered until its line is run. */
long long dl_turn(const char *layer, const char *name, double to) {
    lock_take(&record_lock);
    int at = dial_named(layer, name), is_there = at >= 0 && dials[at].kind != DIAL_WANTED;
    if (is_there) dials[at].now = dial_within(&dials[at], to);
    else if (*layer && (at = dial_made(layer, name)) >= 0) dials[at].now = to, dials[at].first = 1;
    lock_give(&record_lock);
    return is_there;
}
/* The place among those `dials_as_text` tells of, plus one, of the dial that is to be compared. */
static int volatile dial_to_compare;
long long dl_compare(const char *layer, const char *name) {
    int at = dial_named(layer, name), place = 1;
    if (at < 0 || dials[at].kind == DIAL_WANTED || dials[at].kind == DIAL_PRESS) return 0;
    for (int i = 0; i < at; i++) place += dials[i].kind != DIAL_WANTED;
    dial_to_compare = place;
    return 1;
}
long long dl_to_compare(void) {
    int place = dial_to_compare;
    dial_to_compare = 0;
    return place - 1;
}
/* The table of the comparison that was made last, for the page round the program. */
static char *dial_table;
long long dl_compared(const char *table) {
    free(dial_table);
    dial_table = copy_of(table);
    return 0;
}
const char *dl_last_table(void) { return text_answer(dial_table ? dial_table : ""); }
/* A line for each: kind, now, first, least, most, layer, name and choices, with a tab between. */
static const char *dials_as_text(void) {
    static pile p;
    char numbers[160];
    p.count = 0;
    pile_say(&p, "");
    for (int i = 0; i < dial_count; i++) {
        const a_dial *d = &dials[i];
        if (d->kind == DIAL_WANTED) continue;
        snprintf(numbers, sizeof numbers, "%d\t%.9g\t%.9g\t%.9g\t%.9g\t", d->kind, d->now, d->first, d->least, d->most);
        pile_say(&p, numbers);
        pile_say(&p, d->layer);
        pile_say(&p, "\t");
        pile_say(&p, d->name);
        pile_say(&p, "\t");
        pile_say(&p, d->choices);
        pile_say(&p, "\n");
    }
    return p.all;
}
const char *dl_text(void) { return text_answer(dials_as_text()); }
#ifdef __wasm__
/* The page writes a layer and a name here, a tab between, and then turns it. */
static char page_dial[256];
char *orion_page_dial(void) { return page_dial; }
const char *orion_page_dials(void) { return dials_as_text(); }
static const char *page_dial_name(void) {
    char *name = page_dial;
    while (*name && *name != '\t') name++;
    if (*name) *name++ = 0;
    return name;
}
int orion_page_turn(double to) {
    const char *name = page_dial_name();
    return (int)dl_turn(page_dial, name, to);
}
const char *orion_page_compared(void) { return dial_table ? dial_table : ""; }
int orion_page_compare(void) {
    const char *name = page_dial_name();
    return (int)dl_compare(page_dial, name);
}
#endif
