/* The events of a pad that Linux knows, through the functions of runtime/window_x11.c. */
#include "../../runtime/window_x11.c"

const char *orion_text_from_c(const char *s) { return s; }
i64 orion_call_turn(void *closure, i64 arg) { (void)closure; return arg; }
long long live_on(void) { return 0; }
long long live_tell_waits(void (*hands)(long long leaves)) { (void)hands; return 0; }

static int wrong;
static void is(const char *what, double got, double wanted) {
    double off = got - wanted;
    if (off < 0.01 && off > -0.01) return;
    printf("FAIL %s: %g and not %g\n", what, got, wanted);
    wrong = 1;
}

static void uses(const char *name, int kind, int later) {
    pad_device d = {.kind = kind, .later = later};
    for (int i = ABS_X; i <= ABS_BRAKE; i++) d.ways[i] = (struct input_absinfo){.minimum = -32768, .maximum = 32767};
    int left = later ? ABS_BRAKE : ABS_Z, right = later ? ABS_GAS : ABS_RZ;
    d.ways[left] = d.ways[right] = (struct input_absinfo){.maximum = 1023};
    printf("%s\n", name);
    is("not all said", pad_event(&d, EV_KEY, BTN_NORTH, 1), 0);
    pad_event(&d, EV_KEY, BTN_TR, 1);
    pad_event(&d, EV_KEY, BTN_START, 1);
    pad_event(&d, EV_ABS, ABS_HAT0Y, -1);
    pad_event(&d, EV_ABS, ABS_Y, -32768);
    pad_event(&d, EV_ABS, later ? ABS_Z : ABS_RX, 32767);
    pad_event(&d, EV_ABS, right, 1023);
    is("all said", pad_event(&d, EV_SYN, SYN_REPORT, 0), 1);
    /* The kernel calls X of an Xbox pad north. */
    is("down", d.now.down, 1u << (kind == PAD_XBOX ? B_WEST : B_NORTH) | 1u << B_R1 | 1u << B_START | 1u << B_UP | 1u << B_STICK_UP | 1u << B_R2);
    is("left stick up", d.now.stick[1], 1), is("right stick", d.now.stick[2], 1), is("r2", d.now.pull[1], 1);
    pad_event(&d, EV_KEY, BTN_NORTH, 0);
    pad_event(&d, EV_ABS, ABS_HAT0Y, 0);
    pad_event(&d, EV_SYN, SYN_REPORT, 0);
    is("let go", d.now.down, 1u << B_R1 | 1u << B_START | 1u << B_STICK_UP | 1u << B_R2);
}

int main(void) {
    uses("Xbox with a cable", PAD_XBOX, 0);
    uses("Xbox without one", PAD_XBOX, 1);
    uses("Switch", PAD_SWITCH, 0);
    /* A machine without pads, and one that is ended while it waits. */
    pads_begin();
    usleep(20000);
    pads_tell(1);
    double since = pads_ms();
    pads_end();
    is("ends at once", pads_ms() - since < 500, 1);
    if (!wrong) printf("pads, Linux: ok\n");
    return wrong;
}
