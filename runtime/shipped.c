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

extern void (*orion_stopping)(void);   /* orion_rt.c: called where no exit is */
static wchar_t name[MAX_PATH], log_path[2 * MAX_PATH];

/* The runtime's own words begin its last lines, "orion: list index 7 out of range". */
static DWORD WINAPI box(void *unused) {
    static char text[65536];
    wchar_t words[1200], said[2600];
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
    int n = MultiByteToWideChar(CP_UTF8, 0, why, (int)strnlen(why, 1000), words, 1199);
    words[n > 0 ? n : 0] = 0;
    _snwprintf(said, 2599, L"%ls stopped.\n\n%ls\n\nAll it said is in\n%ls", name, words, log_path);
    MessageBoxW(NULL, said, name, MB_OK | MB_ICONERROR | MB_SETFOREGROUND);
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
