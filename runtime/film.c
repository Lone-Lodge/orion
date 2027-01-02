/* film.c - makes a film of pictures: H.264 in an .mp4, which every telephone, page and chat plays as it is.
 *
 * Linked in by `orbit run` and `--live`, as live.c is, and by nothing else: orion_rt.c has weak answers of "no" in its
 * place, so a game that is handed to others is no larger for it. One film at a time, kept in memory until it is done.
 * The pictures are packed by minih264 (vendor/minih264e.h, public domain); the file around them is written here.
 */
#if !defined(__wasm__)
#include <math.h>
#include <stdlib.h>
#include <string.h>
#define H264E_MAX_THREADS 0
#define MINIH264_IMPLEMENTATION
#if defined(__clang__)
#pragma clang diagnostic push
#pragma clang diagnostic ignored "-Weverything"
#endif
#include "../vendor/minih264e.h"
#if defined(__clang__)
#pragma clang diagnostic pop
#endif

typedef long long i64;
typedef unsigned char u8;
char *orion_text_alloc(i64 len);

typedef struct { u8 *at; size_t n, room; } pile;
static pile packed, sizes, keys, heard, heard_sizes; /* the pictures after each other, how long each is, and which can be begun at */
static u8 sps[64], pps[64];
static int sps_n, pps_n, wide, high, per_second, count;
static H264E_persist_t *enc;
static H264E_scratch_t *scratch;
static u8 *planes;

#include "film_sound.h"
static float ears[2][2048]; /* the stretch before, and the one that is filled */
static int ear_at;

static int lay(pile *p, const void *bytes, size_t n) {
    if (p->n + n > p->room) {
        size_t room = (p->n + n) * 2 + 4096;
        u8 *more = realloc(p->at, room);
        if (!more) return 0;
        p->at = more, p->room = room;
    }
    memcpy(p->at + p->n, bytes, n);
    p->n += n;
    return 1;
}
static int lay32(pile *p, unsigned v) {
    u8 b[4] = {(u8)(v >> 24), (u8)(v >> 16), (u8)(v >> 8), (u8)v};
    return lay(p, b, 4);
}
static void lay16(pile *p, unsigned v) {
    u8 b[2] = {(u8)(v >> 8), (u8)v};
    lay(p, b, 2);
}
static void forget(pile *p) { free(p->at), memset(p, 0, sizeof *p); }

static void let_go(void) {
    free(enc), free(scratch), free(planes);
    enc = 0, scratch = 0, planes = 0;
    forget(&packed), forget(&sizes), forget(&keys), forget(&heard), forget(&heard_sizes);
    memset(ears, 0, sizeof ears), ear_at = 0;
    sps_n = pps_n = count = 0;
}

i64 film_can(void) { return 1; }

i64 film_begin(i64 width, i64 height, i64 rate) {
    let_go();
    /* Colours are kept for each four pixels, so both are even. */
    wide = (int)width & ~1, high = (int)height & ~1, per_second = (int)rate;
    if (wide < 16 || high < 16 || wide > 8192 || high > 8192 || per_second < 1) return 0;
    H264E_create_param_t how;
    memset(&how, 0, sizeof how);
    how.width = wide, how.height = high, how.gop = per_second * 5, how.num_layers = 1, how.const_input_flag = 1;
    int a = 0, b = 0;
    if (H264E_sizeof(&how, &a, &b)) return 0;
    enc = calloc(1, (size_t)a + 64), scratch = calloc(1, (size_t)b + 64);
    int w16 = (wide + 15) & ~15, h16 = (high + 15) & ~15;
    planes = calloc(1, (size_t)w16 * h16 * 3 / 2 + 64);
    if (!enc || !scratch || !planes || H264E_init(enc, &how)) { let_go(); return 0; }
    return 1;
}

static int byte_of(int v) { return v < 0 ? 0 : v > 255 ? 255 : v; }

/* `list` holds a pixel in four bytes, red first, row by row from the top, `from_wide` in each. What is wider than the film loses as much on both sides. */
i64 film_picture(const void *list, i64 from_wide) {
    i64 pixels = ((const i64 *)list)[1];
    const u8 *from = (const u8 *)((const i64 *)list + 2) + (from_wide - wide) / 2 * 4;
    if (!enc || from_wide < wide || pixels < from_wide * high) return 0;
    int w16 = (wide + 15) & ~15, h16 = (high + 15) & ~15;
    u8 *ys = planes, *us = ys + (size_t)w16 * h16, *vs = us + (size_t)w16 * h16 / 4;
    /* BT.709, as every screen shows it, 16 to 235. What fills up to sixteen is the edge once more. */
    for (int y = 0; y < h16; y++) {
        const u8 *row = from + (size_t)(y < high ? y : high - 1) * from_wide * 4;
        u8 *to = ys + (size_t)y * w16;
        for (int x = 0; x < w16; x++) {
            const u8 *p = row + 4 * (x < wide ? x : wide - 1);
            to[x] = (u8)((p[0] * 11966 + p[1] * 40254 + p[2] * 4064 + (16 << 16) + 32768) >> 16);
        }
    }
    for (int y = 0; y < h16; y += 2) {
        int y0 = y < high ? y : high - 1, y1 = y + 1 < high ? y + 1 : high - 1;
        for (int x = 0; x < w16; x += 2) {
            int x0 = x < wide ? x : wide - 1, x1 = x + 1 < wide ? x + 1 : wide - 1, r = 0, g = 0, b = 0;
            const u8 *a = from + (size_t)y0 * from_wide * 4, *c = from + (size_t)y1 * from_wide * 4;
            const u8 *four[4] = {a + x0 * 4, a + x1 * 4, c + x0 * 4, c + x1 * 4};
            for (int i = 0; i < 4; i++) r += four[i][0], g += four[i][1], b += four[i][2];
            size_t at = (size_t)(y / 2) * (w16 / 2) + x / 2;
            us[at] = (u8)byte_of((-r * 6596 - g * 22188 + b * 28784 + (128 << 18) + (1 << 17)) >> 18);
            vs[at] = (u8)byte_of((r * 28784 - g * 26145 - b * 2639 + (128 << 18) + (1 << 17)) >> 18);
        }
    }
    H264E_io_yuv_t yuv = {{ys, us, vs}, {w16, w16 / 2, w16 / 2}};
    H264E_run_param_t run;
    memset(&run, 0, sizeof run);
    run.encode_speed = 4, run.qp_min = run.qp_max = 20;
    u8 *out = 0;
    int n = 0;
    if (H264E_encode(enc, scratch, &run, &yuv, &out, &n)) return 0;
    /* Each piece begins with 0 0 1 there, and with how long it is in the file. */
    size_t before = packed.n;
    int is_key = 0, at = 0;
#define MARK(i) (out[i] == 0 && out[(i) + 1] == 0 && out[(i) + 2] == 1)
    while (at + 3 < n && !MARK(at)) at++;
    while (at + 3 < n) {
        int first = at + 3, end = first;
        while (end + 2 < n && !(out[end] == 0 && out[end + 1] == 0 && out[end + 2] <= 1)) end++;
        if (end + 2 >= n) end = n;
        int kind = out[first] & 31, size = end - first;
        if (kind == 7 && size <= (int)sizeof sps) memcpy(sps, out + first, (size_t)size), sps_n = size;
        else if (kind == 8 && size <= (int)sizeof pps) memcpy(pps, out + first, (size_t)size), pps_n = size;
        else {
            if (kind == 5) is_key = 1;
            if (!lay32(&packed, (unsigned)size) || !lay(&packed, out + first, (size_t)size)) { let_go(); return 0; }
        }
        at = end;
        while (at + 3 < n && !MARK(at)) at++;
    }
    count++;
    lay32(&sizes, (unsigned)(packed.n - before));
    if (is_key) lay32(&keys, (unsigned)count);
    return 1;
}

static void stretch_done(void) {
    static aac_bits b;
    int n = aac_stretch(ears, &b);
    lay(&heard, b.at, (size_t)n), lay32(&heard_sizes, (unsigned)n);
    for (int e = 0; e < 2; e++) memmove(ears[e], ears[e] + AAC_FRAME, AAC_FRAME * sizeof(float));
    ear_at = 0;
}

/* `list` is a `list of f32`, left and right in turn, 48000 of each a second. */
i64 film_sound(const void *list) {
    if (!enc) return 0;
    i64 n = ((const i64 *)list)[1] / 2;
    const float *from = (const float *)((const i64 *)list + 2);
    for (i64 i = 0; i < n; i++) {
        for (int e = 0; e < 2; e++) {
            float v = from[i * 2 + e];
            ears[e][AAC_FRAME + ear_at] = (v < -1 ? -1 : v > 1 ? 1 : v) * 32767;
        }
        if (++ear_at == AAC_FRAME) stretch_done();
    }
    return 1;
}

static size_t opens(pile *p, const char *kind) {
    size_t at = p->n;
    lay32(p, 0), lay(p, kind, 4);
    return at;
}
static void closes(pile *p, size_t at) {
    unsigned n = (unsigned)(p->n - at);
    for (int i = 0; i < 4; i++) p->at[at + i] = (u8)(n >> (24 - i * 8));
}
static void zeros(pile *p, int n) { while (n-- > 0) lay(p, "", 1); }
static void no_turn(pile *p) {
    static const unsigned m[9] = {0x10000, 0, 0, 0, 0x10000, 0, 0, 0, 0x40000000};
    for (int i = 0; i < 9; i++) lay32(p, m[i]);
}

/* The sound of it. The first 1024 samples are only there for those that come after them, and are left out. */
static void tells_sound(pile *p, unsigned data_at, unsigned whole) {
    unsigned stretches = (unsigned)(heard_sizes.n / 4);
    size_t trak = opens(p, "trak"), at = opens(p, "tkhd");
    lay32(p, 3), zeros(p, 8), lay32(p, 2), zeros(p, 4), lay32(p, whole), zeros(p, 8), lay32(p, 0), lay16(p, 0x100), zeros(p, 2), no_turn(p), zeros(p, 8), closes(p, at);
    size_t edts = opens(p, "edts");
    at = opens(p, "elst"), lay32(p, 0), lay32(p, 1), lay32(p, whole), lay32(p, AAC_FRAME), lay32(p, 0x10000), closes(p, at), closes(p, edts);
    size_t mdia = opens(p, "mdia");
    at = opens(p, "mdhd"), zeros(p, 12), lay32(p, 48000), lay32(p, stretches * AAC_FRAME), lay16(p, 0x55c4), lay16(p, 0), closes(p, at);
    at = opens(p, "hdlr"), zeros(p, 8), lay(p, "soun", 4), zeros(p, 12), lay(p, "Orion", 6), closes(p, at);
    size_t minf = opens(p, "minf");
    at = opens(p, "smhd"), zeros(p, 8), closes(p, at);
    size_t dinf = opens(p, "dinf"), dref = opens(p, "dref");
    lay32(p, 0), lay32(p, 1), at = opens(p, "url "), lay32(p, 1), closes(p, at), closes(p, dref), closes(p, dinf);
    size_t stbl = opens(p, "stbl"), stsd = opens(p, "stsd");
    lay32(p, 0), lay32(p, 1);
    size_t mp4a = opens(p, "mp4a");
    zeros(p, 6), lay16(p, 1), zeros(p, 8), lay16(p, 2), lay16(p, 16), zeros(p, 4), lay32(p, 48000u << 16);
    /* AAC-LC, 48000, two ears. */
    static const u8 says[31] = {0, 0, 0, 0, 3, 25, 0, 2, 0, 4, 17, 0x40, 0x15, 0, 0, 0, 0, 5, 0, 0, 0, 4, 0xe2, 0, 5, 2, 0x11, 0x90, 6, 1, 2};
    at = opens(p, "esds"), lay(p, says, 31), closes(p, at), closes(p, mp4a), closes(p, stsd);
    at = opens(p, "stts"), lay32(p, 0), lay32(p, 1), lay32(p, stretches), lay32(p, AAC_FRAME), closes(p, at);
    at = opens(p, "stsc"), lay32(p, 0), lay32(p, 1), lay32(p, 1), lay32(p, stretches), lay32(p, 1), closes(p, at);
    at = opens(p, "stsz"), lay32(p, 0), lay32(p, 0), lay32(p, stretches), lay(p, heard_sizes.at, heard_sizes.n), closes(p, at);
    at = opens(p, "stco"), lay32(p, 0), lay32(p, 1), lay32(p, data_at), closes(p, at);
    closes(p, stbl), closes(p, minf), closes(p, mdia), closes(p, trak);
}

/* What the film is, with `data_at` as where in the file the pictures begin. */
static void tells(pile *p, unsigned data_at, unsigned sound_at) {
    unsigned each = 512, scale = each * (unsigned)per_second, whole = each * (unsigned)count;
    size_t moov = opens(p, "moov"), at = opens(p, "mvhd");
    zeros(p, 12), lay32(p, scale), lay32(p, whole), lay32(p, 0x10000), lay16(p, 0x100), zeros(p, 10), no_turn(p), zeros(p, 24), lay32(p, 3), closes(p, at);
    size_t trak = opens(p, "trak");
    at = opens(p, "tkhd"), lay32(p, 3), zeros(p, 8), lay32(p, 1), zeros(p, 4), lay32(p, whole), zeros(p, 16), no_turn(p);
    lay32(p, (unsigned)wide << 16), lay32(p, (unsigned)high << 16), closes(p, at);
    size_t mdia = opens(p, "mdia");
    at = opens(p, "mdhd"), zeros(p, 12), lay32(p, scale), lay32(p, whole), lay16(p, 0x55c4), lay16(p, 0), closes(p, at);
    at = opens(p, "hdlr"), zeros(p, 8), lay(p, "vide", 4), zeros(p, 12), lay(p, "Orion", 6), closes(p, at);
    size_t minf = opens(p, "minf");
    at = opens(p, "vmhd"), lay32(p, 1), zeros(p, 8), closes(p, at);
    size_t dinf = opens(p, "dinf"), dref = opens(p, "dref");
    lay32(p, 0), lay32(p, 1), at = opens(p, "url "), lay32(p, 1), closes(p, at), closes(p, dref), closes(p, dinf);
    size_t stbl = opens(p, "stbl"), stsd = opens(p, "stsd");
    lay32(p, 0), lay32(p, 1);
    size_t avc1 = opens(p, "avc1");
    zeros(p, 6), lay16(p, 1), zeros(p, 16), lay16(p, (unsigned)wide), lay16(p, (unsigned)high), lay32(p, 72 << 16), lay32(p, 72 << 16);
    zeros(p, 4), lay16(p, 1), zeros(p, 32), lay16(p, 24), lay16(p, 0xffff);
    u8 head[6] = {1, sps[1], sps[2], sps[3], 0xff, 0xe1};
    at = opens(p, "avcC"), lay(p, head, 6), lay16(p, (unsigned)sps_n), lay(p, sps, (size_t)sps_n), lay(p, "\1", 1), lay16(p, (unsigned)pps_n), lay(p, pps, (size_t)pps_n), closes(p, at);
    at = opens(p, "colr"), lay(p, "nclx", 4), lay16(p, 1), lay16(p, 1), lay16(p, 1), zeros(p, 1), closes(p, at);
    closes(p, avc1), closes(p, stsd);
    at = opens(p, "stts"), lay32(p, 0), lay32(p, 1), lay32(p, (unsigned)count), lay32(p, each), closes(p, at);
    at = opens(p, "stss"), lay32(p, 0), lay32(p, (unsigned)(keys.n / 4)), lay(p, keys.at, keys.n), closes(p, at);
    at = opens(p, "stsc"), lay32(p, 0), lay32(p, 1), lay32(p, 1), lay32(p, (unsigned)count), lay32(p, 1), closes(p, at);
    at = opens(p, "stsz"), lay32(p, 0), lay32(p, 0), lay32(p, (unsigned)count), lay(p, sizes.at, sizes.n), closes(p, at);
    at = opens(p, "stco"), lay32(p, 0), lay32(p, 1), lay32(p, data_at), closes(p, at);
    closes(p, stbl), closes(p, minf), closes(p, mdia), closes(p, trak);
    if (heard_sizes.n) tells_sound(p, sound_at, whole);
    closes(p, moov);
}

/* The whole file, or "" when there is no film. What it is stands first, so that it plays while it is fetched. */
const char *film_end(void) {
    pile head = {0};
    char *out = 0;
    /* What is left of the sound, and a stretch of silence that the last one rings out in. */
    if (heard_sizes.n || ear_at) for (int i = 0; i < 2; i++) {
        for (int e = 0; e < 2; e++) memset(ears[e] + AAC_FRAME + ear_at, 0, (size_t)(AAC_FRAME - ear_at) * sizeof(float));
        stretch_done();
    }
    if (enc && count > 0 && keys.n && sps_n && pps_n && packed.n + heard.n < 0xf0000000u) {
        size_t at = opens(&head, "ftyp");
        lay(&head, "isom\0\0\2\0isomiso2avc1mp41", 24), closes(&head, at);
        size_t first = head.n;
        tells(&head, 0, 0);
        unsigned data_at = (unsigned)head.n + 8;
        head.n = first;
        tells(&head, data_at, data_at + (unsigned)packed.n);
        lay32(&head, (unsigned)(packed.n + heard.n) + 8), lay(&head, "mdat", 4);
        out = orion_text_alloc((i64)(head.n + packed.n + heard.n));
        memcpy(out, head.at, head.n), memcpy(out + head.n, packed.at, packed.n);
        if (heard.n) memcpy(out + head.n + packed.n, heard.at, heard.n);
    }
    forget(&head);
    let_go();
    return out ? out : orion_text_alloc(0);
}
#endif
