/* steam.c - how orbs/steam reaches the Steam that runs on this computer.
 *
 * Linked in only when a program uses it. Nothing of Valve's is in here: its library is the
 * developer's own copy, loaded when the program runs, and spoken to by the plain C names
 * that it exports. Without it, or without Steam, stm_open says why and the rest does nothing.
 *
 * What Steam tells is read by hand (its "manual dispatch") and laid in a row, and the
 * program takes the news one at a time with stm_next. Nothing here waits for an answer.
 */
#define _CRT_SECURE_NO_WARNINGS 1
typedef long long i64;
char *orion_text_alloc(i64 len);

#if defined(__wasm__) || defined(__ANDROID__) || !(defined(_M_X64) || defined(__x86_64__) || defined(__APPLE__))
/* Steam is on 64-bit Windows, Linux and Mac. */
static const char *copied(const char *t) {
    i64 n = 0;
    while (t[n]) n++;
    char *out = orion_text_alloc(n);
    for (i64 i = 0; i < n; i++) out[i] = t[i];
    return out;
}
#define NOTHING(name, takes) i64 name takes { return 0; }
#define EMPTY(name, takes) const char *name takes { return copied(""); }
#pragma clang diagnostic ignored "-Wunused-parameter"
const char *stm_open(i64 app, const char *named) { return copied("there is no Steam on this kind of device"); }
NOTHING(stm_close, (void)) NOTHING(stm_next, (void)) NOTHING(stm_said, (i64 which)) NOTHING(stm_me, (void))
EMPTY(stm_name, (i64 who)) NOTHING(stm_friends, (void)) NOTHING(stm_friend, (i64 i)) NOTHING(stm_is_here, (i64 who)) NOTHING(stm_plays, (i64 who))
NOTHING(stm_earned, (const char *name)) NOTHING(stm_earn, (const char *name, i64 yes)) NOTHING(stm_count, (const char *name)) NOTHING(stm_set_count, (const char *name, i64 to)) NOTHING(stm_store, (void))
NOTHING(stm_board, (const char *name, i64 low_wins)) EMPTY(stm_board_name, (i64 board)) NOTHING(stm_score, (i64 board, i64 score)) NOTHING(stm_rows, (i64 board, i64 kind, i64 from, i64 to)) NOTHING(stm_row, (i64 rows, i64 i, i64 which))
NOTHING(stm_room_open, (i64 kind, i64 most)) NOTHING(stm_room_enter, (i64 room)) NOTHING(stm_room_leave, (i64 room)) NOTHING(stm_room_find, (const char *key, const char *value)) NOTHING(stm_room_found, (i64 i)) NOTHING(stm_room_owner, (i64 room)) NOTHING(stm_room_most, (i64 room)) NOTHING(stm_room_count, (i64 room)) NOTHING(stm_room_who, (i64 room, i64 i)) NOTHING(stm_room_shut, (i64 room, i64 shut))
EMPTY(stm_room_word, (i64 room, const char *key)) NOTHING(stm_room_set, (i64 room, const char *key, const char *value)) NOTHING(stm_room_ask, (i64 room, i64 who))
NOTHING(stm_file_keep, (const char *name, const char *bytes)) NOTHING(stm_file_size, (const char *name)) EMPTY(stm_file, (const char *name)) NOTHING(stm_file_drop, (const char *name)) NOTHING(stm_files_on, (void))
NOTHING(stm_accept, (i64 who)) NOTHING(stm_hang_up, (i64 who)) NOTHING(stm_send, (i64 who, const char *bytes)) EMPTY(stm_letter, (void)) NOTHING(stm_letter_from, (void))
NOTHING(stm_mods, (void)) NOTHING(stm_mod, (i64 i)) NOTHING(stm_mod_state, (i64 id)) EMPTY(stm_mod_folder, (i64 id)) NOTHING(stm_mod_fetch, (i64 id)) NOTHING(stm_mod_want, (i64 id, i64 yes)) NOTHING(stm_mod_see, (i64 id))
NOTHING(stm_mod_new, (void)) NOTHING(stm_mod_send, (i64 id, const char *title, const char *about, const char *folder, const char *picture, const char *tags, i64 door, const char *note)) NOTHING(stm_mod_part, (void))

#else
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#ifdef _WIN32
#include <windows.h>
#else
#include <dlfcn.h>
#endif
i64 orion_tlen_c(const char *p);
const char *orion_text_empty(void);
const char *exe_path(void);

static const char *as_text(const char *t) {
    size_t n = t ? strlen(t) : 0;
    if (!n) return orion_text_empty();
    char *out = orion_text_alloc((i64)n);
    memcpy(out, t, n);
    return out;
}

/* --- The library --- */

static void *library, *user, *friends, *stats, *rooms, *files, *utils, *messages, *mods;
static int32_t pipe_no;
static i64 app_no;

static void *opened(const char *path) {
#ifdef _WIN32
    wchar_t wide[1024];
    if (!MultiByteToWideChar(CP_UTF8, 0, path, -1, wide, 1024)) return 0;
    for (wchar_t *c = wide; *c; c++) if (*c == '/') *c = '\\';
    return (void *)LoadLibraryExW(wide, 0, LOAD_WITH_ALTERED_SEARCH_PATH);
#else
    return dlopen(path, RTLD_NOW | RTLD_LOCAL);
#endif
}

static void *symbol(const char *name) {
#ifdef _WIN32
    return (void *)GetProcAddress((HMODULE)library, name);
#else
    return dlsym(library, name);
#endif
}

static void unloaded(void) {
    if (!library) return;
#ifdef _WIN32
    FreeLibrary((HMODULE)library);
#else
    dlclose(library);
#endif
    library = 0;
}

/* What is called of it. S is Steam's own object, that the call is made on. */
typedef void *S;
typedef const char *T;
#define CALLS(X) \
    X(int, SteamAPI_InitFlat, (char *)) X(void, SteamAPI_Shutdown, (void)) X(int32_t, SteamAPI_GetHSteamPipe, (void)) \
    X(void, SteamAPI_ManualDispatch_Init, (void)) X(void, SteamAPI_ManualDispatch_RunFrame, (int32_t)) \
    X(bool, SteamAPI_ManualDispatch_GetNextCallback, (int32_t, void *)) X(void, SteamAPI_ManualDispatch_FreeLastCallback, (int32_t)) \
    X(bool, SteamAPI_ManualDispatch_GetAPICallResult, (int32_t, uint64_t, void *, int, int, bool *)) \
    X(uint64_t, SteamAPI_ISteamUser_GetSteamID, (S)) \
    X(T, SteamAPI_ISteamFriends_GetPersonaName, (S)) X(T, SteamAPI_ISteamFriends_GetFriendPersonaName, (S, uint64_t)) \
    X(int, SteamAPI_ISteamFriends_GetFriendCount, (S, int)) X(uint64_t, SteamAPI_ISteamFriends_GetFriendByIndex, (S, int, int)) \
    X(int, SteamAPI_ISteamFriends_GetFriendPersonaState, (S, uint64_t)) X(bool, SteamAPI_ISteamFriends_GetFriendGamePlayed, (S, uint64_t, void *)) \
    X(void, SteamAPI_ISteamFriends_ActivateGameOverlayInviteDialog, (S, uint64_t)) \
    X(bool, SteamAPI_ISteamUserStats_GetAchievement, (S, T, bool *)) X(bool, SteamAPI_ISteamUserStats_SetAchievement, (S, T)) \
    X(bool, SteamAPI_ISteamUserStats_ClearAchievement, (S, T)) X(bool, SteamAPI_ISteamUserStats_StoreStats, (S)) \
    X(bool, SteamAPI_ISteamUserStats_GetStatInt32, (S, T, int32_t *)) X(bool, SteamAPI_ISteamUserStats_SetStatInt32, (S, T, int32_t)) \
    X(uint64_t, SteamAPI_ISteamUserStats_FindOrCreateLeaderboard, (S, T, int, int)) X(T, SteamAPI_ISteamUserStats_GetLeaderboardName, (S, uint64_t)) \
    X(uint64_t, SteamAPI_ISteamUserStats_UploadLeaderboardScore, (S, uint64_t, int, int32_t, const int32_t *, int)) \
    X(uint64_t, SteamAPI_ISteamUserStats_DownloadLeaderboardEntries, (S, uint64_t, int, int, int)) \
    X(bool, SteamAPI_ISteamUserStats_GetDownloadedLeaderboardEntry, (S, uint64_t, int, void *, int32_t *, int)) \
    X(uint64_t, SteamAPI_ISteamMatchmaking_CreateLobby, (S, int, int)) X(uint64_t, SteamAPI_ISteamMatchmaking_JoinLobby, (S, uint64_t)) \
    X(void, SteamAPI_ISteamMatchmaking_LeaveLobby, (S, uint64_t)) X(uint64_t, SteamAPI_ISteamMatchmaking_RequestLobbyList, (S)) \
    X(void, SteamAPI_ISteamMatchmaking_AddRequestLobbyListStringFilter, (S, T, T, int)) X(void, SteamAPI_ISteamMatchmaking_AddRequestLobbyListDistanceFilter, (S, int)) \
    X(uint64_t, SteamAPI_ISteamMatchmaking_GetLobbyByIndex, (S, int)) X(uint64_t, SteamAPI_ISteamMatchmaking_GetLobbyOwner, (S, uint64_t)) \
    X(int, SteamAPI_ISteamMatchmaking_GetLobbyMemberLimit, (S, uint64_t)) X(int, SteamAPI_ISteamMatchmaking_GetNumLobbyMembers, (S, uint64_t)) \
    X(uint64_t, SteamAPI_ISteamMatchmaking_GetLobbyMemberByIndex, (S, uint64_t, int)) X(bool, SteamAPI_ISteamMatchmaking_SetLobbyJoinable, (S, uint64_t, bool)) \
    X(T, SteamAPI_ISteamMatchmaking_GetLobbyData, (S, uint64_t, T)) X(bool, SteamAPI_ISteamMatchmaking_SetLobbyData, (S, uint64_t, T, T)) \
    X(bool, SteamAPI_ISteamMatchmaking_InviteUserToLobby, (S, uint64_t, uint64_t)) \
    X(bool, SteamAPI_ISteamRemoteStorage_FileWrite, (S, T, const void *, int32_t)) X(int32_t, SteamAPI_ISteamRemoteStorage_FileRead, (S, T, void *, int32_t)) \
    X(bool, SteamAPI_ISteamRemoteStorage_FileExists, (S, T)) X(int32_t, SteamAPI_ISteamRemoteStorage_GetFileSize, (S, T)) \
    X(bool, SteamAPI_ISteamRemoteStorage_FileDelete, (S, T)) \
    X(bool, SteamAPI_ISteamRemoteStorage_IsCloudEnabledForAccount, (S)) X(bool, SteamAPI_ISteamRemoteStorage_IsCloudEnabledForApp, (S)) \
    X(void, SteamAPI_ISteamNetworkingUtils_InitRelayNetworkAccess, (S)) \
    X(void, SteamAPI_SteamNetworkingIdentity_SetSteamID64, (void *, uint64_t)) X(uint64_t, SteamAPI_SteamNetworkingIdentity_GetSteamID64, (void *)) \
    X(int, SteamAPI_ISteamNetworkingMessages_SendMessageToUser, (S, const void *, const void *, uint32_t, int, int)) \
    X(int, SteamAPI_ISteamNetworkingMessages_ReceiveMessagesOnChannel, (S, int, void **, int)) \
    X(bool, SteamAPI_ISteamNetworkingMessages_AcceptSessionWithUser, (S, const void *)) X(bool, SteamAPI_ISteamNetworkingMessages_CloseSessionWithUser, (S, const void *)) \
    X(void, SteamAPI_SteamNetworkingMessage_t_Release, (void *)) \
    X(void, SteamAPI_ISteamFriends_ActivateGameOverlayToWebPage, (S, T, int)) \
    X(uint32_t, SteamAPI_ISteamUGC_GetSubscribedItems, (S, uint64_t *, uint32_t, bool)) \
    X(uint32_t, SteamAPI_ISteamUGC_GetItemState, (S, uint64_t)) X(bool, SteamAPI_ISteamUGC_GetItemInstallInfo, (S, uint64_t, uint64_t *, char *, uint32_t, uint32_t *)) \
    X(bool, SteamAPI_ISteamUGC_DownloadItem, (S, uint64_t, bool)) \
    X(uint64_t, SteamAPI_ISteamUGC_SubscribeItem, (S, uint64_t)) X(uint64_t, SteamAPI_ISteamUGC_UnsubscribeItem, (S, uint64_t)) \
    X(uint64_t, SteamAPI_ISteamUGC_CreateItem, (S, uint32_t, int)) X(uint64_t, SteamAPI_ISteamUGC_StartItemUpdate, (S, uint32_t, uint64_t)) \
    X(bool, SteamAPI_ISteamUGC_SetItemTitle, (S, uint64_t, T)) X(bool, SteamAPI_ISteamUGC_SetItemDescription, (S, uint64_t, T)) \
    X(bool, SteamAPI_ISteamUGC_SetItemVisibility, (S, uint64_t, int)) X(bool, SteamAPI_ISteamUGC_SetItemTags, (S, uint64_t, const void *, bool)) \
    X(bool, SteamAPI_ISteamUGC_SetItemContent, (S, uint64_t, T)) X(bool, SteamAPI_ISteamUGC_SetItemPreview, (S, uint64_t, T)) \
    X(uint64_t, SteamAPI_ISteamUGC_SubmitItemUpdate, (S, uint64_t, T)) X(int, SteamAPI_ISteamUGC_GetItemUpdateProgress, (S, uint64_t, uint64_t *, uint64_t *))
#define HELD(gives, name, takes) static gives (*p_##name) takes;
CALLS(HELD)
#define A(name) p_SteamAPI_##name
#define FRIENDS(name) p_SteamAPI_ISteamFriends_##name
#define STATS(name) p_SteamAPI_ISteamUserStats_##name
#define ROOMS(name) p_SteamAPI_ISteamMatchmaking_##name
#define FILES(name) p_SteamAPI_ISteamRemoteStorage_##name
#define MESSAGES(name) p_SteamAPI_ISteamNetworkingMessages_##name
#define MODS(name) p_SteamAPI_ISteamUGC_##name

/* Each SDK has a version of its own of every object, and says which in the name. */
static void *object(const char *name) {
    char whole[96];
    for (int v = 60; v > 0; v--) {
        snprintf(whole, sizeof whole, "SteamAPI_%s_v%03d", name, v);
        void *(*made)(void) = (void *(*)(void))symbol(whole);
        if (made) return made();
    }
    return 0;
}

/* What the news are, and what goes with them; `room_in` and so on in orbs/steam. */
typedef struct { int kind; i64 a, b, c; } News;
#define MOST_NEWS 1024
static News row[MOST_NEWS], now;
static int row_at, row_count;
enum { IS_IN = 1, NO_WAY_IN, ROOM_CHANGED, ASKED_IN, FOUND, COVERED, KNOCKED, BOARD, ROWS, SCORED, FRIENDS_CHANGED, SHUT, MOD_MADE, MOD_SENT, MOD_CAME, MODS_CHANGED };

static void tell(int kind, i64 a, i64 b, i64 c) {
    if (row_count == MOST_NEWS) return;
    row[(row_at + row_count++) % MOST_NEWS] = (News){kind, a, b, c};
}

static const char *failed(const char *why) {
    const char *out = as_text(why);
    unloaded();
    return out;
}

/* "" when Steam is there. `named` is a file, or the SDK's folder. */
const char *stm_open(i64 app, const char *named) {
#if defined(_WIN32)
    const char *file = "steam_api64.dll", *in_sdk = "redistributable_bin/win64/steam_api64.dll";
#elif defined(__APPLE__)
    const char *file = "libsteam_api.dylib", *in_sdk = "redistributable_bin/osx/libsteam_api.dylib";
#else
    const char *file = "libsteam_api.so", *in_sdk = "redistributable_bin/linux64/libsteam_api.so";
#endif
    char path[1024];
    if (library) return as_text("Steam is open already");
    /* Whole paths only, so that no other folder can slip in a library of its own. */
    if (*named) {
        library = opened(named);
        if (!library && snprintf(path, sizeof path, "%s/%s", named, in_sdk) < (int)sizeof path) library = opened(path);
        if (!library && snprintf(path, sizeof path, "%s/%s", named, file) < (int)sizeof path) library = opened(path);
    }
    if (!library) {
        const char *program = exe_path();
        int n = (int)strlen(program);
        while (n && program[n - 1] != '/' && program[n - 1] != '\\') n--;
        if (n && snprintf(path, sizeof path, "%.*s%s", n, program, file) < (int)sizeof path) library = opened(path);
    }
    if (!library) {
        snprintf(path, sizeof path, "%s is not beside the program", file);
        return as_text(path);
    }
#define FETCHED(gives, name, takes) \
    p_##name = (gives (*) takes)symbol(#name); \
    if (!p_##name) return failed("the Steam library lacks " #name ": take it from SDK 1.61 or later");
    CALLS(FETCHED)
    /* Steam says which game it is when it has started it; otherwise the program does. */
    char number[24];
    snprintf(number, sizeof number, "%lld", app);
#ifdef _WIN32
    if (!GetEnvironmentVariableA("SteamAppId", path, sizeof path)) { SetEnvironmentVariableA("SteamAppId", number); SetEnvironmentVariableA("SteamGameId", number); }
#else
    setenv("SteamAppId", number, 0);
    setenv("SteamGameId", number, 0);
#endif
    char why[1024] = {0};
    if (A(InitFlat)(why) != 0) {
        why[sizeof why - 1] = 0;
        return failed(*why ? why : "Steam did not answer");
    }
    A(ManualDispatch_Init)();
    pipe_no = A(GetHSteamPipe)();
    app_no = app;
    user = object("SteamUser");
    friends = object("SteamFriends");
    stats = object("SteamUserStats");
    rooms = object("SteamMatchmaking");
    files = object("SteamRemoteStorage");
    utils = object("SteamNetworkingUtils_SteamAPI");
    messages = object("SteamNetworkingMessages_SteamAPI");
    mods = object("SteamUGC");
    if (!user || !friends || !stats || !rooms || !files || !utils || !messages || !mods) {
        A(Shutdown)();
        return failed("the Steam library is not of the kind that is known here");
    }
    row_at = row_count = 0;
    return orion_text_empty();
}

i64 stm_close(void) {
    if (!library) return 0;
    A(Shutdown)();
    unloaded();
    row_count = 0;
    return 1;
}

/* --- News --- */

static uint64_t u64(const uint8_t *p) { uint64_t v; memcpy(&v, p, 8); return v; }
static int32_t i32(const uint8_t *p) { int32_t v; memcpy(&v, p, 4); return v; }

static void heard(int kind, uint8_t *p, int size) {
    /* On Windows a number of eight bytes begins at a multiple of eight, and elsewhere of four. */
    switch (kind) {
    case 304: tell(FRIENDS_CHANGED, 0, 0, 0); break;
    case 331: if (size >= 1) tell(COVERED, p[0] != 0, 0, 0); break;
    case 333: if (size >= 8) tell(ASKED_IN, (i64)u64(p), size >= 16 ? (i64)u64(p + 8) : 0, 0); break;
    case 504: if (size >= 20) { if (i32(p + 16) == 1) tell(IS_IN, (i64)u64(p), 0, 0); else tell(NO_WAY_IN, i32(p + 16), 0, 0); } break;
    case 505: if (size >= 8) tell(ROOM_CHANGED, (i64)u64(p), 0, 0); break;
    case 506: if (size >= 28) tell(ROOM_CHANGED, (i64)u64(p), (i64)u64(p + 8), i32(p + 24)); break;
    case 510: if (size >= 4) tell(FOUND, i32(p), 0, 0); break;
    /* A room that was made is entered too, and that is told by itself. */
    case 513: if (size >= 12 && i32(p) != 1) tell(NO_WAY_IN, -i32(p), 0, 0); break;
    case 704: tell(SHUT, 0, 0, 0); break;
    case 1104: if (size >= 9) tell(BOARD, p[8] ? (i64)u64(p) : 0, 0, 0); break;
    case 1105: if (size >= 20) tell(ROWS, (i64)u64(p), (i64)u64(p + 8), i32(p + 16)); break;
    case 1106: {
        int at = size >= 32 ? 8 : 4;
        if (size >= at + 24) tell(SCORED, p[0] ? (i64)u64(p + at) : 0, i32(p + at + 16), p[at + 12]);
        break;
    }
    /* Of the workshop. The news of every game come here, so those of this one are picked out. */
    case 1321: case 1322: if (size >= 12 && i32(p + 8) == (int32_t)app_no) tell(MODS_CHANGED, 0, 0, 0); break;
    case 3403: { int at = size >= 24 ? 8 : 4; if (size >= at + 9) tell(MOD_MADE, i32(p), (i64)u64(p + at), p[at + 8] != 0); break; }
    case 3404: if (size >= 16) tell(MOD_SENT, i32(p), (i64)u64(p + 8), p[4] != 0); break;
    case 3405: if (size >= 28 && i32(p) == (int32_t)app_no) tell(MOD_CAME, (i64)u64(p + (size >= 32 ? 8 : 4)), 1, 0); break;
    case 3406: { int at = size >= 24 ? 8 : 4; if (size >= at + 12 && i32(p) == (int32_t)app_no) tell(MOD_CAME, (i64)u64(p + at), i32(p + at + 8), 0); break; }
    case 3418: if (size >= 4 && i32(p) == (int32_t)app_no) tell(MODS_CHANGED, 0, 0, 0); break;
    case 1251: if (size >= 16) { uint64_t who[32] = {0}; memcpy(who, p, (size_t)(size < 256 ? size : 256)); tell(KNOCKED, (i64)A(SteamNetworkingIdentity_GetSteamID64)(who), 0, 0); } break;
    }
}

typedef struct { int32_t user; int kind; uint8_t *bytes; int size; } Callback;

static void hear_steam(void) {
    Callback it;
    A(ManualDispatch_RunFrame)(pipe_no);
    while (row_count < MOST_NEWS && A(ManualDispatch_GetNextCallback)(pipe_no, &it)) {
        if (it.kind == 703 && it.size >= 16) {
            /* The answer to something that was asked. */
            uint64_t answer[64] = {0};
            bool lost = false;
            int kind = i32(it.bytes + 8), size = i32(it.bytes + 12);
            if (size >= 0 && size <= (int)sizeof answer) {
                bool had = A(ManualDispatch_GetAPICallResult)(pipe_no, u64(it.bytes), answer, size, kind, &lost);
                if (had && !lost) heard(kind, (uint8_t *)answer, size);
                else if (kind == 504 || kind == 513) tell(NO_WAY_IN, 0, 0, 0);
                else if (kind == 510) tell(FOUND, 0, 0, 0);
                else if (kind == 1104) tell(BOARD, 0, 0, 0);
                else if (kind == 3403) tell(MOD_MADE, 0, 0, 0);
                else if (kind == 3404) tell(MOD_SENT, 0, 0, 0);
            }
        } else heard(it.kind, it.bytes, it.size);
        A(ManualDispatch_FreeLastCallback)(pipe_no);
    }
}

/* What kind the next news is, or 0 when there is no more this time. */
i64 stm_next(void) {
    if (!library) return 0;
    if (!row_count) hear_steam();
    if (!row_count) return 0;
    now = row[row_at];
    row_at = (row_at + 1) % MOST_NEWS;
    row_count--;
    return now.kind;
}
i64 stm_said(i64 which) { return which == 0 ? now.a : which == 1 ? now.b : now.c; }

/* --- People --- */

i64 stm_me(void) { return library ? (i64)A(ISteamUser_GetSteamID)(user) : 0; }

const char *stm_name(i64 who) {
    if (!library) return orion_text_empty();
    return as_text(who == stm_me() ? FRIENDS(GetPersonaName)(friends) : FRIENDS(GetFriendPersonaName)(friends, (uint64_t)who));
}
/* 4 is those who are friends, and not those who have only asked to be. */
i64 stm_friends(void) { return library ? FRIENDS(GetFriendCount)(friends, 4) : 0; }
i64 stm_friend(i64 i) { return library ? (i64)FRIENDS(GetFriendByIndex)(friends, (int)i, 4) : 0; }
i64 stm_is_here(i64 who) { return library && FRIENDS(GetFriendPersonaState)(friends, (uint64_t)who) != 0; }
/* The room somebody is in when they play this game, 1 when in none that can be seen, and
 * otherwise 0. */
i64 stm_plays(i64 who) {
    struct { uint64_t game; uint32_t ip; uint16_t port, query; uint64_t room; uint64_t spare; } it = {0};
    if (!library || !FRIENDS(GetFriendGamePlayed)(friends, (uint64_t)who, &it) || (i64)(it.game & 0xffffff) != app_no) return 0;
    return it.room ? (i64)it.room : 1;
}

/* --- What is earned and counted --- */

i64 stm_earned(const char *name) { bool yes = false; return library && STATS(GetAchievement)(stats, name, &yes) && yes; }
i64 stm_earn(const char *name, i64 yes) { return library && (yes ? STATS(SetAchievement) : STATS(ClearAchievement))(stats, name); }
i64 stm_count(const char *name) { int32_t n = 0; return library && STATS(GetStatInt32)(stats, name, &n) ? n : 0; }
i64 stm_set_count(const char *name, i64 to) { return library && STATS(SetStatInt32)(stats, name, (int32_t)to); }
i64 stm_store(void) { return library && STATS(StoreStats)(stats); }

i64 stm_board(const char *name, i64 low_wins) { return library && STATS(FindOrCreateLeaderboard)(stats, name, low_wins ? 1 : 2, 1) != 0; }
const char *stm_board_name(i64 board) { return library ? as_text(STATS(GetLeaderboardName)(stats, (uint64_t)board)) : orion_text_empty(); }
/* Only a better one than before is kept. */
i64 stm_score(i64 board, i64 score) { return library && STATS(UploadLeaderboardScore)(stats, (uint64_t)board, 1, (int32_t)score, 0, 0) != 0; }
i64 stm_rows(i64 board, i64 kind, i64 from, i64 to) { return library && STATS(DownloadLeaderboardEntries)(stats, (uint64_t)board, (int)kind, (int)from, (int)to) != 0; }
i64 stm_row(i64 rows, i64 i, i64 which) {
    uint64_t it[8] = {0};
    if (!library || !STATS(GetDownloadedLeaderboardEntry)(stats, (uint64_t)rows, (int)i, it, 0, 0)) return 0;
    return which == 0 ? (i64)it[0] : i32((uint8_t *)it + (which == 1 ? 8 : 12));
}

/* --- Rooms, which Steam calls lobbies --- */

i64 stm_room_open(i64 kind, i64 most) {
    if (!library) return 0;
    /* The way through Valve's net takes a while to find, so it is looked for already. */
    p_SteamAPI_ISteamNetworkingUtils_InitRelayNetworkAccess(utils);
    return ROOMS(CreateLobby)(rooms, (int)kind, (int)most) != 0;
}
i64 stm_room_enter(i64 room) {
    if (!library) return 0;
    p_SteamAPI_ISteamNetworkingUtils_InitRelayNetworkAccess(utils);
    return ROOMS(JoinLobby)(rooms, (uint64_t)room) != 0;
}
i64 stm_room_leave(i64 room) { if (library) ROOMS(LeaveLobby)(rooms, (uint64_t)room); return 0; }
/* Those anywhere in the world, with that word in them when there is a key. */
i64 stm_room_find(const char *key, const char *value) {
    if (!library) return 0;
    ROOMS(AddRequestLobbyListDistanceFilter)(rooms, 3);
    if (*key) ROOMS(AddRequestLobbyListStringFilter)(rooms, key, value, 0);
    return ROOMS(RequestLobbyList)(rooms) != 0;
}
i64 stm_room_found(i64 i) { return library ? (i64)ROOMS(GetLobbyByIndex)(rooms, (int)i) : 0; }
i64 stm_room_owner(i64 room) { return library ? (i64)ROOMS(GetLobbyOwner)(rooms, (uint64_t)room) : 0; }
i64 stm_room_most(i64 room) { return library ? ROOMS(GetLobbyMemberLimit)(rooms, (uint64_t)room) : 0; }
i64 stm_room_count(i64 room) { return library ? ROOMS(GetNumLobbyMembers)(rooms, (uint64_t)room) : 0; }
i64 stm_room_who(i64 room, i64 i) { return library ? (i64)ROOMS(GetLobbyMemberByIndex)(rooms, (uint64_t)room, (int)i) : 0; }
i64 stm_room_shut(i64 room, i64 shut) { return library && ROOMS(SetLobbyJoinable)(rooms, (uint64_t)room, !shut); }
const char *stm_room_word(i64 room, const char *key) { return library ? as_text(ROOMS(GetLobbyData)(rooms, (uint64_t)room, key)) : orion_text_empty(); }
i64 stm_room_set(i64 room, const char *key, const char *value) { return library && ROOMS(SetLobbyData)(rooms, (uint64_t)room, key, value); }
/* With nobody named, Steam's own window asks whom. */
i64 stm_room_ask(i64 room, i64 who) {
    if (!library) return 0;
    if (who) return ROOMS(InviteUserToLobby)(rooms, (uint64_t)room, (uint64_t)who);
    FRIENDS(ActivateGameOverlayInviteDialog)(friends, (uint64_t)room);
    return 1;
}

/* --- Files in Steam's cloud --- */

i64 stm_files_on(void) { return library && FILES(IsCloudEnabledForAccount)(files) && FILES(IsCloudEnabledForApp)(files); }
i64 stm_file_keep(const char *name, const char *bytes) {
    i64 n = orion_tlen_c(bytes);
    return library && n <= 100 * 1024 * 1024 && FILES(FileWrite)(files, name, bytes, (int32_t)n);
}
i64 stm_file_size(const char *name) { return library && FILES(FileExists)(files, name) ? FILES(GetFileSize)(files, name) : -1; }
const char *stm_file(const char *name) {
    i64 n = stm_file_size(name);
    if (n <= 0) return orion_text_empty();
    char *out = orion_text_alloc(n);
    return FILES(FileRead)(files, name, out, (int32_t)n) == n ? out : orion_text_empty();
}
i64 stm_file_drop(const char *name) { return library && FILES(FileDelete)(files, name); }

/* --- Letters between players, through Valve's own net --- */

/* Larger than the 136 bytes that Steam's own takes. */
typedef struct { uint64_t held[32]; } Who;
static Who who_is(i64 who) {
    Who it = {{0}};
    p_SteamAPI_SteamNetworkingIdentity_SetSteamID64(&it, (uint64_t)who);
    return it;
}
i64 stm_accept(i64 who) { if (!library) return 0; Who it = who_is(who); return MESSAGES(AcceptSessionWithUser)(messages, &it); }
i64 stm_hang_up(i64 who) { if (!library) return 0; Who it = who_is(who); return MESSAGES(CloseSessionWithUser)(messages, &it); }
/* 33 is: may be lost, goes at once, and opens a way again that has broken. */
i64 stm_send(i64 who, const char *bytes) {
    if (!library) return 0;
    Who it = who_is(who);
    return MESSAGES(SendMessageToUser)(messages, &it, bytes, (uint32_t)orion_tlen_c(bytes), 33, 0) == 1;
}
static i64 letter_from;
/* The next that has come. When there is none stm_letter_from is 0. */
const char *stm_letter(void) {
    struct Message { void *bytes; int32_t size; uint32_t line; uint8_t from[136]; } *it = 0;
    letter_from = 0;
    if (!library || MESSAGES(ReceiveMessagesOnChannel)(messages, 0, (void **)&it, 1) != 1 || !it) return orion_text_empty();
    Who from = {{0}};
    memcpy(&from, it->from, sizeof it->from);
    letter_from = (i64)p_SteamAPI_SteamNetworkingIdentity_GetSteamID64(&from);
    char *out = orion_text_alloc(it->size);
    memcpy(out, it->bytes, (size_t)it->size);
    p_SteamAPI_SteamNetworkingMessage_t_Release(it);
    return out;
}
i64 stm_letter_from(void) { return letter_from; }

/* --- The workshop: what players have made and share --- */

#define MOST_MODS 1024
static uint64_t mod_ids[MOST_MODS];
/* How many the player subscribes to, and has not rested in Steam. */
i64 stm_mods(void) { return library ? MODS(GetSubscribedItems)(mods, mod_ids, MOST_MODS, false) : 0; }
i64 stm_mod(i64 i) { return i >= 0 && i < MOST_MODS ? (i64)mod_ids[i] : 0; }
i64 stm_mod_state(i64 id) { return library ? MODS(GetItemState)(mods, (uint64_t)id) : 0; }
/* Where it lies on this computer, or "". */
const char *stm_mod_folder(i64 id) {
    char path[4096] = {0};
    uint64_t size = 0;
    uint32_t when = 0;
    if (!library || !MODS(GetItemInstallInfo)(mods, (uint64_t)id, &size, path, sizeof path, &when)) return orion_text_empty();
    path[sizeof path - 1] = 0;
    for (char *c = path; *c; c++) if (*c == '\\') *c = '/';
    return as_text(path);
}
i64 stm_mod_fetch(i64 id) { return library && MODS(DownloadItem)(mods, (uint64_t)id, true); }
i64 stm_mod_want(i64 id, i64 yes) { return library && (yes ? MODS(SubscribeItem) : MODS(UnsubscribeItem))(mods, (uint64_t)id) != 0; }
/* The page of one, or with 0 the workshop of the game, in Steam's window over it. */
i64 stm_mod_see(i64 id) {
    char where[96];
    if (!library) return 0;
    if (id) snprintf(where, sizeof where, "steam://url/CommunityFilePage/%lld", id);
    else snprintf(where, sizeof where, "steam://url/SteamWorkshopPage/%lld", app_no);
    FRIENDS(ActivateGameOverlayToWebPage)(friends, where, 0);
    return 1;
}

static uint64_t sending;
i64 stm_mod_new(void) { return library && MODS(CreateItem)(mods, (uint32_t)app_no, 0) != 0; }

/* Steam asks for whole paths. */
static bool whole_path(const char *path, char *out, int size) {
#ifdef _WIN32
    wchar_t wide[1024], full[1024];
    if (!MultiByteToWideChar(CP_UTF8, 0, path, -1, wide, 1024)) return false;
    DWORD n = GetFullPathNameW(wide, 1024, full, 0);
    return n && n < 1024 && WideCharToMultiByte(CP_UTF8, 0, full, -1, out, size, 0, 0) > 0;
#else
    char *full = realpath(path, 0);
    bool fits = full && snprintf(out, (size_t)size, "%s", full) < size;
    free(full);
    return fits;
#endif
}

/* 1 when it is on its way. What is "", and a door below 0, is left as it is there. `tags` has a new line between them. */
i64 stm_mod_send(i64 id, const char *title, const char *about, const char *folder, const char *picture, const char *tags, i64 door, const char *note) {
    char path[4096], words[1024];
    const char *each[32];
    struct { const char **words; int32_t count; } list = {each, 0};
    if (!library || !whole_path(folder, path, sizeof path)) return 0;
    uint64_t it = MODS(StartItemUpdate)(mods, (uint32_t)app_no, (uint64_t)id);
    if (it == UINT64_MAX) return 0;
    if (!MODS(SetItemTitle)(mods, it, title) || !MODS(SetItemContent)(mods, it, path)) return 0;
    if ((*about && !MODS(SetItemDescription)(mods, it, about)) || (door >= 0 && !MODS(SetItemVisibility)(mods, it, (int)door))) return 0;
    if (*picture && (!whole_path(picture, path, sizeof path) || !MODS(SetItemPreview)(mods, it, path))) return 0;
    if (*tags && snprintf(words, sizeof words, "%s", tags) < (int)sizeof words) {
        for (char *at = words; at && *at && list.count < 32;) {
            each[list.count++] = at;
            at = strchr(at, '\n');
            if (at) *at++ = 0;
        }
        if (!MODS(SetItemTags)(mods, it, &list, false)) return 0;
    }
    sending = it;
    return MODS(SubmitItemUpdate)(mods, it, note) != 0;
}
/* How far it has come, in thousandths of the step that Steam is at, and 10,000 for each step before. */
i64 stm_mod_part(void) {
    uint64_t done = 0, all = 0;
    if (!library || !sending) return 0;
    int step = MODS(GetItemUpdateProgress)(mods, sending, &done, &all);
    return (i64)step * 10000 + (all ? (i64)(done * 1000 / all) : 0);
}
#endif
