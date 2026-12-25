/* window_x11.c - the window on Linux, through X11 (or a Wayland desktop's own X).
 *
 * libX11 is loaded when a window is opened, so a program links without it and
 * building needs no headers: what is used of them is written out here.
 */
#include "screen.h"
#include <dlfcn.h>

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
typedef union { int type; XAnyEvent any; XInputEvent input; XConfigureEvent configure; XClientEvent client; XSelectionRequestEvent request; XSelectionEvent selection; long room[24]; } XEvent;
enum { KeyPress = 2, KeyRelease, ButtonPress, ButtonRelease, MotionNotify, FocusIn = 9, FocusOut, ConfigureNotify = 22, SelectionRequest = 30, SelectionNotify, ClientMessage = 33 };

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
    X(int, XPending, (Display *)) \
    X(int, XNextEvent, (Display *, XEvent *)) \
    X(int, XPeekEvent, (Display *, XEvent *)) \
    X(char *, XGetDefault, (Display *, const char *, const char *)) \
    X(int, XSetSelectionOwner, (Display *, XID, XID, unsigned long)) \
    X(int, XConvertSelection, (Display *, XID, XID, XID, XID, unsigned long)) \
    X(int, XSendEvent, (Display *, XID, int, long, XEvent *)) \
    X(int, XGetWindowProperty, (Display *, XID, XID, long, long, int, XID, XID *, int *, unsigned long *, unsigned long *, unsigned char **)) \
    X(int, XFree, (void *)) \
    X(int, XLookupString, (XInputEvent *, char *, int, XID *, void *))
#define DECLARE(answer, name, params) static answer (*p##name) params;
X_FUNCTIONS(DECLARE)

static Display *display;
static XID window, delete_message;
static int width, height, still_open;
static double scale = 1;
static const char *says = "";
#include "screen_events.h"
static int keeps, kept_now, in_front;

/* X counts keys from 8, and the ones a PC got later have numbers of their own. */
static int key_of_scan_x(unsigned code) {
    static const unsigned char later[] = {KEY_PAD_ENTER, KEY_RIGHT_CONTROL, KEY_PAD_DIVIDE, 0, KEY_RIGHT_ALT, 0, KEY_HOME, KEY_UP, KEY_PAGE_UP,
                                          KEY_LEFT, KEY_RIGHT, KEY_END, KEY_DOWN, KEY_PAGE_DOWN, KEY_INSERT, KEY_DELETE};
    int scan = (int)code - 8;
    if (scan >= 96 && scan < 96 + (int)sizeof later) return later[scan - 96];
    return scan == 125 || scan == 126 ? KEY_SUPER : key_of_scan(scan);
}

const char *wnd_says(void) { return orion_text_from_c(says); }
void *wnd_handle(int which) { return which ? (void *)window : (void *)display; }
i64 wnd_width(void) { return width; }
i64 wnd_height(void) { return height; }
double wnd_scale(void) { return scale; }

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
    /* keys, buttons, moves, size, focus */
    pXSelectInput(display, window, 1 | 2 | 4 | 8 | 64 | (1 << 17) | (1 << 21));
    delete_message = pXInternAtom(display, "WM_DELETE_WINDOW", 0);
    pXSetWMProtocols(display, window, &delete_message, 1);
    wnd_title(title);
    window_place old;
    if (!follow_takes_over(&old)) pXMapWindow(display, window);
    else {
        width = old.wide;
        height = old.high;
        pXMoveResizeWindow(display, window, old.x, old.y, (unsigned)width, (unsigned)height);
    }
    pXFlush(display);
    still_open = 1;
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
static XID named(const char *name) { return pXInternAtom(display, name, 0); }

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

/* What a key writes, or what it asks for together with ctrl. */
static void write_key(XInputEvent *in) {
    char latin[16];
    int n = pXLookupString(in, latin, sizeof latin, NULL, NULL);
    for (int i = 0; i < n; i++) {
        unsigned c = (unsigned char)latin[i];
        if (c >= 32 && c != 127) event_text(c);
        else if (c == 22) pXConvertSelection(display, named("CLIPBOARD"), named("UTF8_STRING"), named("ORION_PASTED"), window, in->time);
        else event_command(c);
    }
}

static void read_event(XEvent *e) {
    XInputEvent *in = &e->input;
    switch (e->type) {
    case KeyPress:
        event_add(EV_KEY_DOWN, key_of_scan_x(in->code), in->x, in->y);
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
        event_add(EV_KEY_UP, key_of_scan_x(in->code), in->x, in->y);
        break;
    case ButtonPress:
        if (in->code >= 4 && in->code <= 7)
            event_add(EV_WHEEL, 0, in->code == 6 ? -120 : in->code == 7 ? 120 : 0, in->code == 4 ? 120 : in->code == 5 ? -120 : 0);
        else event_add(EV_MOUSE_DOWN, in->code == 2 ? 3 : in->code == 3 ? 2 : (int)in->code, in->x, in->y);
        break;
    case ButtonRelease:
        if (in->code < 4 || in->code > 7) event_add(EV_MOUSE_UP, in->code == 2 ? 3 : in->code == 3 ? 2 : (int)in->code, in->x, in->y);
        break;
    case MotionNotify: if (!kept_now) event_add(EV_MOUSE_MOVE, 0, in->x, in->y); break;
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

/* The desktop does it when it is asked. */
i64 wnd_fill(i64 on) {
    if (!display) return 0;
    XEvent ask = {0};
    ask.client = (XClientEvent){.any = {.type = ClientMessage, .display = display, .window = window}, .type = named("_NET_WM_STATE"), .format = 32,
                                .data = {on != 0, (long)named("_NET_WM_STATE_FULLSCREEN"), 0, 1}};
    pXSendEvent(display, pXDefaultRootWindow(display), 0, (1 << 19) | (1 << 20), &ask);
    pXFlush(display);
    return 0;
}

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

i64 wnd_pump(void) {
    if (!display) return 0;
    while (pXPending(display)) {
        XEvent e;
        pXNextEvent(display, &e);
        read_event(&e);
    }
    look_with_mouse();
    return still_open;
}

i64 wnd_close(void) {
    still_open = 0;
    if (!display) return 0;
    pXDestroyWindow(display, window);
    pXCloseDisplay(display);
    display = NULL;
    window = 0;
    return 0;
}
