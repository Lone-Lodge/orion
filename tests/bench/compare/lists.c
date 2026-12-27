#include <stdio.h>
#include <stdlib.h>
#include <stdbool.h>
int main(void) {
    long n = 20000000, count = 0, len = 0, cap = 0;
    bool *open = NULL;
    for (long i = 0; i <= n; i++) {
        if (len == cap) open = realloc(open, cap = cap ? cap * 2 : 16);
        open[len++] = true;
    }
    for (long i = 2; i <= n; i++)
        if (open[i]) {
            count++;
            for (long j = i * i; j <= n; j += i) open[j] = false;
        }
    printf("%ld\n", count);
}
