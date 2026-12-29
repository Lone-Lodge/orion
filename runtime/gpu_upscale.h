/* gpu_upscale.h - what the makers of graphics cards give away for games on Windows: a sharp picture
 * out of few pixels (NVIDIA's DLSS, AMD's FSR), pictures between those that are drawn (FSR) and a
 * shorter way from a press to a picture (NVIDIA's Reflex). A part of gpu_vulkan.c.
 *
 * Their libraries lie beside the game, or in the folder that ORION_UPSCALERS names, and are asked for
 * when the card is opened. Where there are none everything is as if this file was not here.
 *
 * What they are handed is written after AMD's FidelityFX SDK 1.1.4 (MIT, Copyright 2024 Advanced Micro
 * Devices, Inc.) and the headers of NVIDIA's Streamline 2.14 (MIT, Copyright 2022 NVIDIA CORPORATION).
 */
enum { BY_DLSS = 1, BY_FSR = 2, BETWEEN = 4, PROMPT = 8, NVIDIAS_LIES = 16, AMDS_LIES = 32, DLSS_IS_DEAR = 64 };
/* What orbs/gpu tells of a picture, in this order. */
enum { SAID_JITTER, SAID_NEAR = 2, SAID_FOV, SAID_STEP, SAID_ANEW, SAID_ASPECT, SAID_SHARP, SAID_EYE, SAID_RIGHT = 11, SAID_UP = 14, SAID_AHEAD = 17, SAID_COUNT = 20 };

#ifdef _WIN32
#include <stdbool.h>
#include <float.h>
#include <math.h>

static int able_to;               /* which of them there are for this card */
static int helped;                /* whether a library was there when the card was opened */
static int between_wanted, between_on, prompt_wanted = 1;
static int prompt_told = -1; /* the driver keeps it with the swapchain, so each new one is told */
static uint64_t picture_id = 1;
static int upscaled_in_this, motion_told, scene_copied;
static i64 scene_picture;         /* the picture before menus are laid on it */
static uint32_t scene_wide, scene_high;
static VkQueue queue_shows, queue_fetches;
static uint32_t family_shows, family_fetches;
static VkPhysicalDevice16BitStorageFeatures halves = {VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_16BIT_STORAGE_FEATURES};
static VkPhysicalDeviceVulkan12Features newer = {VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_VULKAN_1_2_FEATURES};
static VkPhysicalDeviceSubgroupSizeControlFeatures sizes = {VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_SUBGROUP_SIZE_CONTROL_FEATURES};
static VkPhysicalDeviceSynchronization2Features in_step = {VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_SYNCHRONIZATION_2_FEATURES};

static void upscale_says(const char *who, long long what) {
    const char *check = getenv("ORION_GPU_CHECK");
    if (check && *check) fprintf(stderr, "orion: %s: %lld\n", who, what);
}

/* Whole paths only, so that no other folder can slip in a library of its own. */
static WCHAR beside[1024];
static const WCHAR *upscale_path(const WCHAR *file) {
    static WCHAR path[1200];
    DWORD n = GetEnvironmentVariableW(L"ORION_UPSCALERS", beside, 1000);
    if (!n || n >= 1000) {
        n = GetModuleFileNameW(NULL, beside, 1000);
        if (!n || n >= 1000) return NULL;
        while (n && beside[n - 1] != '\\' && beside[n - 1] != '/') n--;
        if (n) n--;
        beside[n] = 0;
    }
    _snwprintf(path, 1200, L"%s\\%s", beside, file);
    return path;
}
static HMODULE upscale_library(const WCHAR *file) {
    const WCHAR *path = upscale_path(file);
    return path ? LoadLibraryExW(path, NULL, LOAD_LIBRARY_SEARCH_DLL_LOAD_DIR | LOAD_LIBRARY_SEARCH_DEFAULT_DIRS) : NULL;
}
static int upscale_lies(const WCHAR *file) {
    const WCHAR *path = upscale_path(file);
    return path && GetFileAttributesW(path) != INVALID_FILE_ATTRIBUTES;
}

/* ---- AMD FidelityFX ---- */
typedef struct ffx_head { uint64_t type; struct ffx_head *next; } ffx_head;
typedef void *ffx_context;
typedef struct { uint32_t w, h; } ffx_size;
typedef struct { float x, y; } ffx_pair;
typedef struct { int32_t left, top, width, height; } ffx_part;
typedef struct { void *image; uint32_t type, format, width, height, depth, mips, flags, usage, state; } ffx_image;
typedef struct { ffx_head head; VkDevice device; VkPhysicalDevice physical; PFN_vkGetDeviceProcAddr find; } ffx_backend;
typedef struct { ffx_head head; uint32_t flags; ffx_size drawn, shown; void (*says)(uint32_t, const WCHAR *); } ffx_upscaler;
typedef struct {
    ffx_head head;
    VkCommandBuffer commands;
    ffx_image colour, depth, motion, exposure, reactive, clear, to;
    ffx_pair jitter, motion_scale;
    ffx_size drawn, shown;
    bool sharpens;
    float sharp, step, exposed;
    bool anew;
    float near_at, far_at, fov, metres;
    uint32_t flags;
} ffx_upscale;
typedef struct { ffx_head head; uint32_t flags; ffx_size shown, drawn; uint32_t format; } ffx_between;
typedef struct { ffx_head head; uint32_t format; } ffx_scene_format;
typedef struct {
    ffx_head head;
    void *swapchain, *shows, *shows_with, *makes, *makes_with;
    bool on, aside;
    ffx_image scene;
    uint32_t flags;
    bool only_made;
    ffx_part part;
    uint64_t id;
} ffx_between_now;
typedef struct {
    ffx_head head;
    uint64_t id;
    uint32_t flags;
    VkCommandBuffer commands;
    ffx_size drawn;
    ffx_pair jitter, motion_scale;
    float step;
    bool anew;
    float near_at, far_at, fov, metres;
    ffx_image depth, motion;
} ffx_prepare;
typedef struct { ffx_head head; float eye[3], up[3], right[3], ahead[3]; } ffx_eye;
typedef struct { VkQueue queue; uint32_t family; void *submits; } ffx_queue;
typedef struct {
    ffx_head head;
    VkPhysicalDevice physical;
    VkDevice device;
    VkSwapchainKHR *swapchain;
    const VkAllocationCallbacks *keeps;
    VkSwapchainCreateInfoKHR info;
    ffx_queue draws, counts, shows, fetches;
} ffx_swapchain;
typedef struct {
    ffx_head head;
    void *makes, *ends;
    PFN_vkGetSwapchainImagesKHR images;
    PFN_vkAcquireNextImageKHR next;
    PFN_vkQueuePresentKHR show;
    void *hdr, *count;
} ffx_swap_calls;

static HMODULE ffx_library;
static uint32_t (*ffx_make)(ffx_context *, ffx_head *, const void *), (*ffx_end)(ffx_context *, const void *);
static uint32_t (*ffx_configure)(ffx_context *, const ffx_head *), (*ffx_query)(ffx_context *, ffx_head *), (*ffx_dispatch)(ffx_context *, const ffx_head *);
static ffx_context fsr, between_maker, between_window;
static ffx_size fsr_for, between_for;
static PFN_vkGetDeviceProcAddr plain_find; /* the driver's own, also when Streamline stands in between */

static void ffx_says(uint32_t kind, const WCHAR *what) {
    const char *check = getenv("ORION_GPU_CHECK");
    if (check && *check) fprintf(stderr, "orion: FSR %s: %ls\n", kind ? "warns" : "fails", what);
}

static int ffx_open(void) {
    ffx_library = upscale_library(L"amd_fidelityfx_vk.dll");
    HMODULE vulkan = ffx_library ? LoadLibraryA("vulkan-1.dll") : NULL;
    if (!vulkan) return 0;
#define FFX_FIND(to, name) if (!(*(void **)&to = (void *)GetProcAddress(ffx_library, name))) return 0;
    FFX_FIND(ffx_make, "ffxCreateContext")
    FFX_FIND(ffx_end, "ffxDestroyContext")
    FFX_FIND(ffx_configure, "ffxConfigure")
    FFX_FIND(ffx_query, "ffxQuery")
    FFX_FIND(ffx_dispatch, "ffxDispatch")
    *(void **)&plain_find = (void *)GetProcAddress(vulkan, "vkGetDeviceProcAddr");
    return plain_find != NULL;
}

static uint32_t ffx_format(VkFormat f) {
    return f == VK_FORMAT_R16G16B16A16_SFLOAT ? 4 : f == VK_FORMAT_R8G8B8A8_UNORM ? 10 : f == VK_FORMAT_B8G8R8A8_UNORM ? 14 : 0;
}

static ffx_image ffx_of(i64 id, int written_on) {
    if (id <= 0) return (ffx_image){0};
    const thing *t = thing_at(id);
    return (ffx_image){t->image, 2, ffx_format(colour_formats[t->bright]), t->width, t->height, 1, 1, 0, written_on ? 2 : 0, written_on ? 2 : 1};
}

#define FFX_TOLD(kind, name, number) kind name; memset(&name, 0, sizeof name); name.head.type = number
#define FFX_BACKEND(name) ffx_backend name = {{3, NULL}, device, physical, plain_find}

/* ---- NVIDIA Streamline ---- */
typedef struct { uint32_t a; uint16_t b, c; uint8_t d[8]; } sl_kind;
typedef struct { void *next; sl_kind kind; size_t version; } sl_head;
typedef struct {
    sl_head head;
    bool console;
    uint32_t log;
    const WCHAR **folders;
    uint32_t folder_count;
    const WCHAR *log_to;
    void *takes, *gives, *says;
    uint64_t flags;
    const uint32_t *wanted;
    uint32_t wanted_count, app, engine;
    const char *engine_version, *project;
    uint32_t drawn_by;
} sl_wishes;
typedef struct { sl_head head; uint8_t *luid; uint32_t luid_bytes; VkPhysicalDevice physical; } sl_card;
typedef struct { sl_head head; uint32_t number; } sl_view;
typedef struct {
    sl_head head;
    float to_clip[16], from_clip[16], to_lens[16], to_before[16], from_before[16];
    float jitter[2], motion_scale[2], pinhole[2], eye[3], up[3], right[3], ahead[3];
    float near_at, far_at, fov, aspect, motion_unsaid;
    char deep_inverted, eye_in_motion, motion_deep, anew, flat, motion_spread, motion_jittered;
    float least_apart;
} sl_facts;
typedef struct {
    sl_head head;
    uint32_t mode, width, height;
    float sharp, exposed, exposure_scale;
    char light, turned_x, turned_y;
    uint32_t presets[6];
    char exposes_itself, clear;
} sl_dlss;
typedef struct {
    sl_head head;
    char type;
    void *image, *memory, *view;
    uint32_t layout, width, height, format, mips, layers;
    uint64_t address;
    uint32_t flags, usage;
    uint16_t inner, left;
} sl_image;
typedef struct { sl_head head; sl_image *image; uint32_t type, lasts, top, left, width, height; } sl_tag;
typedef struct { sl_head head; uint32_t mode, least_us; bool by_marks; uint16_t key; uint32_t thread; } sl_reflex;
_Static_assert(sizeof(sl_wishes) == 144 && sizeof(sl_card) == 56 && sizeof(sl_view) == 40 && sizeof(sl_facts) == 456 && sizeof(sl_dlss) == 88 && sizeof(sl_image) == 112 && sizeof(sl_tag) == 64 && sizeof(sl_reflex) == 48,
               "what Streamline is handed lies as its headers say");
#define SL_HEAD(v, a, b, c, ...) {NULL, {a, b, c, {__VA_ARGS__}}, v}
enum { SL_DLSS = 0, SL_REFLEX = 3, SL_PCL = 4 };
enum { MARK_BEGINS, MARK_THOUGHT, MARK_DRAWS, MARK_DRAWN, MARK_SHOWS, MARK_SHOWN };

static HMODULE sl_library;
static uint32_t (*sl_init)(const sl_wishes *, uint64_t), (*sl_shutdown)(void), (*sl_supported)(uint32_t, const sl_card *);
static uint32_t (*sl_function)(uint32_t, const char *, void **), (*sl_token)(void **, const uint32_t *);
static uint32_t (*sl_constants)(const sl_facts *, const void *, const sl_view *), (*sl_tags)(const void *, const sl_view *, const sl_tag *, uint32_t, void *);
static uint32_t (*sl_evaluate)(uint32_t, const void *, const void **, uint32_t, void *);
static uint32_t (*sl_dlss_options)(const sl_view *, const sl_dlss *), (*sl_reflex_options)(const sl_reflex *), (*sl_sleep)(const void *), (*sl_mark)(uint32_t, const void *);
static void *sl_picture; /* what Streamline calls the picture that is made now */
static const sl_view sl_eye = {SL_HEAD(1, 0x171b6435, 0x9b3c, 0x4fc8, 0x99, 0x94, 0xfb, 0xe5, 0x25, 0x69, 0xaa, 0xa4), 0};

static void sl_says(uint32_t kind, const char *what) {
    const char *check = getenv("ORION_GPU_CHECK");
    if (check && *check) fprintf(stderr, "orion: DLSS %s: %s", kind == 2 ? "fails" : kind ? "warns" : "says", what);
}

/* Before the driver is asked for anything. Only where NVIDIA's driver is, since it takes time. */
static int sl_open(void) {
    HMODULE nvidia = LoadLibraryExA("nvapi64.dll", NULL, LOAD_LIBRARY_SEARCH_SYSTEM32);
    if (!nvidia) return 0;
    sl_library = upscale_library(L"sl.interposer.dll");
    if (!sl_library) return 0;
#define SL_FIND(to, name) if (!(*(void **)&to = (void *)GetProcAddress(sl_library, name))) return 0;
    SL_FIND(sl_init, "slInit")
    SL_FIND(sl_shutdown, "slShutdown")
    SL_FIND(sl_supported, "slIsFeatureSupported")
    SL_FIND(sl_function, "slGetFeatureFunction")
    SL_FIND(sl_token, "slGetNewFrameToken")
    SL_FIND(sl_constants, "slSetConstants")
    SL_FIND(sl_tags, "slSetTagForFrame")
    SL_FIND(sl_evaluate, "slEvaluateFeature")
    static const uint32_t wanted[] = {SL_DLSS, SL_REFLEX, SL_PCL};
    static const WCHAR *folders[] = {beside};
    sl_wishes w = {SL_HEAD(1, 0x1ca10965, 0xbf8e, 0x432b, 0x8d, 0xa1, 0x67, 0x16, 0xd8, 0x79, 0xfb, 0x14)};
    w.log = 1;
    w.folders = folders;
    w.folder_count = 1;
    w.says = (void *)sl_says;
    w.flags = 1 << 0 | 1 << 7; /* we set anew what the commands had, and each tag is for one picture */
    w.wanted = wanted;
    w.wanted_count = 3;
    w.engine_version = "1.0";
    w.project = "7d1c3b2e-52a4-4f0e-9d55-6f72696f6e31";
    w.drawn_by = 2;
    uint32_t r = sl_init(&w, (uint64_t)2 << 48 | (uint64_t)14 << 32 | (uint64_t)16 << 16 | 0xfedc);
    if (r) upscale_says("Streamline would not start", r);
    return !r;
}

/* What the card and the driver can do of it, when both are there. */
static void sl_ask(void) {
    sl_card on = {SL_HEAD(1, 0x677315f, 0xa746, 0x4492, 0x9f, 0x42, 0xcb, 0x61, 0x42, 0xc9, 0xc3, 0xd4)};
    on.physical = physical;
    uint32_t r = sl_supported(SL_DLSS, &on);
    if (!r && !sl_function(SL_DLSS, "slDLSSSetOptions", (void **)&sl_dlss_options)) {
        able_to |= BY_DLSS;
        /* Before RTX 40 it takes longer than the engine's own way: 3.5 ms against 0.8 at 3440 x 1280 on an RTX 3050. */
        const char *name = card.deviceName;
        if (!strstr(name, " Ada") && (strstr(name, "RTX 20") || strstr(name, "RTX 30") || strstr(name, "RTX A") || strstr(name, "Quadro") || strstr(name, "TITAN"))) able_to |= DLSS_IS_DEAR;
    }
    else upscale_says("DLSS is not for this card or driver", r);
    if (!sl_supported(SL_PCL, &on)) sl_function(SL_PCL, "slPCLSetMarker", (void **)&sl_mark);
    r = sl_supported(SL_REFLEX, &on);
    if (!r && sl_mark && !sl_function(SL_REFLEX, "slReflexSetOptions", (void **)&sl_reflex_options) && !sl_function(SL_REFLEX, "slReflexSleep", (void **)&sl_sleep)) able_to |= PROMPT;
    else upscale_says("Reflex is not for this card or driver", r);
}

static void marked(uint32_t what) {
    if (sl_mark && sl_picture) sl_mark(what, sl_picture);
}

/* Reflex waits by the clock of Windows. That goes in steps of 15.6 ms, 64 pictures a second, until a program asks for finer ones, and
 * Windows 11 gives them to a window that is not in front only when it is told not to spare the power. */
static void clock_fine(int on) {
    static UINT(WINAPI *begins)(UINT), (WINAPI *ends)(UINT);
    static int is_fine;
    HMODULE winmm = begins ? NULL : LoadLibraryExA("winmm.dll", NULL, LOAD_LIBRARY_SEARCH_SYSTEM32);
    if (winmm) {
        *(void **)&begins = (void *)GetProcAddress(winmm, "timeBeginPeriod");
        *(void **)&ends = (void *)GetProcAddress(winmm, "timeEndPeriod");
    }
    if (!begins || !ends || on == is_fine) return;
    PROCESS_POWER_THROTTLING_STATE spare = {PROCESS_POWER_THROTTLING_CURRENT_VERSION, on ? PROCESS_POWER_THROTTLING_IGNORE_TIMER_RESOLUTION : 0, 0};
    SetProcessInformation(GetCurrentProcess(), ProcessPowerThrottling, &spare, sizeof spare);
    (on ? begins : ends)(1);
    is_fine = on;
}

/* A new picture begins: what was pressed is asked for after this, so here it waits when the card is behind. */
static void picture_starts(void) {
    picture_id++;
    upscaled_in_this = motion_told = scene_copied = 0;
    if (!sl_library || !(able_to & (BY_DLSS | PROMPT))) return;
    uint32_t number = (uint32_t)picture_id;
    if (sl_token(&sl_picture, &number)) sl_picture = NULL;
    if (able_to & PROMPT && sl_picture) {
        if (swapchain && prompt_told != prompt_wanted) {
            sl_reflex o = {SL_HEAD(1, 0xf03af81a, 0x6d0b, 0x4902, 0xa6, 0x51, 0xc4, 0x96, 0x5e, 0x21, 0x54, 0x34)};
            o.mode = (uint32_t)prompt_wanted;
            upscale_says("Reflex set", sl_reflex_options(&o));
            prompt_told = prompt_wanted;
            clock_fine(prompt_wanted > 0);
        }
        WAIT((sl_sleep(sl_picture), VK_SUCCESS));
        marked(MARK_BEGINS);
    }
}

/* ---- Opening the card ---- */
static PFN_vkGetInstanceProcAddr upscale_driver(PFN_vkGetInstanceProcAddr plain) {
    int fsr_there = ffx_open(), sl_there = sl_open();
    helped = fsr_there || sl_there;
    if (!fsr_there) ffx_library = NULL;
    if (!sl_there) { sl_library = NULL; return plain; }
    PFN_vkGetInstanceProcAddr through = (PFN_vkGetInstanceProcAddr)(void *)GetProcAddress(sl_library, "vkGetInstanceProcAddr");
    return through ? through : plain;
}

/* Reflex asks which picture each piece of work and each shown one belongs to. */
static VkPhysicalDevicePresentIdFeaturesKHR numbered = {VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_PRESENT_ID_FEATURES_KHR, NULL, VK_TRUE};
static int is_numbered;
static void number_device(VkDeviceCreateInfo *want) {
    static const char *extensions[24];
    static VkExtensionProperties has[512];
    uint32_t there = 512, n = want->enabledExtensionCount;
    is_numbered = 0;
    if (!sl_library || !surface || n > 22) return;
    pvkEnumerateDeviceExtensionProperties(physical, NULL, &there, has);
    for (uint32_t i = 0; i < there; i++) is_numbered |= !strcmp(has[i].extensionName, VK_KHR_PRESENT_ID_EXTENSION_NAME);
    if (!is_numbered) return;
    memcpy(extensions, want->ppEnabledExtensionNames, n * sizeof *extensions);
    extensions[n++] = VK_KHR_PRESENT_ID_EXTENSION_NAME;
    want->ppEnabledExtensionNames = extensions;
    want->enabledExtensionCount = n;
    numbered.pNext = (void *)want->pNext;
    want->pNext = &numbered;
}
static void sent_as(VkSubmitInfo *info) {
    static VkLatencySubmissionPresentIdNV as = {VK_STRUCTURE_TYPE_LATENCY_SUBMISSION_PRESENT_ID_NV};
    if (!is_numbered || !(able_to & PROMPT) || between_on) return;
    as.presentID = picture_id;
    info->pNext = &as;
}
static void shown_as(VkPresentInfoKHR *info) {
    static VkPresentIdKHR as = {VK_STRUCTURE_TYPE_PRESENT_ID_KHR, NULL, 1, &picture_id};
    if (is_numbered && able_to & PROMPT && !between_on) info->pNext = &as;
}

/* What AMD's shaders ask of the card, and the queues that pictures in between are shown on: the first
 * of the program's own family, or of another that reaches the window. */
static void upscale_device(PFN_vkGetInstanceProcAddr find, VkDeviceCreateInfo *want, VkPhysicalDeviceFeatures *features) {
    static const char *extensions[24];
    static VkDeviceQueueCreateInfo lines[8];
    static const float firsts[4] = {1, 1, 1, 1};
    number_device(want);
    if (!ffx_library || card.apiVersion < VK_API_VERSION_1_2) { ffx_library = NULL; return; }
    PFN_vkGetPhysicalDeviceFeatures2 ask = (PFN_vkGetPhysicalDeviceFeatures2)find(instance, "vkGetPhysicalDeviceFeatures2");
    if (!ask) { ffx_library = NULL; return; }
    uint32_t n = 0;
    for (; n < want->enabledExtensionCount; n++) extensions[n] = want->ppEnabledExtensionNames[n];
    static VkExtensionProperties has[512];
    uint32_t there = 512;
    static const char *const wished[] = {VK_EXT_SUBGROUP_SIZE_CONTROL_EXTENSION_NAME, VK_KHR_SYNCHRONIZATION_2_EXTENSION_NAME, VK_KHR_GET_MEMORY_REQUIREMENTS_2_EXTENSION_NAME, VK_KHR_DEDICATED_ALLOCATION_EXTENSION_NAME};
    int got[4] = {0};
    pvkEnumerateDeviceExtensionProperties(physical, NULL, &there, has);
    for (uint32_t i = 0; i < there; i++)
        for (int k = 0; k < 4; k++)
            if (!strcmp(has[i].extensionName, wished[k])) extensions[n++] = wished[k], got[k] = 1;
    int sized = got[0], stepped = got[1];
    /* AMD's library calls it by the name it had before it was a part of Vulkan. */
    if (!got[2]) { ffx_library = NULL; return; }
    newer.pNext = &halves;
    halves.pNext = sized ? (void *)&sizes : stepped ? (void *)&in_step : NULL;
    sizes.pNext = stepped ? &in_step : NULL;
    in_step.pNext = NULL;
    VkPhysicalDeviceFeatures2 all = {VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_FEATURES_2, &newer};
    ask(physical, &all);
    newer.bufferDeviceAddressCaptureReplay = newer.bufferDeviceAddressMultiDevice = newer.vulkanMemoryModel = newer.vulkanMemoryModelDeviceScope = newer.vulkanMemoryModelAvailabilityVisibilityChains = VK_FALSE;
    features->shaderStorageImageReadWithoutFormat = all.features.shaderStorageImageReadWithoutFormat;
    features->shaderStorageImageWriteWithoutFormat = all.features.shaderStorageImageWriteWithoutFormat;
    features->shaderStorageImageExtendedFormats = all.features.shaderStorageImageExtendedFormats;
    features->shaderInt16 = all.features.shaderInt16;
    want->pNext = &newer;
    if (is_numbered) numbered.pNext = &newer, want->pNext = &numbered;
    want->ppEnabledExtensionNames = extensions;
    want->enabledExtensionCount = n;
    able_to |= BY_FSR;
    if (!surface || !newer.timelineSemaphore) return;
    VkQueueFamilyProperties families[32];
    uint32_t most = 32, taken[32] = {0}, found = 0, number[2] = {0}, of[2] = {0};
    pvkGetPhysicalDeviceQueueFamilyProperties(physical, &most, families);
    taken[family] = 1;
    for (uint32_t k = 0; k < most * 2 && found < 2; k++) {
        /* The program's own family first, and then the others. */
        uint32_t f = k < most ? (family + k) % most : k - most;
        VkBool32 shows = VK_FALSE;
        pvkGetPhysicalDeviceSurfaceSupportKHR(physical, f, surface, &shows);
        while (found < 2 && taken[f] < families[f].queueCount && taken[f] < 4 && (found || (shows && families[f].queueFlags & 7))) of[found] = f, number[found++] = taken[f]++;
    }
    if (found < 2) return;
    uint32_t count = 0;
    for (uint32_t f = 0; f < most; f++)
        if (taken[f]) lines[count++] = (VkDeviceQueueCreateInfo){VK_STRUCTURE_TYPE_DEVICE_QUEUE_CREATE_INFO, NULL, 0, f, taken[f], firsts};
    want->pQueueCreateInfos = lines;
    want->queueCreateInfoCount = count;
    family_shows = of[0], family_fetches = of[1];
    queue_shows = (VkQueue)(uintptr_t)(number[0] + 1), queue_fetches = (VkQueue)(uintptr_t)(number[1] + 1);
    able_to |= BETWEEN;
}

static void upscale_opened(void) {
    if (able_to & BETWEEN) {
        pvkGetDeviceQueue(device, family_shows, (uint32_t)(uintptr_t)queue_shows - 1, &queue_shows);
        pvkGetDeviceQueue(device, family_fetches, (uint32_t)(uintptr_t)queue_fetches - 1, &queue_fetches);
    }
    if (sl_library) sl_ask();
    if (!surface) able_to &= ~PROMPT;
    picture_starts();
}

/* ---- A sharp picture out of few pixels ---- */
/* The card does nothing any longer, and nobody else hands it work. */
static void card_rests(void) {
    if (between_on) {
        FFX_TOLD(ffx_backend, wait, 0x40007);
        ffx_dispatch(&between_window, &wait.head);
    }
    pvkDeviceWaitIdle(device);
}

static int fsr_ready(uint32_t w, uint32_t h) {
    if (fsr && fsr_for.w == w && fsr_for.h == h) return 1;
    if (fsr) {
        card_rests();
        ffx_end(&fsr, NULL);
        fsr = NULL;
    }
    FFX_BACKEND(on);
    FFX_TOLD(ffx_upscaler, made, 0x10000);
    made.head.next = &on.head;
    /* Depth is 1 at the eye and 0 without end, the size may change, and the colours are those of a screen. */
    made.flags = 1 << 3 | 1 << 4 | 1 << 6 | 1 << 8;
    made.drawn = made.shown = fsr_for = (ffx_size){w, h};
    made.says = ffx_says;
    uint32_t r = ffx_make(&fsr, &made.head, NULL);
    if (r) {
        upscale_says("FSR would not start", r);
        fsr = NULL;
        able_to &= ~BY_FSR;
    }
    return !r;
}

static int by_fsr(i64 colour, i64 motion, i64 depth, i64 clear, i64 to, const float *said) {
    const thing *t = thing_at(to), *from = thing_at(colour);
    if (!(able_to & BY_FSR) || !fsr_ready(t->width, t->height)) return 0;
    FFX_TOLD(ffx_upscale, now, 0x10001);
    now.commands = commands();
    now.colour = ffx_of(colour, 0);
    now.depth = ffx_of(depth, 0);
    now.motion = ffx_of(motion, 0);
    now.reactive = ffx_of(clear, 0);
    now.to = ffx_of(to, 1);
    now.jitter = (ffx_pair){said[SAID_JITTER], said[SAID_JITTER + 1]};
    now.motion_scale = (ffx_pair){(float)from->width, (float)from->height};
    now.drawn = (ffx_size){from->width, from->height};
    now.shown = fsr_for;
    now.sharpens = said[SAID_SHARP] > 0;
    now.sharp = said[SAID_SHARP];
    now.step = said[SAID_STEP];
    now.exposed = 1;
    now.anew = said[SAID_ANEW] > 0;
    now.near_at = FLT_MAX;
    now.far_at = said[SAID_NEAR];
    now.fov = said[SAID_FOV];
    now.metres = 1;
    now.flags = 1 << 1;
    uint32_t r = ffx_dispatch(&fsr, &now.head);
    if (r) {
        upscale_says("FSR stopped", r);
        able_to &= ~BY_FSR;
    }
    return !r;
}

static void ones(float *m) {
    for (int i = 0; i < 16; i++) m[i] = i % 5 == 0;
}

static int by_dlss(i64 colour, i64 motion, i64 depth, i64 clear, i64 to, const float *said) {
    if (!(able_to & BY_DLSS) || !sl_picture) return 0;
    const thing *t = thing_at(to), *from = thing_at(colour);
    /* As it was told last: the same again costs time. */
    static uint32_t mode_told, wide_told, high_told;
    double times = (double)t->width / from->width;
    uint32_t mode = times < 1.05 ? 6 : times < 1.6 ? 3 : times < 1.85 ? 2 : times < 2.5 ? 1 : 4, r = 0;
    if (mode != mode_told || t->width != wide_told || t->height != high_told) {
        sl_dlss o = {SL_HEAD(3, 0x6ac826e4, 0x4c61, 0x4101, 0xa9, 0x2d, 0x63, 0x8d, 0x42, 0x10, 0x57, 0xb8)};
        o.mode = mode, o.width = t->width, o.height = t->height;
        o.exposed = o.exposure_scale = 1;
        /* The models NVIDIA takes for the two fastest ways take twice as long there as the one for the rest (K). */
        if (able_to & DLSS_IS_DEAR)
            for (int i = 0; i < 5; i++) o.presets[i] = 11;
        r = sl_dlss_options(&sl_eye, &o);
        mode_told = mode, wide_told = t->width, high_told = t->height;
    }
    sl_facts f = {SL_HEAD(2, 0xdcd35ad7, 0x4e4a, 0x4bad, 0xa9, 0xc, 0xe0, 0xc4, 0x9e, 0xb2, 0x3a, 0xfe)};
    ones(f.to_clip), ones(f.from_clip), ones(f.to_lens), ones(f.to_before), ones(f.from_before);
    /* How the eye has moved is in the motion already, so the last two are not used for this. */
    float up = 1 / tanf(said[SAID_FOV] / 2), wide = up / said[SAID_ASPECT], nearest = said[SAID_NEAR];
    f.to_clip[0] = wide, f.to_clip[5] = up, f.to_clip[10] = 0, f.to_clip[11] = 1, f.to_clip[14] = nearest, f.to_clip[15] = 0;
    f.from_clip[0] = 1 / wide, f.from_clip[5] = 1 / up, f.from_clip[10] = 0, f.from_clip[11] = 1 / nearest, f.from_clip[14] = 1, f.from_clip[15] = 0;
    memcpy(f.jitter, said + SAID_JITTER, 8);
    f.motion_scale[0] = f.motion_scale[1] = 1;
    memcpy(f.eye, said + SAID_EYE, 12), memcpy(f.up, said + SAID_UP, 12), memcpy(f.right, said + SAID_RIGHT, 12), memcpy(f.ahead, said + SAID_AHEAD, 12);
    f.near_at = nearest, f.far_at = 100000, f.fov = said[SAID_FOV], f.aspect = said[SAID_ASPECT];
    f.motion_unsaid = FLT_MAX;
    f.deep_inverted = f.eye_in_motion = f.motion_spread = 1;
    f.anew = said[SAID_ANEW] > 0;
    f.least_apart = 40;
    if (!r) r = sl_constants(&f, sl_picture, &sl_eye);
    const i64 ids[] = {colour, to, depth, motion, clear};
    static const uint32_t types[] = {3, 4, 0, 1, 29};
    sl_image images[5];
    sl_tag tags[5];
    uint32_t n = 0;
    for (int i = 0; i < 5; i++) {
        if (ids[i] <= 0) continue;
        const thing *p = thing_at(ids[i]);
        images[n] = (sl_image){SL_HEAD(1, 0x3a9d70cf, 0x2418, 0x4b72, 0x83, 0x91, 0x13, 0xf8, 0x72, 0x1c, 0x72, 0x61), 0, p->image, p->memory, p->view, VK_IMAGE_LAYOUT_GENERAL, p->width, p->height, (uint32_t)colour_formats[p->bright], 1, 1, 0, 0,
                               VK_IMAGE_USAGE_SAMPLED_BIT | (i == 1 ? VK_IMAGE_USAGE_STORAGE_BIT : 0), 0, 0};
        tags[n] = (sl_tag){SL_HEAD(1, 0x4c6a5aad, 0xb445, 0x496c, 0x87, 0xff, 0x1a, 0xf3, 0x84, 0x5b, 0xe6, 0x53), &images[n], types[i], 2, 0, 0, p->width, p->height};
        n++;
    }
    if (!r) r = sl_tags(sl_picture, &sl_eye, tags, n, commands());
    const void *inputs[] = {&sl_eye};
    if (!r) r = sl_evaluate(SL_DLSS, sl_picture, inputs, 1, commands());
    if (r) {
        upscale_says("DLSS stopped", r);
        able_to &= ~BY_DLSS;
    }
    return !r;
}

/* Whose libraries lie beside the program is told too, whatever card this is: their marks are to be seen. */
i64 gpu_upscalers(void) {
    static int lies = -1;
    if (lies < 0) lies = (upscale_lies(L"nvngx_dlss.dll") ? NVIDIAS_LIES : 0) | (upscale_lies(L"amd_fidelityfx_vk.dll") ? AMDS_LIES : 0);
    return able_to | lies;
}

/* `to` is made of `colour` by DLSS (1) or FSR (2). 0 when it could not be, and then it is to be made in another way. */
i64 gpu_upscale(i64 maker, i64 colour, i64 motion, i64 depth, i64 clear, i64 to, const void *list) {
    const float *said = list_items(list);
    /* Once in a picture, for one eye. Without a window every call is a picture of its own. */
    if (upscaled_in_this && !surface) picture_starts();
    if (!device || upscaled_in_this || list_length(list) < SAID_COUNT) return 0;
    pass_end();
    in_order();
    const char *name = maker == BY_DLSS ? "DLSS" : "FSR";
    stamp(name, NULL);
    clock_begin(name);
    int done = maker == BY_DLSS ? by_dlss(colour, motion, depth, clear, to, said) : by_fsr(colour, motion, depth, clear, to, said);
    clock_end();
    written();
    upscaled_in_this = done;
    return done;
}

/* ---- Pictures in between ---- */
static uint32_t between_makes(ffx_head *now, void *unused) {
    (void)unused;
    return ffx_dispatch(&between_maker, now);
}

static void between_forget(void) {
    if (between_maker) ffx_end(&between_maker, NULL);
    between_maker = NULL;
}

/* Shows the picture itself again, and nothing in between. */
static void between_end(void) {
    prompt_told = -1;
    if (!between_on) return;
    card_rests();
    FFX_TOLD(ffx_between_now, off, 0x20002);
    off.swapchain = swapchain;
    if (between_maker) ffx_configure(&between_maker, &off.head);
    ffx_end(&between_window, NULL);
    between_window = NULL;
    between_forget();
    between_on = 0;
    swapchain = VK_NULL_HANDLE;
#define OWN_CALL(name) p##name = (PFN_##name)pvkGetDeviceProcAddr(device, #name);
    OWN_CALL(vkGetSwapchainImagesKHR) OWN_CALL(vkAcquireNextImageKHR) OWN_CALL(vkQueuePresentKHR)
}

/* The window's pictures are handed out and shown by FSR from here on. */
static int between_begin(VkSwapchainCreateInfoKHR *info) {
    FFX_TOLD(ffx_swapchain, made, 0x40001);
    made.physical = physical;
    made.device = device;
    made.swapchain = &swapchain;
    made.info = *info;
    made.info.oldSwapchain = VK_NULL_HANDLE;
    if (made.info.minImageCount > 3) made.info.minImageCount = 3;
    made.draws = (ffx_queue){queue, family};
    made.shows = (ffx_queue){queue_shows, family_shows};
    made.fetches = (ffx_queue){queue_fetches, family_fetches};
    uint32_t r = ffx_make(&between_window, &made.head, NULL);
    if (!r) {
        FFX_TOLD(ffx_swap_calls, calls, 0x40005);
        r = ffx_query(&between_window, &calls.head);
        pvkGetSwapchainImagesKHR = calls.images;
        pvkAcquireNextImageKHR = calls.next;
        pvkQueuePresentKHR = calls.show;
        FFX_BACKEND(on);
        FFX_TOLD(ffx_scene_format, scene, 0x20009);
        FFX_TOLD(ffx_between, maker, 0x20001);
        maker.head.next = &scene.head;
        scene.head.next = &on.head;
        scene.format = ffx_format(VK_FORMAT_R8G8B8A8_UNORM);
        maker.flags = 1 << 3 | 1 << 4;
        maker.shown = maker.drawn = between_for = (ffx_size){info->imageExtent.width, info->imageExtent.height};
        maker.format = ffx_format(info->imageFormat);
        between_on = 1;
        if (!r) r = ffx_make(&between_maker, &maker.head, NULL);
        if (r) between_maker = NULL, between_end();
    } else between_window = NULL, swapchain = VK_NULL_HANDLE;
    if (r) {
        upscale_says("no pictures in between", r);
        able_to &= ~BETWEEN;
    }
    return !r;
}

/* Whether pictures in between are to be shown, which takes a window that is made anew. */
static int between_changes(void) { return (between_wanted && able_to & BETWEEN) != between_on; }

/* How everything moves in this picture, for the one between it and the next. */
i64 gpu_moves(i64 motion, i64 depth, const void *list) {
    const float *said = list_items(list);
    if (!between_on || motion_told || list_length(list) < SAID_COUNT) return 0;
    const thing *t = thing_at(motion);
    if (t->width > between_for.w || t->height > between_for.h) return 0;
    pass_end();
    in_order();
    stamp("between", NULL);
    clock_begin("between");
    FFX_TOLD(ffx_eye, eye, 0x2000a);
    memcpy(eye.eye, said + SAID_EYE, 12), memcpy(eye.up, said + SAID_UP, 12), memcpy(eye.right, said + SAID_RIGHT, 12), memcpy(eye.ahead, said + SAID_AHEAD, 12);
    FFX_TOLD(ffx_prepare, now, 0x20004);
    now.head.next = &eye.head;
    now.id = picture_id;
    now.commands = commands();
    now.drawn = (ffx_size){t->width, t->height};
    now.jitter = (ffx_pair){said[SAID_JITTER], said[SAID_JITTER + 1]};
    now.motion_scale = (ffx_pair){(float)t->width, (float)t->height};
    now.step = said[SAID_STEP];
    now.near_at = FLT_MAX;
    now.far_at = said[SAID_NEAR];
    now.fov = said[SAID_FOV];
    now.metres = 1;
    now.depth = ffx_of(depth, 0);
    now.motion = ffx_of(motion, 0);
    uint32_t r = ffx_dispatch(&between_maker, &now.head);
    clock_end();
    written();
    if (r) upscale_says("nothing in between this time", r);
    motion_told = !r && said[SAID_ANEW] <= 0;
    return motion_told;
}

/* All of the world is drawn, and menus come after: they are not to be bent along with it. */
i64 gpu_scene_done(void) {
    const thing *t = thing_at(screen_picture);
    if (!between_on || !motion_told || t->width != between_for.w || t->height != between_for.h) return 0;
    if (!scene_picture || scene_wide != t->width || scene_high != t->height) {
        if (scene_picture) gpu_forget(scene_picture);
        scene_picture = picture_new(t->width, t->height, 0);
        scene_wide = t->width, scene_high = t->height;
    }
    if (scene_picture) gpu_picture_part(scene_picture, 0, 0, screen_picture, 0, 0, scene_wide, scene_high);
    scene_copied = scene_picture > 0;
    return 0;
}

/* Just before the picture is shown. */
static void between_told(void) {
    if (!between_on) return;
    FFX_TOLD(ffx_between_now, now, 0x20002);
    now.swapchain = swapchain;
    now.makes = (void *)between_makes;
    now.on = motion_told;
    if (scene_copied) now.scene = ffx_of(scene_picture, 0);
    now.part = (ffx_part){0, 0, (int32_t)between_for.w, (int32_t)between_for.h};
    now.id = picture_id;
    uint32_t r = ffx_configure(&between_maker, &now.head);
    if (r) upscale_says("nothing in between this time", r);
}

i64 gpu_between(i64 on) {
    between_wanted = on > 0;
    return between_on;
}

/* 0 off, 1 on, 2 on with the card kept at its fastest. */
i64 gpu_prompt(i64 how) {
    prompt_wanted = how < 0 ? 0 : how > 2 ? 2 : (int)how;
    return (able_to & PROMPT) > 0;
}

/* Before the card is let go of. */
static void upscale_close(void) {
    between_end();
    if (fsr) ffx_end(&fsr, NULL);
    fsr = NULL;
    scene_picture = 0;
}
static void upscale_closed(void) {
    if (sl_library) sl_shutdown(); /* without it the program crashes as it ends */
    sl_library = NULL;
    sl_picture = NULL;
    able_to = helped = 0;
}
#else
enum { helped = 0, between_on = 0 };
#define marked(what) ((void)0)
#define shown_as(info) ((void)0)
#define picture_starts() ((void)0)
#define upscale_driver(plain) (plain)
#define upscale_device(find, want, features) ((void)0)
#define upscale_opened() ((void)0)
#define between_end() ((void)0)
#define between_begin(info) 0
#define between_changes() 0
#define between_told() ((void)0)
#define upscale_close() ((void)0)
#define upscale_closed() ((void)0)
i64 gpu_upscalers(void) { return 0; }
i64 gpu_upscale(i64 maker, i64 colour, i64 motion, i64 depth, i64 clear, i64 to, const void *list) { return 0; }
i64 gpu_moves(i64 motion, i64 depth, const void *list) { return 0; }
i64 gpu_scene_done(void) { return 0; }
i64 gpu_between(i64 on) { return 0; }
i64 gpu_prompt(i64 how) { return 0; }
#endif
