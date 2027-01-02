/* speakers.c - hands the samples of orbs/sound to the machine's speakers.
 *
 * The program makes sound a little ahead of what is heard (`spk_wanted`, `spk_give`) and a
 * thread of the system's takes it from a ring: WASAPI on Windows, ALSA on Linux, AAudio
 * on Android, AudioQueue on Mac. A page has its own in orion_host.js. ALSA and AAudio are found when the program runs, so
 * nothing has to be installed to build one. Without speakers the clock takes the samples.
 */
#ifdef _WIN32
#define COBJMACROS
#define INITGUID
#include <windows.h>
#include <mmdeviceapi.h>
#include <audioclient.h>
#pragma comment(lib, "ole32.lib")
/* The headers only name these for C++. */
DEFINE_GUID(SPK_ALL, 0xBCDE0395, 0xE52F, 0x467C, 0x8E, 0x3D, 0xC4, 0x57, 0x92, 0x91, 0x69, 0x2E);
DEFINE_GUID(SPK_IALL, 0xA95664D2, 0x9614, 0x4F35, 0xA7, 0x46, 0xDE, 0x8D, 0xB6, 0x36, 0x17, 0xE6);
DEFINE_GUID(SPK_CLIENT, 0x1CB9AD4C, 0xDBFA, 0x4C32, 0xB1, 0x78, 0xC2, 0xF5, 0x68, 0xA7, 0x03, 0xB2);
DEFINE_GUID(SPK_RENDER, 0xF294ACFC, 0x3146, 0x4483, 0xA7, 0xBF, 0xAD, 0xDC, 0xA7, 0xC2, 0x60, 0xE2);
#else
#include <pthread.h>
#endif
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef long long i64;
extern i64 __orion_monotonic_ms(void);
extern const char *orion_text_from_c(const char *text);
static inline i64 list_length(const void *list) { return ((const i64 *)list)[1]; }

#define RATE 48000
#define RING 16384 /* frames, a power of two */
#define SPARE 1024 /* what is to be left when the program comes with more */

static float ring[RING * 2];
static unsigned made, taken; /* frames since the start; each side writes its own */
static unsigned lead = 2048; /* how far ahead the program is kept */
static int late;             /* the ring ran out since the program last asked */
static int playing;          /* somebody takes from it */
static int silent;           /* there are no speakers */

/* Which of the system's outputs: its name, or "" for the one the system uses. The thread opens it anew when `changes` has
 * gone up since it opened the last. */
#define NAME_ROOM 256
static char wished[NAME_ROOM];
static unsigned changes;
static int wishes_lock;
static unsigned wish_now(char *name) {
    while (__atomic_exchange_n(&wishes_lock, 1, __ATOMIC_ACQUIRE)) {}
    memcpy(name, wished, NAME_ROOM);
    unsigned n = changes;
    __atomic_store_n(&wishes_lock, 0, __ATOMIC_RELEASE);
    return n;
}
static __attribute__((unused)) int wish_is_old(unsigned n) { return __atomic_load_n(&changes, __ATOMIC_ACQUIRE) != n; }
i64 spk_use(const char *name) {
    size_t n = strlen(name);
    if (n >= NAME_ROOM) return 0;
    while (__atomic_exchange_n(&wishes_lock, 1, __ATOMIC_ACQUIRE)) {}
    if (strcmp(wished, name)) {
        memcpy(wished, name, n + 1);
        __atomic_add_fetch(&changes, 1, __ATOMIC_RELEASE);
    }
    __atomic_store_n(&wishes_lock, 0, __ATOMIC_RELEASE);
    return 0;
}
/* The names there are, one to a line, "" where the system decides. */
static __attribute__((unused)) void name_add(char *all, size_t room, const char *name) {
    size_t at = strlen(all), n = strlen(name);
    if (n && n < NAME_ROOM && at + n + 2 < room) memcpy(all + at, name, n), memcpy(all + at + n, "\n", 2);
}

/* The system's side: fills `out`, with silence where there is nothing yet. It falls silent in some milliseconds from where it
 * was and comes back as softly: a cut is a click. */
#define SOFT 128
static void take(float *out, unsigned frames) {
    static float last[2];
    static unsigned back = SOFT; /* how far it has come back */
    unsigned at = taken, there = __atomic_load_n(&made, __ATOMIC_ACQUIRE) - at;
    unsigned n = there < frames ? there : frames;
    for (unsigned i = 0; i < n * 2; i++) out[i] = ring[(at * 2 + i) % (RING * 2)];
    for (unsigned i = 0; i < n && back < SOFT; i++, back++) out[i * 2] *= (float)back / SOFT, out[i * 2 + 1] *= (float)back / SOFT;
    if (n) last[0] = out[n * 2 - 2], last[1] = out[n * 2 - 1];
    for (unsigned i = n; i < frames; i++)
        for (int ear = 0; ear < 2; ear++) out[i * 2 + ear] = last[ear] = last[ear] > 1e-5f || last[ear] < -1e-5f ? last[ear] * 0.97f : 0;
    if (n < frames) back = 0;
    if (n < frames && at) __atomic_store_n(&late, 1, __ATOMIC_RELAXED);
    __atomic_store_n(&taken, at + n, __ATOMIC_RELEASE);
}

#ifdef _WIN32
/* PKEY_Device_FriendlyName: "Headphones (USB Audio)". */
static const PROPERTYKEY SPK_NAME = {{0xA45C254E, 0xDF1C, 0x4EFD, {0x80, 0x20, 0x67, 0xD1, 0x46, 0xA8, 0x50, 0xE0}}, 14};

/* Looks through what is plugged in: writes every name to `all`, or answers with the one that has the name `like`. */
static IMMDevice *look_through(IMMDeviceEnumerator *from, char *all, size_t room, const char *like) {
    IMMDeviceCollection *there = NULL;
    IMMDevice *found = NULL;
    UINT count = 0;
    if (FAILED(IMMDeviceEnumerator_EnumAudioEndpoints(from, eRender, DEVICE_STATE_ACTIVE, &there))) return NULL;
    IMMDeviceCollection_GetCount(there, &count);
    for (UINT i = 0; i < count && !found; i++) {
        IMMDevice *one = NULL;
        IPropertyStore *of = NULL;
        PROPVARIANT is;
        char name[NAME_ROOM] = "";
        memset(&is, 0, sizeof is);
        if (FAILED(IMMDeviceCollection_Item(there, i, &one))) continue;
        if (SUCCEEDED(IMMDevice_OpenPropertyStore(one, STGM_READ, &of)) && SUCCEEDED(IPropertyStore_GetValue(of, &SPK_NAME, &is)) && is.vt == VT_LPWSTR && is.pwszVal) {
            if (!WideCharToMultiByte(CP_UTF8, 0, is.pwszVal, -1, name, NAME_ROOM, NULL, NULL)) name[0] = 0;
            CoTaskMemFree(is.pwszVal);
        }
        if (of) IPropertyStore_Release(of);
        if (all) name_add(all, room, name);
        if (like && name[0] && !strcmp(name, like)) found = one;
        else IMMDevice_Release(one);
    }
    IMMDeviceCollection_Release(there);
    return found;
}

/* Asked in a thread of its own, for it takes some milliseconds and a menu asks for every picture. */
static char names[2][16 * NAME_ROOM];
static int names_at, names_asked;
static DWORD WINAPI look(LPVOID nothing) {
    IMMDeviceEnumerator *from = NULL;
    int to = !__atomic_load_n(&names_at, __ATOMIC_ACQUIRE);
    (void)nothing;
    CoInitializeEx(NULL, COINIT_MULTITHREADED);
    names[to][0] = 0;
    if (SUCCEEDED(CoCreateInstance(&SPK_ALL, NULL, CLSCTX_ALL, &SPK_IALL, (void **)&from))) {
        look_through(from, names[to], sizeof names[to], NULL);
        IMMDeviceEnumerator_Release(from);
    }
    CoUninitialize();
    __atomic_store_n(&names_at, to, __ATOMIC_RELEASE);
    __atomic_store_n(&names_asked, 0, __ATOMIC_RELEASE);
    return 0;
}
const char *spk_outputs(void) {
    static i64 looked;
    i64 now = __orion_monotonic_ms();
    if ((!looked || now - looked > 2000) && !__atomic_exchange_n(&names_asked, 1, __ATOMIC_ACQ_REL)) {
        looked = now;
        HANDLE thread = CreateThread(NULL, 0, look, NULL, 0, NULL);
        if (thread) CloseHandle(thread);
        else __atomic_store_n(&names_asked, 0, __ATOMIC_RELEASE);
    }
    return orion_text_from_c(names[__atomic_load_n(&names_at, __ATOMIC_ACQUIRE)]);
}

/* Whether the system plays in something else than `device` by now, as when headphones were plugged in. */
static int has_moved(IMMDeviceEnumerator *all, IMMDevice *device) {
    IMMDevice *usual = NULL;
    LPWSTR was = NULL, is = NULL;
    int moved = 0;
    if (SUCCEEDED(IMMDeviceEnumerator_GetDefaultAudioEndpoint(all, eRender, eConsole, &usual))) {
        if (SUCCEEDED(IMMDevice_GetId(device, &was)) && SUCCEEDED(IMMDevice_GetId(usual, &is))) moved = wcscmp(was, is) != 0;
        IMMDevice_Release(usual);
    }
    CoTaskMemFree(was);
    CoTaskMemFree(is);
    return moved;
}

static DWORD WINAPI run(LPVOID nothing) {
    (void)nothing;
    CoInitializeEx(NULL, COINIT_MULTITHREADED);
    char name[NAME_ROOM];
    unsigned wish = wish_now(name);
    for (int at_once = 0;; wish_is_old(wish) || at_once ? (void)0 : Sleep(1000)) { /* again when the headphones are pulled out */
        wish = wish_now(name);
        at_once = 0;
        IMMDeviceEnumerator *all = NULL;
        IMMDevice *device = NULL;
        IAudioClient *client = NULL;
        IAudioRenderClient *render = NULL;
        HANDLE more = CreateEventA(NULL, FALSE, FALSE, NULL);
        UINT32 room = 0;
        WAVEFORMATEX form = {WAVE_FORMAT_IEEE_FLOAT, 2, RATE, RATE * 8, 8, 32, 0};
        /* The system changes the rate when the card has another. */
        DWORD how = AUDCLNT_STREAMFLAGS_EVENTCALLBACK | 0x80000000 /* AUTOCONVERTPCM */ | 0x08000000 /* SRC_DEFAULT_QUALITY */;
        if (SUCCEEDED(CoCreateInstance(&SPK_ALL, NULL, CLSCTX_ALL, &SPK_IALL, (void **)&all)) &&
            /* One that was chosen and is not plugged in gives way to the system's own. */
            ((name[0] && (device = look_through(all, NULL, 0, name))) || SUCCEEDED(IMMDeviceEnumerator_GetDefaultAudioEndpoint(all, eRender, eConsole, &device))) &&
            SUCCEEDED(IMMDevice_Activate(device, &SPK_CLIENT, CLSCTX_ALL, NULL, (void **)&client)) &&
            SUCCEEDED(IAudioClient_Initialize(client, AUDCLNT_SHAREMODE_SHARED, how, 200000, 0, &form, NULL)) &&
            SUCCEEDED(IAudioClient_SetEventHandle(client, more)) && SUCCEEDED(IAudioClient_GetBufferSize(client, &room)) &&
            SUCCEEDED(IAudioClient_GetService(client, &SPK_RENDER, (void **)&render)) && SUCCEEDED(IAudioClient_Start(client))) {
            __atomic_store_n(&playing, 1, __ATOMIC_RELEASE);
            for (i64 asked = __orion_monotonic_ms();;) {
                UINT32 waiting;
                BYTE *out;
                WaitForSingleObject(more, 200);
                if (wish_is_old(wish)) break;
                if (!name[0] && __orion_monotonic_ms() - asked > 1000) {
                    asked = __orion_monotonic_ms();
                    if (has_moved(all, device)) { at_once = 1; break; }
                }
                if (FAILED(IAudioClient_GetCurrentPadding(client, &waiting))) break;
                if (waiting == room) continue;
                if (FAILED(IAudioRenderClient_GetBuffer(render, room - waiting, &out))) break;
                take((float *)out, room - waiting);
                IAudioRenderClient_ReleaseBuffer(render, room - waiting, 0);
            }
            __atomic_store_n(&playing, 0, __ATOMIC_RELEASE);
        }
        __atomic_store_n(&silent, 1, __ATOMIC_RELEASE);
        if (render) IAudioRenderClient_Release(render);
        if (client) IAudioClient_Release(client);
        if (device) IMMDevice_Release(device);
        if (all) IMMDeviceEnumerator_Release(all);
        CloseHandle(more);
    }
}
static void begin(void) { CloseHandle(CreateThread(NULL, 0, run, NULL, 0, NULL)); }

#elif defined(__APPLE__)
/* The system chooses where it is heard. */
const char *spk_outputs(void) { return orion_text_from_c(""); }
#include <AudioToolbox/AudioToolbox.h>
static void refill(void *nothing, AudioQueueRef queue, AudioQueueBufferRef part) {
    (void)nothing;
    part->mAudioDataByteSize = part->mAudioDataBytesCapacity;
    take(part->mAudioData, part->mAudioDataByteSize / 8);
    AudioQueueEnqueueBuffer(queue, part, 0, NULL);
}
static int start(void) {
    AudioStreamBasicDescription form = {RATE, kAudioFormatLinearPCM, kLinearPCMFormatFlagIsFloat | kLinearPCMFormatFlagIsPacked, 8, 1, 8, 2, 32, 0};
    AudioQueueRef queue;
    if (AudioQueueNewOutput(&form, refill, NULL, NULL, NULL, 0, &queue)) return 0;
    for (int i = 0; i < 3; i++) {
        AudioQueueBufferRef part;
        if (AudioQueueAllocateBuffer(queue, 512 * 8, &part)) return 0;
        refill(NULL, queue, part);
    }
    return AudioQueueStart(queue, NULL) == 0;
}
static void begin(void) {
    if (start()) playing = 1;
    else silent = 1;
}

#elif defined(__ANDROID__)
const char *spk_outputs(void) { return orion_text_from_c(""); }
#include <dlfcn.h>
static int refill(void *stream, void *nothing, void *out, int frames) {
    (void)stream, (void)nothing;
    take(out, (unsigned)frames);
    return 0;
}
static int start(void);
static void *again(void *nothing) {
    if (!start()) __atomic_store_n(&silent, 1, __ATOMIC_RELEASE);
    return nothing;
}
/* The headphones were pulled out. A new stream may not be opened from in here. */
static void gone(void *stream, void *nothing, int why) {
    (void)stream, (void)nothing, (void)why;
    pthread_t thread;
    __atomic_store_n(&playing, 0, __ATOMIC_RELEASE);
    if (pthread_create(&thread, NULL, again, NULL) == 0) pthread_detach(thread);
}
static int start(void) {
    void *lib = dlopen("libaaudio.so", RTLD_NOW), *how = NULL, *stream = NULL;
    if (!lib) return 0;
    int (*new)(void **) = dlsym(lib, "AAudio_createStreamBuilder");
    int (*open)(void *, void **) = dlsym(lib, "AAudioStreamBuilder_openStream");
    int (*play)(void *) = dlsym(lib, "AAudioStream_requestStart");
    void (*asks)(void *, int (*)(void *, void *, void *, int), void *) = dlsym(lib, "AAudioStreamBuilder_setDataCallback");
    void (*tells)(void *, void (*)(void *, void *, int), void *) = dlsym(lib, "AAudioStreamBuilder_setErrorCallback");
    if (!new || !open || !play || !asks || !tells || new(&how) != 0) return 0;
    /* Floats, left and right, and soon after they are made. */
    static const struct { const char *name; int is; } wants[] = {
        {"AAudioStreamBuilder_setFormat", 2}, {"AAudioStreamBuilder_setChannelCount", 2}, {"AAudioStreamBuilder_setSampleRate", RATE}, {"AAudioStreamBuilder_setPerformanceMode", 12}};
    for (int i = 0; i < 4; i++) {
        void (*set)(void *, int) = dlsym(lib, wants[i].name);
        if (set) set(how, wants[i].is);
    }
    asks(how, refill, NULL);
    tells(how, gone, NULL);
    if (open(how, &stream) != 0 || play(stream) != 0) return 0;
    __atomic_store_n(&playing, 1, __ATOMIC_RELEASE);
    return 1;
}
static void begin(void) { if (!start()) silent = 1; }

#else
#include <dlfcn.h>
static void quiet(const char *file, int line, const char *function, int err, const char *form, ...) {
    (void)file, (void)line, (void)function, (void)err, (void)form;
}
/* A card is named by what it says of itself, and opened by its number. */
static int (*card_next)(int *), (*card_name)(int, char **);
static void *cards(void) {
    void *alsa = dlopen("libasound.so.2", RTLD_NOW);
    if (alsa) card_next = dlsym(alsa, "snd_card_next"), card_name = dlsym(alsa, "snd_card_get_name");
    return alsa;
}
const char *spk_outputs(void) {
    static char all[16 * NAME_ROOM];
    static i64 looked;
    i64 now = __orion_monotonic_ms();
    if (looked && now - looked < 2000) return orion_text_from_c(all);
    looked = now;
    all[0] = 0;
    if (cards() && card_next && card_name)
        for (int i = -1; card_next(&i) == 0 && i >= 0;) {
            char *name;
            if (card_name(i, &name) == 0) name_add(all, sizeof all, name), free(name);
        }
    return orion_text_from_c(all);
}
static void device_of(const char *like, char *device, size_t room) {
    snprintf(device, room, "default");
    if (!like[0] || !card_next || !card_name) return;
    for (int i = -1; card_next(&i) == 0 && i >= 0;) {
        char *name;
        if (card_name(i, &name) != 0) continue;
        if (!strcmp(name, like)) snprintf(device, room, "plughw:%d", i);
        free(name);
    }
}

static void play(void) {
    void *alsa = cards(), *out = NULL;
    if (!alsa) return;
    int (*open)(void **, const char *, int, int) = dlsym(alsa, "snd_pcm_open");
    int (*set)(void *, int, int, unsigned, unsigned, int, unsigned) = dlsym(alsa, "snd_pcm_set_params");
    long (*write)(void *, const void *, unsigned long) = dlsym(alsa, "snd_pcm_writei");
    int (*mend)(void *, int, int) = dlsym(alsa, "snd_pcm_recover");
    int (*leave)(void *) = dlsym(alsa, "snd_pcm_close");
    int (*says)(void (*)(const char *, int, const char *, int, const char *, ...)) = dlsym(alsa, "snd_lib_error_set_handler");
    if (!open || !set || !write || !mend || !leave) return;
    if (says) says(quiet); /* a machine without speakers is no error */
    /* Played, floats, left and right in turn, resampled if need be, 20 ms. */
    for (;;) {
        char name[NAME_ROOM], device[32];
        unsigned wish = wish_now(name);
        device_of(name, device, sizeof device);
        int is_open = open(&out, device, 0, 0) >= 0;
        if (is_open && set(out, 14, 3, 2, RATE, 1, 20000) < 0) leave(out), is_open = 0;
        /* A card that is taken or gone gives way to the system's own. */
        if (!is_open && strcmp(device, "default")) {
            is_open = open(&out, "default", 0, 0) >= 0;
            if (is_open && set(out, 14, 3, 2, RATE, 1, 20000) < 0) leave(out), is_open = 0;
        }
        if (!is_open) return;
        __atomic_store_n(&playing, 1, __ATOMIC_RELEASE);
        float part[256 * 2];
        while (!wish_is_old(wish)) {
            take(part, 256);
            long n = write(out, part, 256);
            if (n < 0 && mend(out, (int)n, 1) < 0) break;
        }
        __atomic_store_n(&playing, 0, __ATOMIC_RELEASE);
        leave(out);
        if (!wish_is_old(wish)) return;
    }
}
static void *run(void *nothing) {
    play();
    __atomic_store_n(&silent, 1, __ATOMIC_RELEASE);
    return nothing;
}
static void begin(void) {
    pthread_t thread;
    if (pthread_create(&thread, NULL, run, NULL) == 0) pthread_detach(thread);
    else silent = 1;
}
#endif

/* How many frames to make now, less than none when there are more than enough. */
i64 spk_wanted(void) {
    static int begun;
    static i64 last, first;
    i64 now = __orion_monotonic_ms();
    if (!begun) {
        begun = 1;
        last = first = now;
        begin();
    }
    i64 gone = now - last;
    last = now;
    if (!__atomic_load_n(&playing, __ATOMIC_ACQUIRE)) {
        /* They are being opened: what is played first waits for them, but not for long. */
        if (!__atomic_load_n(&silent, __ATOMIC_ACQUIRE) && now - first < 1000) return 0;
        return (gone < 100 ? gone : 100) * (RATE / 1000);
    }
    /* A game with uneven turns is kept farther ahead, so that it need not crackle. */
    if (__atomic_exchange_n(&late, 0, __ATOMIC_RELAXED) && lead < 8192) lead += 512;
    /* A window that nobody sees takes its turns far apart, and then it is made for two of them. One long turn alone is
     * something that was loaded. */
    static i64 before;
    i64 apart = gone < before ? gone : before;
    before = gone;
    unsigned enough = (unsigned)((apart < 120 ? apart : 120) * 2 * (RATE / 1000));
    if (enough < lead) enough = lead;
    unsigned ahead = made - __atomic_load_n(&taken, __ATOMIC_ACQUIRE);
    /* And nearer again when ten seconds have shown that it was more than was needed: what is ahead is how long one waits to
     * hear what happens. */
    static unsigned least = RING;
    static i64 since;
    if (!since) since = now;
    if (ahead < least) least = ahead;
    if (now - since > 10000) {
        if (least > SPARE) lead = lead - 2048 > (least - SPARE) / 2 ? lead - (least - SPARE) / 2 : 2048;
        since = now, least = RING;
    }
    return (i64)enough - (i64)ahead;
}

/* `list` is a `list of f32`: left and right in turn. */
i64 spk_give(const void *list) {
    if (!__atomic_load_n(&playing, __ATOMIC_ACQUIRE)) return 0;
    const float *from = (const float *)((const i64 *)list + 2);
    unsigned at = made, frames = (unsigned)(list_length(list) / 2), room = RING - (at - __atomic_load_n(&taken, __ATOMIC_ACQUIRE));
    if (frames > room) frames = room;
    for (unsigned i = 0; i < frames * 2; i++) ring[(at * 2 + i) % (RING * 2)] = from[i];
    __atomic_store_n(&made, at + frames, __ATOMIC_RELEASE);
    return 0;
}
