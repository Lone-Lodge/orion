/* film_sound.h - the sound of a film, as AAC-LC (ISO 14496-3): what every telephone and page hears in an .mp4. Part of film.c.
 *
 * Two ears, 48000 samples a second, always long blocks and the one code book that holds every size, so it is a small packer
 * and not a thrifty one: some 300 kilobits a second. The two code tables and the edges of the bands are those of the standard.
 */
#define AAC_FRAME 1024
static const unsigned char aac_pair_bits[289] = {
    4, 5, 6, 7, 8, 8, 9, 10, 10, 10, 11, 11, 12, 11, 12, 12, 10,
    5, 4, 5, 6, 7, 7, 8, 8, 9, 9, 9, 10, 10, 10, 10, 11, 8,
    6, 5, 5, 6, 7, 7, 8, 8, 8, 9, 9, 9, 10, 10, 10, 10, 8,
    7, 6, 6, 6, 7, 7, 8, 8, 8, 9, 9, 9, 10, 10, 10, 10, 8,
    8, 7, 7, 7, 7, 8, 8, 8, 8, 9, 9, 9, 10, 10, 10, 10, 8,
    8, 7, 7, 7, 7, 8, 8, 8, 9, 9, 9, 9, 10, 10, 10, 10, 8,
    9, 8, 8, 8, 8, 8, 8, 8, 9, 9, 9, 10, 10, 10, 10, 10, 8,
    9, 8, 8, 8, 8, 8, 8, 9, 9, 9, 10, 10, 10, 10, 10, 10, 8,
    10, 9, 8, 8, 9, 9, 9, 9, 9, 10, 10, 10, 10, 10, 10, 11, 8,
    10, 9, 9, 9, 9, 9, 9, 9, 10, 10, 10, 10, 10, 10, 11, 11, 8,
    11, 9, 9, 9, 9, 9, 9, 10, 10, 10, 10, 10, 11, 10, 11, 11, 8,
    11, 10, 9, 9, 10, 9, 10, 10, 10, 10, 10, 11, 11, 11, 11, 11, 8,
    11, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 11, 11, 11, 11, 11, 9,
    11, 10, 9, 9, 10, 10, 10, 10, 10, 10, 11, 11, 11, 11, 11, 11, 9,
    11, 10, 10, 10, 10, 10, 10, 10, 10, 10, 11, 11, 11, 11, 11, 11, 9,
    12, 10, 10, 10, 10, 10, 10, 10, 11, 11, 11, 11, 11, 11, 12, 12, 9,
    9, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 9, 5,
};
static const unsigned short aac_pair_code[289] = {
    0x0, 0x6, 0x19, 0x3d, 0x9c, 0xc6, 0x1a7, 0x390, 0x3c2, 0x3df, 0x7e6, 0x7f3, 0xffb, 0x7ec, 0xffa, 0xffe, 0x38e,
    0x5, 0x1, 0x8, 0x14, 0x37, 0x42, 0x92, 0xaf, 0x191, 0x1a5, 0x1b5, 0x39e, 0x3c0, 0x3a2, 0x3cd, 0x7d6, 0xae,
    0x17, 0x7, 0x9, 0x18, 0x39, 0x40, 0x8e, 0xa3, 0xb8, 0x199, 0x1ac, 0x1c1, 0x3b1, 0x396, 0x3be, 0x3ca, 0x9d,
    0x3c, 0x15, 0x16, 0x1a, 0x3b, 0x44, 0x91, 0xa5, 0xbe, 0x196, 0x1ae, 0x1b9, 0x3a1, 0x391, 0x3a5, 0x3d5, 0x94,
    0x9a, 0x36, 0x38, 0x3a, 0x41, 0x8c, 0x9b, 0xb0, 0xc3, 0x19e, 0x1ab, 0x1bc, 0x39f, 0x38f, 0x3a9, 0x3cf, 0x93,
    0xbf, 0x3e, 0x3f, 0x43, 0x45, 0x9e, 0xa7, 0xb9, 0x194, 0x1a2, 0x1ba, 0x1c3, 0x3a6, 0x3a7, 0x3bb, 0x3d4, 0x9f,
    0x1a0, 0x8f, 0x8d, 0x90, 0x98, 0xa6, 0xb6, 0xc4, 0x19f, 0x1af, 0x1bf, 0x399, 0x3bf, 0x3b4, 0x3c9, 0x3e7, 0xa8,
    0x1b6, 0xab, 0xa4, 0xaa, 0xb2, 0xc2, 0xc5, 0x198, 0x1a4, 0x1b8, 0x38c, 0x3a4, 0x3c4, 0x3c6, 0x3dd, 0x3e8, 0xad,
    0x3af, 0x192, 0xbd, 0xbc, 0x18e, 0x197, 0x19a, 0x1a3, 0x1b1, 0x38d, 0x398, 0x3b7, 0x3d3, 0x3d1, 0x3db, 0x7dd, 0xb4,
    0x3de, 0x1a9, 0x19b, 0x19c, 0x1a1, 0x1aa, 0x1ad, 0x1b3, 0x38b, 0x3b2, 0x3b8, 0x3ce, 0x3e1, 0x3e0, 0x7d2, 0x7e5, 0xb7,
    0x7e3, 0x1bb, 0x1a8, 0x1a6, 0x1b0, 0x1b2, 0x1b7, 0x39b, 0x39a, 0x3ba, 0x3b5, 0x3d6, 0x7d7, 0x3e4, 0x7d8, 0x7ea, 0xba,
    0x7e8, 0x3a0, 0x1bd, 0x1b4, 0x38a, 0x1c4, 0x392, 0x3aa, 0x3b0, 0x3bc, 0x3d7, 0x7d4, 0x7dc, 0x7db, 0x7d5, 0x7f0, 0xc1,
    0x7fb, 0x3c8, 0x3a3, 0x395, 0x39d, 0x3ac, 0x3ae, 0x3c5, 0x3d8, 0x3e2, 0x3e6, 0x7e4, 0x7e7, 0x7e0, 0x7e9, 0x7f7, 0x190,
    0x7f2, 0x393, 0x1be, 0x1c0, 0x394, 0x397, 0x3ad, 0x3c3, 0x3c1, 0x3d2, 0x7da, 0x7d9, 0x7df, 0x7eb, 0x7f4, 0x7fa, 0x195,
    0x7f8, 0x3bd, 0x39c, 0x3ab, 0x3a8, 0x3b3, 0x3b9, 0x3d0, 0x3e3, 0x3e5, 0x7e2, 0x7de, 0x7ed, 0x7f1, 0x7f9, 0x7fc, 0x193,
    0xffd, 0x3dc, 0x3b6, 0x3c7, 0x3cc, 0x3cb, 0x3d9, 0x3da, 0x7d3, 0x7e1, 0x7ee, 0x7ef, 0x7f5, 0x7f6, 0xffc, 0xfff, 0x19d,
    0x1c2, 0xb5, 0xa1, 0x96, 0x97, 0x95, 0x99, 0xa0, 0xa2, 0xac, 0xa9, 0xb1, 0xb3, 0xbb, 0xc0, 0x18f, 0x4,
};
static const unsigned char aac_step_bits[121] = {
    18, 18, 18, 18, 19, 19, 19, 19, 19, 19, 19, 19, 19, 19, 19, 19, 19, 19, 19, 18, 19, 18, 17, 17,
    16, 17, 16, 16, 16, 16, 15, 15, 14, 14, 14, 14, 14, 14, 13, 13, 12, 12, 12, 11, 12, 11, 10, 10,
    10, 9, 9, 8, 8, 8, 7, 6, 6, 5, 4, 3, 1, 4, 4, 5, 6, 6, 7, 7, 8, 8, 9, 9,
    10, 10, 10, 11, 11, 11, 11, 12, 12, 13, 13, 13, 14, 14, 16, 15, 16, 15, 18, 19, 19, 19, 19, 19,
    19, 19, 19, 19, 19, 19, 19, 19, 19, 19, 19, 19, 19, 19, 19, 19, 19, 19, 19, 19, 19, 19, 19, 19,
    19,
};
static const unsigned aac_step_code[121] = {
    0x3ffe8, 0x3ffe6, 0x3ffe7, 0x3ffe5, 0x7fff5, 0x7fff1, 0x7ffed, 0x7fff6, 0x7ffee, 0x7ffef, 0x7fff0, 0x7fffc,
    0x7fffd, 0x7ffff, 0x7fffe, 0x7fff7, 0x7fff8, 0x7fffb, 0x7fff9, 0x3ffe4, 0x7fffa, 0x3ffe3, 0x1ffef, 0x1fff0,
    0xfff5, 0x1ffee, 0xfff2, 0xfff3, 0xfff4, 0xfff1, 0x7ff6, 0x7ff7, 0x3ff9, 0x3ff5, 0x3ff7, 0x3ff3,
    0x3ff6, 0x3ff2, 0x1ff7, 0x1ff5, 0xff9, 0xff7, 0xff6, 0x7f9, 0xff4, 0x7f8, 0x3f9, 0x3f7,
    0x3f5, 0x1f8, 0x1f7, 0xfa, 0xf8, 0xf6, 0x79, 0x3a, 0x38, 0x1a, 0xb, 0x4,
    0x0, 0xa, 0xc, 0x1b, 0x39, 0x3b, 0x78, 0x7a, 0xf7, 0xf9, 0x1f6, 0x1f9,
    0x3f4, 0x3f6, 0x3f8, 0x7f5, 0x7f4, 0x7f6, 0x7f7, 0xff5, 0xff8, 0x1ff4, 0x1ff6, 0x1ff8,
    0x3ff8, 0x3ff4, 0xfff0, 0x7ff4, 0xfff6, 0x7ff5, 0x3ffe2, 0x7ffd9, 0x7ffda, 0x7ffdb, 0x7ffdc, 0x7ffdd,
    0x7ffde, 0x7ffd8, 0x7ffd2, 0x7ffd3, 0x7ffd4, 0x7ffd5, 0x7ffd6, 0x7fff2, 0x7ffdf, 0x7ffe7, 0x7ffe8, 0x7ffe9,
    0x7ffea, 0x7ffeb, 0x7ffe6, 0x7ffe0, 0x7ffe1, 0x7ffe2, 0x7ffe3, 0x7ffe4, 0x7ffe5, 0x7ffd7, 0x7ffec, 0x7fff4,
    0x7fff3,
};
static const short aac_edges[50] = {0, 4, 8, 12, 16, 20, 24, 28, 32, 36, 40, 48, 56, 64, 72, 80, 88, 96, 108, 120, 132, 144, 160, 176, 196, 216, 240, 264, 292,
    320, 352, 384, 416, 448, 480, 512, 544, 576, 608, 640, 672, 704, 736, 768, 800, 832, 864, 896, 928, 1024};
#define AAC_BANDS 46 /* up to 20 kHz */

typedef struct { u8 at[2048]; int n; } aac_bits;
static void aac_put(aac_bits *b, unsigned v, int n) {
    while (n-- > 0) {
        if (v >> n & 1) b->at[b->n >> 3] |= (u8)(128 >> (b->n & 7));
        b->n++;
    }
}

/* The turn from 2048 samples to 1024 pitches, by a transform of whole waves. */
static void aac_turn(const float *in, float *out) {
    static float window[2048], c[2048], s[2048], pre_c[2048], pre_s[2048], post_c[1024], post_s[1024];
    static int made;
    const double pi = 3.14159265358979323846;
    if (!made) {
        for (int i = 0; i < 2048; i++) {
            window[i] = (float)sin(pi / 2048 * (i + 0.5));
            c[i] = (float)cos(2 * pi * i / 2048), s[i] = (float)-sin(2 * pi * i / 2048);
            pre_c[i] = (float)cos(pi * i / 2048), pre_s[i] = (float)-sin(pi * i / 2048);
        }
        for (int k = 0; k < 1024; k++) {
            double a = 2 * pi / 2048 * 512.5 * (k + 0.5);
            post_c[k] = (float)(2 * cos(a)), post_s[k] = (float)(-2 * sin(a));
        }
        made = 1;
    }
    static float re[2048], im[2048];
    for (int i = 0; i < 2048; i++) {
        int j = 0;
        for (int b = 0; b < 11; b++) j |= (i >> b & 1) << (10 - b);
        float x = in[i] * window[i];
        re[j] = x * pre_c[i], im[j] = x * pre_s[i];
    }
    for (int half = 1; half < 2048; half *= 2) for (int from = 0; from < 2048; from += half * 2) for (int i = 0; i < half; i++) {
        int a = from + i, b = a + half, w = i * (1024 / half);
        float x = re[b] * c[w] - im[b] * s[w], y = re[b] * s[w] + im[b] * c[w];
        re[b] = re[a] - x, im[b] = im[a] - y, re[a] += x, im[a] += y;
    }
    for (int k = 0; k < 1024; k++) out[k] = re[k] * post_c[k] - im[k] * post_s[k];
}

/* One ear. `coarse` is how many steps coarser all of it is than one would like, for a stretch that else takes more than there is room for. */
static void aac_ear(aac_bits *b, const float *pitch, int coarse) {
    static int q[1024];
    int step[AAC_BANDS], is_heard[AAC_BANDS], first = -1;
    for (int k = 0; k < AAC_BANDS; k++) {
        int from = aac_edges[k], upto = aac_edges[k + 1], most = 0;
        double strong = 0, peak = 0;
        for (int i = from; i < upto; i++) {
            double v = pitch[i] < 0 ? -pitch[i] : pitch[i];
            strong += v * v;
            if (v > peak) peak = v;
        }
        strong = sqrt(strong / (upto - from));
        /* How many steps the usual strength of it is: the ear is keenest low down. Nothing is finer than sixteen bits are. */
        double steps = from < 88 ? 9 : from < 264 ? 5 : from < 600 ? 3 : 1.6, width = strong / pow(steps, 4.0 / 3);
        if (width < 12) width = 12;
        int sf = (int)floor(4 * log2(width)) + 100 + coarse;
        double least = 4 * log2(pow(peak + 1, 1) / pow(8000, 4.0 / 3)) + 101;
        if (sf < least) sf = (int)least;
        step[k] = sf < 0 ? 0 : sf > 255 ? 255 : sf;
        double by = pow(2, -0.25 * (step[k] - 100));
        for (int i = from; i < upto; i++) {
            double v = pitch[i] < 0 ? -pitch[i] : pitch[i];
            int n = (int)(pow(v * by, 0.75) + 0.4054);
            if (n > most) most = n;
            q[i] = pitch[i] < 0 ? -n : n;
        }
        is_heard[k] = most > 0;
        if (most > 0 && first < 0) first = k;
    }
    /* From one band to the next it may not change more than sixty. */
    aac_put(b, first < 0 ? 100 : (unsigned)step[first], 8);
    aac_put(b, 0, 1 + 2 + 1), aac_put(b, AAC_BANDS, 6), aac_put(b, 0, 1);
    for (int k = 0; k < AAC_BANDS;) {
        int upto = k;
        while (upto < AAC_BANDS && is_heard[upto] == is_heard[k]) upto++;
        aac_put(b, is_heard[k] ? 11 : 0, 4);
        int n = upto - k;
        while (n >= 31) aac_put(b, 31, 5), n -= 31;
        aac_put(b, (unsigned)n, 5);
        k = upto;
    }
    int last = first < 0 ? 100 : step[first];
    for (int k = 0; k < AAC_BANDS; k++) if (is_heard[k]) {
        int by = step[k] - last + 60;
        aac_put(b, aac_step_code[by], aac_step_bits[by]);
        last = step[k];
    }
    aac_put(b, 0, 3);
    for (int k = 0; k < AAC_BANDS; k++) if (is_heard[k]) for (int i = aac_edges[k]; i < aac_edges[k + 1]; i += 2) {
        int v[2] = {abs(q[i]), abs(q[i + 1])}, at = (v[0] < 16 ? v[0] : 16) * 17 + (v[1] < 16 ? v[1] : 16);
        aac_put(b, aac_pair_code[at], aac_pair_bits[at]);
        for (int j = 0; j < 2; j++) if (v[j]) aac_put(b, q[i + j] < 0, 1);
        for (int j = 0; j < 2; j++) if (v[j] >= 16) {
            int n = 4;
            while (v[j] >> (n + 1)) n++;
            aac_put(b, (1u << (n - 3)) - 2, n - 3), aac_put(b, (unsigned)v[j] - (1u << n), n);
        }
    }
}

/* 1024 samples for each ear, with those before them: two lists of 2048, as loud as sixteen bits. How many bytes it became. */
static int aac_stretch(float ears[2][2048], aac_bits *b) {
    static float pitch[2][1024];
    for (int e = 0; e < 2; e++) aac_turn(ears[e], pitch[e]);
    for (int coarse = 0;; coarse += 3) {
        memset(b, 0, sizeof *b);
        aac_put(b, 1, 3), aac_put(b, 0, 4), aac_put(b, 0, 1);
        int from = b->n;
        aac_ear(b, pitch[0], coarse);
        int one = b->n - from;
        from = b->n;
        if (one < 6000) aac_ear(b, pitch[1], coarse);
        if (one < 6000 && b->n - from < 6000) break;
    }
    aac_put(b, 7, 3);
    return (b->n + 7) / 8;
}
