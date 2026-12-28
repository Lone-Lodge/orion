/* page_base.c - the runtime of a page before there is a program to go with it.
 *
 * tools/learn.sh links it with orion_wasm.c into base.wasm, everything exported. A program that
 * is written in the page is put beside it by ll_to_wasm.js. What the runtime wants of a program
 * it gets here, through places that the page fills in.
 */
typedef long long i64;

/* The program's own tables, by the names that the runtime has for them. */
void *orion_slots;
void *orion_shape_rows[4096];

/* Two functions that every program carries, by their numbers in the table. */
i64 (*page_map_get)(void *map, void *key);
i64 (*page_map_has)(void *map, void *key);
i64 orion_map_get(void *map, void *key) { return page_map_get(map, key); }
i64 orion_map_has(void *map, void *key) { return page_map_has(map, key); }

int (*page_main)(int argc, char **argv);
int page_program(int argc, char **argv) { return page_main(argc, argv); }

/* Whether a product is too large for 64 bits. */
int page_mul_over(i64 a, i64 b) { i64 to; return __builtin_mul_overflow(a, b, &to); }

/* Where a program's own texts and tables lie: below the heap, so that nobody takes one of them
 * for a value that is to be given back. */
static _Alignas(16) unsigned char room[4 << 20];
unsigned char *page_room(unsigned long n) { return n <= sizeof room ? room : 0; }
