/* window_win.c - the window on Windows. */
#define UNICODE
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <windowsx.h>
#include "screen.h"
#pragma comment(lib, "user32.lib")
#pragma comment(lib, "gdi32.lib")

static HWND window;
static int width, height, still_open;
static double scale = 1;
static const char *says = "";
#include "screen_events.h"

const char *wnd_says(void) { return orion_text_from_c(says); }
void *wnd_handle(int which) { return which ? (void *)window : (void *)GetModuleHandleW(NULL); }
i64 wnd_width(void) { return width; }
i64 wnd_height(void) { return height; }
double wnd_scale(void) { return scale; }

static int key_of(LPARAM l) {
    int scan = (int)(l >> 16) & 0xFF;
    if (!(l & (1 << 24))) return key_of_scan(scan);
    switch (scan) {
    case 0x1C: return KEY_PAD_ENTER;
    case 0x1D: return KEY_RIGHT_CONTROL;
    case 0x35: return KEY_PAD_DIVIDE;
    case 0x38: return KEY_RIGHT_ALT;
    case 0x47: return KEY_HOME;
    case 0x48: return KEY_UP;
    case 0x49: return KEY_PAGE_UP;
    case 0x4B: return KEY_LEFT;
    case 0x4D: return KEY_RIGHT;
    case 0x4F: return KEY_END;
    case 0x50: return KEY_DOWN;
    case 0x51: return KEY_PAGE_DOWN;
    case 0x52: return KEY_INSERT;
    case 0x53: return KEY_DELETE;
    case 0x5B: case 0x5C: return KEY_SUPER;
    }
    return 0;
}

static int kept_now;

/* A game may load for seconds before its first picture. Until then its name stands in the
 * window, so that nobody takes it for one that never began. */
static int begun;
static void paint_name(HWND w) {
    PAINTSTRUCT paint;
    RECT all;
    wchar_t name[256];
    HDC on = BeginPaint(w, &paint);
    GetClientRect(w, &all);
    FillRect(on, &all, (HBRUSH)GetStockObject(BLACK_BRUSH));
    int n = GetWindowTextW(w, name, 250);
    wcscpy(name + n, L" ...");
    HFONT font = CreateFontW((int)(-28 * scale), 0, 0, 0, FW_NORMAL, 0, 0, 0, DEFAULT_CHARSET, 0, 0, CLEARTYPE_QUALITY, 0, L"Segoe UI");
    HGDIOBJ old = SelectObject(on, font);
    SetBkMode(on, TRANSPARENT);
    SetTextColor(on, RGB(220, 220, 220));
    DrawTextW(on, name, -1, &all, DT_CENTER | DT_VCENTER | DT_SINGLELINE);
    SelectObject(on, old);
    DeleteObject(font);
    EndPaint(w, &paint);
}

/* The clipboard as UTF-8. Another program may hold it for a moment, and then nothing is
 * pasted. */
static void paste(void) {
    if (!OpenClipboard(window)) return;
    HANDLE kept = GetClipboardData(CF_UNICODETEXT);
    const wchar_t *from = kept ? GlobalLock(kept) : NULL;
    if (from) {
        int n = WideCharToMultiByte(CP_UTF8, 0, from, -1, NULL, 0, NULL, NULL);
        char *text = n > 0 ? malloc((size_t)n) : NULL;
        if (text) {
            WideCharToMultiByte(CP_UTF8, 0, from, -1, text, n, NULL, NULL);
            event_paste(text, (size_t)n - 1);
            free(text);
        }
        GlobalUnlock(kept);
    }
    CloseClipboard();
}

i64 wnd_copy(const char *text) {
    int n = MultiByteToWideChar(CP_UTF8, 0, text, -1, NULL, 0);
    HGLOBAL kept = n > 0 && window ? GlobalAlloc(GMEM_MOVEABLE, (size_t)n * sizeof(wchar_t)) : NULL;
    if (!kept) return 0;
    MultiByteToWideChar(CP_UTF8, 0, text, -1, GlobalLock(kept), n);
    GlobalUnlock(kept);
    int done = 0;
    if (OpenClipboard(window)) {
        EmptyClipboard();
        done = SetClipboardData(CF_UNICODETEXT, kept) != NULL;
        CloseClipboard();
    }
    /* What was handed over is the system's from now on. */
    if (!done) GlobalFree(kept);
    return done;
}

static LRESULT CALLBACK on_message(HWND w, UINT message, WPARAM wp, LPARAM l) {
    int x = GET_X_LPARAM(l), y = GET_Y_LPARAM(l);
    static int buttons;
    static unsigned high;
    switch (message) {
    case WM_CLOSE:
        event_add(EV_CLOSE, 0, 0, 0);
        still_open = 0;
        return 0;
    case WM_SIZE:
        /* Put away in the taskbar it has no size, and the old one stays. */
        if (LOWORD(l) && HIWORD(l) && (LOWORD(l) != width || HIWORD(l) != height)) {
            width = LOWORD(l);
            height = HIWORD(l);
            event_add(EV_RESIZE, 0, width, height);
        }
        return 0;
    case WM_DPICHANGED: {
        RECT *to = (RECT *)l;
        scale = LOWORD(wp) / 96.0;
        SetWindowPos(w, NULL, to->left, to->top, to->right - to->left, to->bottom - to->top, SWP_NOZORDER | SWP_NOACTIVATE);
        return 0;
    }
    case WM_KEYDOWN: case WM_SYSKEYDOWN:
        if (!(l & (1 << 30))) event_add(EV_KEY_DOWN, key_of(l), 0, 0);
        /* Alt+F4 and the like are for the system. */
        if (message == WM_SYSKEYDOWN) break;
        return 0;
    case WM_KEYUP: case WM_SYSKEYUP:
        event_add(EV_KEY_UP, key_of(l), 0, 0);
        return 0;
    case WM_CHAR:
        if (wp >= 0xD800 && wp < 0xDC00) high = (unsigned)wp;
        else if (wp >= 0xDC00 && wp < 0xE000) event_text(0x10000 + ((high - 0xD800) << 10) + ((unsigned)wp - 0xDC00));
        else if (wp >= 32 && wp != 127) event_text((unsigned)wp);
        else if (wp == 22) paste();
        else event_command((unsigned)wp);
        return 0;
    case WM_MOUSEMOVE: if (!kept_now) event_add(EV_MOUSE_MOVE, 0, x, y); return 0;
    case WM_LBUTTONDOWN: case WM_RBUTTONDOWN: case WM_MBUTTONDOWN:
        if (!buttons++) SetCapture(w);
        event_add(EV_MOUSE_DOWN, message == WM_LBUTTONDOWN ? 1 : message == WM_RBUTTONDOWN ? 2 : 3, x, y);
        return 0;
    case WM_LBUTTONUP: case WM_RBUTTONUP: case WM_MBUTTONUP:
        if (buttons > 0 && !--buttons) ReleaseCapture();
        event_add(EV_MOUSE_UP, message == WM_LBUTTONUP ? 1 : message == WM_RBUTTONUP ? 2 : 3, x, y);
        return 0;
    case WM_MOUSEWHEEL: event_add(EV_WHEEL, 0, 0, GET_WHEEL_DELTA_WPARAM(wp)); return 0;
    case WM_MOUSEHWHEEL: event_add(EV_WHEEL, 0, GET_WHEEL_DELTA_WPARAM(wp), 0); return 0;
    case WM_SETFOCUS: event_add(EV_FOCUS, 0, 0, 0); return 0;
    case WM_KILLFOCUS:
        buttons = 0;
        event_add(EV_BLUR, 0, 0, 0);
        return 0;
    case WM_ERASEBKGND: return 1;
    case WM_PAINT:
        if (begun) break;
        paint_name(w);
        return 0;
    }
    return DefWindowProcW(w, message, wp, l);
}

static wchar_t *wide_text(const char *t) {
    static wchar_t out[512];
    if (!MultiByteToWideChar(CP_UTF8, 0, t, -1, out, 512)) out[0] = 0;
    return out;
}

/* Shows what stands in the window before the game does: seen first when its messages are taken. */
static void show_name(void) {
    InvalidateRect(window, NULL, FALSE);
    UpdateWindow(window);
    for (MSG m; PeekMessageW(&m, window, 0, 0, PM_REMOVE);) DispatchMessageW(&m);
    GdiFlush();
}

i64 wnd_title(const char *title) {
    if (!window) return 0;
    SetWindowTextW(window, wide_text(title));
    if (!begun) show_name();
    return 0;
}

/* A program asks LANG what people speak. Windows says it elsewhere. */
__attribute__((constructor)) static void tongue(void) {
    wchar_t wide[LOCALE_NAME_MAX_LENGTH];
    char name[LOCALE_NAME_MAX_LENGTH];
    if (getenv("LANG") || !GetUserDefaultLocaleName(wide, LOCALE_NAME_MAX_LENGTH)) return;
    if (WideCharToMultiByte(CP_UTF8, 0, wide, -1, name, sizeof name, NULL, NULL)) _putenv_s("LANG", name);
}

i64 wnd_open(const char *title, i64 wide, i64 high) {
    HMODULE user = GetModuleHandleW(L"user32.dll");
    /* Every pixel its own: each screen's scale is asked for, not faked. */
    BOOL (WINAPI *aware)(HANDLE) = (BOOL (WINAPI *)(HANDLE))(void *)GetProcAddress(user, "SetProcessDpiAwarenessContext");
    UINT (WINAPI *dpi_of)(HWND) = (UINT (WINAPI *)(HWND))(void *)GetProcAddress(user, "GetDpiForWindow");
    if (aware) aware((HANDLE)-4);
    WNDCLASSW kind = {0};
    kind.lpfnWndProc = on_message;
    kind.hInstance = GetModuleHandleW(NULL);
    kind.hCursor = LoadCursorW(NULL, (LPCWSTR)IDC_ARROW);
    kind.hIcon = LoadIconW(kind.hInstance, MAKEINTRESOURCEW(1));
    kind.lpszClassName = L"OrionWindow";
    RegisterClassW(&kind);
    window = CreateWindowExW(0, kind.lpszClassName, wide_text(title), WS_OVERLAPPEDWINDOW, CW_USEDEFAULT, CW_USEDEFAULT, (int)wide, (int)high, NULL, NULL, kind.hInstance, NULL);
    if (!window) return says = "Windows would not open a window", 0;
    if (dpi_of && dpi_of(window)) scale = dpi_of(window) / 96.0;
    /* The size asked for is that of the inside. */
    RECT inside = {0, 0, (LONG)((double)wide * scale), (LONG)((double)high * scale)}, outside = inside;
    AdjustWindowRect(&outside, WS_OVERLAPPEDWINDOW, FALSE);
    SetWindowPos(window, NULL, 0, 0, outside.right - outside.left, outside.bottom - outside.top, SWP_NOMOVE | SWP_NOZORDER);
    window_place old;
    if (follow_takes_over(&old)) SetWindowPos(window, NULL, old.x, old.y, old.wide, old.high, SWP_NOZORDER | SWP_NOACTIVATE);
    else ShowWindow(window, SW_SHOW);
    GetClientRect(window, &inside);
    width = inside.right;
    height = inside.bottom;
    still_open = 1;
    show_name();
    return 1;
}

/* The frame is taken away and the window laid over all of the screen it stands on. */
i64 wnd_fill(i64 on) {
    static WINDOWPLACEMENT before;
    if (!window) return 0;
    LONG_PTR style = GetWindowLongPtrW(window, GWL_STYLE);
    int fills = !(style & WS_CAPTION);
    if (fills == (on != 0)) return 0;
    if (on) {
        MONITORINFO screen = {.cbSize = sizeof screen};
        before.length = sizeof before;
        GetWindowPlacement(window, &before);
        GetMonitorInfoW(MonitorFromWindow(window, MONITOR_DEFAULTTONEAREST), &screen);
        RECT r = screen.rcMonitor;
        SetWindowLongPtrW(window, GWL_STYLE, style & ~(LONG_PTR)WS_OVERLAPPEDWINDOW);
        SetWindowPos(window, HWND_TOP, r.left, r.top, r.right - r.left, r.bottom - r.top, SWP_FRAMECHANGED | SWP_NOOWNERZORDER);
    } else {
        SetWindowLongPtrW(window, GWL_STYLE, style | WS_OVERLAPPEDWINDOW);
        SetWindowPlacement(window, &before);
        SetWindowPos(window, NULL, 0, 0, 0, 0, SWP_NOMOVE | SWP_NOSIZE | SWP_NOZORDER | SWP_FRAMECHANGED);
    }
    return 0;
}

static void window_where(window_place *p) {
    WINDOWPLACEMENT is = {.length = sizeof is};
    GetWindowPlacement(window, &is);
    RECT r = is.rcNormalPosition;
    p->filled = is.showCmd == SW_SHOWMAXIMIZED;
    if (!p->filled && !IsIconic(window)) GetWindowRect(window, &r);
    p->x = r.left;
    p->y = r.top;
    p->wide = r.right - r.left;
    p->high = r.bottom - r.top;
    p->typed_in = GetForegroundWindow() == window;
}

static void window_appear(const window_place *p) {
    if (p->filled) ShowWindow(window, SW_SHOWMAXIMIZED);
    else ShowWindow(window, p->typed_in ? SW_SHOW : SW_SHOWNOACTIVATE);
    if (p->typed_in) SetForegroundWindow(window);
}

/* Pads that Windows knows as XInput, those of an Xbox and most others. `xinput` is loaded
 * by name, so a machine without it still starts. A place without a pad is slow to ask, so
 * it is asked again about once a second. */
static unsigned pads_down(double sticks[4]) {
    typedef struct { DWORD packet; WORD buttons; BYTE left, right; SHORT lx, ly, rx, ry; } pad_state;
    static DWORD (WINAPI *ask)(DWORD, pad_state *);
    static int looked, again[4];
    /* In the order of `key_names`: south to r3 and the four ways, by XInput's bits. */
    static const WORD bits[] = {0x1000, 0x2000, 0x4000, 0x8000, 0x0100, 0x0200, 0, 0, 0x0020, 0x0010, 0x0040, 0x0080, 0x0001, 0x0002, 0x0004, 0x0008};
    if (!looked) {
        HMODULE from = LoadLibraryW(L"xinput1_4.dll");
        if (!from) from = LoadLibraryW(L"xinput9_1_0.dll");
        if (from) ask = (DWORD (WINAPI *)(DWORD, pad_state *))(void *)GetProcAddress(from, "XInputGetState");
        looked = 1;
    }
    unsigned down = 0;
    for (DWORD i = 0; ask && i < 4; i++) {
        pad_state p;
        if (again[i] > 0 && again[i]--) continue;
        if (ask(i, &p)) {
            again[i] = 60 + (int)i * 7;
            continue;
        }
        for (int b = 0; b < 16; b++) if (p.buttons & bits[b]) down |= 1u << b;
        if (p.left > 60) down |= 1u << 6;
        if (p.right > 60) down |= 1u << 7;
        if (p.ly > 16000) down |= 1u << 16;
        if (p.ly < -16000) down |= 1u << 17;
        if (p.lx < -16000) down |= 1u << 18;
        if (p.lx > 16000) down |= 1u << 19;
        const double at[] = {p.lx / 32767.0, p.ly / 32767.0, p.rx / 32767.0, p.ry / 32767.0};
        /* Of several pads, the one that is pushed the most. */
        for (int s = 0; s < 4; s += 2)
            if (at[s] * at[s] + at[s + 1] * at[s + 1] > sticks[s] * sticks[s] + sticks[s + 1] * sticks[s + 1]) sticks[s] = at[s], sticks[s + 1] = at[s + 1];
    }
    return down;
}

/* A mouse that is kept is hidden and put back in the middle, and says only how it was moved. */
static int keeps;

i64 wnd_keep_mouse(i64 on) {
    keeps = on != 0;
    return 0;
}

static void look_with_mouse(int front) {
    int keep = keeps && front && window;
    if (keep != kept_now) ShowCursor(!keep);
    if (keep) {
        POINT middle = {width / 2, height / 2}, at;
        ClientToScreen(window, &middle);
        if (GetCursorPos(&at) && kept_now && (at.x != middle.x || at.y != middle.y)) event_add(EV_LOOK, 0, at.x - middle.x, at.y - middle.y);
        SetCursorPos(middle.x, middle.y);
    }
    kept_now = keep;
}

i64 wnd_pump(void) {
    begun = 1;
    MSG m;
    while (PeekMessageW(&m, NULL, 0, 0, PM_REMOVE)) {
        TranslateMessage(&m);
        DispatchMessageW(&m);
    }
    /* Nothing is held on a pad while another window is in front. */
    int front = GetForegroundWindow() == window;
    double sticks[4] = {0};
    event_pads(front ? pads_down(sticks) : 0);
    event_sticks(sticks);
    look_with_mouse(front);
    return still_open;
}

i64 wnd_close(void) {
    still_open = 0;
    if (window) DestroyWindow(window);
    window = NULL;
    return 0;
}
