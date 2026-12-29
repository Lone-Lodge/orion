/* stand_in.c - what orbs/steam is tried against, since no test can have a Steam that is signed in.
 *
 * It answers to the names that orbs/steam calls, as Valve's public documentation says they
 * answer, for up to nine players on this computer who share the file STAND_IN_STATE. STAND_IN
 * says who one is, and without it there is "no Steam". It has no part in any game.
 * Nothing in it is Valve's, and it shows nothing of how the real one behaves beyond that.
 */
#define _CRT_SECURE_NO_WARNINGS 1
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#ifdef _WIN32
#include <windows.h>
#define API __declspec(dllexport)
#pragma pack(push, 8)
#else
#include <fcntl.h>
#include <sys/mman.h>
#include <unistd.h>
#define API __attribute__((visibility("default")))
#pragma pack(push, 4)
#endif
typedef uint64_t u64;
typedef struct { int result; u64 room; } Created;
typedef struct { u64 room; uint32_t unused; bool locked; uint32_t answer; } Entered;
typedef struct { u64 room, member; uint8_t ok; } Changed;
typedef struct { u64 room, who, by; uint32_t how; } Moved;
typedef struct { u64 call; int kind; uint32_t size; } Completed;
typedef struct { u64 board; uint8_t found; } Found;
typedef struct { u64 board, rows; int count; } Rows;
typedef struct { uint8_t ok; u64 board; int score; uint8_t better; int rank, before; } Scored;
typedef struct { u64 who; int rank, score, details; u64 file; } Row;
typedef struct { int result; u64 item; bool must_agree; } Made;
typedef struct { int result; bool must_agree; u64 item; } Sent;
typedef struct { uint32_t app; u64 item, old, manifest; } Installed;
typedef struct { uint32_t app; u64 item; int result; } Fetched;
#pragma pack(pop)
typedef struct { int kind; u64 who; uint8_t rest[120]; } Identity; /* 136 bytes */
typedef struct { void *bytes; int size; uint32_t line; Identity from; } Message;

#define FIRST 76561197960287930ULL
typedef struct { u64 id, owner; int kind, most, shut, count; u64 who[8]; int words; char key[8][32], value[8][64]; } Room;
typedef struct { u64 to; int turn, kind, size; uint8_t bytes[64]; } Note;
typedef struct { u64 to, from; int turn, size; uint8_t bytes[4096]; } Mail;
typedef struct { u64 id; int wanted[10], seen; char title[128], folder[512], tags[64]; } Item;
typedef struct { int busy, turn; Item items[8]; Room rooms[8]; Note notes[128]; Mail mails[256]; } State;
static State *all;
static u64 me;

static void hold(void) { while (__sync_lock_test_and_set(&all->busy, 1)) {} }
static void let(void) { __sync_lock_release(&all->busy); }

static void note(u64 to, int kind, const void *bytes, int size) {
    for (int i = 0; i < 128; i++) if (!all->notes[i].to) {
        Note *n = &all->notes[i];
        n->to = to; n->turn = ++all->turn; n->kind = kind; n->size = size;
        memcpy(n->bytes, bytes, (size_t)size);
        return;
    }
}
static struct { int kind, size; uint8_t bytes[64]; } calls[256];
static int call_count;
static u64 answer(int kind, const void *bytes, int size) {
    int at = ++call_count % 256;
    calls[at].kind = kind; calls[at].size = size;
    memcpy(calls[at].bytes, bytes, (size_t)size);
    Completed done = {(u64)at, kind, (uint32_t)size};
    note(me, 703, &done, sizeof done);
    return (u64)at;
}
static Room *room_at(u64 id) { for (int i = 0; i < 8; i++) if (id && all->rooms[i].id == id) return &all->rooms[i]; return 0; }

API int SteamAPI_InitFlat(char *why) {
    const char *who = getenv("STAND_IN"), *path = getenv("STAND_IN_STATE");
    if (!who || !path) { strcpy(why, "Steam is not running"); return 2; }
    char app[16] = "";
#ifdef _WIN32
    GetEnvironmentVariableA("SteamAppId", app, sizeof app);
#else
    if (getenv("SteamAppId")) strncpy(app, getenv("SteamAppId"), 15);
#endif
    if (strcmp(app, "480")) { strcpy(why, "another game"); return 1; }
    me = FIRST + (u64)atoi(who);
#ifdef _WIN32
    HANDLE f = CreateFileA(path, GENERIC_READ | GENERIC_WRITE, FILE_SHARE_READ | FILE_SHARE_WRITE, 0, OPEN_ALWAYS, 0, 0);
    HANDLE m = CreateFileMappingA(f, 0, PAGE_READWRITE, 0, sizeof(State), 0);
    all = (State *)MapViewOfFile(m, FILE_MAP_ALL_ACCESS, 0, 0, sizeof(State));
#else
    int f = open(path, O_RDWR | O_CREAT, 0600);
    if (ftruncate(f, sizeof(State))) return 1;
    all = (State *)mmap(0, sizeof(State), PROT_READ | PROT_WRITE, MAP_SHARED, f, 0);
#endif
    /* A stranger writes to everybody at once. */
    hold();
    all->mails[255] = (Mail){me, FIRST + 99, ++all->turn, 5, "hello"};
    let();
    return 0;
}
API void SteamAPI_Shutdown(void) { fprintf(stderr, "shut down\n"); }
API int32_t SteamAPI_GetHSteamPipe(void) { return 7; }

/* --- News --- */
static bool lets_in[100];
static uint8_t given[136];
API void SteamAPI_ManualDispatch_Init(void) {}
API void SteamAPI_ManualDispatch_RunFrame(int32_t pipe) { (void)pipe; }
API bool SteamAPI_ManualDispatch_GetNextCallback(int32_t pipe, void *out) {
    struct { int32_t user; int kind; uint8_t *bytes; int size; } it = {1, 0, given, 0};
    if (pipe != 7) return false;
    hold();
    Note *first = 0;
    for (int i = 0; i < 128; i++) if (all->notes[i].to == me && (!first || all->notes[i].turn < first->turn)) first = &all->notes[i];
    if (first) {
        it.kind = first->kind; it.size = first->size;
        memcpy(given, first->bytes, (size_t)first->size);
        first->to = 0;
    } else for (int i = 0; i < 256; i++) if (all->mails[i].to == me && !lets_in[all->mails[i].from - FIRST]) {
        /* The first letter from somebody new waits for a yes, and is asked for again by the next. */
        Identity from = {16, all->mails[i].from, {0}};
        all->mails[i].to = 0;
        it.kind = 1251; it.size = sizeof from;
        memcpy(given, &from, sizeof from);
        break;
    }
    let();
    if (!it.kind) return false;
    memcpy(out, &it, sizeof it);
    return true;
}
API void SteamAPI_ManualDispatch_FreeLastCallback(int32_t pipe) { (void)pipe; }
API bool SteamAPI_ManualDispatch_GetAPICallResult(int32_t pipe, u64 call, void *out, int size, int kind, bool *lost) {
    (void)pipe;
    *lost = false;
    if (calls[call].kind != kind || calls[call].size != size) return false;
    memcpy(out, calls[call].bytes, (size_t)size);
    return true;
}

/* --- Each object, by the version it has in an SDK --- */
static int object;
#define OBJECT(name) API void *SteamAPI_##name(void) { return &object; }
OBJECT(SteamUser_v023) OBJECT(SteamFriends_v018) OBJECT(SteamUserStats_v013) OBJECT(SteamMatchmaking_v009)
OBJECT(SteamRemoteStorage_v016) OBJECT(SteamNetworkingUtils_SteamAPI_v004) OBJECT(SteamNetworkingMessages_SteamAPI_v002) OBJECT(SteamUGC_v021)
typedef void *S;
typedef const char *T;

API u64 SteamAPI_ISteamUser_GetSteamID(S s) { (void)s; return me; }
static T name_of(u64 who) { return who == FIRST + 1 ? "\xc3\x85sa" : who == FIRST + 2 ? "Bo" : "[unknown]"; }
API T SteamAPI_ISteamFriends_GetPersonaName(S s) { (void)s; return name_of(me); }
API T SteamAPI_ISteamFriends_GetFriendPersonaName(S s, u64 who) { (void)s; return name_of(who); }
API int SteamAPI_ISteamFriends_GetFriendCount(S s, int which) { (void)s; return which == 4 ? 1 : 0; }
API u64 SteamAPI_ISteamFriends_GetFriendByIndex(S s, int i, int which) { (void)s; (void)i; (void)which; return me == FIRST + 1 ? FIRST + 2 : FIRST + 1; }
API int SteamAPI_ISteamFriends_GetFriendPersonaState(S s, u64 who) { (void)s; (void)who; return 1; }
API bool SteamAPI_ISteamFriends_GetFriendGamePlayed(S s, u64 who, void *out) {
    (void)s;
    struct { u64 game; uint32_t ip; uint16_t a, b; u64 room; } it = {480, 0, 0, 0, 0};
    for (int i = 0; i < 8; i++) for (int k = 0; k < all->rooms[i].count; k++) if (all->rooms[i].who[k] == who) it.room = all->rooms[i].id;
    memcpy(out, &it, sizeof it);
    return true;
}
API void SteamAPI_ISteamFriends_ActivateGameOverlayInviteDialog(S s, u64 room) { (void)s; (void)room; uint8_t on[8] = {1}; hold(); note(me, 331, on, 8); let(); }

/* --- What is earned --- */
static bool has_boat;
static int boats, kept_boats;
API bool SteamAPI_ISteamUserStats_GetAchievement(S s, T name, bool *yes) { (void)s; if (strcmp(name, "FIRST_BOAT")) return false; *yes = has_boat; return true; }
API bool SteamAPI_ISteamUserStats_SetAchievement(S s, T name) { (void)s; if (strcmp(name, "FIRST_BOAT")) return false; has_boat = true; return true; }
API bool SteamAPI_ISteamUserStats_ClearAchievement(S s, T name) { (void)s; if (strcmp(name, "FIRST_BOAT")) return false; has_boat = false; return true; }
API bool SteamAPI_ISteamUserStats_StoreStats(S s) { (void)s; kept_boats = boats; fprintf(stderr, "stored boat %d boats %d\n", has_boat, kept_boats); return true; }
API bool SteamAPI_ISteamUserStats_GetStatInt32(S s, T name, int32_t *n) { (void)s; if (strcmp(name, "BOATS")) return false; *n = boats; return true; }
API bool SteamAPI_ISteamUserStats_SetStatInt32(S s, T name, int32_t n) { (void)s; if (strcmp(name, "BOATS")) return false; boats = n; return true; }
API u64 SteamAPI_ISteamUserStats_FindOrCreateLeaderboard(S s, T name, int sort, int show) {
    (void)s;
    fprintf(stderr, "board %s %d %d\n", name, sort, show);
    Found it = {5000000000ULL, 1};
    hold(); u64 call = answer(1104, &it, sizeof it); let();
    return call;
}
API T SteamAPI_ISteamUserStats_GetLeaderboardName(S s, u64 board) { (void)s; return board == 5000000000ULL ? "Fastest" : ""; }
static int best;
API u64 SteamAPI_ISteamUserStats_UploadLeaderboardScore(S s, u64 board, int how, int32_t score, const int32_t *more, int count) {
    (void)s; (void)how; (void)more; (void)count;
    best = score;
    Scored it = {1, board, score, 1, 2, 0};
    hold(); u64 call = answer(1106, &it, sizeof it); let();
    return call;
}
API u64 SteamAPI_ISteamUserStats_DownloadLeaderboardEntries(S s, u64 board, int kind, int from, int to) {
    (void)s;
    fprintf(stderr, "rows %d %d %d\n", kind, from, to);
    Rows it = {board, 6000000000ULL, 2};
    hold(); u64 call = answer(1105, &it, sizeof it); let();
    return call;
}
API bool SteamAPI_ISteamUserStats_GetDownloadedLeaderboardEntry(S s, u64 rows, int i, void *out, int32_t *more, int count) {
    (void)s; (void)more; (void)count;
    if (rows != 6000000000ULL || i > 1) return false;
    Row it = {i ? me : FIRST + 2, i + 1, i ? best : 40, 0, 0};
    memcpy(out, &it, sizeof it);
    return true;
}

/* --- Rooms --- */
static void tell_room(Room *r, u64 who, int how) {
    Moved it = {r->id, who, who, (uint32_t)how};
    for (int i = 0; i < r->count; i++) if (r->who[i] != who) note(r->who[i], 506, &it, sizeof it);
}
API u64 SteamAPI_ISteamMatchmaking_CreateLobby(S s, int kind, int most) {
    (void)s;
    hold();
    u64 call = 0;
    for (int i = 0; i < 8 && !call; i++) if (!all->rooms[i].count) {
        u64 id = 109775240000000000ULL + (u64)++all->turn;
        all->rooms[i] = (Room){.id = id, .owner = me, .kind = kind, .most = most, .count = 1, .who = {me}};
        Created made = {1, id};
        Entered in = {id, 0, false, 1};
        call = answer(513, &made, sizeof made);
        note(me, 504, &in, sizeof in);
    }
    let();
    return call;
}
API u64 SteamAPI_ISteamMatchmaking_JoinLobby(S s, u64 id) {
    (void)s;
    hold();
    Room *r = room_at(id);
    Entered in = {id, 0, false, !r ? 2 : r->shut ? 3 : r->count == r->most ? 4 : 1};
    if (in.answer == 1) { tell_room(r, me, 1); r->who[r->count++] = me; }
    u64 call = answer(504, &in, sizeof in);
    let();
    return call;
}
API void SteamAPI_ISteamMatchmaking_LeaveLobby(S s, u64 id) {
    (void)s;
    hold();
    Room *r = room_at(id);
    if (r) {
        for (int i = 0; i < r->count; i++) if (r->who[i] == me) r->who[i] = r->who[--r->count];
        tell_room(r, me, 2);
        if (r->owner == me) r->owner = r->who[0];
    }
    let();
}
static char want_key[32], want_value[64];
API void SteamAPI_ISteamMatchmaking_AddRequestLobbyListDistanceFilter(S s, int distance) { (void)s; (void)distance; want_key[0] = 0; }
API void SteamAPI_ISteamMatchmaking_AddRequestLobbyListStringFilter(S s, T key, T value, int how) { (void)s; (void)how; strncpy(want_key, key, 31); strncpy(want_value, value, 63); }
static T word_in(Room *r, T key) { for (int i = 0; r && i < r->words; i++) if (!strcmp(r->key[i], key)) return r->value[i]; return ""; }
static u64 found[8];
API u64 SteamAPI_ISteamMatchmaking_RequestLobbyList(S s) {
    (void)s;
    uint32_t n = 0;
    hold();
    for (int i = 0; i < 8; i++) {
        Room *r = &all->rooms[i];
        if (r->count && r->kind == 2 && !r->shut && (!want_key[0] || !strcmp(word_in(r, want_key), want_value))) found[n++] = r->id;
    }
    u64 call = answer(510, &n, sizeof n);
    let();
    return call;
}
API u64 SteamAPI_ISteamMatchmaking_GetLobbyByIndex(S s, int i) { (void)s; return found[i]; }
API u64 SteamAPI_ISteamMatchmaking_GetLobbyOwner(S s, u64 id) { (void)s; Room *r = room_at(id); return r ? r->owner : 0; }
API int SteamAPI_ISteamMatchmaking_GetLobbyMemberLimit(S s, u64 id) { (void)s; Room *r = room_at(id); return r ? r->most : 0; }
API int SteamAPI_ISteamMatchmaking_GetNumLobbyMembers(S s, u64 id) { (void)s; Room *r = room_at(id); return r ? r->count : 0; }
API u64 SteamAPI_ISteamMatchmaking_GetLobbyMemberByIndex(S s, u64 id, int i) { (void)s; Room *r = room_at(id); return r && i < r->count ? r->who[i] : 0; }
API bool SteamAPI_ISteamMatchmaking_SetLobbyJoinable(S s, u64 id, bool open) { (void)s; Room *r = room_at(id); if (r) r->shut = !open; return r != 0; }
API T SteamAPI_ISteamMatchmaking_GetLobbyData(S s, u64 id, T key) { (void)s; return word_in(room_at(id), key); }
API bool SteamAPI_ISteamMatchmaking_SetLobbyData(S s, u64 id, T key, T value) {
    (void)s;
    hold();
    Room *r = room_at(id);
    if (r && r->owner == me && r->words < 8) {
        strncpy(r->key[r->words], key, 31);
        strncpy(r->value[r->words++], value, 63);
        Changed it = {id, id, 1};
        for (int i = 0; i < r->count; i++) note(r->who[i], 505, &it, sizeof it);
    }
    let();
    return r != 0;
}
/* Whoever is asked says yes at once. */
API bool SteamAPI_ISteamMatchmaking_InviteUserToLobby(S s, u64 room, u64 who) { (void)s; u64 it[2] = {room, me}; hold(); note(who, 333, it, 16); let(); return true; }

/* --- Files --- */
static char file_name[64], *file_bytes;
static int file_size;
API bool SteamAPI_ISteamRemoteStorage_FileWrite(S s, T name, const void *bytes, int32_t n) {
    (void)s;
    strncpy(file_name, name, 63);
    file_bytes = (char *)realloc(file_bytes, (size_t)n + 1);
    memcpy(file_bytes, bytes, (size_t)n);
    file_size = n;
    return true;
}
static bool is_file(T name) { return file_name[0] && !strcmp(name, file_name); }
API int32_t SteamAPI_ISteamRemoteStorage_FileRead(S s, T name, void *to, int32_t n) { (void)s; if (!is_file(name)) return 0; memcpy(to, file_bytes, (size_t)n); return n; }
API bool SteamAPI_ISteamRemoteStorage_FileExists(S s, T name) { (void)s; return is_file(name); }
API int32_t SteamAPI_ISteamRemoteStorage_GetFileSize(S s, T name) { (void)s; return is_file(name) ? file_size : 0; }
API bool SteamAPI_ISteamRemoteStorage_FileDelete(S s, T name) { (void)s; bool was = is_file(name); if (was) file_name[0] = 0; return was; }
API bool SteamAPI_ISteamRemoteStorage_IsCloudEnabledForAccount(S s) { (void)s; return true; }
API bool SteamAPI_ISteamRemoteStorage_IsCloudEnabledForApp(S s) { (void)s; return true; }

/* --- Letters --- */
API void SteamAPI_ISteamNetworkingUtils_InitRelayNetworkAccess(S s) { (void)s; }
API void SteamAPI_SteamNetworkingIdentity_SetSteamID64(void *it, u64 who) { ((Identity *)it)->kind = 16; ((Identity *)it)->who = who; }
API u64 SteamAPI_SteamNetworkingIdentity_GetSteamID64(void *it) { return ((Identity *)it)->kind == 16 ? ((Identity *)it)->who : 0; }
API bool SteamAPI_ISteamNetworkingMessages_AcceptSessionWithUser(S s, const void *who) { (void)s; u64 id = ((const Identity *)who)->who; lets_in[id - FIRST] = true; fprintf(stderr, "let in %d\n", (int)(id - FIRST)); return true; }
API bool SteamAPI_ISteamNetworkingMessages_CloseSessionWithUser(S s, const void *who) { (void)s; u64 id = ((const Identity *)who)->who; lets_in[id - FIRST] = false; return true; }
API int SteamAPI_ISteamNetworkingMessages_SendMessageToUser(S s, const void *who, const void *bytes, uint32_t n, int how, int channel) {
    (void)s; (void)how;
    u64 to = ((const Identity *)who)->who;
    if (channel || n > 4096) return 8;
    lets_in[to - FIRST] = true;
    hold();
    for (int i = 0; i < 255; i++) if (!all->mails[i].to) {
        Mail *m = &all->mails[i];
        m->to = to; m->from = me; m->turn = ++all->turn; m->size = (int)n;
        memcpy(m->bytes, bytes, n);
        break;
    }
    let();
    return 1;
}
API int SteamAPI_ISteamNetworkingMessages_ReceiveMessagesOnChannel(S s, int channel, void **out, int most) {
    (void)s; (void)channel; (void)most;
    hold();
    Mail *first = 0;
    for (int i = 0; i < 256; i++) if (all->mails[i].to == me && lets_in[all->mails[i].from - FIRST] && (!first || all->mails[i].turn < first->turn)) first = &all->mails[i];
    if (first) {
        Message *m = (Message *)calloc(1, sizeof(Message) + (size_t)first->size);
        m->bytes = m + 1; m->size = first->size;
        m->from = (Identity){16, first->from, {0}};
        memcpy(m->bytes, first->bytes, (size_t)first->size);
        *out = m;
        first->to = 0;
    }
    let();
    return first != 0;
}
API void SteamAPI_SteamNetworkingMessage_t_Release(void *m) { free(m); }

/* --- The workshop --- */
static Item *item_at(u64 id) { for (int i = 0; i < 8; i++) if (id && all->items[i].id == id) return &all->items[i]; return 0; }
API void SteamAPI_ISteamFriends_ActivateGameOverlayToWebPage(S s, T url, int how) { (void)s; (void)how; fprintf(stderr, "page %s\n", url); }
API u64 SteamAPI_ISteamUGC_CreateItem(S s, uint32_t app, int kind) {
    (void)s;
    if (app != 480 || kind) return 0;
    hold();
    Made it = {25, 0, false};
    for (int i = 0; i < 8 && it.result != 1; i++) if (!all->items[i].id) {
        all->items[i].id = 3400000000ULL + (u64)++all->turn;
        it = (Made){1, all->items[i].id, true};
    }
    u64 call = answer(3403, &it, sizeof it);
    let();
    return call;
}
static Item change;
API u64 SteamAPI_ISteamUGC_StartItemUpdate(S s, uint32_t app, u64 id) { (void)s; if (app != 480) return ~0ULL; memset(&change, 0, sizeof change); change.id = id; change.seen = -1; return 77; }
API bool SteamAPI_ISteamUGC_SetItemTitle(S s, u64 h, T t) { (void)s; strncpy(change.title, t, 127); return h == 77; }
API bool SteamAPI_ISteamUGC_SetItemDescription(S s, u64 h, T t) { (void)s; (void)t; return h == 77; }
API bool SteamAPI_ISteamUGC_SetItemVisibility(S s, u64 h, int seen) { (void)s; change.seen = seen; return h == 77; }
API bool SteamAPI_ISteamUGC_SetItemTags(S s, u64 h, const void *tags, bool admin) {
    (void)s; (void)admin;
    struct { const char **words; int32_t count; } it;
    memcpy(&it, tags, sizeof it);
    for (int i = 0; i < it.count; i++) { strcat(change.tags, it.words[i]); strcat(change.tags, ";"); }
    return h == 77;
}
API bool SteamAPI_ISteamUGC_SetItemContent(S s, u64 h, T t) { (void)s; strncpy(change.folder, t, 511); return h == 77; }
API bool SteamAPI_ISteamUGC_SetItemPreview(S s, u64 h, T t) { (void)s; FILE *f = fopen(t, "rb"); if (f) fclose(f); return h == 77 && f; }
API int SteamAPI_ISteamUGC_GetItemUpdateProgress(S s, u64 h, u64 *done, u64 *whole) { (void)s; if (h != 77) return 0; *done = 1; *whole = 2; return 3; }
/* The item of this game that has come, and one of another game, which is none of ours. */
static void tell_came(u64 who, u64 item) {
    Installed other = {99, 1, 0, 0}, it = {480, item, 0, 0};
    uint32_t app = 480;
    note(who, 3405, &other, sizeof other);
    note(who, 3405, &it, sizeof it);
    note(who, 3418, &app, sizeof app);
}
API u64 SteamAPI_ISteamUGC_SubmitItemUpdate(S s, u64 h, T what) {
    (void)s;
    if (h != 77) return 0;
    hold();
    Item *it = item_at(change.id);
    Sent sent = {it ? 1 : 9, it != 0, change.id};
    if (it) {
        memcpy(change.wanted, it->wanted, sizeof change.wanted);
        *it = change;
        for (int i = 0; i < 10; i++) if (it->wanted[i]) tell_came(FIRST + (u64)i, it->id);
        fprintf(stderr, "sent %s [%s] seen %d: %s\n", it->title, it->tags, it->seen, what);
    }
    u64 call = answer(3404, &sent, sizeof sent);
    let();
    return call;
}
static u64 want(u64 id, int yes) {
    hold();
    Item *it = item_at(id);
    uint32_t app = 480;
    if (it) { it->wanted[me - FIRST] = yes; if (yes) tell_came(me, id); else note(me, 3418, &app, sizeof app); }
    let();
    return 1;
}
API u64 SteamAPI_ISteamUGC_SubscribeItem(S s, u64 id) { (void)s; return want(id, 1); }
API u64 SteamAPI_ISteamUGC_UnsubscribeItem(S s, u64 id) { (void)s; return want(id, 0); }
API uint32_t SteamAPI_ISteamUGC_GetSubscribedItems(S s, u64 *out, uint32_t most, bool rested) {
    (void)s; (void)rested;
    uint32_t n = 0;
    for (int i = 0; i < 8 && n < most; i++) if (all->items[i].id && all->items[i].wanted[me - FIRST]) out[n++] = all->items[i].id;
    return n;
}
API uint32_t SteamAPI_ISteamUGC_GetItemState(S s, u64 id) { (void)s; Item *it = item_at(id); return it && it->wanted[me - FIRST] ? 5 : 0; }
API bool SteamAPI_ISteamUGC_GetItemInstallInfo(S s, u64 id, u64 *size, char *folder, uint32_t most, uint32_t *when) {
    (void)s;
    Item *it = item_at(id);
    if (!it || !it->folder[0] || strlen(it->folder) >= most) return false;
    *size = 1; *when = 1;
    strcpy(folder, it->folder);
    return true;
}
API bool SteamAPI_ISteamUGC_DownloadItem(S s, u64 id, bool now) { (void)s; (void)now; Fetched it = {480, id, 1}; hold(); note(me, 3406, &it, sizeof it); let(); return true; }
