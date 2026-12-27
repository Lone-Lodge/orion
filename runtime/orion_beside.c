/* The large texts of a page that lie in files beside it (`orbit package game.or web --beside`): brought
 * the first time each is used, if the page has not fetched it already. tools/orbit.or lays them there. */
#define FROM_PAGE(name) __attribute__((import_module("env"), import_name(#name)))
FROM_PAGE(host_beside_now) int host_beside_now(const char *path, int long_path, char *to, int size);
FROM_PAGE(host_beside) void host_beside(const char *path, int long_path, char *to, int size);

/* `text` has room for its hash, its size and its bytes, as every text that is written in a program. */
void orion_beside(char *text, long long hash, long long size, const char *path) {
    long long *head = (long long *)text;
    if (head[1]) return;
    int long_path = 0;
    while (path[long_path]) long_path++;
    if (!host_beside_now(path, long_path, text + 16, (int)size)) host_beside(path, long_path, text + 16, (int)size);
    head[0] = hash;
    head[1] = size;
}

/* All their paths, a line for each: what the page fetches when its first picture is there. */
extern const char orion_beside_all[];
__attribute__((export_name("orion_beside_paths"))) const char *orion_beside_paths(void) { return orion_beside_all; }
