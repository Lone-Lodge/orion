/* page_compiler.c - the compiler as a page has it: its files are in memory, and the orbs there
 * are stand in `names`. tools/learn.sh links it with the compiler's own code. */
#include <stddef.h>

char *orion_text_alloc(long long n);
void *page_store(const char *name, size_t len);
void *page_stored(const char *name, size_t *len);
int program_main(int argc, char **argv) __asm__("main");

static char names[1 << 14];
__attribute__((export_name("names"))) char *page_names(void) { return names; }
__attribute__((export_name("names_room"))) size_t page_names_room(void) { return sizeof names; }
/* The files in `ui/`, a line each: they are in a program by lying beside it. */
static char shown[1 << 12];
/* Room for a file called what stands in `names`. */
__attribute__((export_name("room"))) void *page_room(size_t len) {
    if (names[0] == 'u' && names[1] == 'i' && names[2] == '/') {
        size_t n = 0, i = 3;
        while (shown[n]) n++;
        while (names[i] && n < sizeof shown - 2) shown[n++] = names[i++];
        shown[n] = '\n';
        shown[n + 1] = 0;
    }
    return page_store(names, len);
}

/* The file called what stands in `names`, and how long it is. */
static size_t long_as;
__attribute__((export_name("room_of"))) void *page_room_of(void) { return page_stored(names, &long_as); }
__attribute__((export_name("room_size"))) size_t page_room_size(void) { return long_as; }

/* It waits only for a program that is being worked on, which a page has not. */
void __orion_sleep_ms(long long ms) { (void)ms; }
/* Nor does a page count which lines a test came to. */
long long covers_drawn(const char *place) { (void)place; return 0; }
static const char *said_again(const char *said) {
    size_t n = 0;
    while (said[n]) n++;
    char *out = orion_text_alloc((long long)n);
    for (size_t i = 0; i <= n; i++) out[i] = said[i];
    return out;
}
/* Is it the folder of an orb, `orbs/water`? All its files are one here, `lib.or`. */
static int is_an_orb(const char *dir) {
    const char *orbs = "orbs/";
    for (int i = 0; orbs[i]; i++) if (dir[i] != orbs[i]) return 0;
    for (const char *at = names; *at;) {
        const char *want = dir + 5;
        while (*want && *want == *at) want++, at++;
        if (!*want && want != dir + 5 && (!*at || *at == '\n')) return 1;
        while (*at && *at++ != '\n');
    }
    return 0;
}
/* And there are no scenes beside a page, but what is on the screen can be. */
const char *orion_dir_list(const char *dir) {
    if (is_an_orb(dir)) return said_again("lib.or");
    const char *ui = "./ui";
    for (int i = 0; i < 5; i++) if (dir[i] != ui[i]) return said_again("");
    return said_again(shown);
}

const char *orion_dir_subdirs(const char *dir) {
    const char *orbs = "orbs/", *said = names;
    for (int i = 0; orbs[i]; i++) if (dir[i] != orbs[i]) said = "";
    if (*said && dir[5]) said = "";
    return said_again(said);
}

__attribute__((export_name("compile"))) int page_compile(void) {
    static char *argv[] = {"orion", "page.or", "page.ll", "--web", "--quiet", "--lib=orbs", "orbs", NULL};
    return program_main(7, argv);
}
