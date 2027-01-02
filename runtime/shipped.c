/* shipped.c - linked into a game that `orbit package` makes, and into nothing else.
 *
 * It is started by a double click, from any folder and with nobody reading what it prints.
 * So it finds its files beside itself, writes what it says in a file, and when it stops by
 * a mistake it says why in a box instead of being gone.
 */
#define _CRT_SECURE_NO_WARNINGS 1
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#if defined(_WIN32)
#define UNICODE
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <fcntl.h>
#include <io.h>
#pragma comment(lib, "user32.lib")
#pragma comment(lib, "gdi32.lib")

extern void (*orion_stopping)(void);   /* orion_rt.c: called where no exit is */
static wchar_t name[MAX_PATH], log_path[2 * MAX_PATH];

/* The box. Nothing of the game can be asked any more, so Windows draws it, in the colours of `tool_theme` in orbs/ui.
 * It says what orionStopped in orion_screen.js says in a page. Its words and buttons are Windows' own, for who has them read. */
enum { GROUND = 0x191919, EDGE = 0x303030, LIT = 0x404040, INK = 0xf0f0f0, WORDS = 0xd2d2d2, QUIET = 0x9c9c9c, FAULT = 0x707aff };   /* blue first */
enum { HEAD = 100, TEXT, KNOWN, MORE, COPY, AGAIN };
static struct { HWND head, text, known, more, copy, close, again; HFONT big, usual, strong, mono; HBRUSH ground; int dots, is_open, top_row, low_row; } it;
static wchar_t known[4 * MAX_PATH + 2000], exe[MAX_PATH];
static const char *report;
static ULONGLONG began;
static int is_swedish;

static const wchar_t *in(const wchar_t *english, const wchar_t *swedish) { return is_swedish ? swedish : english; }
static int px(int n) { return MulDiv(n, it.dots, 96); }
static HFONT letters(int high, int weight, const wchar_t *face) {
    return CreateFontW(-px(high), 0, 0, 0, weight, 0, 0, 0, DEFAULT_CHARSET, 0, 0, CLEARTYPE_QUALITY, 0, face);
}
static void fill(HDC dc, RECT r, COLORREF colour) {
    SetDCBrushColor(dc, colour);
    FillRect(dc, &r, GetStockObject(DC_BRUSH));
}
/* GDI has no smooth edges: how much of a point the star covers is counted, sixteen times in each. */
static void star(HDC dc, int left, int top, int wide, COLORREF colour) {
    for (int y = 0; y < wide; y++) for (int x = 0; x < wide; x++) {
        int in_it = 0, mixed = 0;
        for (int i = 0; i < 16; i++) {
            float u = (x + (i % 4 + 0.5f) / 4) * 2 / wide - 1, v = (y + (i / 4 + 0.5f) / 4) * 2 / wide - 1;
            if (u < 0) u = -u;
            if (v < 0) v = -v;
            /* sqrt(u) + sqrt(v) < 1 */
            float rest = 1 - u - v;
            if (rest > 0 && 4 * u * v < rest * rest) in_it++;
        }
        for (int k = 0; k < 24; k += 8) mixed |= (((GROUND >> k & 255) * (16 - in_it) + ((int)colour >> k & 255) * in_it) / 16) << k;
        if (in_it) SetPixelV(dc, left + x, top + y, (COLORREF)mixed);
    }
}

static int high_of(HWND words, HFONT font, int wide) {
    wchar_t text[sizeof known / sizeof *known];
    RECT r = {0, 0, wide, 0};
    HDC dc = GetDC(words);
    HGDIOBJ old = SelectObject(dc, font);
    int n = GetWindowTextW(words, text, sizeof text / sizeof *text);
    DrawTextW(dc, text, n, &r, DT_CALCRECT | DT_WORDBREAK | DT_EDITCONTROL | DT_NOPREFIX);
    SelectObject(dc, old);
    ReleaseDC(words, dc);
    return r.bottom;
}

/* Everything in its place, and the window as high as that takes. */
static void lay(HWND w) {
    int wide = px(440), in_it = wide - 2 * px(20), y = px(20), x = wide - px(20);
    MoveWindow(it.head, px(44), y, wide - px(64), px(26), TRUE);
    y += px(36);
    int high = high_of(it.text, it.usual, in_it);
    MoveWindow(it.text, px(20), y, in_it, high, TRUE);
    it.top_row = y += high + px(20);
    MoveWindow(it.more, px(12), y + px(4), px(200), px(28), TRUE);
    y += px(36);
    ShowWindow(it.known, it.is_open ? SW_SHOW : SW_HIDE);
    if (it.is_open) {
        high = high_of(it.known, it.mono, in_it);
        MoveWindow(it.known, px(20), y, in_it, high, TRUE);
        y += high + px(16);
    }
    it.low_row = y;
    HWND row[] = {it.again, it.copy, it.close};
    int size[] = {px(96), px(120), px(72)};
    for (int i = 0; i < 3; i++) {
        x -= size[i];
        MoveWindow(row[i], x, y + px(12), size[i], px(28), TRUE);
        x -= px(8);
    }
    y += px(52);
    RECT now, desk = {0, 0, 0, 0};
    GetWindowRect(w, &now);
    SystemParametersInfoW(SPI_GETWORKAREA, 0, &desk, 0);
    int is_new = now.right == now.left;
    SetWindowPos(w, NULL, is_new ? (desk.left + desk.right - wide) / 2 : now.left, is_new ? (desk.top + desk.bottom - y) / 2 : now.top, wide, y, SWP_NOZORDER);
    InvalidateRect(w, NULL, TRUE);
    InvalidateRect(it.more, NULL, TRUE);
}

static void copy_report(HWND w) {
    int n = MultiByteToWideChar(CP_UTF8, 0, report, -1, NULL, 0);
    HGLOBAL held = GlobalAlloc(GMEM_MOVEABLE, (SIZE_T)n * sizeof(wchar_t));
    if (!held) return;
    MultiByteToWideChar(CP_UTF8, 0, report, -1, GlobalLock(held), n);
    GlobalUnlock(held);
    if (!OpenClipboard(w)) { GlobalFree(held); return; }
    EmptyClipboard();
    if (!SetClipboardData(CF_UNICODETEXT, held)) GlobalFree(held);
    else SetWindowTextW(it.copy, in(L"Copied", L"Kopierad"));
    CloseClipboard();
}

static void begin_again(void) {
    STARTUPINFOW how = {.cb = sizeof how};
    PROCESS_INFORMATION made;
    /* The log is this one's own. */
    SetStdHandle(STD_OUTPUT_HANDLE, NULL);
    SetStdHandle(STD_ERROR_HANDLE, NULL);
    if (!CreateProcessW(exe, GetCommandLineW(), NULL, NULL, FALSE, 0, NULL, NULL, &how, &made)) return;
    AllowSetForegroundWindow(made.dwProcessId);
    CloseHandle(made.hThread);
    CloseHandle(made.hProcess);
}

static void draw_button(const DRAWITEMSTRUCT *d) {
    wchar_t words[64];
    RECT r = d->rcItem;
    int is_main = d->CtlID == AGAIN, is_more = d->CtlID == MORE, is_down = (d->itemState & ODS_SELECTED) != 0;
    fill(d->hDC, r, GROUND);
    if (!is_more) {
        SelectObject(d->hDC, GetStockObject(DC_BRUSH));
        SelectObject(d->hDC, GetStockObject(DC_PEN));
        COLORREF colour = is_main ? 0xf7f7f7 : is_down ? LIT : EDGE;
        SetDCBrushColor(d->hDC, colour);
        SetDCPenColor(d->hDC, colour);
        RoundRect(d->hDC, r.left, r.top, r.right, r.bottom, px(6), px(6));
    }
    if (d->itemState & ODS_FOCUS && !(d->itemState & ODS_NOFOCUSRECT)) {
        RECT inside = {r.left + 2, r.top + 2, r.right - 2, r.bottom - 2};
        SetDCBrushColor(d->hDC, is_main ? GROUND : INK);
        FrameRect(d->hDC, &inside, GetStockObject(DC_BRUSH));
    }
    if (is_more) {
        /* An arrow: to the right, or down when it is open. */
        int s = px(3), x = r.left + px(8) + s, y = (r.top + r.bottom) / 2;
        POINT to_right[] = {{x - s / 2, y - s}, {x + s / 2 + 1, y}, {x - s / 2 - 1, y + s + 1}}, down[] = {{x - s, y - s / 2}, {x, y + s / 2 + 1}, {x + s + 1, y - s / 2 - 1}};
        SelectObject(d->hDC, GetStockObject(DC_PEN));
        SetDCPenColor(d->hDC, QUIET);
        Polyline(d->hDC, it.is_open ? down : to_right, 3);
        r.left += px(24);
    }
    SetBkMode(d->hDC, TRANSPARENT);
    SetTextColor(d->hDC, is_main ? GROUND : is_more ? QUIET : INK);
    SelectObject(d->hDC, is_more ? it.usual : it.strong);
    DrawTextW(d->hDC, words, GetWindowTextW(d->hwndItem, words, 64), &r, DT_SINGLELINE | DT_VCENTER | DT_NOPREFIX | (is_more ? DT_LEFT : DT_CENTER));
}

static LRESULT CALLBACK on_box(HWND w, UINT what, WPARAM a, LPARAM b) {
    switch (what) {
    case WM_PAINT: {
        PAINTSTRUCT p;
        RECT r, line;
        HDC dc = BeginPaint(w, &p);
        GetClientRect(w, &r);
        fill(dc, r, GROUND);
        SetDCBrushColor(dc, EDGE);
        FrameRect(dc, &r, GetStockObject(DC_BRUSH));
        line = (RECT){0, it.top_row, r.right, it.top_row + 1};
        fill(dc, line, EDGE);
        line = (RECT){0, it.low_row, r.right, it.low_row + 1};
        fill(dc, line, EDGE);
        star(dc, px(20), px(24), px(14), FAULT);
        EndPaint(w, &p);
        return 0;
    }
    case WM_ERASEBKGND: return 1;
    case WM_CTLCOLORSTATIC:
        SetTextColor((HDC)a, (HWND)b == it.head ? INK : WORDS);
        SetBkColor((HDC)a, GROUND);
        return (LRESULT)it.ground;
    case WM_DRAWITEM: draw_button((const DRAWITEMSTRUCT *)b); return TRUE;
    /* It has no bar to hold it in, so it is held anywhere. */
    case WM_NCHITTEST: return HTCAPTION;
    case WM_COMMAND:
        if (LOWORD(a) == MORE) { it.is_open = !it.is_open; lay(w); }
        else if (LOWORD(a) == COPY) copy_report(w);
        else if (LOWORD(a) == AGAIN) { begin_again(); DestroyWindow(w); }
        else if (LOWORD(a) == IDCANCEL) DestroyWindow(w);
        return 0;
    case WM_CLOSE: DestroyWindow(w); return 0;
    case WM_DESTROY: PostQuitMessage(0); return 0;
    }
    return DefWindowProcW(w, what, a, b);
}

static HWND part(HWND w, const wchar_t *kind, int id, DWORD style, HFONT font, const wchar_t *words) {
    HWND made = CreateWindowExW(0, kind, words, WS_CHILD | style, 0, 0, 0, 0, w, (HMENU)(INT_PTR)id, GetModuleHandleW(NULL), NULL);
    SendMessageW(made, WM_SETFONT, (WPARAM)font, FALSE);
    return made;
}

/* 0 when Windows makes no window for it. */
static int show_box(const wchar_t *plain) {
    HDC dc = GetDC(NULL);
    it.dots = GetDeviceCaps(dc, LOGPIXELSY);
    ReleaseDC(NULL, dc);
    WNDCLASSW kind = {.style = CS_DROPSHADOW, .lpfnWndProc = on_box, .hInstance = GetModuleHandleW(NULL), .hCursor = LoadCursorW(NULL, (LPCWSTR)IDC_ARROW), .lpszClassName = L"OrionStopped"};
    RegisterClassW(&kind);
    wchar_t said[800];
    _snwprintf(said, 799, in(L"%ls\nIt happened after %llu seconds. It is the game's fault, not yours.\n\nCopy the report and send it to whoever makes the game.",
                             L"%ls\nDet h\u00e4nde efter %llu sekunder. Det \u00e4r spelets fel, inte ditt.\n\nKopiera rapporten och skicka den till den som g\u00f6r spelet."), plain, (GetTickCount64() - began) / 1000);
    HWND w = CreateWindowExW(WS_EX_APPWINDOW, kind.lpszClassName, name, WS_POPUP | WS_CLIPCHILDREN, 0, 0, 0, 0, NULL, NULL, kind.hInstance, NULL);
    if (!w) return 0;
    it.ground = CreateSolidBrush(GROUND);
    it.big = letters(18, FW_MEDIUM, L"Segoe UI");
    it.usual = letters(13, FW_NORMAL, L"Segoe UI");
    it.strong = letters(13, FW_MEDIUM, L"Segoe UI");
    it.mono = letters(12, FW_NORMAL, L"Consolas");
    const DWORD words = WS_VISIBLE | SS_NOPREFIX | SS_EDITCONTROL, press = WS_VISIBLE | WS_TABSTOP | BS_OWNERDRAW;
    wchar_t head[MAX_PATH + 20];
    _snwprintf(head, MAX_PATH + 19, in(L"%ls stopped", L"%ls stannade"), name);
    it.head = part(w, L"STATIC", HEAD, WS_VISIBLE | SS_NOPREFIX | SS_ENDELLIPSIS, it.big, head);
    it.text = part(w, L"STATIC", TEXT, words, it.usual, said);
    it.more = part(w, L"BUTTON", MORE, press, it.usual, in(L"Technical details", L"Teknisk information"));
    it.known = part(w, L"STATIC", KNOWN, SS_NOPREFIX | SS_EDITCONTROL, it.mono, known);
    it.close = part(w, L"BUTTON", IDCANCEL, press, it.strong, in(L"Close", L"St\u00e4ng"));
    it.copy = part(w, L"BUTTON", COPY, press, it.strong, in(L"Copy report", L"Kopiera rapport"));
    it.again = part(w, L"BUTTON", AGAIN, press, it.strong, in(L"Begin again", L"B\u00f6rja om"));
    lay(w);
    /* Windows 11 rounds it a little. */
    HMODULE dwm = LoadLibraryW(L"dwmapi.dll");
    HRESULT (WINAPI *set)(HWND, DWORD, const void *, DWORD) = dwm ? (HRESULT (WINAPI *)(HWND, DWORD, const void *, DWORD))(void *)GetProcAddress(dwm, "DwmSetWindowAttribute") : NULL;
    const DWORD a_little = 3;
    if (set) set(w, 33, &a_little, sizeof a_little);
    /* Where one is, is shown to who goes by the keys. */
    SendMessageW(w, WM_CHANGEUISTATE, MAKEWPARAM(UIS_SET, UISF_HIDEFOCUS), 0);
    ShowWindow(w, SW_SHOW);
    SetForegroundWindow(w);
    SetFocus(it.again);
    for (MSG m; GetMessageW(&m, NULL, 0, 0) > 0;) {
        if (m.message == WM_KEYDOWN && m.wParam == VK_RETURN) SendMessageW(GetFocus(), BM_CLICK, 0, 0);
        else if (!IsDialogMessageW(w, &m)) { TranslateMessage(&m); DispatchMessageW(&m); }
    }
    return 1;
}

/* The runtime's own words begin its last lines, "orion: list index 7 out of range (len 2) at tower.or:214:9". */
static DWORD WINAPI box(void *unused) {
    static char text[65536];
    wchar_t words[1200];
    (void)unused;
    FILE *f = _wfopen(log_path, L"rb");
    if (!f) return 0;
    if (fseek(f, 0, SEEK_END) == 0) {
        long all = ftell(f);
        fseek(f, all > (long)sizeof text - 1 ? all - (long)sizeof text + 1 : 0, SEEK_SET);
    }
    text[fread(text, 1, sizeof text - 1, f)] = 0;
    fclose(f);
    const char *why = NULL;
    for (const char *line = text; line; line = strchr(line, '\n')) {
        if (*line == '\n') line++;
        if (!strncmp(line, "orion: ", 7) || !strncmp(line, "[orion] FATAL", 13)) why = line;
    }
    if (!why) return 0;
    report = text;
    is_swedish = PRIMARYLANGID(GetUserDefaultUILanguage()) == LANG_SWEDISH;
    int n = MultiByteToWideChar(CP_UTF8, 0, why, (int)strcspn(why, "\r\n") < 1000 ? (int)strcspn(why, "\r\n") : 1000, words, 1199);
    words[n > 0 ? n : 0] = 0;
    const wchar_t *what = !wcsncmp(words, L"orion: ", 7) ? words + 7 : words;
    const wchar_t *plain = wcsstr(words, L"graphics card") ? in(L"The game lost touch with the graphics card.", L"Spelet tappade kontakten med grafikkortet.")
                         : wcsstr(words, L"memory") ? in(L"The memory ran out.", L"Minnet tog slut.") : in(L"Something went wrong in the game.", L"N\u00e5got gick fel i spelet.");
    _snwprintf(known, sizeof known / sizeof *known - 1, L"%ls\n\n%ls\n%ls", what, in(L"All it said is in", L"Allt det sa finns i"), log_path);
    if (!show_box(plain)) MessageBoxW(NULL, known, name, MB_OK | MB_SETFOREGROUND);
    return 0;
}

/* A stack that ran out has no room for all that, and another thread has. */
static void look_why(void) {
    static int looked;
    if (looked++) return;
    fflush(NULL);
    HANDLE shown = CreateThread(NULL, 0, box, NULL, 0, NULL);
    if (shown) WaitForSingleObject(shown, INFINITE);
}

__attribute__((constructor)) static void shipped(void) {
    wchar_t folder[MAX_PATH], home[MAX_PATH];
    if (!GetModuleFileNameW(NULL, folder, MAX_PATH)) return;
    wcscpy(exe, folder);
    began = GetTickCount64();
    wchar_t *last = wcsrchr(folder, L'\\');
    if (!last) return;
    wcscpy(name, last + 1);
    *last = 0;
    wchar_t *dot = wcsrchr(name, L'.');
    if (dot) *dot = 0;
    SetCurrentDirectoryW(folder);
    /* Someone who started it from a terminal or a test reads it there. */
    if (GetFileType(GetStdHandle(STD_OUTPUT_HANDLE)) != FILE_TYPE_UNKNOWN) return;
    DWORD n = GetEnvironmentVariableW(L"LOCALAPPDATA", home, MAX_PATH);
    if (!n || n >= MAX_PATH) return;
    _snwprintf(log_path, 2 * MAX_PATH - 1, L"%ls\\%ls", home, name);
    CreateDirectoryW(log_path, NULL);
    _snwprintf(log_path, 2 * MAX_PATH - 1, L"%ls\\%ls\\log.txt", home, name);
    FILE *empty = _wfopen(log_path, L"wb");
    if (!empty) return;
    fclose(empty);
    if (!_wfreopen(log_path, L"ab", stdout) || !_wfreopen(log_path, L"ab", stderr)) return;
    setvbuf(stderr, NULL, _IONBF, 0);
    SetStdHandle(STD_OUTPUT_HANDLE, (HANDLE)_get_osfhandle(_fileno(stdout)));
    SetStdHandle(STD_ERROR_HANDLE, (HANDLE)_get_osfhandle(_fileno(stderr)));
    orion_stopping = look_why;
    atexit(look_why);
}

#else
#include <unistd.h>
#if defined(__APPLE__)
#include <mach-o/dyld.h>
#endif

__attribute__((constructor)) static void shipped(void) {
    char path[4096];
#if defined(__APPLE__)
    unsigned int room = sizeof path;
    if (_NSGetExecutablePath(path, &room) != 0) return;
#else
    ssize_t n = readlink("/proc/self/exe", path, sizeof path - 1);
    if (n <= 0) return;
    path[n] = 0;
#endif
    char *last = strrchr(path, '/');
    if (!last) return;
    *last = 0;
    /* In a Mac app the program is in Contents/MacOS and its files in Contents/Resources. */
    char *inside = strstr(path, ".app/Contents/MacOS");
    if (inside) strcpy(inside, ".app/Contents/Resources");
    if (chdir(path) != 0) return;
}
#endif
