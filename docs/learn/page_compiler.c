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
/* Room for a file called what stands in `names`. */
__attribute__((export_name("room"))) void *page_room(size_t len) { return page_store(names, len); }

/* The file called what stands in `names`, and how long it is. */
static size_t long_as;
__attribute__((export_name("room_of"))) void *page_room_of(void) { return page_stored(names, &long_as); }
__attribute__((export_name("room_size"))) size_t page_room_size(void) { return long_as; }

/* It waits only for a program that is being worked on, which a page has not. */
void __orion_sleep_ms(long long ms) { (void)ms; }
/* Nor does a page count which lines a test came to. */
long long covers_drawn(const char *place) { (void)place; return 0; }
/* And there are no scenes beside a page. */
const char *orion_dir_list(const char *dir) { (void)dir; return orion_text_alloc(0); }

const char *orion_dir_subdirs(const char *dir) {
    const char *orbs = "orbs/", *said = names;
    for (int i = 0; orbs[i]; i++) if (dir[i] != orbs[i]) said = "";
    if (*said && dir[5]) said = "";
    size_t n = 0;
    while (said[n]) n++;
    char *out = orion_text_alloc((long long)n);
    for (size_t i = 0; i <= n; i++) out[i] = said[i];
    return out;
}

__attribute__((export_name("compile"))) int page_compile(void) {
    static char *argv[] = {"orion", "page.or", "page.ll", "--web", "--quiet", "--lib=orbs", "orbs", NULL};
    return program_main(7, argv);
}
