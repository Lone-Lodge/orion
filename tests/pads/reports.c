/* What pads write and are told, without a pad: reports as they are known to look go through the
 * functions the window uses. tools/pads_test.sh runs it. */
#include "../../runtime/screen.h"

static int still_open = 1;
const char *orion_text_from_c(const char *s) { return s; }
i64 orion_call_turn(void *closure, i64 arg) { (void)closure; return arg; }
long long live_on(void) { return 0; }
long long live_tell_waits(void (*hands)(long long leaves)) { (void)hands; return 0; }
#include "../../runtime/screen_events.h"
static int wnd_seen(void) { return SEEN_FRONT; }
static double wnd_hertz(void) { return 0; }
#include "../../runtime/pads.h"

/* There is no window here to ask how large it is. */
i64 wnd_width(void) { return 0; }
i64 wnd_height(void) { return 0; }

i64 wnd_pump(void) { return 0; }
i64 wnd_close(void) { return 0; }
static void window_where(window_place *p) { (void)p; }
static void window_put(const window_place *p) { (void)p; }
static void window_appear(const window_place *p) { (void)p; }

static double clock_now = 1000, phone_force;
static void pads_lock(void) {}
static void pads_unlock(void) {}
static void pads_wake(void) {}
static double pads_ms(void) { return clock_now; }
static void phone_shakes(double strength, int ms) { (void)ms; phone_force = strength; }

static int wrong;
static void is(const char *what, double got, double wanted) {
    double off = got - wanted;
    if (off < 0.01 && off > -0.01) return;
    printf("FAIL %s: %g and not %g\n", what, got, wanted);
    wrong = 1;
}

/* Cross, the way left, l1, options, the left stick to the right and r2 pressed. */
static void reads(const char *name, int kind, int wireless, const unsigned char *r, int n, int whole) {
    pad_now p;
    printf("%s\n", name);
    is("is one", pad_reads(&p, kind, wireless, r, n), 1);
    is("down", p.down, 1u << B_SOUTH | 1u << B_LEFT | 1u << B_L1 | 1u << B_START | 1u << B_R2 | 1u << B_STICK_RIGHT);
    is("left stick", p.stick[0], 1);
    is("up is more", p.stick[3], 1);
    is("r2", p.pull[1], 1);
    if (!whole) return;
    is("turned", p.turn[1], 1000 * 2000.0 / 32768 * 3.14159265 / 180);
    is("lies still", p.rest[1], 1);
    is("a finger", p.finger[0], 1);
    is("no other", p.finger[1], 0);
    is("across", p.at[0][0], 960 / 1919.0);
    is("down it", p.at[0][1], 270 / (kind == PAD_DUALSENSE ? 1079.0 : 941.0));
    is("battery", p.battery, 75);
}

static void put_moves(unsigned char *moves, unsigned char *finger) {
    moves[2] = 1000 & 255, moves[3] = 1000 >> 8;       /* turn */
    moves[8] = 8192 & 255, moves[9] = 8192 >> 8;       /* weight */
    finger[0] = 3, finger[1] = 960 & 255, finger[2] = 960 >> 8 | (270 & 15) << 4, finger[3] = 270 >> 4;
    finger[4] = 0x80;
}

int main(void) {
    unsigned char sense[78] = {1, 255, 128, 128, 0, 0, 255, 0, 0x26, 0x29}, wide[78] = {0x31, 1};
    put_moves(sense + 16, sense + 33);
    sense[53] = 7;
    reads("DualSense with a cable", PAD_DUALSENSE, 0, sense, 64, 1);
    memcpy(wide + 2, sense + 1, 63);
    reads("DualSense without one", PAD_DUALSENSE, 1, wide, 78, 1);
    unsigned char shock[78] = {1, 255, 128, 128, 0, 0x26, 0x29, 0, 0, 255}, far4[78] = {0x11, 0xC0, 0};
    reads("before it was told anything", PAD_DUALSENSE, 1, shock, 10, 0);
    put_moves(shock + 13, shock + 35);
    shock[30] = 7;
    reads("DualShock with a cable", PAD_DUALSHOCK, 0, shock, 64, 1);
    memcpy(far4 + 3, shock + 1, 63);
    reads("DualShock without one", PAD_DUALSHOCK, 1, far4, 78, 1);

    printf("what a DualSense is told\n");
    pad_now here;
    pad_do d;
    double until;
    unsigned char out[78];
    pad_reads(&here, PAD_DUALSENSE, 0, sense, 64);
    is("nothing is there", (double)wnd_pad_kind(0), 0);
    pad_said(2, &here, 4);
    is("it is the third place", wnd_pad_says(0, 3), 3);
    wnd_pad_light(0, 10, 20, 30);
    wnd_pad_player(0, 1);
    wnd_pad_shake(0, 1000, 0, 0, 0, 100);
    wnd_pad_shake(0, 200, 500, 0, 0, 300);
    wnd_pad_push(0, 1, PUSH_CLICK, 3, 6, 8, 0);
    is("there is news", pad_has_news(&pads[2], clock_now, &d, &until), 1);
    is("until the first ends", until, 1100);
    is("bytes with a cable", pad_writes(&d, PAD_DUALSENSE, 0, 0, out), 63);
    const unsigned char begins[] = {2, 15, 20, 128, 255}, click[] = {0x25, 1 << 3 | 1 << 6, 0, 7};
    is("flags and motors", memcmp(out, begins, 5), 0);
    is("the right trigger clicks", memcmp(out + 11, click, 4), 0);
    is("the left one is loose", out[22], 5);
    is("the lamp in the middle", out[44], 4);
    is("red", out[45], 10), is("green", out[46], 20), is("blue", out[47], 30);
    is("no news", pad_has_news(&pads[2], clock_now, &d, &until), 0);
    is("the strong one has ended", pad_has_news(&pads[2], 1150, &d, &until), 1);
    is("deep is less", d.deep, 51), is("fine stays", d.fine, 128);
    is("all have ended", pad_has_news(&pads[2], 1350, &d, &until), 1);
    is("it is still", d.deep + d.fine, 0), is("and stays so", until, 0);

    /* A trigger that is loose shivers when it is to shake, and is loose again. */
    clock_now = 2000;
    wnd_pad_shake(0, 0, 0, 1000, 1000, 50);
    pad_has_news(&pads[2], 2000, &d, &until);
    is("the left one shivers", d.push[0][0], 0x26), is("the right one clicks", d.push[1][0], 0x25);
    pad_has_news(&pads[2], 2100, &d, &until);
    is("loose again", d.push[0][0], 5);
    pads_in_front = 0;
    pad_has_news(&pads[2], 2100, &d, &until);
    is("loose behind another window", d.push[1][0], 5);
    pads_in_front = 1;

    /* The sum of an empty report, made with another program (zlib's crc32 over 0xA2 and the rest). */
    memset(&d, 0, sizeof d);
    pad_writes(&d, PAD_DUALSENSE, 1, 3, out);
    is("its number", out[1], 0x30);
    is("the sum", (out[74] | out[75] << 8 | out[76] << 16) + (double)out[77] * 16777216, 309033271.0);

    printf("who is meant\n");
    pad_now xbox = {.kind = PAD_XBOX, .can = CAN_SHAKE, .battery = -1, .down = 1};
    pad_said(0, &xbox, 0);
    wnd_pad_shake(0, 0, 0, 1000, 0, 50);
    pad_has_news(&pads[0], clock_now, &d, &until);
    is("one without motors in its triggers uses the fine one", d.fine, 127);
    event_add(EV_FINGER_DOWN, 1, 5, 5);
    wnd_pad_shake(0, 500, 0, 0, 0, 50);
    is("the telephone", phone_force, 0.5);
    event_add(EV_KEY_DOWN, KEY_A, 0, 0);
    phone_force = 0;
    wnd_pad_shake(0, 500, 0, 0, 0, 50);
    is("the keys feel nothing", phone_force + pad_has_news(&pads[0], clock_now, &d, &until), 0);

    printf("as events\n");
    pads_tell(1);
    while (wnd_next()) {}
    here.turn[0] = 1, here.turn[1] = -2, here.down = 1u << B_TOUCH_PAD;
    pad_said(2, &here, 10);
    here.down = 0;
    pad_said(2, &here, 10);
    wnd_tell_turning(1);
    pads_tell(1);
    int pressed = 0;
    for (i64 kind; (kind = wnd_next());) {
        if (kind == EV_KEY_DOWN && wnd_event_key() == KEY_SOUTH + B_TOUCH_PAD) pressed = 1;
        if (kind == EV_TURN) is("turned right", (double)wnd_event_x(), 400), is("and up", (double)wnd_event_y(), 200);
    }
    is("a press that was over before it was asked for", pressed, 1);
    if (!wrong) printf("pads: ok\n");
    return wrong;
}
