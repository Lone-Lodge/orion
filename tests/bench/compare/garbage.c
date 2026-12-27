#include <stdio.h>
#include <stdlib.h>
#include <string.h>
int main(void) {
    long long total = 0;
    for (long long i = 0; i < 10000000; i++) {
        long long *xs = malloc(4 * sizeof *xs);
        for (int k = 0; k < 4; k++) xs[k] = i + k;
        char *name = malloc(32);
        snprintf(name, 32, "item %lld", i);
        total += xs[i % 4] + (long long)strlen(name);
        free(name); free(xs);
    }
    printf("%lld\n", total);
}
