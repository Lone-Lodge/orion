/* window_android.c - the window on Android, and the app round it.
 *
 * An app is a library that the system's own NativeActivity loads, so there is no Java in
 * it. The system calls from its thread, and the program runs on one of its own, begun here:
 * what the system tells is left under `lock`, and `wnd_pump` takes it. So a program that loads
 * for ten seconds still answers the system, which else offers to close it.
 *
 * What the program prints goes to `adb logcat -s orion` and to log.txt among the app's files. When
 * it stops by a mistake a box says why.
 */
#include "screen.h"
#include <android/asset_manager.h>
#include <android/configuration.h>
#include <android/input.h>
#include <android/keycodes.h>
#include <android/log.h>
#include <android/looper.h>
#include <android/native_activity.h>
#include <android/native_window.h>
#include <android/window.h>
#include <dlfcn.h>
#include <jni.h>
#include <pthread.h>
#include <sys/stat.h>
#include <time.h>
#include <unistd.h>

extern int main(int argc, char **argv);
extern void (*orion_stopping)(void);   /* orion_rt.c: called where no exit is */

static ANativeActivity *app;
static pthread_mutex_t lock = PTHREAD_MUTEX_INITIALIZER;
static pthread_cond_t news = PTHREAD_COND_INITIALIZER;
static ANativeWindow *window, *window_next;   /* what is drawn in, and what the system has given */
static int ended, resting = 1, in_front, in_front_next, window_taken;
static pthread_t player;
static int width, height, still_open;
static double scale = 1;
static const char *says = "";
#include "screen_events.h"

/* ---- What the program asks ---- */
const char *wnd_says(void) { return orion_text_from_c(says); }
void *wnd_handle(int which) { return which ? window : NULL; }
i64 wnd_width(void) { return width; }
i64 wnd_height(void) { return height; }
double wnd_scale(void) { return scale; }
i64 wnd_title(const char *title) { (void)title; return 0; }
i64 wnd_copy(const char *text) { (void)text; return 0; }
i64 wnd_keep_mouse(i64 on) { (void)on; return 0; }
/* It always has the whole screen. */
i64 wnd_fill(i64 on) { (void)on; return 0; }
static void window_where(window_place *p) { (void)p; }
static void window_appear(const window_place *p) { (void)p; }

/* The size may change without a word, when the telephone is turned. */
static void look_at_size(void) {
    int w = ANativeWindow_getWidth(window), h = ANativeWindow_getHeight(window);
    if (w <= 0 || h <= 0 || (w == width && h == height)) return;
    width = w;
    height = h;
    event_add(EV_RESIZE, 0, w, h);
}

/* Takes what the system has left. While the app is not seen the program stands still here,
 * and takes nothing of the battery. */
static void take_news(void) {
    pthread_mutex_lock(&lock);
    for (;;) {
        if (window != window_next) {
            if (window) ANativeWindow_release(window);
            window = window_next;
            if (window) ANativeWindow_acquire(window);
        }
        window_taken = 1;
        pthread_cond_broadcast(&news);
        if (window && !resting) break;
        pthread_cond_wait(&news, &lock);
    }
    if (in_front != in_front_next) event_add((in_front = in_front_next) ? EV_FOCUS : EV_BLUR, 0, 0, 0);
    pthread_mutex_unlock(&lock);
    look_at_size();
}

i64 wnd_open(const char *title, i64 wide, i64 high) {
    (void)title, (void)wide, (void)high;
    if (!app) return says = "a window can only be opened in an app", 0;
    AConfiguration *is = AConfiguration_new();
    AConfiguration_fromAssetManager(is, app->assetManager);
    int dots = AConfiguration_getDensity(is);
    AConfiguration_delete(is);
    if (dots > 0 && dots < 0xfffe) scale = dots / 160.0;
    take_news();
    still_open = 1;
    return 1;
}

/* ---- Fingers, keys and pads, on the system's thread ---- */

/* What was done and `wnd_pump` has not taken: an event, what is down on a pad, or its sticks
 * in thousandths. A finger that moves on is one move. */
typedef struct { enum { DONE_EVENT, DONE_PADS, DONE_STICKS } what; int a[4]; } deed;
static deed deeds[512];
static int deed_count;

static void done(int what, int a, int b, int c, int d) {
    pthread_mutex_lock(&lock);
    if (deed_count && what == DONE_EVENT && a == EV_FINGER_MOVE)
        for (int i = deed_count - 1; i >= 0 && deeds[i].what == DONE_EVENT && deeds[i].a[0] == a; i--)
            if (deeds[i].a[1] == b) {
                deeds[i] = (deed){what, {a, b, c, d}};
                pthread_mutex_unlock(&lock);
                return;
            }
    if (deed_count == 512) memmove(deeds, deeds + 1, sizeof deeds - sizeof *deeds), deed_count--;
    deeds[deed_count++] = (deed){what, {a, b, c, d}};
    pthread_mutex_unlock(&lock);
}

/* Every finger has a number from 1 while it is down. */
static int finger_id[10], finger_used[10];
static int finger_number(int id, int down) {
    for (int i = 0; i < 10; i++) if (finger_used[i] && finger_id[i] == id) return i + 1;
    for (int i = 0; down && i < 10; i++)
        if (!finger_used[i]) {
            finger_used[i] = 1;
            finger_id[i] = id;
            return i + 1;
        }
    return 0;
}

static void finger(int kind, int id, int x, int y) {
    int n = finger_number(id, kind == EV_FINGER_DOWN);
    if (!n) return;
    done(DONE_EVENT, kind, n, x, y);
    if (kind == EV_FINGER_UP) finger_used[n - 1] = 0;
}

static unsigned pads_down;

/* A pad's sticks, triggers and cross are told as places and not as keys. */
static void pad_moved(const AInputEvent *e) {
    double at[4] = {AMotionEvent_getAxisValue(e, AMOTION_EVENT_AXIS_X, 0), -AMotionEvent_getAxisValue(e, AMOTION_EVENT_AXIS_Y, 0),
                    AMotionEvent_getAxisValue(e, AMOTION_EVENT_AXIS_Z, 0), -AMotionEvent_getAxisValue(e, AMOTION_EVENT_AXIS_RZ, 0)};
    float x = AMotionEvent_getAxisValue(e, AMOTION_EVENT_AXIS_HAT_X, 0), y = AMotionEvent_getAxisValue(e, AMOTION_EVENT_AXIS_HAT_Y, 0);
    unsigned now = pads_down & ~(0xffu << 12);
    if (y < -0.5f) now |= 1u << 12;
    if (y > 0.5f) now |= 1u << 13;
    if (x < -0.5f) now |= 1u << 14;
    if (x > 0.5f) now |= 1u << 15;
    if (at[1] > 0.5) now |= 1u << 16;
    if (at[1] < -0.5) now |= 1u << 17;
    if (at[0] < -0.5) now |= 1u << 18;
    if (at[0] > 0.5) now |= 1u << 19;
    done(DONE_PADS, (int)(pads_down = now), 0, 0, 0);
    done(DONE_STICKS, (int)(at[0] * 1000), (int)(at[1] * 1000), (int)(at[2] * 1000), (int)(at[3] * 1000));
}

static void moved(const AInputEvent *e) {
    int what = AMotionEvent_getAction(e), kind = what & AMOTION_EVENT_ACTION_MASK;
    size_t which = (size_t)(what & AMOTION_EVENT_ACTION_POINTER_INDEX_MASK) >> AMOTION_EVENT_ACTION_POINTER_INDEX_SHIFT, n = AMotionEvent_getPointerCount(e);
    if (AInputEvent_getSource(e) & AINPUT_SOURCE_CLASS_JOYSTICK) {
        pad_moved(e);
        return;
    }
#define AT(i) AMotionEvent_getPointerId(e, i), (int)AMotionEvent_getX(e, i), (int)AMotionEvent_getY(e, i)
    if (kind == AMOTION_EVENT_ACTION_DOWN || kind == AMOTION_EVENT_ACTION_POINTER_DOWN) finger(EV_FINGER_DOWN, AT(which));
    else if (kind == AMOTION_EVENT_ACTION_UP || kind == AMOTION_EVENT_ACTION_POINTER_UP) finger(EV_FINGER_UP, AT(which));
    else if (kind == AMOTION_EVENT_ACTION_MOVE) for (size_t i = 0; i < n; i++) finger(EV_FINGER_MOVE, AT(i));
    else if (kind == AMOTION_EVENT_ACTION_CANCEL) for (size_t i = 0; i < n; i++) finger(EV_FINGER_UP, AT(i));
    else if (kind == AMOTION_EVENT_ACTION_HOVER_MOVE) done(DONE_EVENT, EV_MOUSE_MOVE, 0, (int)AMotionEvent_getX(e, 0), (int)AMotionEvent_getY(e, 0));
    else if (kind == AMOTION_EVENT_ACTION_SCROLL)
        done(DONE_EVENT, EV_WHEEL, 0, (int)(120 * AMotionEvent_getAxisValue(e, AMOTION_EVENT_AXIS_HSCROLL, 0)), (int)(120 * AMotionEvent_getAxisValue(e, AMOTION_EVENT_AXIS_VSCROLL, 0)));
#undef AT
}

/* 1 when it was one for the program. The volume is the system's. */
static int key_pressed(const AInputEvent *e) {
    /* In the order of `key_names` in orbs/window: south east west north l1 r1 l2 r2 back start l3 r3, and the cross. */
    static const int pad[] = {AKEYCODE_BUTTON_A, AKEYCODE_BUTTON_B, AKEYCODE_BUTTON_X, AKEYCODE_BUTTON_Y, AKEYCODE_BUTTON_L1, AKEYCODE_BUTTON_R1, AKEYCODE_BUTTON_L2,
                              AKEYCODE_BUTTON_R2, AKEYCODE_BUTTON_SELECT, AKEYCODE_BUTTON_START, AKEYCODE_BUTTON_THUMBL, AKEYCODE_BUTTON_THUMBR};
    int code = AKeyEvent_getKeyCode(e), down = AKeyEvent_getAction(e) == AKEY_EVENT_ACTION_DOWN, key;
    for (int i = 0; i < 12; i++)
        if (code == pad[i]) {
            pads_down = down ? pads_down | 1u << i : pads_down & ~(1u << i);
            done(DONE_PADS, (int)pads_down, 0, 0, 0);
            return 1;
        }
    if (code == AKEYCODE_VOLUME_UP || code == AKEYCODE_VOLUME_DOWN || code == AKEYCODE_VOLUME_MUTE || code == AKEYCODE_POWER) return 0;
    /* The way back is what escape is on a computer. */
    if (code == AKEYCODE_BACK) key = KEY_ESCAPE;
    else key = key_of_evdev(AKeyEvent_getScanCode(e));
    if (!key) return 0;
    done(DONE_EVENT, down ? EV_KEY_DOWN : EV_KEY_UP, key, 0, 0);
    return 1;
}

static int take_input(int from, int events, void *queue) {
    (void)from, (void)events;
    AInputEvent *e;
    while (AInputQueue_getEvent(queue, &e) >= 0) {
        if (AInputQueue_preDispatchEvent(queue, e)) continue;
        int mine = 1;
        if (AInputEvent_getType(e) == AINPUT_EVENT_TYPE_MOTION) moved(e);
        else mine = key_pressed(e);
        AInputQueue_finishEvent(queue, e, mine);
    }
    return 1;
}

i64 wnd_pump(void) {
    static deed now[512];
    static int mouse, down;   /* the finger that is the mouse too, the one that came down alone, and how many are */
    if (!still_open) return 0;
    take_news();
    pthread_mutex_lock(&lock);
    int n = deed_count;
    memcpy(now, deeds, (size_t)n * sizeof *now);
    deed_count = 0;
    pthread_mutex_unlock(&lock);
    for (int i = 0; i < n; i++) {
        const int *a = now[i].a;
        if (now[i].what == DONE_PADS) event_pads((unsigned)a[0]);
        else if (now[i].what == DONE_STICKS) event_sticks((double[]){a[0] / 1000.0, a[1] / 1000.0, a[2] / 1000.0, a[3] / 1000.0});
        else event_add(a[0], a[1], a[2], a[3]);
        if (now[i].what != DONE_EVENT || a[0] < EV_FINGER_DOWN || a[0] > EV_FINGER_UP) continue;
        if (a[0] == EV_FINGER_DOWN && !down++) mouse = a[1];
        if (a[0] == EV_FINGER_UP) down--;
        if (a[1] != mouse) continue;
        event_add(EV_MOUSE_MOVE, 0, a[2], a[3]);
        if (a[0] != EV_FINGER_MOVE) event_add(a[0] == EV_FINGER_DOWN ? EV_MOUSE_DOWN : EV_MOUSE_UP, 1, a[2], a[3]);
        if (a[0] == EV_FINGER_UP) mouse = 0;
    }
    return still_open;
}

/* A telephone gives a program that rests between its pictures a slow core, and then the picture
 * that has much to do comes late. So it is told how long each took and how long it may take: a
 * turn of a screen that shows 120 a second. Android 13 and later; before that nothing is said. */
void wnd_worked(double ms) {
    typedef void *(*manager_of)(void);
    typedef void *(*session_of)(void *manager, const int32_t *threads, size_t count, int64_t wanted);
    static int (*tell_of)(void *session, int64_t took);
    static void *session;
    static int asked;
    if (!asked) {
        asked = 1;
        void *lib = dlopen("libandroid.so", RTLD_NOW);
        manager_of manager = lib ? (manager_of)dlsym(lib, "APerformanceHint_getManager") : NULL;
        session_of begin = lib ? (session_of)dlsym(lib, "APerformanceHint_createSession") : NULL;
        tell_of = lib ? (int (*)(void *, int64_t))dlsym(lib, "APerformanceHint_reportActualWorkDuration") : NULL;
        int32_t me = gettid();
        if (manager && begin && tell_of && manager()) session = begin(manager(), &me, 1, 8333333);
    }
    /* A program that has rested did not work all that time. */
    if (session && ms > 0 && ms < 100) tell_of(session, (int64_t)(ms * 1e6));
}

i64 wnd_close(void) {
    still_open = 0;
    return 0;
}

/* ---- What it prints, and why it stopped ---- */
static char said[4096];
static int said_length, box_pipe[2];

static void *listen(void *from) {
    char part[512], line[1024];
    int n, held = 0;
    FILE *log = fopen("log.txt", "w");
    while ((n = (int)read((int)(intptr_t)from, part, sizeof part)) > 0) {
        if (log) fwrite(part, 1, (size_t)n, log), fflush(log);
        pthread_mutex_lock(&lock);
        if (said_length + n > (int)sizeof said - 1) {
            int keep = (int)sizeof said - 1 - n;
            memmove(said, said + said_length - keep, (size_t)keep);
            said_length = keep;
        }
        memcpy(said + said_length, part, (size_t)n);
        said[said_length += n] = 0;
        pthread_mutex_unlock(&lock);
        for (int i = 0; i < n; i++) {
            if (part[i] != '\n' && held < (int)sizeof line - 1) {
                line[held++] = part[i];
                continue;
            }
            line[held] = 0;
            __android_log_write(ANDROID_LOG_INFO, "orion", line);
            held = 0;
        }
    }
    return NULL;
}

/* On the system's thread, the only one that may show a box. */
static int show_box(int from, int events, void *unused) {
    (void)events, (void)unused;
    char any;
    if (read(from, &any, 1) != 1) return 1;
    char why[1200] = "";
    pthread_mutex_lock(&lock);
    /* The runtime's own words begin its last lines, "orion: list index 7 out of range". */
    for (const char *at = said; at; at = strchr(at, '\n')) {
        if (*at == '\n') at++;
        if (!strncmp(at, "orion: ", 7) || !strncmp(at, "[orion] FATAL", 13)) snprintf(why, sizeof why, "%.1000s", at);
    }
    pthread_mutex_unlock(&lock);
    if (!why[0]) {
        ANativeActivity_finish(app);
        return 1;
    }
    /* Java takes a UTF-8 of its own, so what is not plain is left out. */
    for (char *c = why; *c; c++) if ((unsigned char)*c > 126) *c = '?';
    JNIEnv *env = app->env;
#define J(name, ...) (*env)->name(env, __VA_ARGS__)
    jclass kind = J(FindClass, "android/app/AlertDialog$Builder");
    jobject box = J(NewObject, kind, J(GetMethodID, kind, "<init>", "(Landroid/content/Context;)V"), app->clazz);
    J(CallObjectMethod, box, J(GetMethodID, kind, "setMessage", "(Ljava/lang/CharSequence;)Landroid/app/AlertDialog$Builder;"), J(NewStringUTF, why));
    J(CallObjectMethod, box, J(GetMethodID, kind, "show", "()Landroid/app/AlertDialog;"));
    if ((*env)->ExceptionCheck(env)) (*env)->ExceptionClear(env), ANativeActivity_finish(app);
    return 1;
}

/* The program is over: its thread ends in here, and the app when it is closed. */
static void over(void) {
    static int once;
    if (once++ || !pthread_equal(pthread_self(), player)) return;
    fflush(NULL);
    usleep(200000);   /* `listen` reads the last of it */
    ended = 1;
    if (write(box_pipe[1], "x", 1) == 1) for (;;) pause();
}

/* ---- The app ---- */

/* The game's files lie in the package, where fopen does not reach. They are put among the
 * app's own when a new version is started for the first time; `files.txt` names them. */
static int put_file(const char *name) {
    AAsset *from = AAssetManager_open(app->assetManager, name, AASSET_MODE_STREAMING);
    char part[65536];
    int n = -1;
    if (!from) return 0;
    for (char *at = strchr(name, '/'); at; at = strchr(at + 1, '/')) {
        snprintf(part, sizeof part, "%.*s", (int)(at - name), name);
        mkdir(part, 0700);
    }
    FILE *to = fopen(name, "wb");
    while (to && (n = AAsset_read(from, part, sizeof part)) > 0) if (fwrite(part, 1, (size_t)n, to) != (size_t)n) break;
    if (to && fclose(to)) n = -1;
    AAsset_close(from);
    return n == 0;
}

static void put_files(void) {
    AAsset *list = AAssetManager_open(app->assetManager, "files.txt", AASSET_MODE_BUFFER);
    if (!list) return;
    size_t size = (size_t)AAsset_getLength(list);
    char *names = malloc(size + 1), *old = calloc(1, size + 2);
    memcpy(names, AAsset_getBuffer(list), size);
    names[size] = 0;
    AAsset_close(list);
    /* Its first line is a sum of all that is in them, so the same list is the same files. */
    FILE *had = fopen(".files", "rb");
    size_t got = had ? fread(old, 1, size + 1, had) : 0;
    if (had) fclose(had);
    if (got != size || memcmp(old, names, size)) {
        int all = 1;
        char *rest, *whole = strdup(names);
        for (char *name = strtok_r(strchr(names, '\n'), "\n", &rest); name; name = strtok_r(NULL, "\n", &rest)) all &= put_file(name);
        if (all && (had = fopen(".files", "wb"))) fwrite(whole, 1, size, had), fclose(had);
        if (!all) fprintf(stderr, "orion: there was no room for the game's files\n"), exit(1);
        free(whole);
    }
    free(names);
    free(old);
}

static void *play(void *unused) {
    (void)unused;
    static char name[] = "game", *arguments[] = {name, NULL};
    atexit(over);
    orion_stopping = over;
    put_files();
    exit(main(1, arguments));
}

static void tell(void) { pthread_cond_broadcast(&news); }
#define TOLD(line) do { pthread_mutex_lock(&lock); line; tell(); pthread_mutex_unlock(&lock); } while (0)

/* All of the screen, also under the bars, which come back for a moment when one swipes. */
static void fill_screen(void) {
    JNIEnv *env = app->env;
    jobject frame = J(CallObjectMethod, app->clazz, J(GetMethodID, J(GetObjectClass, app->clazz), "getWindow", "()Landroid/view/Window;"));
    jobject view = J(CallObjectMethod, frame, J(GetMethodID, J(GetObjectClass, frame), "getDecorView", "()Landroid/view/View;"));
    J(CallVoidMethod, view, J(GetMethodID, J(GetObjectClass, view), "setSystemUiVisibility", "(I)V"), 0x1000 | 0x400 | 0x200 | 0x100 | 0x4 | 0x2);
    if ((*env)->ExceptionCheck(env)) (*env)->ExceptionClear(env);
}

static void on_window(ANativeActivity *a, ANativeWindow *w) { (void)a; TOLD(window_next = w); }
static void on_window_gone(ANativeActivity *a, ANativeWindow *w) {
    (void)a, (void)w;
    /* The program holds on to the old one until it sees this, which may be after a long
     * piece of work. Drawing in it then gives an error and no harm, so the wait is short. */
    struct timespec until;
    clock_gettime(CLOCK_REALTIME, &until);
    until.tv_sec += 1;
    pthread_mutex_lock(&lock);
    window_next = NULL;
    window_taken = 0;
    tell();
    while (!window_taken && !ended && pthread_cond_timedwait(&news, &lock, &until) == 0) {}
    pthread_mutex_unlock(&lock);
}
static void on_input(ANativeActivity *a, AInputQueue *q) { (void)a; AInputQueue_attachLooper(q, ALooper_forThread(), 0, take_input, q); }
static void on_input_gone(ANativeActivity *a, AInputQueue *q) { (void)a; AInputQueue_detachLooper(q); }
static void on_focus(ANativeActivity *a, int has) {
    (void)a;
    if (has && ended) {   /* the box has been read */
        ANativeActivity_finish(app);
        return;
    }
    if (has) fill_screen();
    TOLD(in_front_next = has);
}
static void on_resume(ANativeActivity *a) { (void)a; TOLD(resting = 0); }
static void on_pause(ANativeActivity *a) { (void)a; TOLD(resting = 1); }
/* What a program keeps is kept for the whole process, so the next start is a new one. */
static void on_destroy(ANativeActivity *a) { (void)a; _exit(0); }

__attribute__((visibility("default"))) void ANativeActivity_onCreate(ANativeActivity *a, void *saved, size_t size) {
    (void)saved, (void)size;
    int out[2];
    app = a;
    a->callbacks->onNativeWindowCreated = on_window;
    a->callbacks->onNativeWindowDestroyed = on_window_gone;
    a->callbacks->onInputQueueCreated = on_input;
    a->callbacks->onInputQueueDestroyed = on_input_gone;
    a->callbacks->onWindowFocusChanged = on_focus;
    a->callbacks->onResume = on_resume;
    a->callbacks->onPause = on_pause;
    a->callbacks->onDestroy = on_destroy;
    ANativeActivity_setWindowFlags(a, AWINDOW_FLAG_FULLSCREEN | AWINDOW_FLAG_KEEP_SCREEN_ON, 0);
    mkdir(a->internalDataPath, 0700);
    if (chdir(a->internalDataPath) == 0) setenv("HOME", a->internalDataPath, 1);
    /* As on Linux: "sv_SE". */
    AConfiguration *is = AConfiguration_new();
    char tongue[6] = "";
    AConfiguration_fromAssetManager(is, a->assetManager);
    AConfiguration_getLanguage(is, tongue);
    AConfiguration_getCountry(is, tongue + 3);
    AConfiguration_delete(is);
    tongue[2] = tongue[3] ? '_' : 0;
    if (tongue[0]) setenv("LANG", tongue, 1);
    pthread_t listener;
    if (pipe(out) == 0) {
        dup2(out[1], 1);
        dup2(out[1], 2);
        setvbuf(stdout, NULL, _IOLBF, 0);
        setvbuf(stderr, NULL, _IONBF, 0);
        if (pthread_create(&listener, NULL, listen, (void *)(intptr_t)out[0]) == 0) pthread_detach(listener);
    }
    if (pipe(box_pipe) == 0) ALooper_addFd(ALooper_forThread(), box_pipe[0], 0, ALOOPER_EVENT_INPUT, show_box, NULL);
    /* As deep a stack as everywhere else. */
    pthread_attr_t how;
    pthread_attr_init(&how);
    pthread_attr_setstacksize(&how, 64 * 1024 * 1024);
    pthread_create(&player, &how, play, NULL);
}
