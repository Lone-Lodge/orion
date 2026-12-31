/* pads.h - the pads one holds: what they say, and what they are to do. Included once, by the
 * file that opens the window on this system (screen_web.c in a page), after screen_events.h.
 *
 * That file finds the devices and talks to them. Here is what is the same everywhere: how a
 * pad from Sony writes its reports, how the shakes a game asks for become one, and the
 * functions that orbs/input declares. tests/pads/reports.c proves it without a pad.
 *
 * The facts about the reports are those of Linux' hid-playstation, and how the triggers are told
 * to push back those of John Klein's TriggerEffectGenerator (MIT).
 */
enum { PADS = 8 };
enum { PAD_NONE, PAD_XBOX, PAD_DUALSENSE, PAD_DUALSHOCK, PAD_SWITCH, PAD_OTHER };
enum { CAN_SHAKE = 1, CAN_SHAKE_TRIGGERS = 2, CAN_LIGHT = 4, CAN_PLAYER = 8, CAN_PUSH = 16, CAN_TOUCH = 32, CAN_TURN = 64 };
/* A bit for each of the pad's names in `key_names` of orbs/window. */
enum { B_SOUTH, B_EAST, B_WEST, B_NORTH, B_L1, B_R1, B_L2, B_R2, B_BACK, B_START, B_L3, B_R3, B_UP, B_DOWN, B_LEFT, B_RIGHT,
       B_STICK_UP, B_STICK_DOWN, B_STICK_LEFT, B_STICK_RIGHT, B_TOUCH_PAD };

/* What a pad says. Sticks have up as more. `turn` is radians a second round the axes to the
 * right, up and towards the one who holds it, `rest` what it weighs along them, 1 lying still. */
typedef struct {
    int kind, can, battery;   /* in hundredths, -1 when it does not say */
    unsigned down;
    double stick[4], pull[2], turn[3], rest[3], at[2][2];
    int finger[2];
} pad_now;

/* What a pad is to do now, and what of it anybody has asked for. */
enum { ASKED_SHAKE = 1, ASKED_LIGHT = 2, ASKED_PLAYER = 4, ASKED_PUSH_LEFT = 8, ASKED_PUSH_RIGHT = 16 };
typedef struct { unsigned char asked, deep, fine, left, right, light[3], player, push[2][11]; } pad_do;

typedef struct { unsigned char force[4]; double until; } pad_shake;
typedef struct {
    pad_now now;
    pad_shake shakes[6];
    pad_do wish, done;
    int wireless;
    unsigned char turn_no;    /* counts the reports sent without a cable */
    unsigned tapped;          /* pressed since it was told, also what was let go again */
} pad_slot;

static pad_slot pads[PADS];
static int pads_last = -1, pads_in_front = 1, pads_asked, pads_strength = 100, pads_tell_turn;
static double turned_yaw, turned_pitch;   /* radians, not told yet */
static pad_shake phone_shake;

/* What the including file gives: the lock when it reads on a thread of its own, a clock, a word
 * that something is to be done, and the telephone's own shaker. */
static void pads_lock(void), pads_unlock(void), pads_wake(void);
static double pads_ms(void);
static void phone_shakes(double strength, int ms);

static inline int le16(const unsigned char *r) { return (short)(r[0] | r[1] << 8); }

static void hat_down(pad_now *p, int hat) {
    if (hat == 7 || hat == 0 || hat == 1) p->down |= 1u << B_UP;
    if (hat >= 1 && hat <= 3) p->down |= 1u << B_RIGHT;
    if (hat >= 3 && hat <= 5) p->down |= 1u << B_DOWN;
    if (hat >= 5 && hat <= 7) p->down |= 1u << B_LEFT;
}

static void sticks_down(pad_now *p) {
    if (p->stick[1] > 0.5) p->down |= 1u << B_STICK_UP;
    if (p->stick[1] < -0.5) p->down |= 1u << B_STICK_DOWN;
    if (p->stick[0] < -0.5) p->down |= 1u << B_STICK_LEFT;
    if (p->stick[0] > 0.5) p->down |= 1u << B_STICK_RIGHT;
}

/* A report of a pad from Sony. 1 when it was one. Without a cable they say little (0x01, ten
 * bytes) until they have been told something, and then all of it (0x31, 0x11). */
static __attribute__((unused)) int pad_reads(pad_now *p, int kind, int wireless, const unsigned char *r, int n) {
    int sense = kind == PAD_DUALSENSE, whole = !wireless && r[0] == 1 && n >= 48;
    if (wireless && r[0] == (sense ? 0x31 : 0x11) && n >= 64) r += sense ? 1 : 2, whole = 1;
    else if (r[0] != 1 || n < 10) return 0;
    const unsigned char *keys = r + (whole && sense ? 8 : 5), *pull = r + (whole && sense ? 5 : 8);
    pad_now is = {.kind = kind, .battery = -1};
    is.can = CAN_SHAKE | CAN_LIGHT | CAN_TOUCH | CAN_TURN | (sense ? CAN_PLAYER | CAN_PUSH | CAN_SHAKE_TRIGGERS : 0);
    for (int i = 0; i < 4; i++) {
        double at = (r[1 + i] - 127.5) / 127.5;
        is.stick[i] = i & 1 ? -at : at;
    }
    is.pull[0] = pull[0] / 255.0;
    is.pull[1] = pull[1] / 255.0;
    static const unsigned char face[] = {B_WEST, B_SOUTH, B_EAST, B_NORTH}, rest[] = {B_L1, B_R1, B_L2, B_R2, B_BACK, B_START, B_L3, B_R3};
    hat_down(&is, keys[0] & 15);
    for (int i = 0; i < 4; i++) if (keys[0] >> (4 + i) & 1) is.down |= 1u << face[i];
    for (int i = 0; i < 8; i++) if (keys[1] >> i & 1) is.down |= 1u << rest[i];
    if (keys[2] & 2) is.down |= 1u << B_TOUCH_PAD;
    sticks_down(&is);
    if (whole) {
        const unsigned char *moves = r + (sense ? 16 : 13), *finger = r + (sense ? 33 : 35), power = r[sense ? 53 : 30];
        for (int i = 0; i < 3; i++) {
            is.turn[i] = le16(moves + 2 * i) * (2000.0 / 32768 * 3.14159265358979 / 180);
            is.rest[i] = le16(moves + 6 + 2 * i) / 8192.0;
        }
        for (int i = 0; i < 2; i++, finger += 4) {
            is.finger[i] = !(finger[0] & 0x80);
            is.at[i][0] = (finger[1] | (finger[2] & 15) << 8) / 1919.0;
            is.at[i][1] = (finger[2] >> 4 | finger[3] << 4) / (sense ? 1079.0 : 941.0);
        }
        is.battery = (power & 15) > 9 ? 100 : (power & 15) * 10 + 5;
        if (sense && power >> 4 == 2) is.battery = 100;
    }
    *p = is;
    return 1;
}

/* The same sum that every network card makes, over what is sent without a cable. */
static unsigned pad_sum(const unsigned char *from, int n) {
    unsigned sum = ~0u;
    for (int i = -1; i < n; i++) {
        sum ^= i < 0 ? 0xA2 : from[i];
        for (int b = 0; b < 8; b++) sum = sum >> 1 ^ (sum & 1 ? 0xEDB88320u : 0);
    }
    return ~sum;
}

/* What is to be done, as a report for a pad from Sony. Answers how long it is. */
static __attribute__((unused)) int pad_writes(const pad_do *d, int kind, int wireless, int no, unsigned char out[78]) {
    memset(out, 0, 78);
    int n;
    if (kind == PAD_DUALSENSE) {
        unsigned char *c = out + (wireless ? 3 : 1);
        n = wireless ? 78 : 63;
        out[0] = wireless ? 0x31 : 0x02;
        if (wireless) out[1] = (unsigned char)(no << 4), out[2] = 0x10;
        c[0] = 3 | (d->asked & ASKED_PUSH_RIGHT ? 4 : 0) | (d->asked & ASKED_PUSH_LEFT ? 8 : 0);
        c[1] = (d->asked & ASKED_LIGHT ? 4 : 0) | (d->asked & ASKED_PLAYER ? 16 : 0);
        c[2] = d->fine;
        c[3] = d->deep;
        memcpy(c + 10, d->push[1], 11);
        memcpy(c + 21, d->push[0], 11);
        /* The blue it shows by itself is taken away the first time. */
        if (d->asked & ASKED_LIGHT) c[38] = 2, c[41] = 2;
        static const unsigned char lamps[] = {0, 4, 10, 21, 27, 31};
        c[43] = lamps[d->player > 5 ? 5 : d->player];
        memcpy(c + 44, d->light, 3);
    } else {
        unsigned char *c = out + (wireless ? 3 : 1);
        n = wireless ? 78 : 32;
        out[0] = wireless ? 0x11 : 0x05;
        if (wireless) out[1] = 0xC4;
        c[0] = 1 | (d->asked & ASKED_LIGHT ? 2 : 0);
        c[3] = d->fine;
        c[4] = d->deep;
        memcpy(c + 5, d->light, 3);
    }
    if (wireless) {
        unsigned sum = pad_sum(out, 74);
        for (int i = 0; i < 4; i++) out[74 + i] = (unsigned char)(sum >> 8 * i);
    }
    return n;
}

/* How a trigger pushes back. `from` and `to` are places on its way in, from 0 to 9, and
 * `strength` is 0 to 8. */
enum { PUSH_LOOSE, PUSH_HARD, PUSH_CLICK, PUSH_SHIVER };
static void push_bytes(unsigned char out[11], int how, int from, int to, int strength, int times) {
    memset(out, 0, 11);
    out[0] = 5;
    if (from < 0) from = 0;
    if (from > 9) from = 9;
    if (strength > 8) strength = 8;
    if (how == PUSH_LOOSE || strength < 1 || (how == PUSH_SHIVER && times < 1)) return;
    if (how == PUSH_CLICK) {
        if (from < 2) from = 2;
        if (from > 7) from = 7;
        if (to <= from) to = from + 1;
        if (to > 8) to = 8;
        unsigned both = 1u << from | 1u << to;
        out[0] = 0x25;
        out[1] = (unsigned char)both;
        out[2] = (unsigned char)(both >> 8);
        out[3] = (unsigned char)(strength - 1);
        return;
    }
    unsigned where = 0, force = 0;
    for (int i = from; i < 10; i++) where |= 1u << i, force |= (unsigned)(strength - 1) << 3 * i;
    out[0] = how == PUSH_HARD ? 0x21 : 0x26;
    out[1] = (unsigned char)where;
    out[2] = (unsigned char)(where >> 8);
    for (int i = 0; i < 4; i++) out[3 + i] = (unsigned char)(force >> 8 * i);
    if (how == PUSH_SHIVER) out[9] = (unsigned char)(times > 255 ? 255 : times);
}

/* What a pad is to do at this moment: of several shakes the strongest is felt, and `until` is when
 * that changes by itself, 0 when it does not. What a pad has not, it does with what it has. */
static pad_do pad_wish(const pad_slot *s, double now, double *until) {
    pad_do d = s->wish;
    unsigned char force[4] = {0};
    *until = 0;
    for (int i = 0; i < 6; i++) {
        const pad_shake *k = &s->shakes[i];
        if (k->until <= now || !pads_in_front) continue;
        for (int m = 0; m < 4; m++) if (k->force[m] > force[m]) force[m] = k->force[m];
        if (!*until || k->until < *until) *until = k->until;
    }
    for (int m = 0; m < 4; m++) force[m] = (unsigned char)(force[m] * pads_strength / 100);
    if (s->now.can & CAN_PUSH) {
        /* It has no motors in its triggers, but they can shiver. */
        if (d.asked & ASKED_SHAKE) d.asked |= ASKED_PUSH_LEFT | ASKED_PUSH_RIGHT;
        for (int side = 0; side < 2; side++) {
            if (!(d.asked & (side ? ASKED_PUSH_RIGHT : ASKED_PUSH_LEFT))) continue;
            if (!d.push[side][0] || !pads_in_front) push_bytes(d.push[side], PUSH_LOOSE, 0, 0, 0, 0);
            if (force[2 + side] && d.push[side][0] == 5) push_bytes(d.push[side], PUSH_SHIVER, 0, 0, 1 + force[2 + side] / 32, 60);
        }
    } else if (!(s->now.can & CAN_SHAKE_TRIGGERS)) {
        int most = (force[2] > force[3] ? force[2] : force[3]) / 2;
        if (most > force[1]) force[1] = (unsigned char)most;
    }
    d.deep = force[0], d.fine = force[1], d.left = force[2], d.right = force[3];
    return d;
}

/* What a game wants of one pad, when that is news. The including file sends it. */
static int pad_has_news(pad_slot *s, double now, pad_do *out, double *until) {
    *out = pad_wish(s, now, until);
    /* One without a cable says all it knows only when it has been told something. */
    int silent = s->wireless && pads_asked && !s->turn_no;
    if (!s->now.kind || (memcmp(out, &s->done, sizeof *out) == 0 && !silent)) return 0;
    s->done = *out;
    s->turn_no = s->turn_no % 15 + 1;
    return 1;
}

/* A pad has said something. `ms` is how long since it did so before. */
static __attribute__((unused)) void pad_said(int i, const pad_now *now, double ms) {
    pad_slot *s = &pads[i];
    unsigned pressed = now->down & ~s->now.down;
    double pushed = 0;
    for (int k = 0; k < 4; k++) pushed += now->stick[k] * now->stick[k];
    s->tapped |= pressed;
    if (pressed || pushed > 0.25) pads_last = i;
    if (pushed > 0.25) used_by = BY_PAD;
    if (ms > 0 && ms < 100) {
        /* It is never quite still in a hand that rests. */
        double yaw = now->turn[1], pitch = now->turn[0], still = 0.01;
        if (yaw * yaw + pitch * pitch > still * still) turned_yaw += yaw * ms / 1000, turned_pitch += pitch * ms / 1000;
    }
    s->now = *now;
}

static __attribute__((unused)) void pad_gone(int i) {
    pads[i] = (pad_slot){0};
    if (pads_last == i) pads_last = -1;
}

static __attribute__((unused)) int pad_free(void) {
    for (int i = 0; i < PADS; i++) if (!pads[i].now.kind) return i;
    return -1;
}

/* What orbs/input asks. A pad is told by its number from 1, and 0 is the one used last. */
static int pad_named(i64 i) {
    if (i > 0) return i <= PADS && pads[i - 1].now.kind ? (int)i - 1 : -1;
    if (pads_last >= 0 && pads[pads_last].now.kind) return pads_last;
    for (int k = 0; k < PADS; k++) if (pads[k].now.kind) return k;
    return -1;
}

i64 wnd_pad_kind(i64 i) {
    pads_lock();
    pads_asked = 1;
    int k = pad_named(i), kind = k < 0 ? 0 : pads[k].now.kind;
    pads_unlock();
    return kind;
}

/* Its numbers, in the order that `pad_now` has them; the sticks without the part in the middle
 * where they are never still. */
double wnd_pad_says(i64 i, i64 what) {
    double answer = 0;
    pads_lock();
    int k = pad_named(i);
    if (k >= 0) {
        const pad_now *p = &pads[k].now;
        int w = (int)what;
        if (w == 0) answer = p->can;
        else if (w == 1) answer = p->battery;
        else if (w == 2) answer = p->down;
        else if (w == 3) answer = k + 1;
        else if (w < 8) {
            const double *s = p->stick + (w - 4) / 2 * 2;
            answer = s[w % 2] * stick_by(s[0], s[1]);
        } else if (w < 10) answer = p->pull[w - 8];
        else if (w < 13) answer = p->turn[w - 10];
        else if (w < 16) answer = p->rest[w - 13];
        else if (w < 18) answer = p->finger[w - 16];
        else if (w < 22) answer = p->at[(w - 18) / 2][w % 2];
    }
    pads_unlock();
    return answer;
}

/* Forces from 0 to 1000: the deep motor, the fine one and those in the triggers. What is asked of
 * no pad in particular is felt by the hand that plays: when a finger was used last it is the
 * telephone that shakes, and with the keys nothing does. */
i64 wnd_pad_shake(i64 i, i64 deep, i64 fine, i64 left, i64 right, i64 ms) {
    i64 asked[4] = {deep, fine, left, right};
    double now = pads_ms(), most = 0;
    pad_shake is = {.until = now + (double)ms};
    for (int m = 0; m < 4; m++) {
        double f = asked[m] < 0 ? 0 : asked[m] > 1000 ? 1 : (double)asked[m] / 1000;
        is.force[m] = (unsigned char)(f * 255 + 0.5);
        if (f > most) most = f;
    }
    pads_lock();
    pads_asked = 1;
    int k = i == 0 && used_by == BY_FINGER ? -1 : pad_named(i), phone = 0;
    if (i == 0 && used_by == BY_KEYS) k = -1;
    if (k >= 0) {
        pad_shake *to = pads[k].shakes;
        for (int s = 1; s < 6; s++) if (pads[k].shakes[s].until < to->until) to = &pads[k].shakes[s];
        *to = is;
        pads[k].wish.asked |= ASKED_SHAKE;
    } else if (i == 0 && used_by == BY_FINGER && most * pads_strength > 0 && ms > 0) {
        /* A telephone has one shaker, which a weaker shake does not take from a stronger. */
        unsigned char strong = (unsigned char)(most * 255);
        if (phone_shake.until <= now || strong >= phone_shake.force[0]) {
            phone_shake = (pad_shake){{strong}, is.until};
            phone = 1;
        }
    }
    pads_unlock();
    if (phone) phone_shakes(most * pads_strength / 100, (int)ms);
    if (k >= 0) pads_wake();
    return 0;
}

static i64 pads_wished(i64 i, int asked, const void *what, size_t at, size_t n) {
    pads_lock();
    pads_asked = 1;
    int k = pad_named(i);
    if (k >= 0) {
        pads[k].wish.asked |= (unsigned char)asked;
        memcpy((char *)&pads[k].wish + at, what, n);
    }
    pads_unlock();
    if (k >= 0) pads_wake();
    return 0;
}

i64 wnd_pad_light(i64 i, i64 red, i64 green, i64 blue) {
    unsigned char c[3] = {(unsigned char)red, (unsigned char)green, (unsigned char)blue};
    return pads_wished(i, ASKED_LIGHT, c, offsetof(pad_do, light), 3);
}

i64 wnd_pad_player(i64 i, i64 number) {
    unsigned char c = (unsigned char)(number < 0 ? 0 : number > 5 ? 5 : number);
    return pads_wished(i, ASKED_PLAYER, &c, offsetof(pad_do, player), 1);
}

i64 wnd_pad_push(i64 i, i64 side, i64 how, i64 from, i64 to, i64 strength, i64 times) {
    unsigned char push[11];
    push_bytes(push, (int)how, (int)from, (int)to, (int)strength, (int)times);
    return pads_wished(i, side ? ASKED_PUSH_RIGHT : ASKED_PUSH_LEFT, push, offsetof(pad_do, push) + (side ? 11 : 0), 11);
}

i64 wnd_pad_strength(i64 hundredths) {
    pads_strength = hundredths < 0 ? 0 : hundredths > 100 ? 100 : (int)hundredths;
    pads_wake();
    return 0;
}

#ifndef __wasm__
/* Only a page has to ask before it may talk to one as it is. */
i64 wnd_pads_ask(void) { return 0; }

i64 wnd_tell_turning(i64 on) {
    pads_tell_turn = on != 0;
    pads_asked = 1;
    return 0;
}

/* Once for each picture: all pads as one, told as events. */
static void pads_tell(int front) {
    double sticks[4] = {0};
    static double yaw, pitch;
    unsigned down = 0;
    pads_lock();
    int before = pads_in_front;
    pads_in_front = front;
    for (int i = 0; i < PADS; i++) {
        pad_slot *s = &pads[i];
        down |= front ? s->now.down | s->tapped : 0;
        s->tapped = 0;
        if (!front) continue;
        const double *at = s->now.stick;
        /* Of several pads, the one that is pushed the most. */
        for (int k = 0; k < 4; k += 2)
            if (at[k] * at[k] + at[k + 1] * at[k + 1] > sticks[k] * sticks[k] + sticks[k + 1] * sticks[k + 1]) sticks[k] = at[k], sticks[k + 1] = at[k + 1];
    }
    yaw += turned_yaw * 10000, pitch += turned_pitch * 10000;
    turned_yaw = turned_pitch = 0;
    if (!pads_tell_turn || !front) yaw = pitch = 0;
    pads_unlock();
    if (before != front) pads_wake();
    event_pads(down);
    event_sticks(sticks);
    int x = (int)-yaw, y = (int)pitch;
    if (x || y) event_add(EV_TURN, 0, x, y);
    yaw += x, pitch -= y;
}
#endif
