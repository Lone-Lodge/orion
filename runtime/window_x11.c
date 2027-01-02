/* window_x11.c - the window on Linux, through X11 (or a Wayland desktop's own X).
 *
 * libX11 is loaded when a window is opened, so a program links without it and
 * building needs no headers: what is used of them is written out here.
 */
#include "screen.h"
#include <dirent.h>
#include <dlfcn.h>
#include <errno.h>
#include <fcntl.h>
#include <linux/hidraw.h>
#include <linux/input.h>
#include <poll.h>
#include <pthread.h>
#include <sys/ioctl.h>
#include <sys/stat.h>
#include <time.h>
#include <unistd.h>

typedef struct _XDisplay Display;
typedef unsigned long XID;
typedef struct { int type; unsigned long serial; int send_event; Display *display; XID window; } XAnyEvent;
typedef struct { XAnyEvent any; XID root, sub; unsigned long time; int x, y, x_root, y_root; unsigned state, code; int same; } XInputEvent;
typedef struct { XAnyEvent any; XID window; int x, y, width, height; } XConfigureEvent;
typedef struct { XAnyEvent any; XID type; int format; long data[5]; } XClientEvent;
typedef struct { unsigned long pixel; unsigned short red, green, blue; char flags, pad; } XColor;
/* In the first `any.window` is who has the clipboard, in the second who asked. */
typedef struct { XAnyEvent any; XID asks, selection, target, property; unsigned long time; } XSelectionRequestEvent;
typedef struct { XAnyEvent any; XID selection, target, property; unsigned long time; } XSelectionEvent;
typedef struct { XAnyEvent any; XID name; unsigned long time; int state; } XPropertyEvent;
typedef struct { XAnyEvent any; int state; } XVisibilityEvent;
typedef union { int type; XVisibilityEvent seen; XAnyEvent any; XInputEvent input; XConfigureEvent configure; XClientEvent client; XSelectionRequestEvent request; XSelectionEvent selection; XPropertyEvent property; long room[24]; } XEvent;
enum { KeyPress = 2, KeyRelease, ButtonPress, ButtonRelease, MotionNotify, FocusIn = 9, FocusOut, VisibilityNotify = 15, UnmapNotify = 18, MapNotify, ConfigureNotify = 22, PropertyNotify = 28, SelectionRequest = 30, SelectionNotify, ClientMessage = 33, MappingNotify };

typedef struct { long flags; int x, y, wide, high, smallest[2], largest[2], step[2], shape[4], base[2], gravity; } XSizeHints;

#define X_FUNCTIONS(X) \
    X(Display *, XOpenDisplay, (const char *)) \
    X(int, XCloseDisplay, (Display *)) \
    X(XID, XDefaultRootWindow, (Display *)) \
    X(XID, XCreateSimpleWindow, (Display *, XID, int, int, unsigned, unsigned, unsigned, unsigned long, unsigned long)) \
    X(int, XStoreName, (Display *, XID, const char *)) \
    X(int, XChangeProperty, (Display *, XID, XID, XID, int, int, const unsigned char *, int)) \
    X(int, XSelectInput, (Display *, XID, long)) \
    X(XID, XInternAtom, (Display *, const char *, int)) \
    X(int, XSetWMProtocols, (Display *, XID, XID *, int)) \
    X(int, XMapWindow, (Display *, XID)) \
    X(void, XSetWMNormalHints, (Display *, XID, XSizeHints *)) \
    X(int, XResizeWindow, (Display *, XID, unsigned, unsigned)) \
    X(int, XDefaultScreen, (Display *)) \
    X(int, XDisplayWidth, (Display *, int)) \
    X(int, XDisplayHeight, (Display *, int)) \
    X(int, XMoveResizeWindow, (Display *, XID, int, int, unsigned, unsigned)) \
    X(int, XTranslateCoordinates, (Display *, XID, XID, int, int, int *, int *, XID *)) \
    X(int, XGetInputFocus, (Display *, XID *, int *)) \
    X(int, XDestroyWindow, (Display *, XID)) \
    X(int, XFlush, (Display *)) \
    X(int, XWarpPointer, (Display *, XID, XID, int, int, unsigned, unsigned, int, int)) \
    X(int, XQueryPointer, (Display *, XID, XID *, XID *, int *, int *, int *, int *, unsigned *)) \
    X(XID, XCreateBitmapFromData, (Display *, XID, const char *, unsigned, unsigned)) \
    X(XID, XCreatePixmapCursor, (Display *, XID, XID, XColor *, XColor *, unsigned, unsigned)) \
    X(int, XDefineCursor, (Display *, XID, XID)) \
    X(XID, XCreateFontCursor, (Display *, unsigned)) \
    X(int, XUngrabPointer, (Display *, unsigned long)) \
    X(int, XPending, (Display *)) \
    X(int, XNextEvent, (Display *, XEvent *)) \
    X(int, XPeekEvent, (Display *, XEvent *)) \
    X(char *, XGetDefault, (Display *, const char *, const char *)) \
    X(int, XSetSelectionOwner, (Display *, XID, XID, unsigned long)) \
    X(int, XConvertSelection, (Display *, XID, XID, XID, XID, unsigned long)) \
    X(int, XSendEvent, (Display *, XID, int, long, XEvent *)) \
    X(int, XGetWindowProperty, (Display *, XID, XID, long, long, int, XID, XID *, int *, unsigned long *, unsigned long *, unsigned char **)) \
    X(int, XFree, (void *)) \
    X(int, XLookupString, (XInputEvent *, char *, int, XID *, void *)) X(int, XRefreshKeyboardMapping, (XEvent *))
#define DECLARE(answer, name, params) static answer (*p##name) params;
X_FUNCTIONS(DECLARE)

static Display *display;
static XID window, delete_message;
static int width, height, still_open;
static double scale = 1;
static const char *says = "";
#define HAS_OWN_TOP
#define HAS_SIDES
#include "screen_events.h"
#include "pads.h"
static int keeps, kept_now, in_front, hidden;
/* Not every desktop says who is in front, so what is seen goes at full pace. */
static int wnd_seen(void) { return hidden && !side_seen() ? SEEN_NOT : SEEN_FRONT; }
static double wnd_hertz(void) { return 0; }
static void pads_begin(void);

/* X counts keys from 8. */
static int key_of_scan_x(unsigned code) { return key_of_evdev((int)code - 8); }

const char *wnd_says(void) { return orion_text_from_c(says); }
void *wnd_handle(int which) { return which ? (void *)window : (void *)display; }
i64 wnd_width(void) { return width; }
i64 wnd_height(void) { return height; }
double wnd_scale(void) { return scale; }

/* ---- The window's own top ----
 * The desktop is asked for no frame, and is told when somebody pulls at the top or at an edge: it
 * does the moving itself, so a window snaps and stays inside as others do. */
static int maximised;
static XID named(const char *name) { return pXInternAtom(display, name, 0); }

static void tell_desktop(const char *what, long a, long b, long c, long d, long e) {
    XEvent ask = {0};
    ask.client = (XClientEvent){.any = {.type = ClientMessage, .display = display, .window = window}, .type = named(what), .format = 32, .data = {a, b, c, d, e}};
    pXSendEvent(display, pXDefaultRootWindow(display), 0, (1 << 19) | (1 << 20), &ask);
    pXFlush(display);
}

static void frame_is(int there) {
    long hints[5] = {2 /* the frame is spoken of */, 0, there, 0, 0};
    XID name = named("_MOTIF_WM_HINTS");
    pXChangeProperty(display, window, name, name, 32, 0, (const unsigned char *)hints, 5);
}

i64 wnd_own_top(i64 high) {
    int was = top_high > 0;
    top_high = (int)high;
    top_count = 0;
    if (display && was != (high > 0)) frame_is(high <= 0);
    return 1;
}

i64 wnd_is_maximised(void) { return maximised; }

i64 wnd_does(i64 what) {
    if (!display) return 0;
    if (what == DOES_MINIMISE) tell_desktop("WM_CHANGE_STATE", 3, 0, 0, 0, 0);
    if (what == DOES_MAXIMISE) tell_desktop("_NET_WM_STATE", 2, (long)named("_NET_WM_STATE_MAXIMIZED_HORZ"), (long)named("_NET_WM_STATE_MAXIMIZED_VERT"), 1, 0);
    if (what == DOES_CLOSE) {
        event_add(EV_CLOSE, 0, 0, 0);
        still_open = 0;
    }
    return 0;
}

static void look_at_state(void) {
    XID kind, wanted = named("_NET_WM_STATE_MAXIMIZED_VERT");
    int bits;
    unsigned long n = 0, more;
    unsigned char *all = NULL;
    pXGetWindowProperty(display, window, named("_NET_WM_STATE"), 0, 64, 0, 4, &kind, &bits, &n, &more, &all);
    maximised = 0;
    for (unsigned long i = 0; all && bits == 32 && i < n; i++) maximised |= ((XID *)all)[i] == wanted;
    if (all) pXFree(all);
}

/* Which edge that is, by the desktop's numbers from the upper left and round, or -1. */
static int edge_at(int x, int y) {
    static const signed char which[3][3] = {{0, 1, 2}, {7, -1, 3}, {6, 5, 4}};
    int reach = (int)(6 * scale);
    if (top_high <= 0 || maximised) return -1;
    return which[y < reach ? 0 : y >= height - reach ? 2 : 1][x < reach ? 0 : x >= width - reach ? 2 : 1];
}

/* The arrow over an edge says that it can be pulled. */
static void point_at_edge(int x, int y) {
    static const unsigned char arrows[] = {134, 138, 136, 96, 14, 16, 12, 70};
    static int before = -1;
    int now = edge_at(x, y);
    if (now != before) pXDefineCursor(display, window, now < 0 ? 0 : pXCreateFontCursor(display, arrows[now]));
    before = now;
}

/* The press that may begin a drag. Only when the mouse has moved is the desktop told, or it would
 * take the second of two quick presses. */
static XInputEvent top_press;

static void pull(const XInputEvent *in, int way) {
    pXUngrabPointer(display, in->time);
    tell_desktop("_NET_WM_MOVERESIZE", in->x_root, in->y_root, way, 1, 1);
    top_press.time = 0;
}

/* 1 when the press is the frame's and not the game's. */
static int pulls(const XInputEvent *in) {
    if (in->code != 1 || top_high <= 0) return 0;
    int way = edge_at(in->x, in->y), twice = top_press.time && in->time - top_press.time < 400;
    if (way >= 0) return pull(in, way), 1;
    if (top_at(in->x, in->y) != TOP_DRAGS) return 0;
    top_press = *in;
    if (twice) wnd_does(DOES_MAXIMISE), top_press.time = 0;
    return 1;
}

/* 1 when the window goes with the mouse from here. */
static int drags(const XInputEvent *in) {
    int x = in->x_root - top_press.x_root, y = in->y_root - top_press.y_root;
    if (!top_press.time || !(in->state & 256) || x * x + y * y < 16) return 0;
    return pull(&top_press, 8), 1;
}

i64 wnd_open(const char *title, i64 wide, i64 high) {
    void *lib = dlopen("libX11.so.6", RTLD_NOW | RTLD_GLOBAL);
    if (!lib) return says = "this computer has no libX11, which a window needs", 0;
#define FETCH(answer, name, params) \
    if (!(p##name = (answer (*) params)dlsym(lib, #name))) return says = "libX11 lacks " #name, 0;
    X_FUNCTIONS(FETCH)
    display = pXOpenDisplay(NULL);
    if (!display) return says = "there is no screen to open a window on (DISPLAY is not set, or nobody answers there)", 0;
    const char *dpi = pXGetDefault(display, "Xft", "dpi");
    if (dpi && atof(dpi) > 0) scale = atof(dpi) / 96;
    width = (int)((double)wide * scale);
    height = (int)((double)high * scale);
    window = pXCreateSimpleWindow(display, pXDefaultRootWindow(display), 0, 0, (unsigned)width, (unsigned)height, 0, 0, 0);
    /* keys, buttons, moves, whether it is seen, size, focus, properties */
    pXSelectInput(display, window, 1 | 2 | 4 | 8 | 64 | (1 << 16) | (1 << 17) | (1 << 21) | (1 << 22));
    delete_message = pXInternAtom(display, "WM_DELETE_WINDOW", 0);
    pXSetWMProtocols(display, window, &delete_message, 1);
    wnd_title(title);
    if (top_high > 0) frame_is(0);
    window_place old;
    if (!follow_is_next()) pXMapWindow(display, window);
    else if (follow_takes_over(&old)) {
        width = old.wide;
        height = old.high;
        window_put(&old);
    }
    pXFlush(display);
    pads_begin();
    still_open = 1;
    if (!follow_is_next()) follow_place(1);
    return 1;
}

i64 wnd_title(const char *title) {
    if (!display) return 0;
    pXStoreName(display, window, title);
    pXChangeProperty(display, window, pXInternAtom(display, "_NET_WM_NAME", 0), pXInternAtom(display, "UTF8_STRING", 0), 8, 0,
                     (const unsigned char *)title, (int)strlen(title));
    return 0;
}

/* The clipboard on X is the program that copied last: others ask it for the text, and we
 * ask them. The answer to what we asked comes as an event. */
static char *copied;

i64 wnd_copy(const char *text) {
    if (!display) return 0;
    free(copied);
    copied = strdup(text);
    pXSetSelectionOwner(display, named("CLIPBOARD"), window, 0);
    pXFlush(display);
    return copied != NULL;
}

static void give_copied(const XSelectionRequestEvent *r) {
    XEvent answer = {0};
    XID utf8 = named("UTF8_STRING"), targets = named("TARGETS"), to = r->property ? r->property : r->target;
    answer.selection = (XSelectionEvent){.any = {.type = SelectionNotify, .display = display, .window = r->asks}, .selection = r->selection, .target = r->target, .time = r->time};
    if (copied && r->target == utf8) {
        pXChangeProperty(display, r->asks, to, utf8, 8, 0, (const unsigned char *)copied, (int)strlen(copied));
        answer.selection.property = to;
    } else if (r->target == targets) {
        long all[] = {(long)targets, (long)utf8};
        pXChangeProperty(display, r->asks, to, 4 /* a list of names */, 32, 0, (const unsigned char *)all, 2);
        answer.selection.property = to;
    }
    pXSendEvent(display, r->asks, 0, 0, &answer);
}

static void take_pasted(const XSelectionEvent *s) {
    if (!s->property) return;
    XID kind;
    int bits;
    unsigned long n, more;
    unsigned char *text = NULL;
    pXGetWindowProperty(display, window, s->property, 0, 1 << 20, 1, 0, &kind, &bits, &n, &more, &text);
    if (text && bits == 8 && kind == named("UTF8_STRING")) event_paste((const char *)text, n);
    if (text) pXFree(text);
}

/* What a key writes when nothing is held with it, on the keyboard that is chosen now. */
static unsigned sign_of_key(const XInputEvent *in) {
    XInputEvent alone = *in;
    char latin[16];
    alone.state &= 0x6000;
    return pXLookupString(&alone, latin, sizeof latin, NULL, NULL) == 1 ? (unsigned char)latin[0] : 0;
}

/* What a key writes, or what it asks for together with ctrl. */
static void write_key(XInputEvent *in) {
    char latin[16];
    int n = pXLookupString(in, latin, sizeof latin, NULL, NULL);
    for (int i = 0; i < n; i++) {
        unsigned c = (unsigned char)latin[i];
        /* With ctrl alone a key asks for something, and writes nothing; AltGr is another key. */
        if (c >= 32 && c != 127 && (in->state & 4) && !(in->state & 0x88)) continue;
        if (c >= 32 && c != 127) event_text(c);
        else if (c == 22) pXConvertSelection(display, named("CLIPBOARD"), named("UTF8_STRING"), named("ORION_PASTED"), window, in->time);
        else event_command(c);
    }
}

/* ---- Windows beside this one ----
 * The desktop has the frame of each, moves it between the screens and keeps it over the program's own. */
static void side_main(int *x, int *y) {
    XID other;
    *x = *y = 0;
    if (display) pXTranslateCoordinates(display, window, pXDefaultRootWindow(display), 0, 0, x, y, &other);
}

static int side_of(XID which) {
    for (int i = 1; which != window && i <= SIDES; i++) if (orion_sides[i].is_open && (XID)orion_sides[i].handle == which) return i;
    return 0;
}

i64 wnd_side_open(const char *title, i64 x, i64 y, i64 wide, i64 high) {
    int n = side_free(), all_wide, all_high;
    if (!display || !n || wide < 1 || high < 1) return 0;
    all_wide = pXDisplayWidth(display, pXDefaultScreen(display)), all_high = pXDisplayHeight(display, pXDefaultScreen(display));
    /* All of it is seen, also when the screen it stood on is gone. */
    if (x + wide > all_wide) x = all_wide - wide;
    if (y + high > all_high) y = all_high - high;
    if (x < 0) x = 0;
    if (y < 0) y = 0;
    XID own = window, w = pXCreateSimpleWindow(display, pXDefaultRootWindow(display), (int)x, (int)y, (unsigned)wide, (unsigned)high, 0, 0, 0);
    if (!w) return 0;
    pXSelectInput(display, w, 1 | 2 | 4 | 8 | 64 | (1 << 16) | (1 << 17) | (1 << 21));
    pXSetWMProtocols(display, w, &delete_message, 1);
    pXStoreName(display, w, title);
    pXChangeProperty(display, w, named("_NET_WM_NAME"), named("UTF8_STRING"), 8, 0, (const unsigned char *)title, (int)strlen(title));
    pXChangeProperty(display, w, 68 /* it belongs to */, 33, 32, 0, (const unsigned char *)&own, 1);
    XSizeHints hints = {.flags = 1 | 2 | 512, .x = (int)x, .y = (int)y, .wide = (int)wide, .high = (int)high, .gravity = 10};
    pXSetWMNormalHints(display, w, &hints);
    pXMapWindow(display, w);
    pXFlush(display);
    orion_sides[n] = (side_window){.is_open = 1, .x = (int)x, .y = (int)y, .wide = (int)wide, .high = (int)high, .handle = (void *)w};
    return n;
}

i64 wnd_side_shut(i64 which) {
    if (which < 1 || which > SIDES || !orion_sides[which].is_open) return 0;
    if (orion_side_ends) orion_side_ends((int)which);
    if (display) pXDestroyWindow(display, (XID)orion_sides[which].handle), pXFlush(display);
    orion_sides[which] = (side_window){0};
    return 1;
}

/* What is only of the window itself. 1 when that is all. */
static int side_event(int n, XEvent *e) {
    side_window *s = &orion_sides[n];
    XID other;
    switch (e->type) {
    case VisibilityNotify: s->hidden = e->seen.state == 2; return 1;
    case UnmapNotify: s->hidden = 1; return 1;
    case MapNotify: s->hidden = 0; return 1;
    case ConfigureNotify:
        s->wide = e->configure.width, s->high = e->configure.height;
        pXTranslateCoordinates(display, (XID)s->handle, pXDefaultRootWindow(display), 0, 0, &s->x, &s->y, &other);
        return 1;
    case ClientMessage:
        if ((XID)e->client.data[0] == delete_message) s->shut = 1;
        return 1;
    case PropertyNotify: return 1;
    }
    return 0;
}

static void read_event(XEvent *e) {
    XInputEvent *in = &e->input;
    /* Another keyboard was chosen. */
    if (e->type == MappingNotify) pXRefreshKeyboardMapping(e);
    int n = e->any.window == window ? 0 : side_of(e->any.window);
    /* One that has just been ended still tells. */
    if (!n && e->any.window != window && e->type != SelectionRequest && e->type != SelectionNotify) return;
    if (n && side_event(n, e)) return;
    if (e->type == KeyPress || e->type == KeyRelease || e->type == ButtonPress || e->type == ButtonRelease || e->type == MotionNotify) side_place(n, &in->x, &in->y);
    switch (e->type) {
    case KeyPress:
        event_add(EV_KEY_DOWN, key_pressed_as(key_of_scan_x(in->code), in->state & 4, sign_of_key(in)), in->x, in->y);
        write_key(in);
        break;
    case KeyRelease:
        /* A key held down says release and press again at the same moment. */
        if (pXPending(display)) {
            XEvent next;
            pXPeekEvent(display, &next);
            if (next.type == KeyPress && next.input.time == in->time && next.input.code == in->code) {
                pXNextEvent(display, &next);
                write_key(&next.input);
                break;
            }
        }
        event_add(EV_KEY_UP, key_let_go(key_of_scan_x(in->code)), in->x, in->y);
        break;
    case ButtonPress:
        if (in->code >= 4 && in->code <= 7)
            event_add(EV_WHEEL, 0, in->code == 6 ? -120 : in->code == 7 ? 120 : 0, in->code == 4 ? 120 : in->code == 5 ? -120 : 0);
        else if (n || !pulls(in)) event_add(EV_MOUSE_DOWN, in->code == 2 ? 3 : in->code == 3 ? 2 : (int)in->code, in->x, in->y);
        break;
    case ButtonRelease:
        if (in->code < 4 || in->code > 7) event_add(EV_MOUSE_UP, in->code == 2 ? 3 : in->code == 3 ? 2 : (int)in->code, in->x, in->y);
        break;
    case MotionNotify:
        if (kept_now || (!n && drags(in))) break;
        if (!n && top_high > 0) point_at_edge(in->x, in->y);
        event_add(EV_MOUSE_MOVE, 0, in->x, in->y);
        break;
    case PropertyNotify: if (e->property.name == named("_NET_WM_STATE")) look_at_state(); break;
    case VisibilityNotify: hidden = e->seen.state == 2; break; /* wholly behind others */
    case UnmapNotify: hidden = 1; break;
    case MapNotify: hidden = 0; break;
    case FocusIn: in_front = 1; event_add(EV_FOCUS, 0, 0, 0); break;
    case FocusOut: in_front = 0; event_add(EV_BLUR, 0, 0, 0); break;
    case ConfigureNotify:
        if (e->configure.width != width || e->configure.height != height) {
            width = e->configure.width;
            height = e->configure.height;
            event_add(EV_RESIZE, 0, width, height);
        }
        break;
    case SelectionRequest: give_copied(&e->request); break;
    case SelectionNotify: take_pasted(&e->selection); break;
    case ClientMessage:
        if ((XID)e->client.data[0] == delete_message) {
            event_add(EV_CLOSE, 0, 0, 0);
            still_open = 0;
        }
        break;
    }
}

/* A mouse that is kept is hidden and put back in the middle, and says only how it was moved. */
i64 wnd_keep_mouse(i64 on) {
    keeps = on != 0;
    return 0;
}

/* All screens side by side are one here. */
i64 wnd_screens(void) { return display != NULL; }
i64 wnd_screen_width(i64 i) { return display && i == 0 ? pXDisplayWidth(display, pXDefaultScreen(display)) : 0; }
i64 wnd_screen_height(i64 i) { return display && i == 0 ? pXDisplayHeight(display, pXDefaultScreen(display)) : 0; }
i64 wnd_screen(void) { return 0; }
i64 wnd_to_screen(i64 i) { (void)i; return 0; }

static int fills_screen;
i64 wnd_size(i64 wide, i64 high) {
    if (!display || wide < 1 || high < 1 || fills_screen || (wide == width && high == height)) return 0;
    pXResizeWindow(display, window, (unsigned)wide, (unsigned)high);
    pXFlush(display);
    return 0;
}

i64 wnd_ways(void) { return 2; }
/* The desktop does it when it is asked. */
i64 wnd_fill(i64 on) {
    if (!display) return 0;
    fills_screen = on != 0;
    tell_desktop("_NET_WM_STATE", on != 0, (long)named("_NET_WM_STATE_FULLSCREEN"), 0, 1, 0);
    return 0;
}

i64 wnd_mouse_is_kept(void) { return kept_now; }

static void look_with_mouse(void) {
    int keep = keeps && in_front;
    if (keep != kept_now) {
        XColor none = {0};
        static const char dot[1];
        XID empty = pXCreateBitmapFromData(display, window, dot, 1, 1);
        pXDefineCursor(display, window, keep ? pXCreatePixmapCursor(display, empty, empty, &none, &none, 0, 0) : 0);
    }
    if (keep) {
        XID root, sub;
        int rx, ry, x, y;
        unsigned mask;
        if (pXQueryPointer(display, window, &root, &sub, &rx, &ry, &x, &y, &mask) && (x != width / 2 || y != height / 2)) {
            if (kept_now) event_add(EV_LOOK, 0, x - width / 2, y - height / 2);
            pXWarpPointer(display, 0, window, 0, 0, 0, 0, width / 2, height / 2);
        }
    }
    if (kept_now && !keep) event_add(EV_MOUSE_MOVE, 0, width / 2, height / 2);
    kept_now = keep;
}

static void window_where(window_place *p) {
    XID other;
    int how;
    pXTranslateCoordinates(display, window, pXDefaultRootWindow(display), 0, 0, &p->x, &p->y, &other);
    p->wide = width;
    p->high = height;
    pXGetInputFocus(display, &other, &how);
    p->typed_in = other == window;
}

static void window_put(const window_place *p) {
    pXMoveResizeWindow(display, window, p->x, p->y, (unsigned)p->wide, (unsigned)p->high);
}

static void window_appear(const window_place *p) {
    /* The place asked for is that of the inside, whatever frame is put round it. */
    XSizeHints hints = {.flags = 1 | 2 | 512, .x = p->x, .y = p->y, .wide = p->wide, .high = p->high, .gravity = 10};
    pXSetWMNormalHints(display, window, &hints);
    /* A window that nobody has touched since time 0 is not given the keys. */
    long never = 0;
    if (!p->typed_in)
        pXChangeProperty(display, window, pXInternAtom(display, "_NET_WM_USER_TIME", 0), pXInternAtom(display, "CARDINAL", 0), 32, 0,
                         (const unsigned char *)&never, 1);
    pXMapWindow(display, window);
    pXFlush(display);
}

/* ---- Pads ----
 * Linux tells every pad the same way, as events, and lets it shake. Those from Sony are taken as
 * they are (hidraw) where this one may, which is where Steam or the like has set it so: only then
 * can their light and triggers be told. A thread of its own does it all. */
static pthread_mutex_t pads_guard = PTHREAD_MUTEX_INITIALIZER;
static pthread_t pads_worker;
static int pads_pipe[2], pads_run;
static volatile int pads_over;
static void pads_lock(void) { pthread_mutex_lock(&pads_guard); }
static void pads_unlock(void) { pthread_mutex_unlock(&pads_guard); }
static void pads_wake(void) { if (pads_run && write(pads_pipe[1], "x", 1) < 0) return; }
static void phone_shakes(double strength, int ms) { (void)strength, (void)ms; }
static double pads_ms(void) {
    struct timespec now;
    clock_gettime(CLOCK_MONOTONIC, &now);
    return (double)now.tv_sec * 1000 + (double)now.tv_nsec / 1e6;
}

typedef struct {
    int file, raw, kind, effect;
    int later;                /* its right stick is Z and RZ, and the triggers have axes of their own */
    char name[300];
    struct input_absinfo ways[ABS_CNT];
    pad_now now;
    unsigned keys;
    double heard;
} pad_device;
static pad_device pad_devices[PADS];

#define HAS(bits, n) (bits[(n) / 8] >> ((n) % 8) & 1)

static double way_at(const pad_device *d, int code, int value) {
    double low = d->ways[code].minimum, high = d->ways[code].maximum;
    return high > low ? (value - low) / (high - low) : 0;
}

/* One event of a pad that Linux knows. 1 when all that happened at once has been said. */
static int pad_event(pad_device *d, int type, int code, int value) {
    pad_now *p = &d->now;
    if (type == EV_SYN && code == SYN_REPORT) {
        p->down = d->keys;
        if (p->pull[0] > 0.3) p->down |= 1u << B_L2;
        if (p->pull[1] > 0.3) p->down |= 1u << B_R2;
        sticks_down(p);
        return 1;
    }
    if (type == EV_KEY) {
        static const unsigned char keys[] = {B_SOUTH, B_EAST, 99, B_NORTH, B_WEST, 99, B_L1, B_R1, B_L2, B_R2, B_BACK, B_START, 99, B_L3, B_R3};
        int is = code >= BTN_SOUTH && code <= BTN_THUMBR ? keys[code - BTN_SOUTH] : code >= BTN_DPAD_UP && code <= BTN_DPAD_RIGHT ? B_UP + code - BTN_DPAD_UP : 99;
        /* Those made as an Xbox pad call X and Y north and west, by their letters. */
        if (d->kind != PAD_DUALSENSE && d->kind != PAD_DUALSHOCK && d->kind != PAD_SWITCH) is = is == B_NORTH ? B_WEST : is == B_WEST ? B_NORTH : is;
        if (is == 99) return 0;
        d->keys = value ? d->keys | 1u << is : d->keys & ~(1u << is);
    }
    if (type != EV_ABS) return 0;
    double at = way_at(d, code, value);
    if (code == ABS_X) p->stick[0] = at * 2 - 1;
    if (code == ABS_Y) p->stick[1] = 1 - at * 2;
    if (code == (d->later ? ABS_Z : ABS_RX)) p->stick[2] = at * 2 - 1;
    if (code == (d->later ? ABS_RZ : ABS_RY)) p->stick[3] = 1 - at * 2;
    if (code == (d->later ? ABS_BRAKE : ABS_Z)) p->pull[0] = at;
    if (code == (d->later ? ABS_GAS : ABS_RZ)) p->pull[1] = at;
    if (code == ABS_HAT0X) d->keys = (d->keys & ~(1u << B_LEFT | 1u << B_RIGHT)) | (value < 0 ? 1u << B_LEFT : value > 0 ? 1u << B_RIGHT : 0);
    if (code == ABS_HAT0Y) d->keys = (d->keys & ~(1u << B_UP | 1u << B_DOWN)) | (value < 0 ? 1u << B_UP : value > 0 ? 1u << B_DOWN : 0);
    return 0;
}

static int kind_of_maker(unsigned maker, unsigned which) {
    if (maker == 0x054C) return which == 0x0CE6 || which == 0x0DF2 ? PAD_DUALSENSE : PAD_DUALSHOCK;
    return maker == 0x045E ? PAD_XBOX : maker == 0x057E ? PAD_SWITCH : PAD_OTHER;
}

static void pad_takes(pad_device *d, int wireless) {
    pads_lock();
    int i = pad_free();
    if (i >= 0) {
        d->heard = pads_ms();
        pad_devices[i] = *d;
        pads[i] = (pad_slot){.now = d->now, .wireless = wireless};
    }
    pads_unlock();
    if (i < 0) close(d->file);
}

static void pad_closes(int i) {
    close(pad_devices[i].file);
    pads_lock();
    pad_devices[i] = (pad_device){0};
    pad_gone(i);
    pads_unlock();
}

static void pad_opens_raw(const char *name) {
    pad_device d = {.raw = 1, .file = open(name, O_RDWR | O_NONBLOCK | O_CLOEXEC)};
    struct hidraw_devinfo is;
    if (d.file < 0) return;
    int known = ioctl(d.file, HIDIOCGRAWINFO, &is) == 0 && (is.vendor & 0xFFFF) == 0x054C;
    unsigned which = known ? is.product & 0xFFFF : 0;
    if (which != 0x0CE6 && which != 0x0DF2 && which != 0x05C4 && which != 0x09CC && which != 0x0BA0) {
        close(d.file);
        return;
    }
    d.kind = kind_of_maker(0x054C, which);
    d.now = (pad_now){.kind = d.kind, .can = CAN_SHAKE | CAN_LIGHT, .battery = -1};
    strcpy(d.name, name);
    pad_takes(&d, is.bustype == BUS_BLUETOOTH);
}

static void pad_opens(const char *name, int raw_from_sony) {
    unsigned char keys[KEY_CNT / 8] = {0}, ways[ABS_CNT / 8] = {0}, forces[FF_CNT / 8 + 1] = {0};
    struct input_id is = {0};
    pad_device d = {.file = open(name, O_RDWR | O_NONBLOCK | O_CLOEXEC), .effect = -1};
    if (d.file < 0) return;
    ioctl(d.file, EVIOCGBIT(EV_KEY, sizeof keys), keys);
    ioctl(d.file, EVIOCGBIT(EV_ABS, sizeof ways), ways);
    ioctl(d.file, EVIOCGBIT(EV_FF, sizeof forces), forces);
    ioctl(d.file, EVIOCGID, &is);
    if (!HAS(keys, BTN_SOUTH) || !HAS(ways, ABS_X) || (raw_from_sony && is.vendor == 0x054C)) {
        close(d.file);
        return;
    }
    d.kind = kind_of_maker(is.vendor, is.product);
    d.later = HAS(ways, ABS_GAS) && HAS(ways, ABS_BRAKE);
    d.now = (pad_now){.kind = d.kind, .can = HAS(forces, FF_RUMBLE) ? CAN_SHAKE : 0, .battery = -1};
    for (int i = 0; i < ABS_CNT; i++)
        if (HAS(ways, i) && ioctl(d.file, EVIOCGABS(i), &d.ways[i]) == 0) pad_event(&d, EV_ABS, i, d.ways[i].value);
    strcpy(d.name, name);
    pad_takes(&d, 0);
}

static void pads_in(const char *folder, const char *begins, int raw) {
    DIR *all = opendir(folder);
    struct dirent *e;
    char name[300];
    while (all && (e = readdir(all))) {
        if (strncmp(e->d_name, begins, strlen(begins))) continue;
        snprintf(name, sizeof name, "%s/%s", folder, e->d_name);
        int have = 0, sony = 0;
        for (int i = 0; i < PADS; i++) have |= !strcmp(pad_devices[i].name, name), sony |= pad_devices[i].raw;
        if (!have && raw) pad_opens_raw(name);
        if (!have && !raw) pad_opens(name, sony);
    }
    if (all) closedir(all);
}

/* A new device comes as a file, and a moment later one may open it: so the folders are looked
 * through a few times after they have changed, and not else. */
static void pads_look(void) {
    static struct timespec before[2];
    static int looks = 3;
    struct stat now[2] = {0};
    stat("/dev", &now[0]);
    stat("/dev/input", &now[1]);
    for (int i = 0; i < 2; i++) {
        if (now[i].st_mtim.tv_sec != before[i].tv_sec || now[i].st_mtim.tv_nsec != before[i].tv_nsec) looks = 3;
        before[i] = now[i].st_mtim;
    }
    if (looks-- <= 0) {
        looks = 0;
        return;
    }
    pads_in("/dev", "hidraw", 1);
    /* What could not be opened as it is a moment ago is not taken twice. */
    for (int i = 0, raw = 0; i < 2 * PADS; i++) {
        raw |= pad_devices[i % PADS].raw;
        if (i >= PADS && raw && !pad_devices[i % PADS].raw && (pad_devices[i % PADS].kind == PAD_DUALSENSE || pad_devices[i % PADS].kind == PAD_DUALSHOCK)) pad_closes(i % PADS);
    }
    pads_in("/dev/input", "event", 0);
}

static void pad_sends(int i, const pad_do *what) {
    pad_device *d = &pad_devices[i];
    if (d->raw) {
        unsigned char out[78];
        int n = pad_writes(what, d->kind, pads[i].wireless, pads[i].turn_no, out);
        if (write(d->file, out, (size_t)n) < 0) return;
        return;
    }
    if (!(d->now.can & CAN_SHAKE)) return;
    /* It is stopped by what is sent after it. */
    struct ff_effect shake = {.type = FF_RUMBLE, .id = (short)d->effect, .replay = {.length = 60000},
                              .u.rumble = {(unsigned short)(what->deep * 257), (unsigned short)(what->fine * 257)}};
    int go = what->deep || what->fine;
    if (go && ioctl(d->file, EVIOCSFF, &shake) < 0) return;
    if (go) d->effect = shake.id;
    struct input_event play = {.type = EV_FF, .code = (unsigned short)d->effect, .value = go};
    if (d->effect >= 0 && write(d->file, &play, sizeof play) < 0) return;
}

/* Sends what is news, and answers when it changes again by itself. */
static double pads_send(void) {
    double soonest = 0;
    for (int i = 0; i < PADS; i++) {
        pad_do what;
        double until;
        pads_lock();
        int news = pad_has_news(&pads[i], pads_ms(), &what, &until);
        pads_unlock();
        if (news) pad_sends(i, &what);
        if (until && (!soonest || until < soonest)) soonest = until;
    }
    return soonest;
}

/* What has come from one pad. 0 when it is gone. */
static int pad_hears(int i) {
    pad_device *d = &pad_devices[i];
    unsigned char said[128];
    struct input_event e;
    ssize_t n;
    while ((n = d->raw ? read(d->file, said, sizeof said) : read(d->file, &e, sizeof e)) > 0) {
        pad_now is = d->now;
        double now = pads_ms();
        if (d->raw ? !pad_reads(&is, d->kind, pads[i].wireless, said, (int)n) : !pad_event(d, e.type, e.code, e.value)) continue;
        if (!d->raw) is = d->now;
        pads_lock();
        pad_said(i, &is, now - d->heard);
        pads_unlock();
        d->heard = now;
    }
    return n < 0 && (errno == EAGAIN || errno == EINTR);
}

static void *pads_work(void *unused) {
    (void)unused;
    double look_at = 0;
    while (!pads_over) {
        if (pads_ms() >= look_at) pads_look(), look_at = pads_ms() + 1500;
        double until = pads_send(), wait = (until && until < look_at ? until : look_at) - pads_ms();
        struct pollfd on[PADS + 1] = {{.fd = pads_pipe[0], .events = POLLIN}};
        int which[PADS + 1], n = 1;
        for (int i = 0; i < PADS; i++) if (pad_devices[i].name[0]) which[n] = i, on[n++] = (struct pollfd){.fd = pad_devices[i].file, .events = POLLIN};
        poll(on, (nfds_t)n, wait < 1 ? 1 : (int)wait);
        char many[64];
        if (on[0].revents && read(pads_pipe[0], many, sizeof many) < 0) continue;
        for (int k = 1; k < n; k++) if (on[k].revents && !pad_hears(which[k])) pad_closes(which[k]);
    }
    /* Nothing shakes or pushes back when the program is gone. */
    pads_lock();
    pads_in_front = 0;
    pads_unlock();
    pads_send();
    return NULL;
}

static void pads_end(void) {
    if (!pads_run) return;
    pads_over = 1;
    pads_wake();
    pads_run = 0;
    pthread_join(pads_worker, NULL);
}

static void pads_begin(void) {
    if (pads_run || pads_over || pipe(pads_pipe)) return;
    fcntl(pads_pipe[0], F_SETFL, O_NONBLOCK);
    fcntl(pads_pipe[1], F_SETFL, O_NONBLOCK);
    pads_run = 1;
    if (pthread_create(&pads_worker, NULL, pads_work, NULL)) pads_run = 0;
    atexit(pads_end);
}

i64 wnd_pump(void) {
    if (!display) return 0;
    while (pXPending(display)) {
        XEvent e;
        pXNextEvent(display, &e);
        read_event(&e);
    }
    pads_tell(in_front);
    look_with_mouse();
    return goes_on();
}

i64 wnd_close(void) {
    still_open = 0;
    one_more = 0;
    pads_end();
    if (!display) return 0;
    for (int i = 1; i <= SIDES; i++) wnd_side_shut(i);
    pXDestroyWindow(display, window);
    pXCloseDisplay(display);
    display = NULL;
    window = 0;
    return 0;
}
