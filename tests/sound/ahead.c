/* A game that now and then takes a long turn: nothing clicks when the sound runs out, and what it is kept ahead for the
 * sake of those turns goes down again when they are over. The clock is made up, so it takes no time. Linux only. */
#include <dlfcn.h>
#define dlopen(name, how) NULL /* without the machine's own speakers */
#include "../../runtime/speakers.c"
#include <math.h>
#include <unistd.h>

static i64 clock_ms = 1;
i64 __orion_monotonic_ms(void) { return clock_ms; }
const char *orion_text_from_c(const char *t) { return t; }

static void give(i64 n) {
    static i64 list[2 + RING];
    static double turn;
    if (n > RING) n = RING;
    list[1] = n * 2;
    for (i64 i = 0; i < n; i++, turn += 6.2831853 * 100 / RATE) ((float *)(list + 2))[i * 2] = ((float *)(list + 2))[i * 2 + 1] = (float)(0.5 * sin(turn));
    spk_give(list);
}

int main(void) {
    spk_wanted();
    while (!__atomic_load_n(&silent, __ATOMIC_ACQUIRE)) usleep(1000);
    playing = 1;
    float out[480 * 2], was = 0, step = 0;
    i64 next_turn = 1, next_take = 1;
    unsigned most = 0;
    for (int long_turns = 0; clock_ms < 130000; clock_ms++) {
        if (clock_ms >= next_turn) {
            i64 n = spk_wanted();
            if (n > 0) give(n);
            next_turn = clock_ms + 16;
            if (clock_ms / 3000 > long_turns && long_turns < 14) long_turns++, next_turn = clock_ms + 100;
        }
        if (clock_ms >= next_take) {
            next_take += 10;
            take(out, 480);
            for (int i = 0; i < 480; i++) step = fmaxf(step, fabsf(out[i * 2] - was)), was = out[i * 2];
        }
        if (lead > most) most = lead;
    }
    printf("kept %u ms ahead at the most and %u at the end, greatest step %.3f\n", most / 48, lead / 48, step);
    return !(most > 3000 && lead < 2400 && step < 0.03);
}
