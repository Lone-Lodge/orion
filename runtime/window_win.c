/* window_win.c - the window on Windows. */
#define UNICODE
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <windowsx.h>
#include <shellapi.h>
#include "screen.h"
#pragma comment(lib, "user32.lib")
#pragma comment(lib, "gdi32.lib")
#pragma comment(lib, "shell32.lib")

static HWND window;
static int width, height, still_open;
static double scale = 1;
static const char *says = "";
#define HAS_OWN_TOP
#define HAS_SIDES
#include "screen_events.h"
#include "pads.h"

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

#define WM_SCREENS (WM_APP + 41)
static void screens_changed(void);
static int kept_now;
static void pads_begin(void);

/* The mouse as its own counts, before Windows makes them quicker or slower, and without the edges
 * of a screen. A mouse over a remote desktop or in a virtual machine says where it is instead. */
static void look_by(LPARAM l) {
    static double left_x, left_y;
    static LONG was_x, was_y;
    static int was_told;
    RAWINPUT in;
    UINT room = sizeof in;
    if (!kept_now) was_told = 0;
    if (!kept_now || GetRawInputData((HRAWINPUT)l, RID_INPUT, &in, &room, sizeof in.header) == (UINT)-1 || in.header.dwType != RIM_TYPEMOUSE) return;
    double x = in.data.mouse.lLastX, y = in.data.mouse.lLastY;
    if (in.data.mouse.usFlags & MOUSE_MOVE_ABSOLUTE) {
        int all = in.data.mouse.usFlags & MOUSE_VIRTUAL_DESKTOP;
        LONG now_x = in.data.mouse.lLastX, now_y = in.data.mouse.lLastY;
        x = was_told ? (now_x - was_x) / 65535.0 * GetSystemMetrics(all ? SM_CXVIRTUALSCREEN : SM_CXSCREEN) : 0;
        y = was_told ? (now_y - was_y) / 65535.0 * GetSystemMetrics(all ? SM_CYVIRTUALSCREEN : SM_CYSCREEN) : 0;
        was_x = now_x, was_y = now_y, was_told = 1;
    } else x *= scale, y *= scale;
    /* What is less than a whole one waits for the next. */
    left_x += x, left_y += y;
    int whole_x = (int)left_x, whole_y = (int)left_y;
    left_x -= whole_x, left_y -= whole_y;
    if (whole_x || whole_y) event_add(EV_LOOK, 0, whole_x, whole_y);
}

/* A game may load for seconds before its first picture. Until then its name stands in the
 * window, so that nobody takes it for one that never began. */
static int begun;
static int alone; /* has the screen to itself */
static int fills_now(void);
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

/* Every finger has a number from 1 while it is down, and the first one is the mouse too. Windows
 * would make a mouse of it as well, but only when it is let go. 1 when it was a finger. */
static int finger(UINT message, UINT32 id, int x, int y) {
    static UINT32 fingers[10], mouse;
    int i = 0, down = message == WM_POINTERDOWN;
    POINTER_INPUT_TYPE kind;
    if (!GetPointerType(id, &kind) || kind != PT_TOUCH) return 0;
    while (i < 10 && fingers[i] != id) i++;
    if (i == 10 && down) for (i = 0; i < 10 && fingers[i]; i++) {}
    if (i == 10) return 1;
    POINT at = {x, y};
    ScreenToClient(window, &at);
    int moves = message == WM_POINTERUPDATE;
    if (down) fingers[i] = id;
    if (down && !mouse) mouse = id;
    event_add(down ? EV_FINGER_DOWN : moves ? EV_FINGER_MOVE : EV_FINGER_UP, i + 1, at.x, at.y);
    if (mouse == id) {
        event_add(EV_MOUSE_MOVE, 0, at.x, at.y);
        if (!moves) event_add(down ? EV_MOUSE_DOWN : EV_MOUSE_UP, 1, at.x, at.y);
    }
    if (down || moves) return 1;
    fingers[i] = 0;
    if (mouse == id) mouse = 0;
    return 1;
}

/* ---- The window's own top ----
 * Windows keeps the frame, and with it the shadow, the round corners, the edges to pull at and the
 * places a window snaps to. Only the title row is given to the game, and Windows is told what is
 * where in it. */
static int edge, top_pressed;
static int own_top(HWND w) { return top_high > 0 && (GetWindowLongPtrW(w, GWL_STYLE) & WS_CAPTION) == WS_CAPTION; }

i64 wnd_own_top(i64 high) {
    int was = top_high > 0;
    top_high = (int)high;
    top_count = 0;
    if (window && was != (high > 0)) SetWindowPos(window, NULL, 0, 0, 0, 0, SWP_NOMOVE | SWP_NOSIZE | SWP_NOZORDER | SWP_NOACTIVATE | SWP_FRAMECHANGED);
    return 1;
}

i64 wnd_is_maximised(void) { return window && IsZoomed(window); }

i64 wnd_does(i64 what) {
    if (!window) return 0;
    if (what == DOES_CLOSE) PostMessageW(window, WM_CLOSE, 0, 0);
    else PostMessageW(window, WM_SYSCOMMAND, what == DOES_MINIMISE ? SC_MINIMIZE : IsZoomed(window) ? SC_RESTORE : SC_MAXIMIZE, 0);
    return 0;
}

/* The room inside takes in the title row. A maximised window lies its edge outside the screen. */
static LRESULT frame_size(HWND w, WPARAM wp, LPARAM l) {
    RECT *r = &((NCCALCSIZE_PARAMS *)l)->rgrc[0], all = *r;
    LRESULT answer = DefWindowProcW(w, WM_NCCALCSIZE, wp, l);
    edge = r->left - all.left;
    r->top = all.top + (IsZoomed(w) ? edge : 0);
    return answer;
}

static LRESULT frame_at(HWND w, WPARAM wp, LPARAM l) {
    LRESULT is = DefWindowProcW(w, WM_NCHITTEST, wp, l);
    if (is != HTCLIENT) return is;
    POINT at = {GET_X_LPARAM(l), GET_Y_LPARAM(l)};
    ScreenToClient(w, &at);
    if (at.y < edge && !IsZoomed(w)) return at.x < edge ? HTTOPLEFT : at.x >= width - edge ? HTTOPRIGHT : HTTOP;
    int top = top_at(at.x, at.y);
    /* By this name Windows knows where to show the places to snap to. */
    return top == TOP_MAXIMISES ? HTMAXBUTTON : top == TOP_DRAGS ? HTCAPTION : HTCLIENT;
}

/* The mouse over what Windows takes for its own is told as any other. 1 when that is all. */
static int over_frame(HWND w, UINT message, WPARAM hit, LPARAM l) {
    POINT at = {GET_X_LPARAM(l), GET_Y_LPARAM(l)};
    if (message == WM_NCMOUSELEAVE) {
        GetCursorPos(&at);
        if (WindowFromPoint(at) == w) return 0;
        event_add(EV_MOUSE_MOVE, 0, -1, -1);
        if (top_pressed) event_add(EV_MOUSE_UP, 1, -1, -1);
        top_pressed = 0;
        return 0;
    }
    ScreenToClient(w, &at);
    if (!kept_now) event_add(EV_MOUSE_MOVE, 0, at.x, at.y);
    if (message == WM_NCMOUSEMOVE) {
        TRACKMOUSEEVENT leave = {.cbSize = sizeof leave, .dwFlags = TME_LEAVE | TME_NONCLIENT, .hwndTrack = w};
        TrackMouseEvent(&leave);
    }
    if (message == WM_NCLBUTTONUP && top_pressed) {
        top_pressed = 0;
        event_add(EV_MOUSE_UP, 1, at.x, at.y);
    }
    if (hit != HTMAXBUTTON) return 0;
    if (message == WM_NCLBUTTONDOWN || message == WM_NCLBUTTONDBLCLK) {
        top_pressed = 1;
        event_add(EV_MOUSE_DOWN, 1, at.x, at.y);
    }
    return 1;
}

static int side_of(HWND which);
static LRESULT CALLBACK on_message(HWND w, UINT message, WPARAM wp, LPARAM l) {
    int x = GET_X_LPARAM(l), y = GET_Y_LPARAM(l);
    if (message >= WM_MOUSEMOVE && message <= WM_MBUTTONUP) side_place(side_of(w), &x, &y);
    static int buttons;
    static unsigned high;
    switch (message) {
    case WM_INPUT: look_by(l); break;
    case WM_NCCALCSIZE:
        if (wp && own_top(w)) return frame_size(w, wp, l);
        break;
    case WM_NCHITTEST:
        if (own_top(w)) return frame_at(w, wp, l);
        break;
    case WM_NCMOUSEMOVE: case WM_NCMOUSELEAVE: case WM_NCLBUTTONDOWN: case WM_NCLBUTTONDBLCLK: case WM_NCLBUTTONUP:
        if (own_top(w) && over_frame(w, message, wp, l)) return 0;
        break;
    case WM_DROPFILES: {
        HDROP all = (HDROP)wp;
        UINT count = DragQueryFileW(all, 0xFFFFFFFF, NULL, 0);
        for (UINT i = 0; i < count; i++) {
            wchar_t wide[4096];
            char path[4096 * 3];
            if (DragQueryFileW(all, i, wide, 4096) && WideCharToMultiByte(CP_UTF8, 0, wide, -1, path, sizeof path, NULL, NULL)) orion_given(path);
        }
        DragFinish(all);
        return 0;
    }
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
        /* One that fills its screen has the size of that already. */
        if (GetWindowLongPtrW(w, GWL_STYLE) & WS_CAPTION) SetWindowPos(w, NULL, to->left, to->top, to->right - to->left, to->bottom - to->top, SWP_NOZORDER | SWP_NOACTIVATE);
        return 0;
    }
    /* A screen was pulled out, came back after sleep or has another size. */
    case WM_DISPLAYCHANGE: PostMessageW(w, WM_SCREENS, 0, 0); break;
    case WM_SCREENS: screens_changed(); return 0;
    case WM_KEYDOWN: case WM_SYSKEYDOWN:
        if (!(l & (1 << 30))) event_add(EV_KEY_DOWN, key_pressed_as(key_of(l), GetKeyState(VK_CONTROL) < 0 && GetKeyState(VK_MENU) >= 0, MapVirtualKeyW((UINT)wp, MAPVK_VK_TO_CHAR) & 0x7FFF), 0, 0);
        /* Alt+F4 and the like are for the system. */
        if (message == WM_SYSKEYDOWN) break;
        return 0;
    case WM_KEYUP: case WM_SYSKEYUP:
        event_add(EV_KEY_UP, key_let_go(key_of(l)), 0, 0);
        return 0;
    /* Alt alone would open a menu there is none of, and take the next key with it. */
    case WM_SYSCOMMAND:
        if ((wp & 0xFFF0) == SC_KEYMENU && l != ' ') return 0;
        break;
    case WM_CHAR:
        if (wp >= 0xD800 && wp < 0xDC00) high = (unsigned)wp;
        else if (wp >= 0xDC00 && wp < 0xE000) event_text(0x10000 + ((high - 0xD800) << 10) + ((unsigned)wp - 0xDC00));
        else if (wp >= 32 && wp != 127) event_text((unsigned)wp);
        else if (wp == 22) paste();
        else event_command((unsigned)wp);
        return 0;
    case WM_MOUSEMOVE: if (!kept_now) event_add(EV_MOUSE_MOVE, 0, x, y); return 0;
    case WM_POINTERDOWN: case WM_POINTERUPDATE: case WM_POINTERUP: case WM_POINTERCAPTURECHANGED:
        if (finger(message, GET_POINTERID_WPARAM(wp), x, y)) return 0;
        break;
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
    case WM_ACTIVATEAPP:
        if (!wp && w == window && alone && fills_now()) ShowWindow(window, SW_MINIMIZE);
        break;
    case WM_ERASEBKGND: return 1;
    case WM_PAINT:
        if (begun) break;
        paint_name(w);
        return 0;
    }
    return DefWindowProcW(w, message, wp, l);
}

static wchar_t *wide_text(const char *t);

/* ---- Windows beside this one ----
 * Windows has the frame of each, moves it between the screens and keeps it over the program's own, which it is put away with. */
static void side_main(int *x, int *y) {
    POINT at = {0, 0};
    if (window) ClientToScreen(window, &at);
    *x = at.x, *y = at.y;
}

static int side_of(HWND which) {
    for (int i = 1; i <= SIDES; i++) if (orion_sides[i].is_open && orion_sides[i].handle == (void *)which) return i;
    return 0;
}

/* Is it one of ours that is typed in? */
static int is_front(void) {
    HWND front = GetForegroundWindow();
    return front == window || side_of(front);
}

static LRESULT CALLBACK on_side(HWND w, UINT message, WPARAM wp, LPARAM l) {
    int n = side_of(w), x = GET_X_LPARAM(l), y = GET_Y_LPARAM(l);
    side_window *s = &orion_sides[n];
    if (!n) return DefWindowProcW(w, message, wp, l);
    switch (message) {
    case WM_CLOSE: s->shut = 1; return 0;
    case WM_MOVE: s->x = x, s->y = y; return 0;
    case WM_SIZE:
        s->hidden = wp == SIZE_MINIMIZED;
        if (LOWORD(l) && HIWORD(l)) s->wide = LOWORD(l), s->high = HIWORD(l);
        return 0;
    case WM_SHOWWINDOW: s->hidden = !wp; break;
    case WM_DPICHANGED: {
        RECT *to = (RECT *)l;
        SetWindowPos(w, NULL, to->left, to->top, to->right - to->left, to->bottom - to->top, SWP_NOZORDER | SWP_NOACTIVATE);
        return 0;
    }
    case WM_PAINT: ValidateRect(w, NULL); return 0;
    /* What is done with keys and mouse is the same in all of them. A finger comes as a mouse. */
    case WM_KEYDOWN: case WM_SYSKEYDOWN: case WM_KEYUP: case WM_SYSKEYUP: case WM_SYSCOMMAND: case WM_CHAR: case WM_ERASEBKGND:
    case WM_MOUSEWHEEL: case WM_MOUSEHWHEEL: case WM_SETFOCUS: case WM_KILLFOCUS:
    case WM_MOUSEMOVE: case WM_LBUTTONDOWN: case WM_RBUTTONDOWN: case WM_MBUTTONDOWN: case WM_LBUTTONUP: case WM_RBUTTONUP: case WM_MBUTTONUP:
        return on_message(w, message, wp, l);
    }
    return DefWindowProcW(w, message, wp, l);
}

i64 wnd_side_open(const char *title, i64 x, i64 y, i64 wide, i64 high) {
    static int known;
    int n = side_free();
    if (!window || !n || wide < 1 || high < 1) return 0;
    if (!known++) {
        WNDCLASSW kind = {0};
        kind.lpfnWndProc = on_side;
        kind.hInstance = GetModuleHandleW(NULL);
        kind.hCursor = LoadCursorW(NULL, (LPCWSTR)IDC_ARROW);
        kind.hIcon = LoadIconW(kind.hInstance, MAKEINTRESOURCEW(1));
        kind.lpszClassName = L"OrionSide";
        RegisterClassW(&kind);
    }
    RECT r = {(LONG)x, (LONG)y, (LONG)(x + wide), (LONG)(y + high)};
    AdjustWindowRect(&r, WS_OVERLAPPEDWINDOW, FALSE);
    /* The screen it stood on may be gone: then it comes to the nearest, whole. */
    POINT title_at = {(r.left + r.right) / 2, (r.top + (LONG)y) / 2};
    if (!MonitorFromPoint(title_at, MONITOR_DEFAULTTONULL)) {
        MONITORINFO on = {.cbSize = sizeof on};
        GetMonitorInfoW(MonitorFromPoint(title_at, MONITOR_DEFAULTTONEAREST), &on);
        LONG w = r.right - r.left, h = r.bottom - r.top, left = r.left, top = r.top;
        if (left + w > on.rcWork.right) left = on.rcWork.right - w;
        if (top + h > on.rcWork.bottom) top = on.rcWork.bottom - h;
        if (left < on.rcWork.left) left = on.rcWork.left;
        if (top < on.rcWork.top) top = on.rcWork.top;
        r = (RECT){left, top, left + w, top + h};
    }
    HWND w = CreateWindowExW(0, L"OrionSide", wide_text(title), WS_OVERLAPPEDWINDOW, r.left, r.top, r.right - r.left, r.bottom - r.top, window, NULL, GetModuleHandleW(NULL), NULL);
    if (!w) return 0;
    RECT inside;
    POINT at = {0, 0};
    GetClientRect(w, &inside);
    ClientToScreen(w, &at);
    orion_sides[n] = (side_window){.is_open = 1, .x = at.x, .y = at.y, .wide = inside.right, .high = inside.bottom, .handle = w};
    ShowWindow(w, SW_SHOWNOACTIVATE);
    return n;
}

i64 wnd_side_shut(i64 which) {
    if (which < 1 || which > SIDES || !orion_sides[which].is_open) return 0;
    HWND w = orion_sides[which].handle;
    int was = GetForegroundWindow() == w;
    if (orion_side_ends) orion_side_ends((int)which);
    orion_sides[which] = (side_window){0};
    DestroyWindow(w);
    if (was && window) SetForegroundWindow(window);
    return 1;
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
    if (top_high > 0) outside.top = 0;
    /* Without SWP_NOACTIVATE even a hidden window takes the keys from the program that somebody is in. */
    SetWindowPos(window, NULL, 0, 0, outside.right - outside.left, outside.bottom - outside.top, SWP_NOMOVE | SWP_NOZORDER | SWP_NOACTIVATE | SWP_FRAMECHANGED);
    window_place old;
    if (follow_takes_over(&old)) window_put(&old);
    else if (!follow_is_next()) ShowWindow(window, SW_SHOW);
    GetClientRect(window, &inside);
    width = inside.right;
    height = inside.bottom;
    still_open = 1;
    DragAcceptFiles(window, TRUE);
    pads_begin();
    show_name();
    if (!follow_is_next()) follow_place(1);
    return 1;
}

/* ---- Which screen, and how large on it ---- */

typedef struct { RECT whole, free; } one_screen;
static one_screen screens[16];
static int screen_count;

static BOOL CALLBACK screen_seen(HMONITOR which, HDC nothing, LPRECT part, LPARAM first) {
    (void)nothing, (void)part;
    MONITORINFO on = {.cbSize = sizeof on};
    if (screen_count == 16 || !GetMonitorInfoW(which, &on) || ((on.dwFlags & MONITORINFOF_PRIMARY) != 0) != (first != 0)) return TRUE;
    screens[screen_count++] = (one_screen){on.rcMonitor, on.rcWork};
    return TRUE;
}

/* The one with the taskbar comes first, and the others as Windows has them. They are looked for again at most once a
 * second, since a menu asks for every picture. */
i64 wnd_screens(void) {
    static ULONGLONG looked;
    ULONGLONG now = GetTickCount64();
    if (!window) return 0;
    if (screen_count && now - looked < 1000) return screen_count;
    looked = now;
    screen_count = 0;
    EnumDisplayMonitors(NULL, NULL, screen_seen, 1);
    EnumDisplayMonitors(NULL, NULL, screen_seen, 0);
    return screen_count;
}
i64 wnd_screen_width(i64 i) { return i >= 0 && i < wnd_screens() ? screens[i].whole.right - screens[i].whole.left : 0; }
i64 wnd_screen_height(i64 i) { return i >= 0 && i < wnd_screens() ? screens[i].whole.bottom - screens[i].whole.top : 0; }

/* The one the window stands on. */
i64 wnd_screen(void) {
    MONITORINFO on = {.cbSize = sizeof on};
    if (!window || !GetMonitorInfoW(MonitorFromWindow(window, MONITOR_DEFAULTTONEAREST), &on)) return 0;
    for (int i = 0; i < wnd_screens(); i++)
        if (EqualRect(&screens[i].whole, &on.rcMonitor)) return i;
    return 0;
}

static int fills_now(void) { return window && !(GetWindowLongPtrW(window, GWL_STYLE) & WS_CAPTION); }

/* In the middle of what the taskbar leaves of a screen, and never so far up that its title cannot be reached. */
static void stand_on(const one_screen *on, int wide, int high) {
    int x = on->free.left + (on->free.right - on->free.left - wide) / 2, y = on->free.top + (on->free.bottom - on->free.top - high) / 2;
    if (y < on->free.top) y = on->free.top;
    SetWindowPos(window, NULL, x, y, wide, high, SWP_NOZORDER | SWP_NOACTIVATE);
}

i64 wnd_to_screen(i64 i) {
    if (!window || i < 0 || i >= wnd_screens() || i == wnd_screen()) return 0;
    if (fills_now()) {
        RECT r = screens[i].whole;
        SetWindowPos(window, HWND_TOP, r.left, r.top, r.right - r.left, r.bottom - r.top, SWP_NOOWNERZORDER);
        return 0;
    }
    int is_large = IsZoomed(window);
    if (is_large) ShowWindow(window, SW_RESTORE);
    RECT r;
    GetWindowRect(window, &r);
    stand_on(&screens[i], r.right - r.left, r.bottom - r.top);
    if (is_large) ShowWindow(window, SW_MAXIMIZE);
    return 0;
}

/* One that fills its screen fills the one it has now, and one that stands where no screen is any more comes in on the nearest. It is asked
 * after Windows has moved what it moves by itself. */
static void screens_changed(void) {
    if (!window || IsIconic(window)) return;
    MONITORINFO on = {.cbSize = sizeof on};
    RECT now;
    GetWindowRect(window, &now);
    if (!GetMonitorInfoW(MonitorFromWindow(window, MONITOR_DEFAULTTONEAREST), &on)) return;
    if (fills_now()) {
        RECT r = on.rcMonitor;
        if (!EqualRect(&r, &now)) SetWindowPos(window, NULL, r.left, r.top, r.right - r.left, r.bottom - r.top, SWP_NOZORDER | SWP_NOACTIVATE);
    } else if (!IsZoomed(window)) {
        /* The title has to be within reach. */
        POINT title = {(now.left + now.right) / 2, now.top + 8};
        one_screen to = {.whole = on.rcMonitor, .free = on.rcWork};
        if (!MonitorFromPoint(title, MONITOR_DEFAULTTONULL)) stand_on(&to, min(now.right - now.left, to.free.right - to.free.left), min(now.bottom - now.top, to.free.bottom - to.free.top));
    }
}

/* The inside gets this size, in pixels. One that fills the screen stays as it is. */
i64 wnd_size(i64 wide, i64 high) {
    if (!window || wide < 1 || high < 1 || fills_now() || (wide == width && high == height)) return 0;
    if (IsZoomed(window)) ShowWindow(window, SW_RESTORE);
    RECT outside, inside;
    GetWindowRect(window, &outside);
    GetClientRect(window, &inside);
    stand_on(&screens[wnd_screen()], (int)wide + (outside.right - outside.left) - inside.right, (int)high + (outside.bottom - outside.top) - inside.bottom);
    return 0;
}

/* The frame is taken away and the window laid over all of the screen it stands on: 1. With 2 it also has the screen to itself, which
 * `gpu_vulkan.c` tells the driver, and is laid down when another program is taken up. */
int wnd_is_alone(void) { return alone; }
i64 wnd_ways(void) { return 3; }
i64 wnd_fill(i64 on) {
    static WINDOWPLACEMENT before;
    static i64 stood_on;
    if (!window) return 0;
    alone = on == 2;
    LONG_PTR style = GetWindowLongPtrW(window, GWL_STYLE);
    int fills = fills_now();
    if (fills == (on != 0)) return 0;
    if (on) {
        MONITORINFO screen = {.cbSize = sizeof screen};
        before.length = sizeof before;
        GetWindowPlacement(window, &before);
        stood_on = wnd_screen();
        GetMonitorInfoW(MonitorFromWindow(window, MONITOR_DEFAULTTONEAREST), &screen);
        RECT r = screen.rcMonitor;
        SetWindowLongPtrW(window, GWL_STYLE, style & ~(LONG_PTR)WS_OVERLAPPEDWINDOW);
        SetWindowPos(window, HWND_TOP, r.left, r.top, r.right - r.left, r.bottom - r.top, SWP_FRAMECHANGED | SWP_NOOWNERZORDER);
    } else {
        i64 stands_on = wnd_screen();
        SetWindowLongPtrW(window, GWL_STYLE, style | WS_OVERLAPPEDWINDOW);
        SetWindowPlacement(window, &before);
        /* It was moved to another screen meanwhile, and stays there. */
        if (stands_on != stood_on) wnd_to_screen(stands_on);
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
    p->which = (int)(intptr_t)window;
    /* Windows lets nobody but the one that is typed in say who is next, and that is asked for here. */
    if (p->typed_in) AllowSetForegroundWindow(ASFW_ANY);
}

static void window_put(const window_place *p) {
    SetWindowPos(window, NULL, p->x, p->y, p->wide, p->high, SWP_NOZORDER | SWP_NOACTIVATE);
}

static void window_appear(const window_place *p) {
    /* Somebody types in another program: right behind the old one, which is about to leave. Is it gone already, then right behind the one that is typed in. */
    HWND leaves = (HWND)(intptr_t)p->which, front = GetForegroundWindow();
    UINT quietly = SWP_NOACTIVATE | SWP_SHOWWINDOW;
    /* One that is still busy beginning has not told that somebody went to another program. */
    int stands = IsWindow(leaves), typed_in = stands ? front == leaves : p->typed_in && !front;
    HWND before = stands ? leaves : front ? front : HWND_BOTTOM;
    if (!typed_in && !p->filled && SetWindowPos(window, before, 0, 0, 0, 0, SWP_NOMOVE | SWP_NOSIZE | quietly)) return;
    /* Windows has no way to maximise a window without going to it, so it is made one, as large as the old one. */
    RECT r;
    if (!typed_in && p->filled) {
        WINDOWPLACEMENT back = {.length = sizeof back};
        if (!stands || !IsZoomed(leaves) || !GetWindowRect(leaves, &r)) {
            MONITORINFO on = {.cbSize = sizeof on};
            GetMonitorInfoW(MonitorFromWindow(window, MONITOR_DEFAULTTONEAREST), &on);
            r = on.rcWork;
        }
        GetWindowPlacement(window, &back);
        back.showCmd = SW_HIDE;
        SetWindowPlacement(window, &back);
        SetWindowLongPtrW(window, GWL_STYLE, GetWindowLongPtrW(window, GWL_STYLE) | WS_MAXIMIZE);
        if (SetWindowPos(window, before, r.left, r.top, r.right - r.left, r.bottom - r.top, SWP_FRAMECHANGED | quietly)) return;
    }
    if (p->filled) ShowWindow(window, SW_SHOWMAXIMIZED);
    else ShowWindow(window, typed_in ? SW_SHOW : SW_SHOWNOACTIVATE);
    if (typed_in) SetForegroundWindow(window);
}

/* ---- Pads ----
 * Those of an Xbox and most others are known as XInput and read once for each picture. Those from
 * Sony are read as they are, on a thread of its own, which also looks for new ones and sends
 * what pads are to do: that can take some milliseconds, and no picture waits for it. */
static CRITICAL_SECTION pads_guard;
static HANDLE pads_news, pads_worker;
static volatile LONG pads_over;
static void pads_lock(void) { if (pads_news) EnterCriticalSection(&pads_guard); }
static void pads_unlock(void) { if (pads_news) LeaveCriticalSection(&pads_guard); }
static void pads_wake(void) { if (pads_news) SetEvent(pads_news); }
static void phone_shakes(double strength, int ms) { (void)strength, (void)ms; }
static double pads_ms(void) {
    LARGE_INTEGER now, each;
    QueryPerformanceCounter(&now);
    QueryPerformanceFrequency(&each);
    return (double)now.QuadPart * 1000 / (double)each.QuadPart;
}

typedef struct {
    int xinput;               /* its place there from 1, or 0 */
    HANDLE file;
    OVERLAPPED in, out;
    char path[260];
    unsigned char said[1024];
    DWORD in_bytes, out_bytes;
    int kind;
    double heard;
} pad_device;
static pad_device pad_devices[PADS];

typedef struct { DWORD packet; WORD buttons; BYTE left, right; SHORT lx, ly, rx, ry; } xinput_says;
typedef struct { WORD deep, fine; } xinput_does;
static DWORD (WINAPI *xinput_ask)(DWORD, xinput_says *);
static DWORD (WINAPI *xinput_tell)(DWORD, xinput_does *);

/* A place without a pad is slow to ask, so it is asked again about once a second. */
static void pads_of_xinput(void) {
    static int again[4], place[4];
    /* In the order of `key_names`: south to r3 and the four ways, by XInput's bits. */
    static const WORD bits[] = {0x1000, 0x2000, 0x4000, 0x8000, 0x0100, 0x0200, 0, 0, 0x0020, 0x0010, 0x0040, 0x0080, 0x0001, 0x0002, 0x0004, 0x0008};
    for (DWORD i = 0; xinput_ask && i < 4; i++) {
        xinput_says p;
        if (again[i] > 0 && again[i]--) continue;
        int there = xinput_ask(i, &p) == 0;
        if (!there) again[i] = 60 + (int)i * 7;
        pads_lock();
        if (!there && place[i]) pad_gone(place[i] - 1), place[i] = 0;
        if (there && !place[i] && (place[i] = pad_free() + 1)) pad_devices[place[i] - 1] = (pad_device){.xinput = (int)i + 1};
        if (place[i]) {
            pad_now is = {.kind = PAD_XBOX, .can = CAN_SHAKE, .battery = -1, .pull = {p.left / 255.0, p.right / 255.0},
                          .stick = {p.lx / 32767.0, p.ly / 32767.0, p.rx / 32767.0, p.ry / 32767.0}};
            for (int b = 0; b < 16; b++) if (p.buttons & bits[b]) is.down |= 1u << b;
            if (p.left > 60) is.down |= 1u << B_L2;
            if (p.right > 60) is.down |= 1u << B_R2;
            sticks_down(&is);
            pad_said(place[i] - 1, &is, 0);
        }
        pads_unlock();
    }
}

static void pad_listens(pad_device *d) {
    ResetEvent(d->in.hEvent);
    if (!ReadFile(d->file, d->said, d->in_bytes, NULL, &d->in) && GetLastError() != ERROR_IO_PENDING) d->in_bytes = 0;
}

static void pad_opens(const char *path, int kind) {
    BOOLEAN (WINAPI *parsed)(HANDLE, void **), (WINAPI *forget)(void *);
    LONG (WINAPI *caps_of)(void *, USHORT *);
    HMODULE hid = GetModuleHandleW(L"hid.dll");
    parsed = (BOOLEAN (WINAPI *)(HANDLE, void **))(void *)GetProcAddress(hid, "HidD_GetPreparsedData");
    forget = (BOOLEAN (WINAPI *)(void *))(void *)GetProcAddress(hid, "HidD_FreePreparsedData");
    caps_of = (LONG (WINAPI *)(void *, USHORT *))(void *)GetProcAddress(hid, "HidP_GetCaps");
    HANDLE file = CreateFileA(path, GENERIC_READ | GENERIC_WRITE, FILE_SHARE_READ | FILE_SHARE_WRITE, NULL, OPEN_EXISTING, FILE_FLAG_OVERLAPPED, NULL);
    if (file == INVALID_HANDLE_VALUE) return;
    /* Two of its numbers: how long a report is in and out, by which one with a cable is known. */
    USHORT caps[64] = {0};
    void *how = NULL;
    if (parsed && caps_of && parsed(file, &how)) {
        caps_of(how, caps);
        if (forget) forget(how);
    }
    pads_lock();
    int i = pad_free();
    if (i < 0 || caps[2] < 10 || caps[2] > sizeof pad_devices[0].said || caps[3] > sizeof pad_devices[0].said) {
        pads_unlock();
        CloseHandle(file);
        return;
    }
    pad_device *d = &pad_devices[i];
    *d = (pad_device){.file = file, .kind = kind, .in_bytes = caps[2], .out_bytes = caps[3], .heard = pads_ms()};
    strcpy(d->path, path);
    d->in.hEvent = CreateEventW(NULL, TRUE, FALSE, NULL);
    d->out.hEvent = CreateEventW(NULL, TRUE, FALSE, NULL);
    pads[i] = (pad_slot){.now = {.kind = kind, .can = CAN_SHAKE | CAN_LIGHT, .battery = -1}, .wireless = caps[2] != 64};
    pads_unlock();
    pad_listens(d);
}

static void pad_closes(int i) {
    pad_device *d = &pad_devices[i];
    CancelIo(d->file);
    DWORD n;
    if (d->in_bytes) GetOverlappedResult(d->file, &d->in, &n, TRUE);
    CloseHandle(d->file);
    CloseHandle(d->in.hEvent);
    CloseHandle(d->out.hEvent);
    pads_lock();
    *d = (pad_device){0};
    pad_gone(i);
    pads_unlock();
}

/* The maker stands in the device's name, as vid_054c with a cable and vid&0002054c without. */
static int kind_of_path(const char *path) {
    const char *maker = strstr(path, "vid_054c"), *which = strstr(path, "pid");
    if (!maker) maker = strstr(path, "vid&0002054c");
    if (!maker || !which) return PAD_NONE;
    long number = strtol(which + 4, NULL, 16);
    if (number == 0x0CE6 || number == 0x0DF2) return PAD_DUALSENSE;
    return number == 0x05C4 || number == 0x09CC || number == 0x0BA0 ? PAD_DUALSHOCK : PAD_NONE;
}

static void pads_from_sony(void) {
    typedef struct { DWORD size; GUID kind; DWORD flags; ULONG_PTR kept; } place;
    static void (WINAPI *kind_of)(GUID *);
    static HANDLE (WINAPI *all_of)(const GUID *, const char *, HWND, DWORD);
    static BOOL (WINAPI *next_of)(HANDLE, void *, const GUID *, DWORD, place *);
    static BOOL (WINAPI *name_of)(HANDLE, place *, void *, DWORD, DWORD *, void *);
    static BOOL (WINAPI *forget)(HANDLE);
    if (!forget) {
        HMODULE hid = LoadLibraryW(L"hid.dll"), setup = LoadLibraryW(L"setupapi.dll");
        if (!hid || !setup) return;
        kind_of = (void (WINAPI *)(GUID *))(void *)GetProcAddress(hid, "HidD_GetHidGuid");
        all_of = (HANDLE (WINAPI *)(const GUID *, const char *, HWND, DWORD))(void *)GetProcAddress(setup, "SetupDiGetClassDevsA");
        next_of = (BOOL (WINAPI *)(HANDLE, void *, const GUID *, DWORD, place *))(void *)GetProcAddress(setup, "SetupDiEnumDeviceInterfaces");
        name_of = (BOOL (WINAPI *)(HANDLE, place *, void *, DWORD, DWORD *, void *))(void *)GetProcAddress(setup, "SetupDiGetDeviceInterfaceDetailA");
        if (!kind_of || !all_of || !next_of || !name_of) return;
        forget = (BOOL (WINAPI *)(HANDLE))(void *)GetProcAddress(setup, "SetupDiDestroyDeviceInfoList");
        if (!forget) return;
    }
    GUID hid;
    kind_of(&hid);
    HANDLE all = all_of(&hid, NULL, NULL, 0x12 /* those that are there, by what they can */);
    if (all == INVALID_HANDLE_VALUE) return;
    place at = {.size = sizeof at};
    for (DWORD i = 0; next_of(all, NULL, &hid, i, &at); i++) {
        struct { DWORD size; char path[260]; } named = {.size = sizeof(void *) == 8 ? 8 : 5};
        if (!name_of(all, &at, &named, sizeof named, NULL, NULL)) continue;
        CharLowerA(named.path);
        int kind = kind_of_path(named.path), have = 0;
        for (int k = 0; k < PADS; k++) have |= pad_devices[k].file && !strcmp(pad_devices[k].path, named.path);
        if (kind && !have) pad_opens(named.path, kind);
    }
    forget(all);
}

static void pad_sends(int i, const pad_do *what) {
    pad_device *d = &pad_devices[i];
    if (d->xinput) {
        xinput_does does = {(WORD)(what->deep * 257), (WORD)(what->fine * 257)};
        if (xinput_tell) xinput_tell((DWORD)d->xinput - 1, &does);
        return;
    }
    /* Windows wants as many bytes as the longest report has. */
    unsigned char out[1024] = {0};
    int n = pad_writes(what, d->kind, pads[i].wireless, pads[i].turn_no, out);
    DWORD all = d->out_bytes > (DWORD)n ? d->out_bytes : (DWORD)n;
    ResetEvent(d->out.hEvent);
    if (!WriteFile(d->file, out, all, NULL, &d->out) && GetLastError() == ERROR_IO_PENDING) {
        if (WaitForSingleObject(d->out.hEvent, 200) != WAIT_OBJECT_0) CancelIoEx(d->file, &d->out);
        GetOverlappedResult(d->file, &d->out, &all, TRUE);
    }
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

static DWORD WINAPI pads_work(void *unused) {
    (void)unused;
    double look_at = 0;
    while (!pads_over) {
        double now = pads_ms();
        if (now >= look_at) pads_from_sony(), look_at = pads_ms() + 2000;
        double until = pads_send(), wait = (until && until < look_at ? until : look_at) - pads_ms();
        HANDLE on[PADS + 1] = {pads_news};
        DWORD n = 1;
        for (int i = 0; i < PADS; i++) if (pad_devices[i].file) on[n++] = pad_devices[i].in.hEvent;
        WaitForMultipleObjects(n, on, FALSE, wait < 1 ? 1 : (DWORD)wait);
        for (int i = 0; i < PADS; i++) {
            pad_device *d = &pad_devices[i];
            DWORD got = 0;
            if (!d->file) continue;
            int told = d->in_bytes && GetOverlappedResult(d->file, &d->in, &got, FALSE);
            if (!told && (!d->in_bytes || GetLastError() != ERROR_IO_INCOMPLETE)) {
                pad_closes(i);
                continue;
            }
            if (!told) continue;
            pad_now is;
            now = pads_ms();
            pads_lock();
            if (pad_reads(&is, d->kind, pads[i].wireless, d->said, (int)got)) pad_said(i, &is, now - d->heard);
            pads_unlock();
            d->heard = now;
            pad_listens(d);
        }
    }
    /* Nothing shakes or pushes back when the program is gone. */
    pads_lock();
    pads_in_front = 0;
    pads_unlock();
    pads_send();
    return 0;
}

static void pads_end(void) {
    if (!pads_worker) return;
    pads_over = 1;
    pads_wake();
    WaitForSingleObject(pads_worker, 1000);
    pads_worker = NULL;
}

static void pads_begin(void) {
    if (pads_news) return;
    InitializeCriticalSection(&pads_guard);
    pads_news = CreateEventW(NULL, FALSE, FALSE, NULL);
    /* Loaded by name, so a machine without it still starts. */
    HMODULE from = LoadLibraryW(L"xinput1_4.dll");
    if (!from) from = LoadLibraryW(L"xinput9_1_0.dll");
    if (from) {
        xinput_ask = (DWORD (WINAPI *)(DWORD, xinput_says *))(void *)GetProcAddress(from, "XInputGetState");
        xinput_tell = (DWORD (WINAPI *)(DWORD, xinput_does *))(void *)GetProcAddress(from, "XInputSetState");
    }
    pads_worker = CreateThread(NULL, 0, pads_work, NULL, 0, NULL);
    atexit(pads_end);
}

/* A mouse that is kept is hidden and held in the middle, and says only how it was moved. */
static int keeps;

i64 wnd_keep_mouse(i64 on) {
    keeps = on != 0;
    return 0;
}

i64 wnd_mouse_is_kept(void) { return kept_now; }

static void look_with_mouse(int front) {
    static int listens;
    int keep = keeps && front && window && !IsIconic(window);
    if (keep && !listens) {
        /* The clicks still come as they always do. */
        RAWINPUTDEVICE mouse = {.usUsagePage = 1, .usUsage = 2, .hwndTarget = window};
        listens = RegisterRawInputDevices(&mouse, 1, sizeof mouse);
    }
    if (keep) {
        /* Windows forgets it when another window comes in front, and the window may have moved. */
        POINT middle = {width / 2, height / 2};
        RECT in, now;
        ClientToScreen(window, &middle);
        SetRect(&in, middle.x, middle.y, middle.x + 1, middle.y + 1);
        if (!GetClipCursor(&now) || !EqualRect(&in, &now)) ClipCursor(&in);
    }
    if (keep == kept_now) return;
    ShowCursor(!keep);
    kept_now = keep;
    if (keep) return;
    ClipCursor(NULL);
    event_add(EV_MOUSE_MOVE, 0, width / 2, height / 2);
}

static RECT inside_of(HWND w) {
    RECT r;
    GetClientRect(w, &r);
    MapWindowPoints(w, NULL, (POINT *)&r, 2);
    return r;
}

/* Whether one window hides all of ours. Windows does not say so itself. Only the inside of the other counts, for its edges may
 * be shadow, and none that one may see through. */
static int is_covered(void) {
    static HRESULT(WINAPI *ask)(HWND, DWORD, void *, DWORD);
    static int asked;
    if (!asked++) {
        HMODULE dwm = LoadLibraryA("dwmapi.dll");
        if (dwm) ask = (HRESULT(WINAPI *)(HWND, DWORD, void *, DWORD))(void *)GetProcAddress(dwm, "DwmGetWindowAttribute");
    }
    RECT mine = inside_of(window);
    int steps = 0;
    for (HWND w = GetWindow(window, GW_HWNDPREV); w && steps < 500; w = GetWindow(w, GW_HWNDPREV), steps++) {
        if (!IsWindowVisible(w) || IsIconic(w)) continue;
        if (GetWindowLongPtrW(w, GWL_EXSTYLE) & (WS_EX_LAYERED | WS_EX_TRANSPARENT | 0x00200000 /* WS_EX_NOREDIRECTIONBITMAP */)) continue;
        /* One on another desktop, or an app that sleeps, is only said to be there. */
        DWORD cloaked = 0;
        if (ask && ask(w, 14 /* DWMWA_CLOAKED */, &cloaked, sizeof cloaked) == S_OK && cloaked) continue;
        RECT its = inside_of(w);
        if (its.left <= mine.left && its.top <= mine.top && its.right >= mine.right && its.bottom >= mine.bottom) return 1;
    }
    return 0;
}

static int wnd_seen(void) {
    static ULONGLONG looked;
    static int covered;
    if (!window) return SEEN_FRONT;
    if (IsIconic(window)) return SEEN_NOT;
    if (is_front()) { looked = 0; return SEEN_FRONT; }
    ULONGLONG now = GetTickCount64();
    if (now - looked > 250) looked = now, covered = is_covered();
    return covered && !side_seen() ? SEEN_NOT : SEEN_BESIDE;
}

/* That of the screen it stands on: a window may be moved, and a screen set to another. */
static double wnd_hertz(void) {
    static ULONGLONG looked;
    static double hertz;
    ULONGLONG now = GetTickCount64();
    if (looked && now - looked < 1000) return hertz;
    looked = now;
    hertz = 0;
    MONITORINFOEXW on;
    DEVMODEW mode = {.dmSize = sizeof mode};
    on.cbSize = sizeof on;
    if (window && GetMonitorInfoW(MonitorFromWindow(window, MONITOR_DEFAULTTONEAREST), (MONITORINFO *)&on) && EnumDisplaySettingsW(on.szDevice, ENUM_CURRENT_SETTINGS, &mode) && mode.dmDisplayFrequency > 1)
        hertz = mode.dmDisplayFrequency;
    return hertz;
}

i64 wnd_pump(void) {
    begun = 1;
    MSG m;
    while (PeekMessageW(&m, NULL, 0, 0, PM_REMOVE)) {
        TranslateMessage(&m);
        DispatchMessageW(&m);
    }
    /* Nothing is held on a pad while another window is in front. */
    int front = is_front();
    pads_of_xinput();
    pads_tell(front);
    look_with_mouse(front);
    return goes_on();
}

i64 wnd_close(void) {
    still_open = 0;
    one_more = 0;
    pads_end();
    for (int i = 1; i <= SIDES; i++) wnd_side_shut(i);
    if (window) DestroyWindow(window);
    window = NULL;
    return 0;
}
