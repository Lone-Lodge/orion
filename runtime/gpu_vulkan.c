/* gpu_vulkan.c - the graphics card on Windows, Linux and Android.
 *
 * The driver's Vulkan is loaded when the card is opened, so a program links without
 * it. What orbs/gpu asks for is written down in one list of commands, which goes to
 * the card when the picture is done. Everything is drawn in a picture of our own and
 * copied to the window last, so what a program draws never depends on the window.
 *
 * ORION_GPU_CHECK=1 turns on Vulkan's own checks, where they are installed.
 * A program built with `--nsight` (names.c) tells a tool that looks on, as NVIDIA's Nsight, what everything is
 * called, and with ORION_GPU_NAMES=1 writes it out too.
 */
#ifdef _WIN32
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#define VK_USE_PLATFORM_WIN32_KHR
#else
#include <dlfcn.h>
#include <fcntl.h>
#include <pthread.h>
#include <sys/stat.h>
#include <unistd.h>
#ifdef __ANDROID__
struct ANativeWindow;
struct AHardwareBuffer;
#else
typedef struct _XDisplay Display;
typedef unsigned long Window, VisualID;
#endif
#endif
#include <time.h>
#include "../vendor/vulkan_min.h"
#include "screen.h"

#define VK_GLOBAL(X) X(vkCreateInstance)
#define VK_INSTANCE(X) \
    X(vkEnumeratePhysicalDevices) X(vkGetPhysicalDeviceProperties) X(vkGetPhysicalDeviceFeatures) X(vkGetPhysicalDeviceQueueFamilyProperties) X(vkGetPhysicalDeviceMemoryProperties) \
    X(vkCreateDevice) X(vkGetDeviceProcAddr) X(vkDestroyInstance) X(vkEnumerateDeviceExtensionProperties)
#define VK_SURFACE(X) \
    X(vkGetPhysicalDeviceSurfaceSupportKHR) X(vkGetPhysicalDeviceSurfaceCapabilitiesKHR) X(vkGetPhysicalDeviceSurfaceFormatsKHR) \
    X(vkGetPhysicalDeviceSurfacePresentModesKHR) X(vkDestroySurfaceKHR)
#define VK_DEVICE(X) \
    X(vkGetDeviceQueue) X(vkDeviceWaitIdle) X(vkDestroyDevice) X(vkCreateCommandPool) X(vkDestroyCommandPool) X(vkAllocateCommandBuffers) \
    X(vkBeginCommandBuffer) X(vkEndCommandBuffer) X(vkQueueSubmit) X(vkCreateFence) X(vkDestroyFence) X(vkWaitForFences) X(vkResetFences) \
    X(vkCreateSemaphore) X(vkDestroySemaphore) X(vkCreateBuffer) X(vkDestroyBuffer) X(vkGetBufferMemoryRequirements) X(vkBindBufferMemory) \
    X(vkAllocateMemory) X(vkFreeMemory) X(vkMapMemory) X(vkCreateImage) X(vkDestroyImage) X(vkGetImageMemoryRequirements) X(vkBindImageMemory) \
    X(vkCreateImageView) X(vkDestroyImageView) X(vkCreateSampler) X(vkDestroySampler) X(vkCreateShaderModule) X(vkDestroyShaderModule) \
    X(vkCreateRenderPass) X(vkDestroyRenderPass) X(vkCreateFramebuffer) X(vkDestroyFramebuffer) X(vkCreateDescriptorSetLayout) \
    X(vkDestroyDescriptorSetLayout) X(vkCreatePipelineLayout) X(vkDestroyPipelineLayout) X(vkCreateGraphicsPipelines) X(vkCreateComputePipelines) \
    X(vkCreatePipelineCache) X(vkDestroyPipelineCache) X(vkGetPipelineCacheData) X(vkMergePipelineCaches) \
    X(vkDestroyPipeline) X(vkCreateDescriptorPool) X(vkDestroyDescriptorPool) X(vkResetDescriptorPool) X(vkAllocateDescriptorSets) \
    X(vkUpdateDescriptorSets) X(vkCmdPipelineBarrier) X(vkCmdBeginRenderPass) X(vkCmdEndRenderPass) X(vkCmdBindPipeline) \
    X(vkCmdBindDescriptorSets) X(vkCmdSetViewport) X(vkCmdSetScissor) X(vkCmdDraw) X(vkCmdDrawIndirect) X(vkCmdBindIndexBuffer) X(vkCmdDrawIndexed) X(vkCmdDrawIndexedIndirect) X(vkCmdDispatch) X(vkCmdDispatchBase) X(vkCmdDispatchIndirect) X(vkCmdCopyBuffer) \
    X(vkCmdCopyBufferToImage) X(vkCmdCopyImageToBuffer) X(vkCmdBlitImage) X(vkCmdCopyImage) X(vkCmdClearColorImage) X(vkCmdClearDepthStencilImage) \
    X(vkCreateQueryPool) X(vkDestroyQueryPool) X(vkCmdResetQueryPool) X(vkCmdWriteTimestamp) X(vkCmdBeginQuery) X(vkCmdEndQuery) X(vkGetQueryPoolResults)
#define VK_SWAP(X) \
    X(vkCreateSwapchainKHR) X(vkDestroySwapchainKHR) X(vkGetSwapchainImagesKHR) X(vkAcquireNextImageKHR) X(vkQueuePresentKHR)
#define VK_POINTER(name) static PFN_##name p##name;
VK_GLOBAL(VK_POINTER) VK_INSTANCE(VK_POINTER) VK_SURFACE(VK_POINTER) VK_DEVICE(VK_POINTER) VK_SWAP(VK_POINTER)

/* What the program keeps on the card, by the number it was given. A number is never
 * used again, so one that was given back finds nothing. */
typedef enum { THING_NONE, THING_BUFFER, THING_PICTURE, THING_LOOK, THING_WORK } thing_kind;
typedef struct making making;
typedef struct {
    thing_kind kind;
    VkDeviceMemory memory;
    VkBuffer buffer;
    VkDeviceSize bytes, room;
    VkDeviceSize from;          /* of a part: where in the buffer of another it begins */
    int borrowed;
    VkImage image, depth;
    VkImageView view, depth_view;
    VkDeviceMemory depth_memory;
    VkImage many;                /* with smooth edges: every sample of its pixels, which each pass settles in `image` */
    VkImageView many_view;
    VkDeviceMemory many_memory;
    int smooth;
    VkFramebuffer frame, flat;   /* with how deep it is, and with its colours alone */
    int deep_gone;               /* 1 when how deep it is is to be cleared yet, 2 when it was not kept */
    uint32_t width, height;
    making *pipelines[7]; /* on colours, the same look on light, both where nothing is kept of how deep it is, both on smooth edges, and on a picture of depth */
    VkShaderModule vertex, pixel, holes; /* `holes` is `pixel` that only says where nothing is */
    int how, bright;            /* LOOK_..., and what a picture holds: 0 colours, 1 light and `DEEP_ALONE` how deep it is */
    uint32_t drawn_in, drawn_times; /* the picture it was last drawn on in, and how often */
    VkPipelineLayout layout;
    VkDescriptorSetLayout set;
    int slots;
    char shapes[32]; /* 'b' for a list, 'w' for one that is written, 'u' for one thing, 'p' for a picture, 'l' for layers of them, 'd' for one of how deep something is */
    char name[48];   /* of the function a shader was made of */
    char *reads;     /* with `--nsight`: what a shader calls each slot, with a space between */
    int is_called;   /* a name was found for it */
} thing;

static i64 lent_now; /* how many lists these commands have been lent */

/* What a list of commands needs until the card is done with it. */
#define RING_BYTES (4u << 20)
#define STAMPS 4096
typedef struct { VkBuffer buffer; VkDeviceMemory memory; unsigned char *at; VkDeviceSize used, room; } ring;
typedef struct {
    VkCommandPool pool;
    VkCommandBuffer commands;
    VkFence fence;
    VkSemaphore ready;
    ring *rings;
    int ring_count, ring_now, waiting;
    VkDescriptorPool *sets;
    int set_count, set_now;
    thing *dead;
    int dead_count;
    VkQueryPool clock;   /* when each pass began and ended, in pictures that are measured */
    VkQueryPool counter; /* what was drawn between the two stamps of each look: triangles and pixels */
    int stamps, stamped[STAMPS / 2], counted[STAMPS / 2];
    int by_look;         /* every look has times of its own in it, and not every pass */
    VkQueryPool stamp_clock; /* with `--times`: when each pass began, and the last ended */
    int passes_now;
    char (*passes)[48];
    /* What is heavy is sent a part at a time, each with commands of its own. `commands` is the
     * one that is written down now, number `part` of these. */
    VkCommandBuffer *parts;
    int part_count, part;
} moment;

static int is_picture(char shape) { return shape != 'b' && shape != 'w' && shape != 'u'; }

/* What a slot of the next draw gets: a stretch of a buffer, or a picture. */
typedef struct { VkBuffer buffer; VkDeviceSize from, bytes; VkImageView view; } gift;

static VkInstance instance;
static VkPhysicalDevice physical;
static VkDevice device;
static VkQueue queue;
static uint32_t family;
static VkPhysicalDeviceProperties card;
static VkPhysicalDeviceMemoryProperties memories;
static VkSurfaceKHR surface;
static VkSwapchainKHR swapchain;
static VkImage swap_images[16];
static VkSemaphore swap_done[16];
static uint32_t swap_count, swap_width, swap_height;
/* On colours, and on light. A card in a telephone takes what a pass draws on in from the memory
 * and out again, so what nobody asks for is said: `[1]` of the first is what was there in the colours,
 * the second is how deep it is: 0 not at all, 1 cleared, 2 taken in, 3 cleared and not kept. */
enum { FLAT, DEEP_NEW, DEEP_ON, DEEP_ONCE };
enum { COLOUR_NEW, COLOUR_ON, COLOUR_ANY };
#define DEEP_ALONE 2
#define ON_DEPTH 6 /* its place among the pipelines */
static VkRenderPass deep_pass[2]; /* on a picture of depth: a clean one, and going on */
static VkSampler past;           /* tells how much of the four around a place is no nearer than what is asked about */
static VkRenderPass pass_for[2][3][4], smooth_pass_for[2][3][4]; /* the second for smooth edges, never flat */
#define SAMPLES VK_SAMPLE_COUNT_4_BIT /* what every card has */
static VkSampler smooth, aslant[5]; /* the others go on for ever, for `layers`, and see 1, 2, 4, 8 and 16 times as well at a slant */
static int aslant_now = 3, aslant_can;
static VkPhysicalDeviceFeatures able;

#define MOMENTS 2
static moment moments[MOMENTS];
static int moment_now, recording, passing, unordered;
static thing *things;
static i64 thing_count, thing_room;
static i64 *free_rows, free_count, free_room; /* rows of `things` with nothing in them */
static gift gifts[32];
static i64 given[32]; /* and whose they are; below 0 what is only lent */
static i64 screen_picture, target;   /* what is drawn on: the screen's picture, or another */
static i64 pass_target;
static int part[4];               /* where on it: x, y down from the top, width and height; no width is all */
static float clear_colour[4] = {0, 0, 0, 1};
static int fresh_wanted, once_wanted; /* all of the target is drawn over; how deep it is is not asked for later */
static int pass_flat;
static int clear_wanted, unnamed; /* `unnamed`: a pass has begun that nothing is drawn in yet */
static char says[256];

const char *gpu_says(void) { return orion_text_from_c(says); }
const char *gpu_name(void) { return orion_text_from_c(card.deviceName); }
i64 gpu_language(void) { return 1; }

static int fail(const char *format, ...) {
    va_list args;
    va_start(args, format);
    vsnprintf(says, sizeof says, format, args);
    va_end(args);
    return 0;
}

/* The driver lets go of a card that hung, that was updated or that was pulled out. All that
 * was kept on it is gone, so the program begins anew, as a page does. How many times, and
 * when the first of them was, is told to the next one in ORION_CARD_LOST. One that loses
 * the card time after time is what makes it hang. */
#define BEGIN_ANEW 3
static void begin_anew(void) {
#ifndef __ANDROID__
    const char *before = getenv("ORION_CARD_LOST");
    long long times = 0, since = 0, now = (long long)time(NULL);
    char mark[64];
    if (!surface) return; /* nobody plays: a tool is to say that it failed */
    if (before) sscanf(before, "%lld %lld", &times, &since);
    if (now - since > 60) times = 0, since = now;
    if (++times > BEGIN_ANEW) return;
    snprintf(mark, sizeof mark, "%lld %lld", times, since);
    fprintf(stderr, "orion: the graphics card was lost, the program begins anew\n");
    fflush(NULL);
#ifdef _WIN32
    static WCHAR self[32768];
    STARTUPINFOW as;
    PROCESS_INFORMATION next;
    DWORD length = GetModuleFileNameW(NULL, self, 32768);
    if (!length || length >= 32768) return;
    SetEnvironmentVariableA("ORION_CARD_LOST", mark);
    ShowWindow((HWND)wnd_handle(1), SW_HIDE);
    Sleep(1000); /* the driver has to come back first */
    GetStartupInfoW(&as);
    if (!CreateProcessW(self, GetCommandLineW(), NULL, NULL, TRUE, 0, NULL, NULL, &as, &next)) return;
    /* Under `orbit run` it is told who goes on. */
    const char *follow = getenv("ORION_FOLLOW"), *bar = follow ? strrchr(follow, '|') : NULL;
    char path[1024];
    FILE *anew = NULL;
    if (bar && snprintf(path, sizeof path, "%.*s/anew.%s", (int)(bar - follow), follow, bar + 1) < (int)sizeof path) anew = fopen(path, "w");
    if (anew) {
        fprintf(anew, "%lu", (unsigned long)next.dwProcessId);
        fclose(anew);
    }
    /* No goodbye to a driver that no longer answers. */
    TerminateProcess(GetCurrentProcess(), 0);
#else
    static char *given[4096];
    static char words[1 << 20];
    FILE *mine = fopen("/proc/self/cmdline", "rb");
    size_t bytes = mine ? fread(words, 1, sizeof words, mine) : 0;
    int n = 0;
    if (mine) fclose(mine);
    if (!bytes || bytes == sizeof words) return;
    for (size_t at = 0; at < bytes && n < 4095; at += strlen(words + at) + 1) given[n++] = words + at;
    given[n] = NULL;
    setenv("ORION_CARD_LOST", mark, 1);
    sleep(1); /* the driver has to come back first */
    /* Its window goes with the line to the screen, and its ports are free again. */
    for (int file = 3; file < 4096; file++) fcntl(file, F_SETFD, FD_CLOEXEC);
    execv("/proc/self/exe", given);
#endif
#endif
}

/* The card is gone, or its memory is. There is nothing to go on with. */
static void must(VkResult r, const char *what) {
    if (r >= 0) return;
    if (r == VK_ERROR_DEVICE_LOST) begin_anew();
    fprintf(stderr, "orion: the graphics card would not %s (%s)\n", what,
            r == VK_ERROR_OUT_OF_DEVICE_MEMORY ? "its memory is used up" : r == VK_ERROR_OUT_OF_HOST_MEMORY ? "the computer's memory is used up"
            : r == VK_ERROR_DEVICE_LOST ? "the driver stopped answering" : "Vulkan said no");
    fflush(NULL);
    exit(1);
}

static thing *thing_at(i64 id) { return &things[ROW(id)]; }
i64 gpu_forget(i64 id), gpu_there(i64 id);
static void gone_forget(void) { for (i64 id; (id = orion_ended(target));) gpu_forget(id); }
static i64 thing_new(thing_kind kind) {
    if (thing_count) gone_forget();
    if (free_count) {
        i64 row = free_rows[--free_count];
        things[row].kind = kind;
        return row_begin(row);
    }
    if (thing_count + 1 >= thing_room) {
        thing_room = thing_room ? thing_room * 2 : 64;
        things = realloc(things, (size_t)thing_room * sizeof *things);
        if (!things) must(VK_ERROR_OUT_OF_HOST_MEMORY, "keep more");
    }
    if (!thing_count) memset(&things[thing_count++], 0, sizeof *things);
    memset(&things[thing_count], 0, sizeof *things);
    things[thing_count].kind = kind;
    return row_begin(thing_count++);
}
static void row_free(i64 id) {
    if (!row_done(id)) return;
    if (free_count == free_room) {
        free_room = free_room * 2 + 64;
        free_rows = realloc(free_rows, (size_t)free_room * sizeof *free_rows);
        if (!free_rows) must(VK_ERROR_OUT_OF_HOST_MEMORY, "keep more");
    }
    free_rows[free_count++] = ROW(id);
}

/* ---- How long it takes ---- */

/* What `gpu_told` tells of. The card's own times are taken for one picture in eight, and only
 * while somebody asks, or what the program measures is recorded. `clock_wanted` is for how many
 * pictures more. */
#define PARTS 256
/* `is_look` is what one look or one work takes by itself, asked for with `gpu_told(2)`: every second picture that is
 * measured is for those. `times` is how many drawings or runs, and `corners` three for each triangle. `pixels` is how many
 * were painted, those that were hidden afterwards too, and `runs` how many corners were reckoned. */
static struct { char recorded_as[72], name[64]; int is_look; double now, ms, times_now, times, corners_now, corners, pixels_now, pixels, runs_now, runs; } parts[PARTS];
extern i64 rec_is_on(void), rec_number(const char *name, double value);
/* Which place in `counter` is being counted in, or -1. */
static int counting = -1;
static int part_count, clock_on, clock_wanted, clock_open, clock_named, shown, looks_wanted, looks_turn;
static double card_ms, card_last, turn_at, waited, told_program, told_worst, told_rate;
static double second_at, second_took, second_worst;
static int second_turns, draws, runs, told_draws, told_runs;
static uint32_t drawn_width, drawn_height, told_width, told_height, drawn_most, pictures_drawn;
/* Of the program's time: writing down what the card is to do, and handing it over. */
static double orders, handing, second_orders, second_handing, told_orders, told_handing;

static double ms_now(void) {
#ifdef _WIN32
    static LARGE_INTEGER unit;
    LARGE_INTEGER at;
    if (!unit.QuadPart) QueryPerformanceFrequency(&unit);
    QueryPerformanceCounter(&at);
    return (double)at.QuadPart * 1000 / (double)unit.QuadPart;
#else
    struct timespec at;
    clock_gettime(CLOCK_MONOTONIC, &at);
    return (double)at.tv_sec * 1000 + (double)at.tv_nsec / 1e6;
#endif
}

/* Waiting is not working: `WAIT(...)` keeps it out of what the program is said to take. */
#define WAIT(call) (wait_from = ms_now(), wait_said = (call), waited += ms_now() - wait_from, wait_said)
static double wait_from;
static VkResult wait_said;

/* Adds what is done between these two to `to`, without what was waiting. */
#define TIMED(to, ...) do { double from_ = ms_now(), waited_ = waited; __VA_ARGS__; (to) += ms_now() - from_ - (waited - waited_); } while (0)

static int part_of(const char *name) {
    int i = 0;
    int is_look = moments[moment_now].by_look;
    while (i < part_count && (parts[i].is_look != is_look || strcmp(parts[i].name, name))) i++;
    if (i == PARTS) return PARTS - 1;
    if (i == part_count) {
        snprintf(parts[i].name, sizeof parts->name, "%s", name);
        snprintf(parts[i].recorded_as, sizeof parts->recorded_as, "card: %s", parts[i].name);
        parts[i].is_look = is_look;
        part_count++;
    }
    return i;
}

static void part_drawn(double corners) {
    moment *m = &moments[moment_now];
    if (!clock_open || !m->by_look) return;
    int i = m->stamped[m->stamps / 2];
    parts[i].times_now++;
    if (!m->counter) parts[i].corners_now += corners;
}

static VkCommandBuffer commands(void);
/* Counting begins and ends within one pass. */
static void count_end(void) {
    if (counting >= 0) pvkCmdEndQuery(commands(), moments[moment_now].counter, (uint32_t)counting);
    counting = -1;
}
static void count_begin(void) {
    moment *m = &moments[moment_now];
    int i = m->stamps / 2;
    if (!m->counter || !m->by_look || counting == i) return;
    count_end();
    pvkCmdBeginQuery(commands(), m->counter, (uint32_t)i, 0);
    m->counted[i] = 1;
    counting = i;
}
static void clock_begin(const char *name) {
    moment *m = &moments[moment_now];
    clock_open = clock_on && m->stamps + 2 <= STAMPS;
    if (!clock_open) return;
    m->stamped[m->stamps / 2] = part_of(name);
    pvkCmdWriteTimestamp(commands(), VK_PIPELINE_STAGE_BOTTOM_OF_PIPE_BIT, m->clock, (uint32_t)m->stamps++);
}
static void clock_end(void) {
    moment *m = &moments[moment_now];
    if (clock_open) pvkCmdWriteTimestamp(commands(), VK_PIPELINE_STAGE_BOTTOM_OF_PIPE_BIT, m->clock, (uint32_t)m->stamps++);
    clock_open = 0;
}

/* The card is done with these commands. What is told is evened out over some pictures, since
 * shadows are not drawn for all of them. */
static void clock_read(moment *m) {
    static uint64_t at[STAMPS];
    int n = m->stamps;
    m->stamps = 0;
    if (n < 2 || pvkGetQueryPoolResults(device, m->clock, 0, (uint32_t)n, sizeof at, at, 8, VK_QUERY_RESULT_64_BIT) != VK_SUCCESS) return;
    double unit = card.limits.timestampPeriod / 1e6, by = card_ms > 0 ? 0.2 : 1;
    for (int i = 0; i < part_count; i++) parts[i].now = 0;
    for (int i = 0; i + 1 < n; i += 2) if (at[i + 1] > at[i]) parts[m->stamped[i / 2]].now += (double)(at[i + 1] - at[i]) * unit;
    if (m->by_look) {
        by = 1;
        for (int i = 0; i < n / 2; i++) if (m->counted[i]) {
            uint64_t many[3];
            m->counted[i] = 0;
            if (pvkGetQueryPoolResults(device, m->counter, (uint32_t)i, 1, sizeof many, many, 24, VK_QUERY_RESULT_64_BIT) != VK_SUCCESS) continue;
            parts[m->stamped[i]].corners_now += (double)many[0] * 3;
            parts[m->stamped[i]].pixels_now += (double)many[2];
            parts[m->stamped[i]].runs_now += (double)many[1];
        }
        for (int i = 0; i < part_count; i++) if (parts[i].is_look && parts[i].ms > 0) by = 0.2;
    }
    for (int i = 0; i < part_count; i++) if (parts[i].is_look == m->by_look) {
        parts[i].ms += (parts[i].now - parts[i].ms) * by;
        parts[i].times += (parts[i].times_now - parts[i].times) * by;
        parts[i].corners += (parts[i].corners_now - parts[i].corners) * by;
        parts[i].pixels += (parts[i].pixels_now - parts[i].pixels) * by;
        parts[i].runs += (parts[i].runs_now - parts[i].runs) * by;
        parts[i].times_now = parts[i].corners_now = parts[i].pixels_now = parts[i].runs_now = 0;
    }
    if (m->by_look) return;
    double all = (double)(at[n - 1] - at[0]) * unit;
    card_ms += (all - card_ms) * by;
    card_last = all;
    if (!rec_is_on()) return;
    rec_number("card, ms in all", all);
    for (int i = 0; i < part_count; i++) if (parts[i].now > 0) rec_number(parts[i].recorded_as, parts[i].now);
}

/* A picture is done. Once a second what is told is changed. */
static void turn_done(void) {
    double now = ms_now(), took = now - turn_at - waited;
    shown++;
    told_draws = draws, told_runs = runs, told_width = drawn_width, told_height = drawn_height;
    if (turn_at) {
        second_turns++;
        second_took += took;
        second_orders += orders;
        second_handing += handing;
        if (took > second_worst) second_worst = took;
#ifdef __ANDROID__
        wnd_worked(took);
#endif
    }
    if (now - second_at >= 1000) {
        if (second_at && second_turns) {
            told_rate = second_turns * 1000 / (now - second_at);
            told_program = second_took / second_turns;
            told_worst = second_worst;
            told_orders = second_orders / second_turns;
            told_handing = second_handing / second_turns;
        }
        second_at = now;
        second_took = second_worst = second_orders = second_handing = second_turns = 0;
    }
    if (clock_wanted) clock_wanted--;
    if (looks_wanted) looks_wanted--;
    turn_at = now;
    waited = orders = handing = 0;
    draws = runs = 0;
    drawn_width = drawn_height = drawn_most = 0;
    pictures_drawn++;
}

/* How the last second went, a line for each: pictures, program, worst, draws, runs, wide, high,
 * card, orders, handing over, and then a line `part <ms> <name>` for each pass. The card's own are measured when
 * `closely` is not 0. With 2 there is also a line `look <ms> <drawings> <triangles> <pixels> <corners> <name>` for each look and each work. */
const char *gpu_told(i64 closely) {
    static char all[PARTS * 130 + 400];
    if (closely) clock_wanted = 60;
    if (closely > 1) looks_wanted = 60;
    int n = snprintf(all, sizeof all, "%.1f\n%.2f\n%.2f\n%d\n%d\n%u\n%u\n%.2f\n%.2f\n%.2f\n", told_rate, told_program, told_worst, told_draws, told_runs, told_width, told_height, card_ms, told_orders, told_handing);
    for (int i = 0; closely && i < part_count; i++) {
        if (!parts[i].is_look) n += snprintf(all + n, sizeof all - (size_t)n, "part %.2f %s\n", parts[i].ms, parts[i].name);
        else if (closely > 1) n += snprintf(all + n, sizeof all - (size_t)n, "look %.2f %.2f %.0f %.0f %.0f %s\n", parts[i].ms, parts[i].times, parts[i].corners / 3, parts[i].pixels, parts[i].runs, parts[i].name);
    }
    return orion_text_from_c(all);
}

/* Only a page has a meter of its own to show or hide. */
i64 gpu_meter(i64 wanted) { (void)wanted; return 0; }

/* How long the card worked on the last picture that was measured, in thousandths of a millisecond, or 0 where nobody knows.
 * For the program itself, which draws fewer pixels where that is too long: so it is evened out by nobody. */
i64 gpu_took(void) {
    if (clock_wanted < 60) clock_wanted = 60;
    return (i64)(card_last * 1000);
}

/* ---- Memory ---- */
static VkDeviceMemory memory_for(VkMemoryRequirements need, VkMemoryPropertyFlags want, VkMemoryPropertyFlags would_like) {
    VkResult last = VK_ERROR_OUT_OF_DEVICE_MEMORY;
    /* When the card's own memory is used up, the computer's is slower and still there. */
    for (int turn = 0; turn < 2; turn++) {
        VkMemoryPropertyFlags flags = turn ? want : want | would_like;
        for (uint32_t i = 0; i < memories.memoryTypeCount; i++) {
            if (!(need.memoryTypeBits >> i & 1) || (memories.memoryTypes[i].propertyFlags & flags) != flags) continue;
            VkMemoryAllocateInfo info = {VK_STRUCTURE_TYPE_MEMORY_ALLOCATE_INFO, NULL, need.size, i};
            VkDeviceMemory memory;
            VkResult r = pvkAllocateMemory(device, &info, NULL, &memory);
            if (r == VK_SUCCESS) return memory;
            last = r;
            if (r == VK_ERROR_DEVICE_LOST) break;
        }
    }
    must(last, "give more memory");
    return VK_NULL_HANDLE;
}

static void buffer_make(VkBuffer *buffer, VkDeviceMemory *memory, VkDeviceSize bytes, VkMemoryPropertyFlags want, VkMemoryPropertyFlags would_like) {
    VkBufferCreateInfo info = {VK_STRUCTURE_TYPE_BUFFER_CREATE_INFO};
    /* One thing is read four numbers at a time, also at its end. */
    info.size = (bytes + 15) / 16 * 16;
    info.usage = VK_BUFFER_USAGE_STORAGE_BUFFER_BIT | VK_BUFFER_USAGE_UNIFORM_BUFFER_BIT | VK_BUFFER_USAGE_INDEX_BUFFER_BIT | VK_BUFFER_USAGE_INDIRECT_BUFFER_BIT | VK_BUFFER_USAGE_TRANSFER_SRC_BIT | VK_BUFFER_USAGE_TRANSFER_DST_BIT;
    must(pvkCreateBuffer(device, &info, NULL, buffer), "keep a list");
    VkMemoryRequirements need;
    pvkGetBufferMemoryRequirements(device, *buffer, &need);
    *memory = memory_for(need, want, would_like);
    must(pvkBindBufferMemory(device, *buffer, *memory, 0), "keep a list");
}

/* ---- What the card's time goes to, with `--times` (times.c) ---- */
#define PASS_STAMPS 2048
extern i64 orion_times_on(void);
extern void orion_time_in(const char *name), orion_time_out(void), orion_time_pass(const char *name, double ms), orion_time_card(double ms);
extern i64 orion_measure_in(const char *name, const char *place), orion_measure_out(void);
static VkCommandBuffer commands(void);

/* What the card does from here on is called `name`, and is on a picture `on`. */
static void stamp(const char *name, const thing *on) {
    if (!orion_times_on() || !card.limits.timestampComputeAndGraphics) return;
    VkCommandBuffer to = commands();
    moment *m = &moments[moment_now];
    if (m->passes_now == PASS_STAMPS) return;
    if (on) snprintf(m->passes[m->passes_now], sizeof *m->passes, "%s %ux%u", name, on->width, on->height);
    else snprintf(m->passes[m->passes_now], sizeof *m->passes, "%s", name);
    pvkCmdWriteTimestamp(to, VK_PIPELINE_STAGE_BOTTOM_OF_PIPE_BIT, m->stamp_clock, (uint32_t)m->passes_now++);
}

/* The commands of `m` are done: tells what they took, and makes ready for the next. */
static void stamps_read(moment *m) {
    static uint64_t at[PASS_STAMPS];
    if (!orion_times_on() || !card.limits.timestampComputeAndGraphics) return;
    if (!m->stamp_clock) {
        VkQueryPoolCreateInfo info = {VK_STRUCTURE_TYPE_QUERY_POOL_CREATE_INFO, NULL, 0, VK_QUERY_TYPE_TIMESTAMP, PASS_STAMPS, 0};
        must(pvkCreateQueryPool(device, &info, NULL, &m->stamp_clock), "tell the time");
        m->passes = calloc(PASS_STAMPS, sizeof *m->passes);
        if (!m->passes) must(VK_ERROR_OUT_OF_HOST_MEMORY, "keep more");
    }
    if (m->passes_now > 1 && pvkGetQueryPoolResults(device, m->stamp_clock, 0, (uint32_t)m->passes_now, sizeof at, at, 8, VK_QUERY_RESULT_64_BIT) == VK_SUCCESS) {
        double each = card.limits.timestampPeriod / 1e6;
        for (int i = 0; i + 1 < m->passes_now; i++)
            if (at[i + 1] > at[i]) orion_time_pass(m->passes[i], (double)(at[i + 1] - at[i]) * each);
        orion_time_card((double)(at[m->passes_now - 1] - at[0]) * each);
    }
    m->passes_now = 0;
}

/* ---- What a tool that looks on is told, with `--nsight` ---- */
extern i64 orion_names_on(void);
static int naming, names_out;
static PFN_vkSetDebugUtilsObjectNameEXT name_set;
static PFN_vkCmdBeginDebugUtilsLabelEXT label_begin;
static PFN_vkCmdEndDebugUtilsLabelEXT label_end;
static char label_now[64]; /* the look that is drawn with, inside the label of its pass */

static void call_it(VkObjectType kind, uint64_t handle, const char *format, ...) {
    if (!naming || !handle) return;
    char name[160];
    va_list args;
    va_start(args, format);
    vsnprintf(name, sizeof name, format, args);
    va_end(args);
    VkDebugUtilsObjectNameInfoEXT info = {VK_STRUCTURE_TYPE_DEBUG_UTILS_OBJECT_NAME_INFO_EXT, NULL, kind, handle, name};
    name_set(device, &info);
    if (names_out) fprintf(stderr, "named: %s\n", name);
}

/* What the card does from here on, until `label_out`, is called `name`, and is on a picture `on`. */
static void label_in(const char *name, const thing *on) {
    if (!naming) return;
    char text[96];
    if (on) snprintf(text, sizeof text, "%s %ux%u", name, on->width, on->height);
    else snprintf(text, sizeof text, "%s", name);
    VkDebugUtilsLabelEXT info = {VK_STRUCTURE_TYPE_DEBUG_UTILS_LABEL_EXT, NULL, text, {0, 0, 0, 0}};
    label_begin(commands(), &info);
    if (names_out) fprintf(stderr, "begins: %s\n", text);
}
static void label_out(void) { if (naming) label_end(commands()); }

/* A picture or a list has no name in a program: it is called what the first shader that is given it calls it. */
static void thing_called(thing *t, const char *what, int long_, const char *by) {
    if (!naming || t->is_called || t->borrowed) return;
    t->is_called = 1;
    snprintf(t->name, sizeof t->name, "%.*s in %s", long_, what, by);
    call_it(VK_OBJECT_TYPE_BUFFER, (uint64_t)(uintptr_t)t->buffer, "%s", t->name);
    call_it(VK_OBJECT_TYPE_IMAGE, (uint64_t)(uintptr_t)t->image, "%s", t->name);
    call_it(VK_OBJECT_TYPE_IMAGE, (uint64_t)(uintptr_t)t->depth, "%s, how deep", t->name);
    call_it(VK_OBJECT_TYPE_IMAGE, (uint64_t)(uintptr_t)t->many, "%s, every sample", t->name);
}

/* `paint_land\nair ground lamps`: its name, and those of all it reads. */
static void shader_called(thing *t, const char *text) {
    int n = (int)strcspn(text, "\n");
    snprintf(t->name, sizeof t->name, "%.*s", n, text);
    if (naming && text[n]) t->reads = strdup(text + n + 1);
}

/* ---- The list of commands ---- */
static void pipeline_end(making *it);
static void thing_end(thing *t) {
    if (t->borrowed) return;
    free(t->reads);
    if (t->frame) pvkDestroyFramebuffer(device, t->frame, NULL);
    if (t->flat) pvkDestroyFramebuffer(device, t->flat, NULL);
    if (t->view) pvkDestroyImageView(device, t->view, NULL);
    if (t->depth_view) pvkDestroyImageView(device, t->depth_view, NULL);
    if (t->image) pvkDestroyImage(device, t->image, NULL);
    if (t->depth) pvkDestroyImage(device, t->depth, NULL);
    if (t->many_view) pvkDestroyImageView(device, t->many_view, NULL);
    if (t->many) pvkDestroyImage(device, t->many, NULL);
    if (t->many_memory) pvkFreeMemory(device, t->many_memory, NULL);
    if (t->buffer) pvkDestroyBuffer(device, t->buffer, NULL);
    if (t->memory) pvkFreeMemory(device, t->memory, NULL);
    if (t->depth_memory) pvkFreeMemory(device, t->depth_memory, NULL);
    for (int i = 0; i < 7; i++) pipeline_end(t->pipelines[i]);
    if (t->vertex) pvkDestroyShaderModule(device, t->vertex, NULL);
    if (t->pixel) pvkDestroyShaderModule(device, t->pixel, NULL);
    if (t->holes) pvkDestroyShaderModule(device, t->holes, NULL);
    if (t->layout) pvkDestroyPipelineLayout(device, t->layout, NULL);
    if (t->set) pvkDestroyDescriptorSetLayout(device, t->set, NULL);
    memset(t, 0, sizeof *t);
}

/* The commands may still read it, so it goes when they are done. */
static void thing_later(thing *t) {
    moment *m = &moments[moment_now];
    m->dead = realloc(m->dead, (size_t)(m->dead_count + 1) * sizeof *m->dead);
    if (!m->dead) must(VK_ERROR_OUT_OF_HOST_MEMORY, "keep more");
    m->dead[m->dead_count++] = *t;
    memset(t, 0, sizeof *t);
}

/* The next list of commands of this moment, to write in. */
static void part_begin(moment *m) {
    if (m->part == m->part_count) {
        m->parts = realloc(m->parts, (size_t)(m->part_count + 1) * sizeof *m->parts);
        if (!m->parts) must(VK_ERROR_OUT_OF_HOST_MEMORY, "keep more");
        VkCommandBufferAllocateInfo one = {VK_STRUCTURE_TYPE_COMMAND_BUFFER_ALLOCATE_INFO, NULL, m->pool, VK_COMMAND_BUFFER_LEVEL_PRIMARY, 1};
        must(pvkAllocateCommandBuffers(device, &one, &m->parts[m->part_count++]), "take commands");
    }
    m->commands = m->parts[m->part];
    VkCommandBufferBeginInfo info = {VK_STRUCTURE_TYPE_COMMAND_BUFFER_BEGIN_INFO};
    info.flags = VK_COMMAND_BUFFER_USAGE_ONE_TIME_SUBMIT_BIT;
    must(pvkBeginCommandBuffer(m->commands, &info), "take commands");
}

/* Clears away after the picture that these commands were for before. */
static void commands_begin(moment *m) {
    if (m->waiting) {
        orion_time_in("the card__wait until it is done");
        must(WAIT(pvkWaitForFences(device, 1, &m->fence, VK_TRUE, UINT64_MAX)), "finish");
        orion_time_out();
        must(pvkResetFences(device, 1, &m->fence), "go on");
        m->waiting = 0;
    }
    for (int i = 0; i < m->dead_count; i++) thing_end(&m->dead[i]);
    m->dead_count = 0;
    for (int i = 0; i < m->ring_count; i++) m->rings[i].used = 0;
    m->ring_now = 0;
    lent_now = 0;
    for (int i = 0; i < m->set_count; i++) pvkResetDescriptorPool(device, m->sets[i], 0);
    m->set_now = 0;
    m->part = 0;
    part_begin(m);
    recording = 1;
    unordered = 1;
    if (m->stamps) clock_read(m);
    clock_on = (clock_wanted || rec_is_on()) && card.limits.timestampComputeAndGraphics && shown % (looks_wanted ? 4 : 8) == 0;
    if (clock_on) m->by_look = looks_wanted && ++looks_turn % 2;
    if (clock_on && !m->clock) {
        VkQueryPoolCreateInfo times = {VK_STRUCTURE_TYPE_QUERY_POOL_CREATE_INFO, NULL, 0, VK_QUERY_TYPE_TIMESTAMP, STAMPS, 0};
        must(pvkCreateQueryPool(device, &times, NULL, &m->clock), "tell the time");
    }
    if (clock_on) pvkCmdResetQueryPool(m->commands, m->clock, 0, STAMPS);
    if (clock_on && m->by_look && !m->counter && able.pipelineStatisticsQuery) {
        VkQueryPoolCreateInfo counts = {VK_STRUCTURE_TYPE_QUERY_POOL_CREATE_INFO, NULL, 0, VK_QUERY_TYPE_PIPELINE_STATISTICS, STAMPS / 2,
                                        2 | 4 | 128 /* triangles that come in, corners reckoned and pixels painted */};
        must(pvkCreateQueryPool(device, &counts, NULL, &m->counter), "count what is drawn");
    }
    if (clock_on && m->counter) pvkCmdResetQueryPool(m->commands, m->counter, 0, STAMPS / 2);
    stamps_read(m);
    if (m->stamp_clock) pvkCmdResetQueryPool(m->commands, m->stamp_clock, 0, PASS_STAMPS);
    stamp("copy", NULL);
}

static VkCommandBuffer commands(void) {
    moment *m = &moments[moment_now];
    if (!recording) TIMED(handing, commands_begin(m));
    return m->commands;
}

/* What the works since the last `in_order` read and wrote. */
typedef struct { VkBuffer buffer; VkDeviceSize from, to; int writes; } stretch;
static stretch used[256];
static int used_count;

/* Whatever was written before is there for whatever comes after. Said once for each time
 * something is `written()`: every time costs, both here and on the card. */
static void in_order(void) {
    VkCommandBuffer to = commands();
    used_count = 0;
    if (!unordered) return;
    unordered = 0;
    VkMemoryBarrier all = {VK_STRUCTURE_TYPE_MEMORY_BARRIER, NULL, VK_ACCESS_MEMORY_WRITE_BIT, VK_ACCESS_MEMORY_READ_BIT | VK_ACCESS_MEMORY_WRITE_BIT};
    pvkCmdPipelineBarrier(to, VK_PIPELINE_STAGE_ALL_COMMANDS_BIT, VK_PIPELINE_STAGE_ALL_COMMANDS_BIT, 0, 1, &all, 0, NULL, 0, NULL);
}

static void written(void) {
    unordered = 1;
    in_order();
}

static void image_to(VkImage image, VkImageAspectFlags aspect, VkImageLayout from, VkImageLayout to) {
    VkImageMemoryBarrier b = {VK_STRUCTURE_TYPE_IMAGE_MEMORY_BARRIER, NULL, VK_ACCESS_MEMORY_WRITE_BIT, VK_ACCESS_MEMORY_READ_BIT | VK_ACCESS_MEMORY_WRITE_BIT,
                              from, to, VK_QUEUE_FAMILY_IGNORED, VK_QUEUE_FAMILY_IGNORED, image, {aspect, 0, VK_REMAINING_MIP_LEVELS, 0, VK_REMAINING_ARRAY_LAYERS}};
    pvkCmdPipelineBarrier(commands(), VK_PIPELINE_STAGE_ALL_COMMANDS_BIT, VK_PIPELINE_STAGE_ALL_COMMANDS_BIT, 0, 0, NULL, 0, NULL, 1, &b);
}

static void pass_end(void) {
    if (!passing) return;
    if (*label_now) label_out(), *label_now = 0;
    count_end();
    pvkCmdEndRenderPass(commands());
    label_out();
    passing = 0;
    clock_end();
    written();
}

/* An Adreno 7xx stands still in some work of four million turns, and after two seconds the card is
 * lost. A sixteenth of it takes 7 ms. So work goes in slices of `SLICE` groups of 64 turns, and
 * small work together until it is `HEAVY` turns. All that was lent is there until the last is done, and the
 * fence of the last is for all of them. */
#ifdef _WIN32
static void sent_as(VkSubmitInfo *info); /* gpu_upscale.h: which picture it is for */
#else
#define sent_as(info) ((void)0)
#endif
#define SLICE 4096
#define HEAVY (4 << 20)
static i64 heavy;
static void send_part(void) {
    moment *m = &moments[moment_now];
    must(pvkEndCommandBuffer(m->commands), "take commands");
    VkSubmitInfo info = {VK_STRUCTURE_TYPE_SUBMIT_INFO, NULL, 0, NULL, NULL, 1, &m->commands, 0, NULL};
    sent_as(&info);
    must(pvkQueueSubmit(queue, 1, &info, VK_NULL_HANDLE), "do its work");
    heavy = 0;
    m->part++;
    part_begin(m);
}

/* Sends what is written down; `wait` until the card has done it. */
static void send(VkSemaphore first, VkSemaphore then, int wait) {
    pass_end();
    stamp("", NULL);
    moment *m = &moments[moment_now];
    must(pvkEndCommandBuffer(commands()), "take commands");
    VkPipelineStageFlags stage = VK_PIPELINE_STAGE_ALL_COMMANDS_BIT;
    VkSubmitInfo info = {VK_STRUCTURE_TYPE_SUBMIT_INFO, NULL, first ? 1 : 0, &first, &stage, 1, &m->commands, then ? 1 : 0, &then};
    sent_as(&info);
    must(pvkQueueSubmit(queue, 1, &info, m->fence), "do its work");
    m->waiting = 1;
    recording = 0;
    heavy = 0;
    if (wait) must(WAIT(pvkWaitForFences(device, 1, &m->fence, VK_TRUE, UINT64_MAX)), "finish");
    moment_now = (moment_now + 1) % MOMENTS;
}

/* Room for `bytes` that both sides see, until these commands are done. */
static unsigned char *lend(VkDeviceSize bytes, gift *where) {
    commands();
    moment *m = &moments[moment_now];
    VkDeviceSize even = card.limits.minStorageBufferOffsetAlignment, one = card.limits.minUniformBufferOffsetAlignment;
    if (one > even) even = one;
    if (even < 16) even = 16;
    bytes = (bytes + 15) / 16 * 16;
    while (m->ring_now < m->ring_count && m->rings[m->ring_now].used + bytes > m->rings[m->ring_now].room) m->ring_now++;
    if (m->ring_now == m->ring_count) {
        m->rings = realloc(m->rings, (size_t)(m->ring_count + 1) * sizeof *m->rings);
        if (!m->rings) must(VK_ERROR_OUT_OF_HOST_MEMORY, "keep more");
        ring *r = &m->rings[m->ring_count++];
        r->used = 0;
        r->room = bytes > RING_BYTES ? bytes : RING_BYTES;
        buffer_make(&r->buffer, &r->memory, r->room, VK_MEMORY_PROPERTY_HOST_VISIBLE_BIT | VK_MEMORY_PROPERTY_HOST_COHERENT_BIT, 0);
        must(pvkMapMemory(device, r->memory, 0, VK_WHOLE_SIZE, 0, (void **)&r->at), "share memory");
    }
    ring *r = &m->rings[m->ring_now];
    where->buffer = r->buffer;
    where->from = r->used;
    where->bytes = bytes;
    where->view = VK_NULL_HANDLE;
    r->used = (r->used + bytes + even - 1) / even * even;
    return r->at + where->from;
}

/* ---- Lists ---- */

/* An empty list still has to be something: one item of nothing. */
static VkDeviceSize list_bytes(const void *list) {
    VkDeviceSize bytes = (VkDeviceSize)(list_length(list) * list_item_bytes(list));
    return bytes ? bytes : 256;
}
static void list_copy_to(unsigned char *to, const void *list, VkDeviceSize bytes) {
    size_t there = (size_t)(list_length(list) * list_item_bytes(list));
    memcpy(to, list_items(list), there);
    if (bytes > there) memset(to + there, 0, (size_t)bytes - there);
}

/* The list as a gift for the next draws: a number below 0. The numbers go round, but never
 * back to one that these commands were given: then there is made more room. */
static gift *lent;
static i64 lent_room, lent_next;
static int has_lent;
static int rehearsing, lent_before; /* a picture is gone through and not drawn, and whether something was lent when that began */
static double shown_at;
i64 gpu_lend(const void *list) {
    gift g;
    has_lent = 1;
    VkDeviceSize bytes = list_bytes(list);
    list_copy_to(lend(bytes, &g), list, bytes);
    if (lent_now == lent_room) {
        lent_next = lent_room;
        lent_room = lent_room ? lent_room * 2 : 1024;
        lent = realloc(lent, (size_t)lent_room * sizeof *lent);
        if (!lent) must(VK_ERROR_OUT_OF_HOST_MEMORY, "keep more");
    } else if (lent_next == lent_room) lent_next = 0;
    lent[lent_next++] = g;
    lent_now++;
    return -lent_next;
}

static void buffer_fill(thing *t, const void *list) {
    gift g;
    VkDeviceSize bytes = list_bytes(list);
    list_copy_to(lend(bytes, &g), list, bytes);
    pass_end();
    in_order();
    VkBufferCopy part = {g.from, 0, bytes};
    pvkCmdCopyBuffer(commands(), g.buffer, t->buffer, 1, &part);
    written();
    t->bytes = bytes;
}

i64 gpu_buffer(const void *list) {
    i64 id = thing_new(THING_BUFFER);
    thing *t = thing_at(id);
    t->room = list_bytes(list);
    buffer_make(&t->buffer, &t->memory, t->room, 0, VK_MEMORY_PROPERTY_DEVICE_LOCAL_BIT);
    buffer_fill(t, list);
    return id;
}

/* What is made in many steps gives back a room for each, and none is free until the card is done.
 * One as large that these commands are done with is taken again instead of a new one. */
static int room_again(thing *t) {
    commands();
    moment *m = &moments[moment_now];
    for (int i = 0; i < m->dead_count; i++) {
        thing *old = &m->dead[i];
        if (old->kind != THING_BUFFER || old->room != t->room) continue;
        t->buffer = old->buffer;
        t->memory = old->memory;
        *old = m->dead[--m->dead_count];
        return 1;
    }
    return 0;
}

i64 gpu_room(i64 bytes) {
    i64 id = thing_new(THING_BUFFER);
    thing *t = thing_at(id);
    t->room = t->bytes = (VkDeviceSize)(bytes < 256 ? 256 : bytes);
    if (room_again(t)) return id;
    buffer_make(&t->buffer, &t->memory, t->room, 0, VK_MEMORY_PROPERTY_DEVICE_LOCAL_BIT);
    return id;
}

/* A list that lies in a part of another, for the card to write and read. It is given back by itself, and before the other. */
i64 gpu_share(i64 whole, i64 from, i64 bytes) {
    i64 id = thing_new(THING_BUFFER);
    thing *t = thing_at(id);
    t->buffer = thing_at(whole)->buffer;
    t->from = (VkDeviceSize)from;
    t->bytes = (VkDeviceSize)bytes;
    t->borrowed = 1;
    return id;
}

i64 gpu_buffer_set(i64 id, const void *list) {
    thing *t = thing_at(id);
    VkDeviceSize bytes = list_bytes(list);
    if (bytes > t->room) {
        thing old = *t;
        commands();
        thing_later(&old);
        t->room = bytes + bytes / 2;
        buffer_make(&t->buffer, &t->memory, t->room, 0, VK_MEMORY_PROPERTY_DEVICE_LOCAL_BIT);
    }
    buffer_fill(t, list);
    return 0;
}

/* The items of `list` written over those that lie from byte `at` on. */
i64 gpu_buffer_part(i64 id, i64 at, const void *list) {
    gift g;
    VkDeviceSize bytes = (VkDeviceSize)(list_length(list) * list_item_bytes(list));
    if (!bytes) return 0;
    list_copy_to(lend(bytes, &g), list, bytes);
    pass_end();
    in_order();
    VkBufferCopy part = {g.from, thing_at(id)->from + (VkDeviceSize)at, bytes};
    pvkCmdCopyBuffer(commands(), g.buffer, thing_at(id)->buffer, 1, &part);
    written();
    return 0;
}

/* A piece of the crate `number` (orion_aside.c), laid where it is to be on the card. */
i64 gpu_crate_part(i64 number, i64 from, i64 bytes) {
    gift g;
    memcpy(lend((VkDeviceSize)bytes, &g), (const char *)aside_crate_at(number) + from, (size_t)bytes);
    pass_end();
    in_order();
    VkBufferCopy part = {g.from, thing_at(number)->from + (VkDeviceSize)from, (VkDeviceSize)bytes};
    pvkCmdCopyBuffer(commands(), g.buffer, thing_at(number)->buffer, 1, &part);
    written();
    return 0;
}

/* What lies in the card's memory now, written over the items of `list`, which nobody
 * else has. */
i64 gpu_buffer_get(i64 id, void *list) {
    thing *t = thing_at(id);
    VkDeviceSize bytes = (VkDeviceSize)(list_length(list) * list_item_bytes(list));
    if (bytes > t->bytes) bytes = t->bytes;
    if (!bytes) return 0;
    gift g;
    unsigned char *at = lend(bytes, &g);
    pass_end();
    in_order();
    VkBufferCopy part = {t->from, g.from, bytes};
    pvkCmdCopyBuffer(commands(), t->buffer, g.buffer, 1, &part);
    written();
    send(VK_NULL_HANDLE, VK_NULL_HANDLE, 1);
    memcpy((void *)list_items(list), at, (size_t)bytes);
    return 0;
}

/* ---- Pictures ---- */
static const VkFormat colour_formats[2] = {VK_FORMAT_R8G8B8A8_UNORM, VK_FORMAT_R16G16B16A16_SFLOAT};
#define DEPTH_FORMAT VK_FORMAT_D32_SFLOAT

/* `layers` is 0 for a picture that is not layers of them. */
static void image_make(VkImage *image, VkImageView *view, VkDeviceMemory *memory, uint32_t w, uint32_t h, uint32_t layers, uint32_t levels, VkSampleCountFlagBits samples, VkFormat format, VkImageUsageFlags usage, VkImageAspectFlags aspect) {
    VkImageCreateInfo info = {VK_STRUCTURE_TYPE_IMAGE_CREATE_INFO};
    info.imageType = VK_IMAGE_TYPE_2D;
    info.format = format;
    info.extent = (VkExtent3D){w, h, 1};
    info.mipLevels = levels;
    info.arrayLayers = layers ? layers : 1;
    info.samples = samples;
    info.usage = usage;
    must(pvkCreateImage(device, &info, NULL, image), "keep a picture");
    VkMemoryRequirements need;
    pvkGetImageMemoryRequirements(device, *image, &need);
    *memory = memory_for(need, 0, VK_MEMORY_PROPERTY_DEVICE_LOCAL_BIT);
    must(pvkBindImageMemory(device, *image, *memory, 0), "keep a picture");
    VkImageViewCreateInfo seen = {VK_STRUCTURE_TYPE_IMAGE_VIEW_CREATE_INFO};
    seen.image = *image;
    seen.viewType = layers ? VK_IMAGE_VIEW_TYPE_2D_ARRAY : VK_IMAGE_VIEW_TYPE_2D;
    seen.format = format;
    seen.subresourceRange = (VkImageSubresourceRange){aspect, 0, levels, 0, info.arrayLayers};
    must(pvkCreateImageView(device, &seen, NULL, view), "keep a picture");
}

static int counted_on; /* the next picture is written by work too, and not only drawn on */
static void picture_make(thing *t, uint32_t w, uint32_t h, int bright) {
    pass_end();
    t->bright = bright;
    t->width = w;
    t->height = h;
    if (bright == DEEP_ALONE) {
        image_make(&t->image, &t->view, &t->memory, w, h, 0, 1, VK_SAMPLE_COUNT_1_BIT, DEPTH_FORMAT,
                   VK_IMAGE_USAGE_DEPTH_STENCIL_ATTACHMENT_BIT | VK_IMAGE_USAGE_SAMPLED_BIT | VK_IMAGE_USAGE_TRANSFER_SRC_BIT | VK_IMAGE_USAGE_TRANSFER_DST_BIT, VK_IMAGE_ASPECT_DEPTH_BIT);
        image_to(t->image, VK_IMAGE_ASPECT_DEPTH_BIT, VK_IMAGE_LAYOUT_UNDEFINED, VK_IMAGE_LAYOUT_GENERAL);
        return;
    }
    image_make(&t->image, &t->view, &t->memory, w, h, 0, 1, VK_SAMPLE_COUNT_1_BIT, colour_formats[bright],
               VK_IMAGE_USAGE_COLOR_ATTACHMENT_BIT | VK_IMAGE_USAGE_SAMPLED_BIT | VK_IMAGE_USAGE_TRANSFER_SRC_BIT | VK_IMAGE_USAGE_TRANSFER_DST_BIT | (counted_on ? VK_IMAGE_USAGE_STORAGE_BIT : 0), VK_IMAGE_ASPECT_COLOR_BIT);
    /* One layout for all uses: which one it is in is then never a question. */
    image_to(t->image, VK_IMAGE_ASPECT_COLOR_BIT, VK_IMAGE_LAYOUT_UNDEFINED, VK_IMAGE_LAYOUT_GENERAL);
}

/* What a picture needs to be drawn on, made the first time it is. */
static void picture_as_target(thing *t, int flat) {
    if (t->bright == DEEP_ALONE) {
        if (t->frame) return;
        VkFramebufferCreateInfo info = {VK_STRUCTURE_TYPE_FRAMEBUFFER_CREATE_INFO, NULL, 0, deep_pass[0], 1, &t->view, t->width, t->height, 1};
        must(pvkCreateFramebuffer(device, &info, NULL, &t->frame), "draw on a picture");
        return;
    }
    if (flat) {
        if (t->flat) return;
        VkFramebufferCreateInfo info = {VK_STRUCTURE_TYPE_FRAMEBUFFER_CREATE_INFO, NULL, 0, pass_for[t->bright][COLOUR_NEW][FLAT], 1, &t->view, t->width, t->height, 1};
        must(pvkCreateFramebuffer(device, &info, NULL, &t->flat), "draw on a picture");
        return;
    }
    if (t->frame) return;
    image_make(&t->depth, &t->depth_view, &t->depth_memory, t->width, t->height, 0, 1, t->smooth ? SAMPLES : VK_SAMPLE_COUNT_1_BIT, DEPTH_FORMAT, VK_IMAGE_USAGE_DEPTH_STENCIL_ATTACHMENT_BIT | VK_IMAGE_USAGE_TRANSFER_DST_BIT, VK_IMAGE_ASPECT_DEPTH_BIT);
    /* Nothing is near yet, also when the picture is drawn on without a background. */
    VkClearDepthStencilValue farthest = {1, 0};
    VkImageSubresourceRange all = {VK_IMAGE_ASPECT_DEPTH_BIT, 0, 1, 0, 1};
    image_to(t->depth, VK_IMAGE_ASPECT_DEPTH_BIT, VK_IMAGE_LAYOUT_UNDEFINED, VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL);
    pvkCmdClearDepthStencilImage(commands(), t->depth, VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL, &farthest, 1, &all);
    image_to(t->depth, VK_IMAGE_ASPECT_DEPTH_BIT, VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL, VK_IMAGE_LAYOUT_DEPTH_STENCIL_ATTACHMENT_OPTIMAL);
    if (t->smooth) {
        image_make(&t->many, &t->many_view, &t->many_memory, t->width, t->height, 0, 1, SAMPLES, colour_formats[t->bright],
                   VK_IMAGE_USAGE_COLOR_ATTACHMENT_BIT | VK_IMAGE_USAGE_TRANSFER_DST_BIT, VK_IMAGE_ASPECT_COLOR_BIT);
        VkClearColorValue nothing = {{0, 0, 0, 0}};
        VkImageSubresourceRange colours = {VK_IMAGE_ASPECT_COLOR_BIT, 0, 1, 0, 1};
        image_to(t->many, VK_IMAGE_ASPECT_COLOR_BIT, VK_IMAGE_LAYOUT_UNDEFINED, VK_IMAGE_LAYOUT_GENERAL);
        pvkCmdClearColorImage(commands(), t->many, VK_IMAGE_LAYOUT_GENERAL, &nothing, 1, &colours);
        written();
    }
    VkImageView views[] = {t->smooth ? t->many_view : t->view, t->depth_view, t->view};
    VkFramebufferCreateInfo info = {VK_STRUCTURE_TYPE_FRAMEBUFFER_CREATE_INFO, NULL, 0, (t->smooth ? smooth_pass_for : pass_for)[t->bright][COLOUR_NEW][DEEP_NEW], t->smooth ? 3 : 2, views, t->width, t->height, 1};
    must(pvkCreateFramebuffer(device, &info, NULL, &t->frame), "draw on a picture");
}

static i64 picture_new(i64 w, i64 h, int bright) {
    if (w > card.limits.maxImageDimension2D || h > card.limits.maxImageDimension2D)
        return fail("this card takes pictures up to %u pixels wide and high", card.limits.maxImageDimension2D);
    i64 id = thing_new(THING_PICTURE);
    thing *t = thing_at(id);
    picture_make(t, (uint32_t)w, (uint32_t)h, bright);
    VkClearColorValue nothing = {{0, 0, 0, 0}};
    VkClearDepthStencilValue farthest = {1, 0};
    VkImageSubresourceRange all = {bright == DEEP_ALONE ? VK_IMAGE_ASPECT_DEPTH_BIT : VK_IMAGE_ASPECT_COLOR_BIT, 0, 1, 0, 1};
    if (bright == DEEP_ALONE) pvkCmdClearDepthStencilImage(commands(), t->image, VK_IMAGE_LAYOUT_GENERAL, &farthest, 1, &all);
    else pvkCmdClearColorImage(commands(), t->image, VK_IMAGE_LAYOUT_GENERAL, &nothing, 1, &all);
    written();
    return id;
}

i64 gpu_light_picture(i64 w, i64 h) { return picture_new(w, h, 1); }
/* The same for `gpu_upscale` to write on. */
i64 gpu_upscaled_picture(i64 w, i64 h) {
    counted_on = 1;
    i64 id = picture_new(w, h, 1);
    counted_on = 0;
    return id;
}
i64 gpu_depth_picture(i64 w, i64 h) { return picture_new(w, h, DEEP_ALONE); }

/* What is drawn on it from here on has several samples for each pixel. */
i64 gpu_smooth(i64 id) {
    thing_at(id)->smooth = 1;
    return 0;
}

i64 gpu_picture(i64 w, i64 h, const void *pixels) {
    i64 id = picture_new(w, h, 0);
    if (id && list_length(pixels)) {
        thing *t = thing_at(id);
        gift g;
        memcpy(lend((VkDeviceSize)(w * h * 4), &g), list_items(pixels), (size_t)(w * h * 4));
        VkBufferImageCopy part = {g.from, 0, 0, {VK_IMAGE_ASPECT_COLOR_BIT, 0, 0, 1}, {0, 0, 0}, {t->width, t->height, 1}};
        pvkCmdCopyBufferToImage(commands(), g.buffer, t->image, VK_IMAGE_LAYOUT_GENERAL, 1, &part);
        written();
    }
    return id;
}

static const VkFormat layer_formats[PIXELS_COUNT] = {VK_FORMAT_R8G8B8A8_SRGB, VK_FORMAT_R8G8B8A8_UNORM, VK_FORMAT_BC7_SRGB_BLOCK,
                                                      VK_FORMAT_BC5_UNORM_BLOCK, VK_FORMAT_ASTC_4x4_SRGB_BLOCK, VK_FORMAT_EAC_R11G11_UNORM_BLOCK,
                                                      VK_FORMAT_BC7_UNORM_BLOCK, VK_FORMAT_ASTC_4x4_UNORM_BLOCK};

i64 gpu_takes(i64 format) {
    return format < PIXELS_BC7 || (format == PIXELS_ASTC || format == PIXELS_ASTC_PLAIN ? able.textureCompressionASTC_LDR : format == PIXELS_EAC ? able.textureCompressionETC2 : able.textureCompressionBC);
}

/* A window is not shown brighter than white yet. */
i64 gpu_peak(void) { return 1; }

i64 gpu_layers(i64 format, i64 w, i64 h, i64 layers, i64 levels) {
    if (w > card.limits.maxImageDimension2D || h > card.limits.maxImageDimension2D || layers > card.limits.maxImageArrayLayers)
        return fail("this card takes up to %u layers of pictures, up to %u pixels wide and high", card.limits.maxImageArrayLayers, card.limits.maxImageDimension2D);
    i64 id = thing_new(THING_PICTURE);
    thing *t = thing_at(id);
    pass_end();
    t->width = (uint32_t)w;
    t->height = (uint32_t)h;
    image_make(&t->image, &t->view, &t->memory, t->width, t->height, (uint32_t)layers, (uint32_t)levels, VK_SAMPLE_COUNT_1_BIT, layer_formats[format],
               VK_IMAGE_USAGE_SAMPLED_BIT | VK_IMAGE_USAGE_TRANSFER_DST_BIT, VK_IMAGE_ASPECT_COLOR_BIT);
    image_to(t->image, VK_IMAGE_ASPECT_COLOR_BIT, VK_IMAGE_LAYOUT_UNDEFINED, VK_IMAGE_LAYOUT_GENERAL);
    return id;
}

/* One of the smaller versions of one layer, or `high` rows of it from `top` on, out of the kept list `from`. */
i64 gpu_layers_fill(i64 id, i64 format, i64 layer, i64 level, i64 from, i64 at, i64 row, i64 top, i64 high) {
    thing *t = thing_at(id);
    pass_end();
    in_order();
    uint32_t w = t->width >> level;
    VkBufferImageCopy part = {(VkDeviceSize)at, (uint32_t)(row / pixels_bytes(format) * pixels_side(format)), 0, {VK_IMAGE_ASPECT_COLOR_BIT, (uint32_t)level, (uint32_t)layer, 1},
                              {0, (int32_t)top, 0}, {w ? w : 1, (uint32_t)high, 1}};
    pvkCmdCopyBufferToImage(commands(), thing_at(from)->buffer, t->image, VK_IMAGE_LAYOUT_GENERAL, 1, &part);
    written();
    return 0;
}

/* The pixels of a picture, or of the screen for 0, as `list of u32`. */
void *gpu_pixels(i64 id) {
    thing *t = thing_at(id ? id : screen_picture);
    i64 count = (i64)t->width * t->height;
    void *list = orion_list_make_shaped(count, SHAPE_U32);
    gift g;
    unsigned char *at = lend((VkDeviceSize)(count * 4), &g);
    pass_end();
    in_order();
    VkBufferImageCopy part = {g.from, 0, 0, {VK_IMAGE_ASPECT_COLOR_BIT, 0, 0, 1}, {0, 0, 0}, {t->width, t->height, 1}};
    pvkCmdCopyImageToBuffer(commands(), t->image, VK_IMAGE_LAYOUT_GENERAL, g.buffer, 1, &part);
    written();
    send(VK_NULL_HANDLE, VK_NULL_HANDLE, 1);
    memcpy((void *)list_items(list), at, (size_t)(count * 4));
    return list;
}

/* ---- Looks and works ---- */
static VkShaderModule module_from(const uint32_t *words, size_t count) {
    VkShaderModuleCreateInfo info = {VK_STRUCTURE_TYPE_SHADER_MODULE_CREATE_INFO, NULL, 0, count * 4, words};
    VkShaderModule module;
    must(pvkCreateShaderModule(device, &info, NULL, &module), "take a shader");
    return module;
}

static VkShaderModule module_of(const void *words) { return module_from(list_items(words), (size_t)list_length(words)); }

/* The same pixels without their colour, for a picture that has none: their way out is neither written to nor told of. */
static VkShaderModule module_colourless(const void *list) {
    enum { AN_ENTRY = 15, A_VARIABLE = 59, A_STORE = 62, GOES_OUT = 3 };
    size_t count = (size_t)list_length(list), size, kept = 5;
    const uint32_t *words = list_items(list);
    uint32_t *less = malloc(count * 4), out = 0;
    for (size_t i = 5; i < count && (size = words[i] >> 16); i += size)
        if ((words[i] & 65535) == A_VARIABLE && words[i + 3] == GOES_OUT) out = words[i + 2];
    memcpy(less, words, 5 * 4);
    for (size_t i = 5; i < count && (size = words[i] >> 16); i += size) {
        uint32_t what = words[i] & 65535;
        if (what == A_STORE && words[i + 1] == out) continue;
        size_t at = kept;
        /* The name of an entry is "main", in two words, and then come its ways in and out. */
        for (size_t k = 0; k < size; k++)
            if (what != AN_ENTRY || k < 5 || words[i + k] != out) less[kept++] = words[i + k];
        less[at] = (uint32_t)(kept - at) << 16 | what;
    }
    VkShaderModule module = module_from(less, kept);
    free(less);
    return module;
}

static VkDescriptorType sort_of(char shape) {
    return shape == 'b' || shape == 'w' ? VK_DESCRIPTOR_TYPE_STORAGE_BUFFER : shape == 'u' ? VK_DESCRIPTOR_TYPE_UNIFORM_BUFFER : VK_DESCRIPTOR_TYPE_COMBINED_IMAGE_SAMPLER;
}

/* `shapes` has a letter for each slot, as in `thing`. */
static void layout_make(thing *t, const char *shapes) {
    VkDescriptorSetLayoutBinding slots[32];
    t->slots = (int)strlen(shapes);
    memcpy(t->shapes, shapes, (size_t)t->slots);
    for (int i = 0; i < t->slots; i++)
        slots[i] = (VkDescriptorSetLayoutBinding){(uint32_t)i, sort_of(shapes[i]), 1,
                                                  t->kind == THING_WORK ? VK_SHADER_STAGE_COMPUTE_BIT : VK_SHADER_STAGE_VERTEX_BIT | VK_SHADER_STAGE_FRAGMENT_BIT, NULL};
    VkDescriptorSetLayoutCreateInfo set = {VK_STRUCTURE_TYPE_DESCRIPTOR_SET_LAYOUT_CREATE_INFO, NULL, 0, (uint32_t)t->slots, slots};
    must(pvkCreateDescriptorSetLayout(device, &set, NULL, &t->set), "take a shader");
    VkPipelineLayoutCreateInfo info = {VK_STRUCTURE_TYPE_PIPELINE_LAYOUT_CREATE_INFO, NULL, 0, 1, &t->set, 0, NULL};
    must(pvkCreatePipelineLayout(device, &info, NULL, &t->layout), "take a shader");
}

/* ---- What the driver has made is kept ----
 * The same shader is never made twice on a computer: not when the game starts again or is built anew, and not by the finished game after
 * the editor. All programs of a user share one file for each card, `ORION_SHADERS` says another folder, and with "" there is none.
 * A driver that is new makes all anew, and so says the head of what it gave. */
#define KEPT_MOST (64u << 20)
typedef struct { char mark[8]; uint64_t size, sum; } kept_head;
static VkPipelineCache made_before;
static size_t kept_bytes;

static uint64_t kept_sum(const unsigned char *at, size_t size) {
    uint64_t sum = 1469598103934665603u;
    for (size_t i = 0; i < size; i++) sum = (sum ^ at[i]) * 1099511628211u;
    return sum;
}

/* The file, with `end` after its name, and its folder is made. */
static int kept_path(char *out, size_t room, const char *end) {
    const char *said = getenv("ORION_SHADERS");
    char folder[900];
    if (said) snprintf(folder, sizeof folder, "%s", said);
    else {
#ifdef _WIN32
        const char *home = getenv("LOCALAPPDATA");
        snprintf(folder, sizeof folder, "%s/Orion/shaders", home ? home : "");
#else
        const char *home = getenv("XDG_CACHE_HOME");
        const int is_said = home && *home;
        if (!is_said) home = getenv("HOME");
        snprintf(folder, sizeof folder, "%s%s/orion/shaders", home ? home : "", is_said ? "" : "/.cache");
#endif
        if (!home || !*home) return 0;
    }
    if (!*folder) return 0;
    for (char *p = folder + 1;; p++) {
        char was = *p;
        if (was && was != '/' && was != '\\') continue;
        *p = 0;
#ifdef _WIN32
        CreateDirectoryA(folder, NULL);
#else
        mkdir(folder, 0755);
#endif
        if (!(*p = was)) break;
    }
    return snprintf(out, room, "%s/%04x-%04x%s", folder, card.vendorID, card.deviceID, end) < (int)room;
}

/* What the file holds, if it is whole and this driver's own, and `size` says how much. */
static unsigned char *kept_read(size_t *size) {
    char path[1000];
    kept_head head;
    unsigned char *all = NULL;
    uint32_t says[4];
    FILE *file = kept_path(path, sizeof path, ".made") ? fopen(path, "rb") : NULL;
    *size = 0;
    if (!file) return NULL;
    int is_good = fread(&head, sizeof head, 1, file) == 1 && !memcmp(head.mark, "ORIMADE1", 8) && head.size >= 16 + VK_UUID_SIZE && head.size <= KEPT_MOST &&
                  (all = malloc((size_t)head.size)) && fread(all, 1, (size_t)head.size, file) == head.size && kept_sum(all, (size_t)head.size) == head.sum;
    fclose(file);
    if (is_good) {
        memcpy(says, all, sizeof says);
        is_good = says[2] == card.vendorID && says[3] == card.deviceID && !memcmp(all + 16, card.pipelineCacheUUID, VK_UUID_SIZE);
    }
    if (!is_good) {
        free(all);
        return NULL;
    }
    *size = (size_t)head.size;
    return all;
}

static VkPipelineCache kept_with(const void *bytes, size_t size) {
    VkPipelineCacheCreateInfo info = {VK_STRUCTURE_TYPE_PIPELINE_CACHE_CREATE_INFO, NULL, 0, size, bytes};
    VkPipelineCache it = VK_NULL_HANDLE;
    return pvkCreatePipelineCache(device, &info, NULL, &it) == VK_SUCCESS ? it : VK_NULL_HANDLE;
}

static size_t kept_much(VkPipelineCache it) {
    size_t size = 0;
    return it && pvkGetPipelineCacheData(device, it, &size, NULL) == VK_SUCCESS ? size : 0;
}

static void kept_open(void) {
    size_t size;
    unsigned char *bytes = kept_read(&size);
    made_before = kept_with(bytes, size);
    kept_bytes = kept_much(made_before);
    free(bytes);
}

/* Written beside and then put in place, with what another program has kept there meanwhile. A file that has grown too large begins anew. */
static void kept_write(void) {
    size_t now = kept_much(made_before), size;
    char path[1000], fresh[1000], end[40];
    if (now <= kept_bytes) return;
    kept_bytes = now;
    unsigned char *bytes = kept_read(&size);
    VkPipelineCache both = kept_with(bytes, size), from = made_before;
    free(bytes);
    if (both && pvkMergePipelineCaches(device, both, 1, &made_before) == VK_SUCCESS && kept_much(both) <= KEPT_MOST) from = both;
    size = kept_much(from);
#ifdef _WIN32
    snprintf(end, sizeof end, ".%lu", (unsigned long)GetCurrentProcessId());
#else
    snprintf(end, sizeof end, ".%ld", (long)getpid());
#endif
    if (size && size <= KEPT_MOST && (bytes = malloc(size))) {
        if (pvkGetPipelineCacheData(device, from, &size, bytes) == VK_SUCCESS && kept_path(path, sizeof path, ".made") && kept_path(fresh, sizeof fresh, end)) {
            kept_head head = {{'O', 'R', 'I', 'M', 'A', 'D', 'E', '1'}, size, kept_sum(bytes, size)};
            FILE *file = fopen(fresh, "wb");
            if (file) {
                int is_whole = fwrite(&head, sizeof head, 1, file) == 1 && fwrite(bytes, 1, size, file) == size;
                is_whole = fclose(file) == 0 && is_whole;
#ifdef _WIN32
                if (!is_whole || !MoveFileExA(fresh, path, MOVEFILE_REPLACE_EXISTING)) remove(fresh);
#else
                if (!is_whole || rename(fresh, path)) remove(fresh);
#endif
            }
        }
        free(bytes);
    }
    if (both) pvkDestroyPipelineCache(device, both, NULL);
}

/* A pipeline is for one kind of picture: `kind` is as in `pipelines`. */
static VkResult look_made(const thing *t, int kind, VkPipeline *made) {
    VkPipelineShaderStageCreateInfo stages[] = {
        {VK_STRUCTURE_TYPE_PIPELINE_SHADER_STAGE_CREATE_INFO, NULL, 0, VK_SHADER_STAGE_VERTEX_BIT, t->vertex, "main", NULL},
        {VK_STRUCTURE_TYPE_PIPELINE_SHADER_STAGE_CREATE_INFO, NULL, 0, VK_SHADER_STAGE_FRAGMENT_BIT, t->pixel, "main", NULL}};
    VkPipelineVertexInputStateCreateInfo nothing_in = {VK_STRUCTURE_TYPE_PIPELINE_VERTEX_INPUT_STATE_CREATE_INFO};
    VkPipelineInputAssemblyStateCreateInfo threes = {VK_STRUCTURE_TYPE_PIPELINE_INPUT_ASSEMBLY_STATE_CREATE_INFO, NULL, 0, VK_PRIMITIVE_TOPOLOGY_TRIANGLE_LIST, VK_FALSE};
    VkPipelineViewportStateCreateInfo view = {VK_STRUCTURE_TYPE_PIPELINE_VIEWPORT_STATE_CREATE_INFO, NULL, 0, 1, NULL, 1, NULL};
    VkPipelineRasterizationStateCreateInfo raster = {VK_STRUCTURE_TYPE_PIPELINE_RASTERIZATION_STATE_CREATE_INFO};
    raster.lineWidth = 1;
    VkPipelineMultisampleStateCreateInfo once = {VK_STRUCTURE_TYPE_PIPELINE_MULTISAMPLE_STATE_CREATE_INFO};
    once.rasterizationSamples = kind != ON_DEPTH && kind & 4 ? SAMPLES : VK_SAMPLE_COUNT_1_BIT;
    VkPipelineDepthStencilStateCreateInfo depth = {VK_STRUCTURE_TYPE_PIPELINE_DEPTH_STENCIL_STATE_CREATE_INFO};
    depth.depthTestEnable = depth.depthWriteEnable = t->how & LOOK_DEEP ? VK_TRUE : VK_FALSE;
    depth.depthCompareOp = VK_COMPARE_OP_LESS_OR_EQUAL;
    /* What lies under shines through as much as the colour's fourth number is below 1. */
    VkBlendFactor behind = t->how & LOOK_LIGHT ? VK_BLEND_FACTOR_ONE : VK_BLEND_FACTOR_ONE_MINUS_SRC_ALPHA;
    VkPipelineColorBlendAttachmentState over = {t->how & LOOK_PLAIN ? VK_FALSE : VK_TRUE, VK_BLEND_FACTOR_SRC_ALPHA, behind, VK_BLEND_OP_ADD,
                                                VK_BLEND_FACTOR_ONE, VK_BLEND_FACTOR_ONE_MINUS_SRC_ALPHA, VK_BLEND_OP_ADD, 15};
    VkPipelineColorBlendStateCreateInfo blend = {VK_STRUCTURE_TYPE_PIPELINE_COLOR_BLEND_STATE_CREATE_INFO, NULL, 0, VK_FALSE, 0, 1, &over, {0}};
    VkDynamicState loose[] = {VK_DYNAMIC_STATE_VIEWPORT, VK_DYNAMIC_STATE_SCISSOR};
    VkPipelineDynamicStateCreateInfo dynamic = {VK_STRUCTURE_TYPE_PIPELINE_DYNAMIC_STATE_CREATE_INFO, NULL, 0, 2, loose};
    VkGraphicsPipelineCreateInfo info = {VK_STRUCTURE_TYPE_GRAPHICS_PIPELINE_CREATE_INFO, NULL, 0, 2, stages, &nothing_in, &threes, NULL, &view, &raster, &once, &depth,
                                         &blend, &dynamic, t->layout, kind == ON_DEPTH ? deep_pass[0] : (kind & 4 ? smooth_pass_for : pass_for)[kind & 1][COLOUR_NEW][kind & 2 ? FLAT : DEEP_NEW], 0, VK_NULL_HANDLE, 0};
    if (kind == ON_DEPTH) {
        /* Nothing is coloured, so the pixels are asked only where some of them are not there. */
        info.stageCount = t->how & LOOK_HOLES ? 2 : 1;
        stages[1].module = t->holes;
        blend.attachmentCount = 0;
        info.renderPass = deep_pass[0];
    }
    orion_measure_in("make a look ready", NULL);
    orion_measure_in(t->name, NULL);
    VkResult said = pvkCreateGraphicsPipelines(device, made_before, 1, &info, NULL, made);
    orion_measure_out();
    orion_measure_out();
    return said;
}

static VkResult work_made(const thing *t, VkPipeline *made) {
    VkComputePipelineCreateInfo info = {VK_STRUCTURE_TYPE_COMPUTE_PIPELINE_CREATE_INFO, NULL, VK_PIPELINE_CREATE_DISPATCH_BASE_BIT,
        {VK_STRUCTURE_TYPE_PIPELINE_SHADER_STAGE_CREATE_INFO, NULL, 0, VK_SHADER_STAGE_COMPUTE_BIT, t->vertex, "main", NULL}, t->layout, VK_NULL_HANDLE, 0};
    orion_measure_in("make a look ready", NULL);
    orion_measure_in(t->name, NULL);
    VkResult said = pvkCreateComputePipelines(device, made_before, 1, &info, NULL, made);
    orion_measure_out();
    orion_measure_out();
    return said;
}

/* The driver takes up to a second for a shader it has not seen, and a game has a hundred.
 * They are made on threads of their own while the program goes on, and waited for when they
 * are used. One that nobody has begun by then is made by the one who waits, and one that is `wanted` goes before the rest.
 * What a look is not said to be for may still be asked of it, so that is made too, but `later`: one at a time, when the program has begun. */
struct making { thing of; int bright, begun, done, wanted, later, elsewhere; VkResult said; VkPipeline made; making *next; };
#define MAKERS 8
static making *making_first, *making_last;
static int makers, making_ends, making_later, program_begins, making_unkept, making_writes;
#ifdef _WIN32
static HANDLE maker[MAKERS];
static SRWLOCK making_lock = SRWLOCK_INIT;
static CONDITION_VARIABLE making_news = CONDITION_VARIABLE_INIT;
#define MAKING_LOCK() AcquireSRWLockExclusive(&making_lock)
#define MAKING_GIVE() ReleaseSRWLockExclusive(&making_lock)
#define MAKING_WAIT() SleepConditionVariableSRW(&making_news, &making_lock, INFINITE, 0)
#define MAKING_WAIT_MS(ms) SleepConditionVariableSRW(&making_news, &making_lock, (DWORD)(ms), 0)
#define MAKING_TELL() WakeAllConditionVariable(&making_news)
#else
static pthread_t maker[MAKERS];
static pthread_mutex_t making_lock = PTHREAD_MUTEX_INITIALIZER;
static pthread_cond_t making_news = PTHREAD_COND_INITIALIZER;
#define MAKING_LOCK() pthread_mutex_lock(&making_lock)
#define MAKING_GIVE() pthread_mutex_unlock(&making_lock)
#define MAKING_WAIT() pthread_cond_wait(&making_news, &making_lock)
#define MAKING_TELL() pthread_cond_broadcast(&making_news)
#define MAKING_WAIT_MS(ms) making_wait_ms(ms)
static void making_wait_ms(i64 ms) {
    struct timespec until;
    clock_gettime(CLOCK_REALTIME, &until);
    until.tv_nsec += (long)(ms % 1000) * 1000000;
    until.tv_sec += (time_t)(ms / 1000) + until.tv_nsec / 1000000000;
    until.tv_nsec %= 1000000000;
    pthread_cond_timedwait(&making_news, &making_lock, &until);
}
#endif

/* Out of the row, with the lock. */
static void making_leaves(making *it) {
    making **at = &making_first, *before = NULL;
    while (*at && *at != it) before = *at, at = &before->next;
    if (!*at) return;
    *at = it->next;
    if (making_last == it) making_last = before;
}

/* With the lock, which is given back meanwhile. */
static void pipeline_make(making *it) {
    it->begun = 1;
    MAKING_GIVE();
    VkResult said = it->of.kind == THING_WORK ? work_made(&it->of, &it->made) : look_made(&it->of, it->bright, &it->made);
    call_it(VK_OBJECT_TYPE_PIPELINE, (uint64_t)(uintptr_t)it->made, "%s", it->of.name);
    MAKING_LOCK();
    it->said = said;
    it->done = 1;
    making_unkept = 1;
    MAKING_TELL();
}

#ifdef _WIN32
static DWORD WINAPI maker_works(void *unused) {
#else
static void *maker_works(void *unused) {
#endif
    (void)unused;
    MAKING_LOCK();
    while (!making_ends) {
        making *it = NULL;
        for (making *other = making_first; other; other = other->next)
            if (other->wanted && !other->begun) {
                it = other;
                break;
            } else if (!it && (!other->later || (!program_begins && !making_later))) it = other;
        if (!it) {
            /* When nothing more has come for a while, what was made is put on the disk. */
            if (!making_unkept || making_writes) MAKING_WAIT();
            else {
                making_unkept = 0;
                making_writes = 1;
                MAKING_WAIT_MS(1500);
                if (making_ends || making_unkept || making_first) making_unkept = 1;
                else {
                    MAKING_GIVE();
                    kept_write();
                    MAKING_LOCK();
                }
                making_writes = 0;
            }
            continue;
        }
        making_leaves(it);
        if (it->begun) continue;
        int later = it->later && !it->wanted;
        making_later += later;
        pipeline_make(it);
        making_later -= later;
    }
    MAKING_GIVE();
    return 0;
}

static void makers_end(void);
static void makers_begin(void) {
    static int told;
    /* The driver may not be in the middle of one when the program ends. */
    if (!told++) atexit(makers_end);
#ifdef _WIN32
    SYSTEM_INFO has;
    GetSystemInfo(&has);
    int cores = (int)has.dwNumberOfProcessors;
#else
    int cores = (int)sysconf(_SC_NPROCESSORS_ONLN);
#endif
    making_ends = 0;
    for (makers = 0; makers < MAKERS && makers < cores - 1; makers++) {
#ifdef _WIN32
        if (!(maker[makers] = CreateThread(NULL, 0, maker_works, NULL, 0, NULL))) break;
#else
        if (pthread_create(&maker[makers], NULL, maker_works, NULL)) break;
#endif
    }
}

static void makers_end(void) {
    MAKING_LOCK();
    making_ends = 1;
    making_first = NULL;
    MAKING_TELL();
    MAKING_GIVE();
    for (int i = 0; i < makers; i++) {
#ifdef _WIN32
        WaitForSingleObject(maker[i], INFINITE);
        CloseHandle(maker[i]);
#else
        pthread_join(maker[i], NULL);
#endif
    }
    makers = 0;
    if (device && made_before) kept_write();
}

static making *pipeline_begin(const thing *t, int bright, int later) {
    making *it = calloc(1, sizeof *it);
    if (!it) must(VK_ERROR_OUT_OF_HOST_MEMORY, "keep more");
    it->of = *t;
    it->bright = bright;
    it->later = later;
    if (!makers) makers_begin();
    MAKING_LOCK();
    if (making_first) making_last->next = it;
    else making_first = it;
    making_last = it;
    MAKING_TELL();
    MAKING_GIVE();
    return it;
}

static VkPipeline pipeline_of(making *it) {
    MAKING_LOCK();
    if (!it->done) {
        orion_measure_in("wait for a look", NULL);
        if (!it->begun) pipeline_make(it);
        while (!it->done) MAKING_WAIT();
        orion_measure_out();
    }
    MAKING_GIVE();
    must(it->said, "take a shader");
    return it->made;
}

static void pipeline_end(making *it) {
    if (!it) return;
    MAKING_LOCK();
    /* Nobody has to make it any longer. */
    making_leaves(it);
    while (it->begun && !it->done) MAKING_WAIT();
    MAKING_GIVE();
    if (it->made) pvkDestroyPipeline(device, it->made, NULL);
    free(it);
}

i64 gpu_look(const char *corners_text, const char *pixels_text, const void *corners, const void *pixels, const char *shapes, i64 how) {
    i64 id = thing_new(THING_LOOK);
    thing *t = thing_at(id);
    shader_called(t, pixels_text);
    layout_make(t, shapes);
    t->vertex = module_of(corners);
    t->pixel = module_of(pixels);
    if (how & LOOK_HOLES) t->holes = module_colourless(pixels);
    t->how = (int)how;
    call_it(VK_OBJECT_TYPE_SHADER_MODULE, (uint64_t)(uintptr_t)t->vertex, "%.*s", (int)strcspn(corners_text, "\n"), corners_text);
    call_it(VK_OBJECT_TYPE_SHADER_MODULE, (uint64_t)(uintptr_t)t->pixel, "%s", t->name);
    call_it(VK_OBJECT_TYPE_SHADER_MODULE, (uint64_t)(uintptr_t)t->holes, "%s, only where it is empty", t->name);
    /* What is deep is never drawn flat, and what covers all it is drawn on mostly comes first there. */
    int held = (how & LOOK_HELD) != 0;
    for (int i = 0; i < 4; i++)
        if (how & LOOK_DEEP ? i < 2 : i > 1 || !(how & LOOK_PLAIN)) {
            int elsewhere = how & (i & 1 ? LOOK_ON_USUAL : LOOK_ON_LIGHT) || (i < 2 && !(how & LOOK_DEEP));
            t->pipelines[i] = pipeline_begin(t, i, held || elsewhere);
            t->pipelines[i]->elsewhere = elsewhere;
        }
    if (how & LOOK_DEEP && how & LOOK_PLAIN && !(how & (LOOK_ON_LIGHT | LOOK_ON_USUAL))) t->pipelines[ON_DEPTH] = pipeline_begin(t, ON_DEPTH, held);
    return id;
}

i64 gpu_work(const char *text, const void *words, const char *shapes) {
    i64 id = thing_new(THING_WORK);
    thing *t = thing_at(id);
    shader_called(t, text);
    layout_make(t, shapes);
    t->vertex = module_of(words);
    call_it(VK_OBJECT_TYPE_SHADER_MODULE, (uint64_t)(uintptr_t)t->vertex, "%s", t->name);
    t->pipelines[0] = pipeline_begin(t, 0, 0);
    return id;
}

/* ---- Drawing ---- */
i64 gpu_give(i64 slot, i64 id, i64 count, i64 bytes) {
    given[slot] = id;
    if (id < 0) gifts[slot] = lent[-id - 1];
    else gifts[slot] = (gift){thing_at(id)->buffer, thing_at(id)->from, 0, thing_at(id)->view};
    gifts[slot].bytes = (VkDeviceSize)(count * bytes);
    return 0;
}

static VkDescriptorSet gifts_set(thing *t) {
    moment *m = &moments[moment_now];
    VkDescriptorSet set = VK_NULL_HANDLE;
    for (;;) {
        if (m->set_now == m->set_count) {
            m->sets = realloc(m->sets, (size_t)(m->set_count + 1) * sizeof *m->sets);
            if (!m->sets) must(VK_ERROR_OUT_OF_HOST_MEMORY, "keep more");
            VkDescriptorPoolSize sizes[] = {{VK_DESCRIPTOR_TYPE_STORAGE_BUFFER, 4096}, {VK_DESCRIPTOR_TYPE_UNIFORM_BUFFER, 2048}, {VK_DESCRIPTOR_TYPE_COMBINED_IMAGE_SAMPLER, 1024}};
            VkDescriptorPoolCreateInfo info = {VK_STRUCTURE_TYPE_DESCRIPTOR_POOL_CREATE_INFO, NULL, 0, 1024, 3, sizes};
            must(pvkCreateDescriptorPool(device, &info, NULL, &m->sets[m->set_count++]), "draw more");
        }
        VkDescriptorSetAllocateInfo info = {VK_STRUCTURE_TYPE_DESCRIPTOR_SET_ALLOCATE_INFO, NULL, m->sets[m->set_now], 1, &t->set};
        if (pvkAllocateDescriptorSets(device, &info, &set) == VK_SUCCESS) break;
        m->set_now++;
    }
    VkWriteDescriptorSet writes[32];
    VkDescriptorBufferInfo buffers[32];
    VkDescriptorImageInfo images[32];
    for (int i = 0; i < t->slots; i++) {
        int one = t->shapes[i] == 'u', picture = is_picture(t->shapes[i]);
        /* Of a list given as one thing only the first is read, and no card has to take more than this there. */
        VkDeviceSize bytes = !one ? gifts[i].bytes : gifts[i].bytes > 16384 ? 16384 : (gifts[i].bytes + 15) / 16 * 16;
        buffers[i] = (VkDescriptorBufferInfo){gifts[i].buffer, gifts[i].from, bytes};
        images[i] = (VkDescriptorImageInfo){t->shapes[i] == 'l' ? aslant[aslant_now] : t->shapes[i] == 'd' ? past : smooth, gifts[i].view, VK_IMAGE_LAYOUT_GENERAL};
        writes[i] = (VkWriteDescriptorSet){VK_STRUCTURE_TYPE_WRITE_DESCRIPTOR_SET, NULL, set, (uint32_t)i, 0, 1,
                                           sort_of(t->shapes[i]), picture ? &images[i] : NULL,
                                           picture ? NULL : &buffers[i], NULL};
    }
    pvkUpdateDescriptorSets(device, (uint32_t)t->slots, writes, 0, NULL);
    const char *word = t->reads;
    for (int i = 0; word && i < t->slots; i++) {
        int n = (int)strcspn(word, " ");
        if (given[i] >= 0) thing_called(thing_at(given[i]), word, n, t->name);
        word += word[n] ? n + 1 : n;
    }
    return set;
}

/* Up is up: Vulkan alone counts down the picture. */
static void part_set(void) {
    thing *t = thing_at(target);
    int w = part[2] ? part[2] : (int)t->width, h = part[2] ? part[3] : (int)t->height;
    VkViewport view = {(float)part[0], (float)(part[1] + h), (float)w, -(float)h, 0, 1};
    VkRect2D inside = {{part[0], part[1]}, {(uint32_t)w, (uint32_t)h}};
    pvkCmdSetViewport(commands(), 0, 1, &view);
    pvkCmdSetScissor(commands(), 0, 1, &inside);
}

/* Draws go to the target from here on, on a clean one when that was asked for. `2d` when what is
 * drawn does not ask how deep it is there. */
static int pass_begin(int flat) {
    int alone = thing_at(target)->bright == DEEP_ALONE;
    if (thing_at(target)->smooth || alone) flat = 0;
    if (passing && pass_target == target && !clear_wanted && !fresh_wanted && (flat || !pass_flat)) return 0;
    pass_end();
    commands();
    thing *t = thing_at(target);
    picture_as_target(t, flat);
    in_order();
    clock_begin("clear");
    clock_named = 0;
    VkClearValue clears[2];
    memcpy(clears[0].color.float32, clear_colour, sizeof clear_colour);
    clears[1].depthStencil = (VkClearDepthStencilValue){1, 0};
    int colour = clear_wanted ? COLOUR_NEW : fresh_wanted ? COLOUR_ANY : COLOUR_ON;
    int deep = flat ? FLAT : clear_wanted && once_wanted ? DEEP_ONCE : clear_wanted || t->deep_gone ? DEEP_NEW : DEEP_ON;
    if (!alone && deep == DEEP_NEW && !clear_wanted && t->deep_gone == 2) must((VkResult)-3, "draw more on a picture that was to be drawn on once");
    t->deep_gone = deep == DEEP_ONCE ? 2 : !flat ? 0 : clear_wanted ? 1 : t->deep_gone;
    VkRenderPassBeginInfo info = {VK_STRUCTURE_TYPE_RENDER_PASS_BEGIN_INFO, NULL, alone ? VK_NULL_HANDLE : (t->smooth ? smooth_pass_for : pass_for)[t->bright][colour][deep], flat ? t->flat : t->frame, {{0, 0}, {t->width, t->height}}, flat ? 1 : 2, clears};
    if (alone) {
        /* What is over all of it anew needs nothing of what was there, and a card clears depth faster than it takes it in. */
        info.renderPass = deep_pass[!clear_wanted && !fresh_wanted];
        info.framebuffer = t->frame;
        info.clearValueCount = 1;
        info.pClearValues = &clears[1];
    }
    if (naming) {
        char on[64];
        snprintf(on, sizeof on, "on %s", t->is_called ? t->name : target == screen_picture ? "the screen's picture" : "a picture");
        label_in(on, t);
    }
    pvkCmdBeginRenderPass(commands(), &info, VK_SUBPASS_CONTENTS_INLINE);
    clear_wanted = fresh_wanted = once_wanted = 0;
    pass_flat = flat;
    passing = 1;
    pass_target = target;
    part_set();
    return 1;
}

i64 gpu_clear(double r, double g, double b, double a, i64 once) {
    if (rehearsing) return 0;
    clear_colour[0] = (float)r, clear_colour[1] = (float)g, clear_colour[2] = (float)b, clear_colour[3] = (float)a;
    clear_wanted = 1;
    once_wanted = once != 0;
    unnamed = pass_begin(0);
    return 0;
}

/* Whether a look is made for what it is said to be drawn on, so that nobody waits for it. One that is `held` is made from now on. */
i64 gpu_made(i64 id) {
    int all = 1;
    MAKING_LOCK();
    for (int i = 0; i < 7; i++) {
        making *it = thing_at(id)->pipelines[i];
        if (!it || it->done || it->elsewhere) continue;
        all = 0;
        if (it->later) it->later = 0, MAKING_TELL();
    }
    MAKING_GIVE();
    return all;
}

/* What is drawn next covers all of the target, so what was there is not taken in. */
i64 gpu_fresh(void) {
    fresh_wanted = 1;
    return 0;
}

/* What is drawn from here on, until the next target, goes on this part of it. */
i64 gpu_part(i64 x, i64 y, i64 w, i64 h) {
    if (clear_wanted) unnamed = pass_begin(0);
    part[0] = (int)x, part[1] = (int)y, part[2] = (int)w, part[3] = (int)h;
    if (passing && pass_target == target) part_set();
    return 0;
}

i64 gpu_target(i64 id) {
    /* The background that was asked for is for the one before. */
    if (clear_wanted) unnamed = pass_begin(0);
    fresh_wanted = 0;
    target = id ? id : screen_picture;
    gpu_part(0, 0, 0, 0);
    return 0;
}

/* A part of one picture goes on another, as it is. */
i64 gpu_picture_part(i64 to, i64 x, i64 y, i64 from, i64 from_x, i64 from_y, i64 w, i64 h) {
    if (clear_wanted) unnamed = pass_begin(0);
    pass_end();
    in_order();
    label_in("copy_part", thing_at(from));
    VkImageSubresourceLayers all = {thing_at(from)->bright == DEEP_ALONE ? VK_IMAGE_ASPECT_DEPTH_BIT : VK_IMAGE_ASPECT_COLOR_BIT, 0, 0, 1};
    VkImageCopy part = {all, {(int32_t)from_x, (int32_t)from_y, 0}, all, {(int32_t)x, (int32_t)y, 0}, {(uint32_t)w, (uint32_t)h, 1}};
    pvkCmdCopyImage(commands(), thing_at(from)->image, VK_IMAGE_LAYOUT_GENERAL, thing_at(to)->image, VK_IMAGE_LAYOUT_GENERAL, 1, &part);
    label_out();
    written();
    return 0;
}

/* The picture things are drawn in, which is smaller for a card that is late: of those with light in them and shaped as
   the screen, the one that is drawn on the most. What is gathered over many pictures is as large as the screen, and
   drawn on once in each. */
static void drawn_on(thing *t) {
    const thing *full = thing_at(screen_picture);
    if (t->bright != 1 || llabs((i64)t->width * full->height - (i64)t->height * full->width) >= 2 * (i64)(full->width > full->height ? full->width : full->height)) return;
    if (t->drawn_in != pictures_drawn) t->drawn_in = pictures_drawn, t->drawn_times = 0;
    if (++t->drawn_times > drawn_most) drawn_most = t->drawn_times, drawn_width = t->width, drawn_height = t->height;
}

static void draw_ready(i64 look, double corners) {
    thing *t = thing_at(look);
    /* A pass is called what is first drawn in it. */
    if (pass_begin(!(t->how & LOOK_DEEP)) || unnamed) stamp(t->name, thing_at(target));
    unnamed = 0;
    if (naming && strcmp(label_now, t->name)) {
        if (*label_now) label_out();
        label_in(t->name, NULL);
        snprintf(label_now, sizeof label_now, "%s", t->name);
    }
    draws++;
    drawn_on(thing_at(target));
    moment *m = &moments[moment_now];
    if (clock_open && (!clock_named || m->by_look)) {
        char name[64];
        snprintf(name, sizeof name, "%s %ux%u", t->name, thing_at(target)->width, thing_at(target)->height);
        /* What was drawn before in this pass is done when this one begins. */
        if (clock_named && strcmp(parts[m->stamped[m->stamps / 2]].name, name)) {
            count_end();
            clock_end();
            clock_begin(name);
        } else if (!clock_named) m->stamped[m->stamps / 2] = part_of(name);
        clock_named = 1;
        part_drawn(corners);
        count_begin();
    }
    VkDescriptorSet set = gifts_set(t);
    int alone = thing_at(target)->bright == DEEP_ALONE;
    if (alone && !(t->how & LOOK_DEEP)) must((VkResult)-3, "draw on a picture of depth with a look that is not `deep`");
    int kind = alone ? ON_DEPTH : thing_at(target)->bright + (thing_at(target)->smooth ? 4 : pass_flat ? 2 : 0);
    if (!t->pipelines[kind]) t->pipelines[kind] = pipeline_begin(t, kind, 0);
    pvkCmdBindPipeline(commands(), VK_PIPELINE_BIND_POINT_GRAPHICS, pipeline_of(t->pipelines[kind]));
    pvkCmdBindDescriptorSets(commands(), VK_PIPELINE_BIND_POINT_GRAPHICS, t->layout, 0, 1, &set, 0, NULL);
}

i64 gpu_draw(i64 look, i64 corners, i64 items) {
    TIMED(orders, draw_ready(look, (double)corners * (double)items); pvkCmdDraw(commands(), (uint32_t)corners, (uint32_t)items, 0, 0));
    return 0;
}

i64 gpu_draw_counted(i64 look, i64 counted) {
    TIMED(orders, draw_ready(look, 0); pvkCmdDrawIndirect(commands(), thing_at(counted)->buffer, thing_at(counted)->from, 1, 16));
    return 0;
}

/* The same with a list that says which corner each is, `again`, so that a corner many triangles share is reckoned once. */
i64 gpu_draws_again(void) { return able.fullDrawIndexUint32 ? 1 : 0; }

static void again_ready(i64 again) {
    pvkCmdBindIndexBuffer(commands(), thing_at(again)->buffer, thing_at(again)->from, VK_INDEX_TYPE_UINT32);
}

i64 gpu_draw_again(i64 look, i64 corners, i64 items, i64 again) {
    TIMED(orders, draw_ready(look, (double)corners * (double)items); again_ready(again); pvkCmdDrawIndexed(commands(), (uint32_t)corners, (uint32_t)items, 0, 0, 0));
    return 0;
}

i64 gpu_draw_counted_again(i64 look, i64 counted, i64 again) {
    TIMED(orders, draw_ready(look, 0); again_ready(again); pvkCmdDrawIndexedIndirect(commands(), thing_at(counted)->buffer, thing_at(counted)->from, 1, 20));
    return 0;
}

/* A work waits for those before it only when it has to do with what they wrote, or writes what they
 * read. A card that waits stands still until the last corner of what was before is done, and all that
 * are free of each other go side by side instead. `counted`: the list that says how many turns, or 0. */
static void run_in_order(const thing *t, i64 counted) {
    stretch mine[33];
    int count = 0, waits = 0;
    for (int i = 0; i < t->slots; i++)
        if (!is_picture(t->shapes[i]) && given[i] >= 0) mine[count++] = (stretch){gifts[i].buffer, gifts[i].from, gifts[i].from + gifts[i].bytes, t->shapes[i] == 'w'};
    if (counted) mine[count++] = (stretch){thing_at(counted)->buffer, thing_at(counted)->from, thing_at(counted)->from + 12, 0};
    for (int i = 0; i < used_count && !waits; i++)
        for (int k = 0; k < count; k++)
            waits |= (used[i].writes || mine[k].writes) && used[i].buffer == mine[k].buffer && used[i].from < mine[k].to && mine[k].from < used[i].to;
    if (waits || !used_count || used_count + count > (int)(sizeof used / sizeof *used)) in_order();
    memcpy(used + used_count, mine, (size_t)count * sizeof *mine);
    used_count += count;
}

static void run_ready(i64 work, i64 counted) {
    thing *t = thing_at(work);
    pass_end();
    run_in_order(t, counted);
    stamp(t->name, NULL);
    label_in(t->name, NULL);
    runs++;
    clock_begin(t->name);
    part_drawn(0);
    VkDescriptorSet set = gifts_set(t);
    pvkCmdBindPipeline(commands(), VK_PIPELINE_BIND_POINT_COMPUTE, pipeline_of(t->pipelines[0]));
    pvkCmdBindDescriptorSets(commands(), VK_PIPELINE_BIND_POINT_COMPUTE, t->layout, 0, 1, &set, 0, NULL);
}

static void run_done(void) {
    label_out();
    clock_end();
    unordered = 1;
}

i64 gpu_run(i64 work, i64 turns) {
    i64 groups = (turns + 63) / 64;
    /* A card takes no more than 65,535 groups beside each other, and there a new row begins. */
    for (i64 from = 0, some; from < groups; from += some) {
        some = groups - from < SLICE ? groups - from : SLICE;
        if (from % 65535 + some > 65535) some = 65535 - from % 65535;
        /* Vulkan's layer looks for what begins too early in the first of these only. */
        TIMED(orders, run_ready(work, 0);
              if (!from) pvkCmdDispatch(commands(), (uint32_t)some, 1, 1);
              else pvkCmdDispatchBase(commands(), (uint32_t)(from % 65535), (uint32_t)(from / 65535), 0, (uint32_t)some, 1, 1);
              run_done());
        heavy += some * 64;
        if (groups > SLICE || heavy >= HEAVY) TIMED(handing, send_part());
    }
    return 0;
}

i64 gpu_run_counted(i64 work, i64 counted) {
    TIMED(orders, run_ready(work, counted); pvkCmdDispatchIndirect(commands(), thing_at(counted)->buffer, thing_at(counted)->from); run_done());
    return 0;
}

i64 gpu_forget(i64 id) {
    id = aside_gone(id);
    if (!gpu_there(id)) return 0;
    thing *t = thing_at(id);
    if (t->borrowed) {
        memset(t, 0, sizeof *t);
        row_free(id);
        return 0;
    }
    if (passing && pass_target == id) pass_end();
    commands();
    thing_later(t);
    row_free(id);
    return 0;
}
/* `number` is from here on another number for what the card calls `id`. */
i64 gpu_same_as(i64 number, i64 id) { aside_is(number, row_real(id)); return 0; }
/* A value that gives `id` back when nobody holds it. `on` is that of what it is a part of, or 0. */
void *gpu_stand_for(i64 id, const void *on) { return orion_stand_for(id, (i64)(uintptr_t)on); }

/* 0 when it was given back, and otherwise what it is. */
i64 gpu_there(i64 id) { return ROW(id) < thing_count && row_is(id) ? (i64)thing_at(id)->kind : 0; }
i64 gpu_kept(void) { return rows_used; }
i64 gpu_changes(i64 id, i64 more) { return changes_of(id, more); }

/* ---- The window ---- */
#include "gpu_upscale.h"

static int has_window;
static int surface_gone; /* the driver took it back: surface_follows asks for another */

#ifdef __ANDROID__
/* A telephone that lies down is "not at its best" for as long as it does. */
#define TURNED_BY_SYSTEM 1
static PFN_vkCreateAndroidSurfaceKHR surface_open;
static void *surface_window;

static VkResult surface_make(void) {
    VkAndroidSurfaceCreateInfoKHR where = {VK_STRUCTURE_TYPE_ANDROID_SURFACE_CREATE_INFO_KHR, NULL, 0, wnd_handle(1)};
    surface_window = where.window;
    return surface_open(instance, &where, NULL, &surface);
}

/* The window is another one each time the app has been away. */
static int surface_follows(void) {
    if (surface_window == wnd_handle(1) && !surface_gone) return 1;
    surface_gone = 0;
    pvkDeviceWaitIdle(device);
    if (swapchain) pvkDestroySwapchainKHR(device, swapchain, NULL);
    pvkDestroySurfaceKHR(instance, surface, NULL);
    swapchain = VK_NULL_HANDLE;
    surface = VK_NULL_HANDLE;
    if (surface_make() == VK_SUCCESS) return 1;
    surface_window = NULL;
    return 0;
}
#else
#define TURNED_BY_SYSTEM 0
static PFN_vkGetInstanceProcAddr driver(void);

static VkResult surface_make(void) {
#ifdef _WIN32
    PFN_vkCreateWin32SurfaceKHR open = (PFN_vkCreateWin32SurfaceKHR)driver()(instance, "vkCreateWin32SurfaceKHR");
    VkWin32SurfaceCreateInfoKHR where = {VK_STRUCTURE_TYPE_WIN32_SURFACE_CREATE_INFO_KHR, NULL, 0, (HINSTANCE)wnd_handle(0), (HWND)wnd_handle(1)};
#else
    PFN_vkCreateXlibSurfaceKHR open = (PFN_vkCreateXlibSurfaceKHR)driver()(instance, "vkCreateXlibSurfaceKHR");
    VkXlibSurfaceCreateInfoKHR where = {VK_STRUCTURE_TYPE_XLIB_SURFACE_CREATE_INFO_KHR, NULL, 0, (Display *)wnd_handle(0), (Window)wnd_handle(1)};
#endif
    return open ? open(instance, &where, NULL, &surface) : VK_ERROR_EXTENSION_NOT_PRESENT;
}

/* The driver may take the window's surface back, as when the screens change or another program takes one of them for itself. Then a new one is
 * asked for, and until there is one nothing is shown. */
static int surface_follows(void) {
    static double tried;
    if (!surface_gone) return 1;
    if (ms_now() - tried < 100) return 0;
    tried = ms_now();
    between_end();
    pvkDeviceWaitIdle(device);
    if (swapchain) pvkDestroySwapchainKHR(device, swapchain, NULL);
    swapchain = VK_NULL_HANDLE;
    swap_width = 0;
    VkSurfaceKHR old = surface;
    if (old) pvkDestroySurfaceKHR(instance, old, NULL);
    surface = VK_NULL_HANDLE;
    VkBool32 shows = VK_FALSE;
    if (surface_make() == VK_SUCCESS && pvkGetPhysicalDeviceSurfaceSupportKHR(physical, family, surface, &shows) == VK_SUCCESS && shows) surface_gone = 0;
    return !surface_gone;
}
#endif

static PFN_vkGetInstanceProcAddr driver(void);

/* How much of the card's own memory this program has, in millions of bytes, or with `all` how much it may have beside other
 * programs. 0 where the driver does not say. Our header is older than the question. */
i64 gpu_memory(i64 all) {
    typedef struct { int type; void *next; VkDeviceSize may[VK_MAX_MEMORY_HEAPS], has[VK_MAX_MEMORY_HEAPS]; } budget;
    typedef struct { int type; void *next; VkPhysicalDeviceMemoryProperties is; } properties;
    static VkPhysicalDevice asked;
    static void (VKAPI_PTR *ask)(VkPhysicalDevice, properties *);
    static double looked;
    static budget now;
    if (!device) return 0;
    if (asked != physical) {
        static VkExtensionProperties has[512];
        uint32_t there = 512;
        asked = physical;
        ask = NULL;
        looked = 0;
        pvkEnumerateDeviceExtensionProperties(physical, NULL, &there, has);
        for (uint32_t i = 0; i < there; i++)
            if (!strcmp(has[i].extensionName, "VK_EXT_memory_budget")) ask = (void (VKAPI_PTR *)(VkPhysicalDevice, properties *))driver()(instance, "vkGetPhysicalDeviceMemoryProperties2");
    }
    if (!ask) return 0;
    if (!looked || ms_now() - looked > 500) {
        looked = ms_now();
        now = (budget){1000237000, NULL, {0}, {0}};
        properties of = {1000059006, &now, {0}};
        ask(physical, &of);
    }
    VkDeviceSize sum = 0;
    for (uint32_t i = 0; i < memories.memoryHeapCount; i++)
        if (memories.memoryHeaps[i].flags & 1 /* the card's own */) sum += all ? now.may[i] : now.has[i];
    return (i64)(sum / 1000000);
}

/* How much memory the card has of its own, in millions of bytes, and 1 for one that shares the computer's. 0 for the software card, which only
 * tests are drawn on. */
i64 gpu_own_memory(void) {
    VkDeviceSize most = 0;
    if (!device || card.deviceType == VK_PHYSICAL_DEVICE_TYPE_CPU) return 0;
    if (card.deviceType == VK_PHYSICAL_DEVICE_TYPE_INTEGRATED_GPU) return 1;
    for (uint32_t i = 0; i < memories.memoryHeapCount; i++)
        if (memories.memoryHeaps[i].flags & 1 && memories.memoryHeaps[i].size > most) most = memories.memoryHeaps[i].size;
    return (i64)(most / 1000000);
}

/* In how many places at most a surface is read that is seen aslant: 1, 2, 4, 8 or 16. Answers whether the card has a choice. */
i64 gpu_filtering(i64 most) {
    aslant_now = most >= 16 ? 4 : most >= 8 ? 3 : most >= 4 ? 2 : most >= 2 ? 1 : 0;
    return device && aslant_can;
}

/* In step with the screen, or at once: then there is less between a press and what is seen, and a picture may be torn. Every
 * card can do the first. For the other a picture that is torn comes sooner than one that waits for its turn. */
static int out_of_step, swap_out_of_step;

/* Whether the window has the screen to itself, or shares it with others that lie over it at once. Left to itself the driver guesses,
 * and a window without a frame may then blink when one goes to another. */
typedef struct { VkStructureType type; const void *next; int may; } alone_wish; /* VkSurfaceFullScreenExclusiveInfoEXT */
static int alone_can, swap_alone;
#define ALONE_LOST ((VkResult)-1000255000)
#ifdef _WIN32
extern int wnd_is_alone(void);
#else
static int wnd_is_alone(void) { return 0; }
#endif
static VkPresentModeKHR at_once(void) {
    VkPresentModeKHR modes[16];
    uint32_t n = 16;
    VkPresentModeKHR best = VK_PRESENT_MODE_FIFO_KHR;
    if (!surface || pvkGetPhysicalDeviceSurfacePresentModesKHR(physical, surface, &n, modes) < 0) return best;
    for (uint32_t i = 0; i < n; i++) {
        if (modes[i] == VK_PRESENT_MODE_IMMEDIATE_KHR) return modes[i];
        if (modes[i] == VK_PRESENT_MODE_MAILBOX_KHR) best = modes[i];
    }
    return best;
}

/* Answers whether there is a choice. What makes pictures in between shows them in its own time, so there is none then. */
i64 gpu_in_step(i64 on) {
    static VkSurfaceKHR asked;
    static int can;
    out_of_step = !on;
    if (surface && asked != surface) {
        asked = surface;
        can = at_once() != VK_PRESENT_MODE_FIFO_KHR;
    }
    return surface && can && !between_on;
}

static int swapchain_make(void) {
    VkSurfaceCapabilitiesKHR can;
    VkResult seen = pvkGetPhysicalDeviceSurfaceCapabilitiesKHR(physical, surface, &can);
    if (seen == VK_ERROR_SURFACE_LOST_KHR) return surface_gone = 1, 0; /* or the window has just been closed */
    must(seen, "look at the window");
    uint32_t w = can.currentExtent.width == UINT32_MAX ? (uint32_t)wnd_width() : can.currentExtent.width;
    uint32_t h = can.currentExtent.height == UINT32_MAX ? (uint32_t)wnd_height() : can.currentExtent.height;
    if (!w || !h) return 0;
    between_end();
    pvkDeviceWaitIdle(device);
    VkSurfaceFormatKHR formats[64];
    uint32_t n = 64;
    pvkGetPhysicalDeviceSurfaceFormatsKHR(physical, surface, &n, formats);
    VkSurfaceFormatKHR format = formats[0];
    for (uint32_t i = 0; i < n; i++)
        if (formats[i].format == VK_FORMAT_B8G8R8A8_UNORM || formats[i].format == VK_FORMAT_R8G8B8A8_UNORM) {
            format = formats[i];
            break;
        }
    /* Work writes on what is in between, and not every card lets it do so with blue first. */
    for (uint32_t i = 0; between_changes() && i < n; i++)
        if (formats[i].format == VK_FORMAT_R8G8B8A8_UNORM) format = formats[i];
    VkSwapchainKHR old = swapchain;
    VkSwapchainCreateInfoKHR info = {VK_STRUCTURE_TYPE_SWAPCHAIN_CREATE_INFO_KHR};
    info.surface = surface;
    info.minImageCount = can.minImageCount + 1;
    if (can.maxImageCount && info.minImageCount > can.maxImageCount) info.minImageCount = can.maxImageCount;
    info.imageFormat = format.format;
    info.imageColorSpace = format.colorSpace;
    info.imageExtent = (VkExtent2D){w, h};
    info.imageArrayLayers = 1;
    info.imageUsage = VK_IMAGE_USAGE_TRANSFER_DST_BIT;
#ifdef __ANDROID__
    /* Turned by the system when the telephone lies down: what we draw is upright. */
    info.preTransform = can.supportedTransforms & VK_SURFACE_TRANSFORM_IDENTITY_BIT_KHR ? VK_SURFACE_TRANSFORM_IDENTITY_BIT_KHR : can.currentTransform;
#else
    info.preTransform = can.currentTransform;
#endif
    info.compositeAlpha = can.supportedCompositeAlpha & VK_COMPOSITE_ALPHA_OPAQUE_BIT_KHR ? VK_COMPOSITE_ALPHA_OPAQUE_BIT_KHR : VK_COMPOSITE_ALPHA_INHERIT_BIT_KHR;
    info.presentMode = out_of_step ? at_once() : VK_PRESENT_MODE_FIFO_KHR;
    swap_out_of_step = out_of_step;
    swap_alone = wnd_is_alone();
    alone_wish alone = {(VkStructureType)1000255000, NULL, swap_alone ? 1 : 2}; /* allowed, and not */
    if (alone_can && !between_changes()) info.pNext = &alone;
    info.clipped = VK_TRUE;
    info.oldSwapchain = old;
    if (between_changes()) {
        if (old) pvkDestroySwapchainKHR(device, old, NULL);
        info.oldSwapchain = old = swapchain = VK_NULL_HANDLE;
        info.presentMode = VK_PRESENT_MODE_FIFO_KHR;
        between_begin(&info);
    }
    if (!between_on) {
        VkResult made = pvkCreateSwapchainKHR(device, &info, NULL, &swapchain);
        if (made == VK_ERROR_SURFACE_LOST_KHR || made == VK_ERROR_NATIVE_WINDOW_IN_USE_KHR) return swapchain = old, surface_gone = 1, 0;
        must(made, "show pictures in the window");
    }
    if (old) pvkDestroySwapchainKHR(device, old, NULL);
    swap_count = 16;
    must(pvkGetSwapchainImagesKHR(device, swapchain, &swap_count, swap_images), "show pictures in the window");
    VkSemaphoreCreateInfo sign = {VK_STRUCTURE_TYPE_SEMAPHORE_CREATE_INFO, NULL, 0};
    for (uint32_t i = 0; i < swap_count; i++)
        if (!swap_done[i]) must(pvkCreateSemaphore(device, &sign, NULL, &swap_done[i]), "show pictures in the window");
    for (uint32_t i = 0; i < swap_count; i++) call_it(VK_OBJECT_TYPE_IMAGE, (uint64_t)(uintptr_t)swap_images[i], "the window %u", i);
    swap_width = w;
    swap_height = h;
    return 1;
}

/* A new picture begins, as large as the window. */
i64 gpu_begin(i64 w, i64 h) {
    has_lent = 0;
    thing *t = thing_at(screen_picture);
    if (w > 0 && h > 0 && (t->width != w || t->height != h)) {
        pass_end();
        commands();
        thing_later(t);
        t->kind = THING_PICTURE;
        picture_make(t, (uint32_t)w, (uint32_t)h, 0);
    }
    target = screen_picture;
    marked(MARK_THOUGHT);
    marked(MARK_DRAWS);
    gone_forget();
    part[2] = 0, part[0] = part[1] = 0;
    clear_colour[0] = clear_colour[1] = clear_colour[2] = 0, clear_colour[3] = 1;
    clear_wanted = 1;
    return 0;
}

/* The picture is done: onto the window with it. */
static void show_picture(void);
static void besides_shown(void);
/* Whether it is time for a picture of something else, and one can be made here: nothing is half drawn, and nothing lent that would be gone after it. */
static int may_stand_aside(void) { return rehearsing ? !lent_before : target == screen_picture && !has_lent; }
i64 gpu_may_rest(void) { return may_stand_aside() && ms_now() - shown_at > 20; }
static struct { gift gifts[32]; i64 given[32], target; int rehearsing, has_lent; } aside;
i64 gpu_step_aside(void) {
    memcpy(aside.gifts, gifts, sizeof gifts);
    memcpy(aside.given, given, sizeof given);
    aside.target = target;
    aside.rehearsing = rehearsing;
    aside.has_lent = has_lent;
    rehearsing = 0;
    return 0;
}
i64 gpu_step_back(i64 w, i64 h) {
    gpu_begin(w, h);
    memcpy(gifts, aside.gifts, sizeof gifts);
    memcpy(given, aside.given, sizeof given);
    target = aside.target;
    rehearsing = aside.rehearsing;
    has_lent = aside.has_lent;
    return 0;
}
/* Here the screen sets the pace of what is shown. With `ms` it waits so long, or until one more shader is there, and below 0 the program has begun. */
i64 gpu_rest(i64 ms) {
    if (!ms) return 1;
    MAKING_LOCK();
    if (ms < 0) {
        program_begins = 0;
        MAKING_TELL();
        MAKING_GIVE();
        return 1;
    }
    MAKING_WAIT_MS(ms);
    MAKING_GIVE();
    return 1;
}

/* What a picture that is gone through will draw with. */
static struct { i64 id; int kind; } rehearsed[1024];
static int rehearsed_count;
static int kind_comes(i64 id, int kind) {
    thing *t = thing_at(id);
    if (t->kind != THING_LOOK && t->kind != THING_WORK) return 0;
    if (!t->pipelines[kind]) t->pipelines[kind] = pipeline_begin(t, kind, 0);
    making *it = t->pipelines[kind];
    MAKING_LOCK();
    /* Those who make them may sleep beside one that was for `later`. */
    if (!it->wanted && !it->begun) MAKING_TELL();
    it->wanted = 1;
    int comes = !it->done;
    MAKING_GIVE();
    return comes;
}

/* Whether a shader is being made that is to be used now, on what is drawn on now. One that is only gone through is noted, and `id` below 0
 * asks for all of those. Where nothing else can be shown meanwhile the answer is no: the one who draws waits by itself. */
i64 gpu_coming(i64 id) {
    int comes = 0;
    if (id < 0) {
        for (int i = 0; i < rehearsed_count; i++) comes |= kind_comes(rehearsed[i].id, rehearsed[i].kind);
        return comes;
    }
    if (!may_stand_aside()) return 0;
    thing *t = thing_at(id), *on = thing_at(target);
    if (t->kind != THING_LOOK && t->kind != THING_WORK) return 0;
    int alone = t->kind == THING_LOOK && on->bright == DEEP_ALONE;
    if (alone && !(t->how & LOOK_DEEP)) return 0;
    int kind = t->kind == THING_WORK ? 0 : alone ? ON_DEPTH : on->bright + (on->smooth ? 4 : t->how & LOOK_DEEP ? 0 : 2);
    comes = kind_comes(id, kind);
    if (!rehearsing) return comes;
    if (comes && rehearsed_count < (int)(sizeof rehearsed / sizeof *rehearsed)) rehearsed[rehearsed_count].id = id, rehearsed[rehearsed_count++].kind = kind;
    return 0;
}

/* A picture is gone through and not drawn, or that is over: then what it asked for is to be waited for, with `gpu_coming(-1)`. */
i64 gpu_rehearse(i64 on) {
    if (on) rehearsed_count = 0, lent_before = has_lent;
    else has_lent = lent_before, target = screen_picture;
    rehearsing = on != 0;
    program_begins = 1;
    return 1;
}
static int is_let_be;
/* Nobody sees the window: what it shows stays, and nothing is drawn onto it this time. */
i64 gpu_let_be(void) { is_let_be = 1; return 0; }
i64 gpu_show(void) {
    TIMED(handing, show_picture());
    besides_shown();
    shown_at = ms_now();
    marked(MARK_SHOWN);
    is_let_be = 0;
    turn_done();
    picture_starts();
    return 0;
}

static void show_picture(void) {
    target = screen_picture;
    part[2] = 0, part[0] = part[1] = 0;
    if (clear_wanted) pass_begin(1);
    pass_end();
    /* A program may close its window in the middle of a picture. */
    if (!has_window || !wnd_handle(1) || is_let_be) {
        send(VK_NULL_HANDLE, VK_NULL_HANDLE, 0);
        return;
    }
    if (!surface_follows()) {
        send(VK_NULL_HANDLE, VK_NULL_HANDLE, 1);
        return;
    }
    /* The picture may have another size than the window has by now: it is stretched. */
    if ((!swapchain || swap_width != wnd_width() || swap_height != wnd_height() || swap_out_of_step != out_of_step || swap_alone != wnd_is_alone() || between_changes()) && !swapchain_make()) {
        send(VK_NULL_HANDLE, VK_NULL_HANDLE, 1);
        return;
    }
    commands();
    moment *m = &moments[moment_now];
    uint32_t which;
    VkResult r = WAIT(pvkAcquireNextImageKHR(device, swapchain, UINT64_MAX, m->ready, VK_NULL_HANDLE, &which));
    if (r == VK_ERROR_OUT_OF_DATE_KHR || r == VK_ERROR_SURFACE_LOST_KHR || r == ALONE_LOST) {
        send(VK_NULL_HANDLE, VK_NULL_HANDLE, 1);
        surface_gone = r == VK_ERROR_SURFACE_LOST_KHR;
        swap_width = 0;
        return;
    }
    must(r, "show pictures in the window");
    thing *t = thing_at(screen_picture);
    in_order();
    image_to(swap_images[which], VK_IMAGE_ASPECT_COLOR_BIT, VK_IMAGE_LAYOUT_UNDEFINED, VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL);
    VkImageBlit part = {{VK_IMAGE_ASPECT_COLOR_BIT, 0, 0, 1}, {{0, 0, 0}, {(int32_t)t->width, (int32_t)t->height, 1}},
                        {VK_IMAGE_ASPECT_COLOR_BIT, 0, 0, 1}, {{0, 0, 0}, {(int32_t)swap_width, (int32_t)swap_height, 1}}};
    label_in("onto the window", NULL);
    pvkCmdBlitImage(commands(), t->image, VK_IMAGE_LAYOUT_GENERAL, swap_images[which], VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL, 1, &part, VK_FILTER_LINEAR);
    label_out();
    image_to(swap_images[which], VK_IMAGE_ASPECT_COLOR_BIT, VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL, VK_IMAGE_LAYOUT_PRESENT_SRC_KHR);
    send(m->ready, swap_done[which], 0);
    between_told();
    marked(MARK_DRAWN);
    marked(MARK_SHOWS);
    VkPresentInfoKHR show = {VK_STRUCTURE_TYPE_PRESENT_INFO_KHR, NULL, 1, &swap_done[which], 1, &swapchain, &which, NULL};
    shown_as(&show);
    r = WAIT(pvkQueuePresentKHR(queue, &show));
    if (r == VK_ERROR_SURFACE_LOST_KHR) surface_gone = 1;
    if (r == VK_ERROR_OUT_OF_DATE_KHR || r == VK_ERROR_SURFACE_LOST_KHR || r == ALONE_LOST || (r == VK_SUBOPTIMAL_KHR && !TURNED_BY_SYSTEM)) swap_width = 0;
    else must(r, "show pictures in the window");
}

/* ---- Windows beside the first ----
 * Each has pictures of its own and is handed one only when there is something new in it. Nothing here waits: one whose turn it is
 * not is asked again in the next picture, so that a window on a slower screen does not hold up the game. */
typedef struct {
    VkSurfaceKHR surface;
    VkSwapchainKHR chain;
    VkImage images[16];
    VkSemaphore done[16], ready;
    VkFence fence;
    VkCommandPool pool;
    VkCommandBuffer list;
    uint32_t count, wide, high;
    VkFormat format;
    i64 wants;       /* the picture it is to show */
    int is_bad;
} side_shown;
static side_shown besides[SIDES + 1];

static void beside_pictures_end(side_shown *b) {
    for (uint32_t i = 0; i < b->count; i++) if (b->done[i]) pvkDestroySemaphore(device, b->done[i], NULL), b->done[i] = VK_NULL_HANDLE;
    if (b->chain) pvkDestroySwapchainKHR(device, b->chain, NULL);
    b->chain = VK_NULL_HANDLE;
    b->count = 0;
}

static void beside_ends(int n) {
    side_shown *b = &besides[n];
    if (device && b->surface) {
        pvkDeviceWaitIdle(device);
        beside_pictures_end(b);
        if (b->ready) pvkDestroySemaphore(device, b->ready, NULL);
        if (b->fence) pvkDestroyFence(device, b->fence, NULL);
        if (b->pool) pvkDestroyCommandPool(device, b->pool, NULL);
        pvkDestroySurfaceKHR(instance, b->surface, NULL);
    }
    memset(b, 0, sizeof *b);
}

#ifdef __ANDROID__
static int beside_begins(side_shown *b, int n) { (void)b, (void)n; return 0; }
#else
static int beside_begins(side_shown *b, int n) {
#ifdef _WIN32
    PFN_vkCreateWin32SurfaceKHR open = (PFN_vkCreateWin32SurfaceKHR)driver()(instance, "vkCreateWin32SurfaceKHR");
    VkWin32SurfaceCreateInfoKHR where = {VK_STRUCTURE_TYPE_WIN32_SURFACE_CREATE_INFO_KHR, NULL, 0, (HINSTANCE)wnd_handle(0), (HWND)orion_sides[n].handle};
#else
    PFN_vkCreateXlibSurfaceKHR open = (PFN_vkCreateXlibSurfaceKHR)driver()(instance, "vkCreateXlibSurfaceKHR");
    VkXlibSurfaceCreateInfoKHR where = {VK_STRUCTURE_TYPE_XLIB_SURFACE_CREATE_INFO_KHR, NULL, 0, (Display *)wnd_handle(0), (Window)orion_sides[n].handle};
#endif
    VkBool32 can = VK_FALSE;
    if (!open || open(instance, &where, NULL, &b->surface) != VK_SUCCESS) return 0;
    if (pvkGetPhysicalDeviceSurfaceSupportKHR(physical, family, b->surface, &can) != VK_SUCCESS || !can) return 0;
    VkSemaphoreCreateInfo sign = {VK_STRUCTURE_TYPE_SEMAPHORE_CREATE_INFO, NULL, 0};
    VkFenceCreateInfo fence = {VK_STRUCTURE_TYPE_FENCE_CREATE_INFO, NULL, VK_FENCE_CREATE_SIGNALED_BIT};
    VkCommandPoolCreateInfo pool = {VK_STRUCTURE_TYPE_COMMAND_POOL_CREATE_INFO, NULL, VK_COMMAND_POOL_CREATE_RESET_COMMAND_BUFFER_BIT, family};
    must(pvkCreateSemaphore(device, &sign, NULL, &b->ready), "show pictures in a window");
    must(pvkCreateFence(device, &fence, NULL, &b->fence), "show pictures in a window");
    must(pvkCreateCommandPool(device, &pool, NULL, &b->pool), "show pictures in a window");
    VkCommandBufferAllocateInfo one = {VK_STRUCTURE_TYPE_COMMAND_BUFFER_ALLOCATE_INFO, NULL, b->pool, VK_COMMAND_BUFFER_LEVEL_PRIMARY, 1};
    must(pvkAllocateCommandBuffers(device, &one, &b->list), "show pictures in a window");
    return 1;
}
#endif

static int beside_pictures(side_shown *b, int n) {
    VkSurfaceCapabilitiesKHR can;
    if (pvkGetPhysicalDeviceSurfaceCapabilitiesKHR(physical, b->surface, &can) != VK_SUCCESS) return 0;
    uint32_t w = can.currentExtent.width == UINT32_MAX ? (uint32_t)orion_sides[n].wide : can.currentExtent.width;
    uint32_t h = can.currentExtent.height == UINT32_MAX ? (uint32_t)orion_sides[n].high : can.currentExtent.height;
    if (!w || !h) return 0;
    if (b->chain && b->wide == w && b->high == h) return 1;
    pvkDeviceWaitIdle(device);
    beside_pictures_end(b);
    VkSurfaceFormatKHR formats[64];
    uint32_t many = 64;
    pvkGetPhysicalDeviceSurfaceFormatsKHR(physical, b->surface, &many, formats);
    VkSurfaceFormatKHR format = formats[0];
    for (uint32_t i = 0; i < many; i++)
        if (formats[i].format == VK_FORMAT_B8G8R8A8_UNORM || formats[i].format == VK_FORMAT_R8G8B8A8_UNORM) { format = formats[i]; break; }
    /* The newest picture and not the next in a line. */
    VkPresentModeKHR modes[16], best = VK_PRESENT_MODE_FIFO_KHR;
    many = 16;
    if (pvkGetPhysicalDeviceSurfacePresentModesKHR(physical, b->surface, &many, modes) >= 0)
        for (uint32_t i = 0; i < many; i++) if (modes[i] == VK_PRESENT_MODE_MAILBOX_KHR) best = modes[i];
    VkSwapchainCreateInfoKHR info = {VK_STRUCTURE_TYPE_SWAPCHAIN_CREATE_INFO_KHR};
    info.surface = b->surface;
    info.minImageCount = can.minImageCount + 1;
    if (can.maxImageCount && info.minImageCount > can.maxImageCount) info.minImageCount = can.maxImageCount;
    info.imageFormat = format.format;
    info.imageColorSpace = format.colorSpace;
    info.imageExtent = (VkExtent2D){w, h};
    info.imageArrayLayers = 1;
    info.imageUsage = VK_IMAGE_USAGE_TRANSFER_DST_BIT;
    info.preTransform = can.currentTransform;
    info.compositeAlpha = can.supportedCompositeAlpha & VK_COMPOSITE_ALPHA_OPAQUE_BIT_KHR ? VK_COMPOSITE_ALPHA_OPAQUE_BIT_KHR : VK_COMPOSITE_ALPHA_INHERIT_BIT_KHR;
    info.presentMode = best;
    info.clipped = VK_TRUE;
    if (pvkCreateSwapchainKHR(device, &info, NULL, &b->chain) != VK_SUCCESS) return b->chain = VK_NULL_HANDLE, 0;
    b->count = 16;
    must(pvkGetSwapchainImagesKHR(device, b->chain, &b->count, b->images), "show pictures in a window");
    VkSemaphoreCreateInfo sign = {VK_STRUCTURE_TYPE_SEMAPHORE_CREATE_INFO, NULL, 0};
    for (uint32_t i = 0; i < b->count; i++) must(pvkCreateSemaphore(device, &sign, NULL, &b->done[i]), "show pictures in a window");
    b->wide = w, b->high = h;
    return 1;
}

/* The window `which` is to show `picture` from now on. It has the same content until this is said again. With 0: is it there already? */
i64 gpu_show_beside(i64 which, i64 picture) {
    if (which < 1 || which > SIDES || !orion_sides[which].is_open || !surface) return 0;
    side_shown *b = &besides[which];
    orion_side_ends = beside_ends;
    if (!picture) return b->surface && !b->wants && !b->is_bad;
    if (b->is_bad) return 0;
    if (!b->surface && !beside_begins(b, (int)which)) return b->is_bad = 1, 0;
    b->wants = picture;
    return 1;
}

static void beside_to(VkCommandBuffer list, VkImage image, VkImageLayout from, VkImageLayout to) {
    VkImageMemoryBarrier b = {VK_STRUCTURE_TYPE_IMAGE_MEMORY_BARRIER, NULL, VK_ACCESS_MEMORY_WRITE_BIT, VK_ACCESS_MEMORY_READ_BIT | VK_ACCESS_MEMORY_WRITE_BIT,
                              from, to, VK_QUEUE_FAMILY_IGNORED, VK_QUEUE_FAMILY_IGNORED, image, {VK_IMAGE_ASPECT_COLOR_BIT, 0, 1, 0, 1}};
    pvkCmdPipelineBarrier(list, VK_PIPELINE_STAGE_ALL_COMMANDS_BIT, VK_PIPELINE_STAGE_ALL_COMMANDS_BIT, 0, 0, NULL, 0, NULL, 1, &b);
}

/* After the picture of the first is sent, which what they show was drawn in. */
static void besides_shown(void) {
    for (int n = 1; n <= SIDES; n++) {
        side_shown *b = &besides[n];
        if (!b->wants || !b->surface || orion_sides[n].hidden) continue;
        if (!row_is(b->wants)) { b->wants = 0; continue; }
        if (pvkWaitForFences(device, 1, &b->fence, VK_TRUE, 0) != VK_SUCCESS || !beside_pictures(b, n)) continue;
        uint32_t which;
        VkResult r = pvkAcquireNextImageKHR(device, b->chain, 0, b->ready, VK_NULL_HANDLE, &which);
        if (r == VK_NOT_READY || r == VK_TIMEOUT) continue;
        if (r == VK_ERROR_OUT_OF_DATE_KHR) b->wide = 0;
        if (r < 0) continue;
        thing *t = thing_at(b->wants);
        pvkResetFences(device, 1, &b->fence);
        VkCommandBufferBeginInfo begins = {VK_STRUCTURE_TYPE_COMMAND_BUFFER_BEGIN_INFO, NULL, VK_COMMAND_BUFFER_USAGE_ONE_TIME_SUBMIT_BIT, NULL};
        must(pvkBeginCommandBuffer(b->list, &begins), "show pictures in a window");
        beside_to(b->list, b->images[which], VK_IMAGE_LAYOUT_UNDEFINED, VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL);
        beside_to(b->list, t->image, VK_IMAGE_LAYOUT_GENERAL, VK_IMAGE_LAYOUT_GENERAL);
        VkImageBlit part = {{VK_IMAGE_ASPECT_COLOR_BIT, 0, 0, 1}, {{0, 0, 0}, {(int32_t)t->width, (int32_t)t->height, 1}},
                            {VK_IMAGE_ASPECT_COLOR_BIT, 0, 0, 1}, {{0, 0, 0}, {(int32_t)b->wide, (int32_t)b->high, 1}}};
        pvkCmdBlitImage(b->list, t->image, VK_IMAGE_LAYOUT_GENERAL, b->images[which], VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL, 1, &part, VK_FILTER_LINEAR);
        beside_to(b->list, b->images[which], VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL, VK_IMAGE_LAYOUT_PRESENT_SRC_KHR);
        beside_to(b->list, t->image, VK_IMAGE_LAYOUT_GENERAL, VK_IMAGE_LAYOUT_GENERAL);
        must(pvkEndCommandBuffer(b->list), "show pictures in a window");
        VkPipelineStageFlags stage = VK_PIPELINE_STAGE_ALL_COMMANDS_BIT;
        VkSubmitInfo work = {VK_STRUCTURE_TYPE_SUBMIT_INFO, NULL, 1, &b->ready, &stage, 1, &b->list, 1, &b->done[which]};
        must(pvkQueueSubmit(queue, 1, &work, b->fence), "show pictures in a window");
        VkPresentInfoKHR show = {VK_STRUCTURE_TYPE_PRESENT_INFO_KHR, NULL, 1, &b->done[which], 1, &b->chain, &which, NULL};
        r = pvkQueuePresentKHR(queue, &show);
        if (r == VK_ERROR_OUT_OF_DATE_KHR || r == VK_SUBOPTIMAL_KHR) { b->wide = 0; if (r < 0) continue; }
        b->wants = 0;
    }
}

/* ---- Beginning and end ---- */
static PFN_vkGetInstanceProcAddr driver(void) {
#ifdef _WIN32
    HMODULE lib = LoadLibraryA("vulkan-1.dll");
    return lib ? (PFN_vkGetInstanceProcAddr)(void *)GetProcAddress(lib, "vkGetInstanceProcAddr") : NULL;
#else
    void *lib = dlopen("libvulkan.so.1", RTLD_NOW);
    if (!lib) lib = dlopen("libvulkan.so", RTLD_NOW); /* Android's */
    return lib ? (PFN_vkGetInstanceProcAddr)dlsym(lib, "vkGetInstanceProcAddr") : NULL;
#endif
}

/* With `smooth` it is drawn on every sample, and those are put together as the pass ends. */
static VkRenderPass pass_make(int bright, int colours, int deep, int smooth) {
    VkSampleCountFlagBits samples = smooth ? SAMPLES : VK_SAMPLE_COUNT_1_BIT;
    static const VkAttachmentLoadOp loads[] = {VK_ATTACHMENT_LOAD_OP_CLEAR, VK_ATTACHMENT_LOAD_OP_LOAD, VK_ATTACHMENT_LOAD_OP_DONT_CARE};
    VkAttachmentDescription both[] = {
        {0, colour_formats[bright], samples, loads[colours], smooth && deep == DEEP_ONCE ? VK_ATTACHMENT_STORE_OP_DONT_CARE : VK_ATTACHMENT_STORE_OP_STORE, VK_ATTACHMENT_LOAD_OP_DONT_CARE, VK_ATTACHMENT_STORE_OP_DONT_CARE,
         VK_IMAGE_LAYOUT_GENERAL, VK_IMAGE_LAYOUT_GENERAL},
        {0, DEPTH_FORMAT, samples, loads[deep == DEEP_ON], deep == DEEP_ONCE ? VK_ATTACHMENT_STORE_OP_DONT_CARE : VK_ATTACHMENT_STORE_OP_STORE, VK_ATTACHMENT_LOAD_OP_DONT_CARE, VK_ATTACHMENT_STORE_OP_DONT_CARE,
         VK_IMAGE_LAYOUT_DEPTH_STENCIL_ATTACHMENT_OPTIMAL, VK_IMAGE_LAYOUT_DEPTH_STENCIL_ATTACHMENT_OPTIMAL},
        {0, colour_formats[bright], VK_SAMPLE_COUNT_1_BIT, VK_ATTACHMENT_LOAD_OP_DONT_CARE, VK_ATTACHMENT_STORE_OP_STORE, VK_ATTACHMENT_LOAD_OP_DONT_CARE, VK_ATTACHMENT_STORE_OP_DONT_CARE,
         VK_IMAGE_LAYOUT_GENERAL, VK_IMAGE_LAYOUT_GENERAL}};
    VkAttachmentReference colour = {0, VK_IMAGE_LAYOUT_GENERAL}, settled = {2, VK_IMAGE_LAYOUT_GENERAL}, depth = {1, VK_IMAGE_LAYOUT_DEPTH_STENCIL_ATTACHMENT_OPTIMAL};
    VkSubpassDescription only = {0};
    only.pipelineBindPoint = VK_PIPELINE_BIND_POINT_GRAPHICS;
    only.colorAttachmentCount = 1;
    only.pColorAttachments = &colour;
    if (deep != FLAT) only.pDepthStencilAttachment = &depth;
    if (smooth) only.pResolveAttachments = &settled;
    VkRenderPassCreateInfo info = {VK_STRUCTURE_TYPE_RENDER_PASS_CREATE_INFO, NULL, 0, smooth ? 3 : deep == FLAT ? 1 : 2, both, 1, &only, 0, NULL};
    VkRenderPass pass;
    must(pvkCreateRenderPass(device, &info, NULL, &pass), "draw");
    return pass;
}

/* On how deep something is and nothing else. */
static VkRenderPass deep_pass_make(int goes_on) {
    VkAttachmentDescription one = {0, DEPTH_FORMAT, VK_SAMPLE_COUNT_1_BIT, goes_on ? VK_ATTACHMENT_LOAD_OP_LOAD : VK_ATTACHMENT_LOAD_OP_CLEAR, VK_ATTACHMENT_STORE_OP_STORE,
                                   VK_ATTACHMENT_LOAD_OP_DONT_CARE, VK_ATTACHMENT_STORE_OP_DONT_CARE, VK_IMAGE_LAYOUT_GENERAL, VK_IMAGE_LAYOUT_GENERAL};
    VkAttachmentReference depth = {0, VK_IMAGE_LAYOUT_GENERAL};
    VkSubpassDescription only = {0};
    only.pipelineBindPoint = VK_PIPELINE_BIND_POINT_GRAPHICS;
    only.pDepthStencilAttachment = &depth;
    VkRenderPassCreateInfo info = {VK_STRUCTURE_TYPE_RENDER_PASS_CREATE_INFO, NULL, 0, 1, &one, 1, &only, 0, NULL};
    VkRenderPass pass;
    must(pvkCreateRenderPass(device, &info, NULL, &pass), "draw");
    return pass;
}

/* The best card there is that can draw, count and reach the window. */
/* Whether the card has something that not all have, as shaders with lines in them that are only for a tool to read. */
static int card_has(const char *name) {
    static VkExtensionProperties has[512];
    uint32_t n = 512;
    pvkEnumerateDeviceExtensionProperties(physical, NULL, &n, has);
    for (uint32_t i = 0; i < n; i++)
        if (!strcmp(has[i].extensionName, name)) return 1;
    return 0;
}

static int card_choose(void) {
    VkPhysicalDevice all[16];
    uint32_t n = 16;
    int best = -1;
    pvkEnumeratePhysicalDevices(instance, &n, all);
    for (uint32_t i = 0; i < n; i++) {
        VkPhysicalDeviceProperties p;
        VkQueueFamilyProperties families[32];
        uint32_t m = 32;
        pvkGetPhysicalDeviceProperties(all[i], &p);
        if (p.apiVersion < VK_API_VERSION_1_1) continue;
        int worth = p.deviceType == VK_PHYSICAL_DEVICE_TYPE_DISCRETE_GPU ? 3 : p.deviceType == VK_PHYSICAL_DEVICE_TYPE_INTEGRATED_GPU ? 2 : 1;
        pvkGetPhysicalDeviceQueueFamilyProperties(all[i], &m, families);
        for (uint32_t k = 0; k < m && worth > best; k++) {
            VkBool32 shows = VK_TRUE;
            if (surface) pvkGetPhysicalDeviceSurfaceSupportKHR(all[i], k, surface, &shows);
            if (!shows || (families[k].queueFlags & 3) != 3) continue;
            best = worth;
            physical = all[i];
            family = k;
            card = p;
        }
    }
    return best >= 0;
}

/* Opens the card, for the window or for pictures alone. 0 and `gpu_says` when there
 * is none to use. */
i64 gpu_open(i64 with_window, i64 w, i64 h) {
    if (device) return 1;
    PFN_vkGetInstanceProcAddr find = driver();
    if (!find) return fail("this computer has no Vulkan; install the graphics card's own driver");
    find = upscale_driver(find);
    pvkCreateInstance = (PFN_vkCreateInstance)find(NULL, "vkCreateInstance");
    VkApplicationInfo app = {VK_STRUCTURE_TYPE_APPLICATION_INFO, NULL, "orion", 1, "orion", 1, helped ? VK_API_VERSION_1_3 : VK_API_VERSION_1_1};
#ifdef _WIN32
    const char *reach[] = {VK_KHR_SURFACE_EXTENSION_NAME, VK_KHR_WIN32_SURFACE_EXTENSION_NAME, "VK_KHR_get_surface_capabilities2", VK_EXT_DEBUG_UTILS_EXTENSION_NAME};
    /* To say who has the screen, the driver asks for this one too. */
    static VkExtensionProperties has[128];
    uint32_t there = 128;
    typedef VkResult(VKAPI_PTR * tells)(const char *, uint32_t *, VkExtensionProperties *);
    tells tell = (tells)find(NULL, "vkEnumerateInstanceExtensionProperties");
    if (tell && tell(NULL, &there, has) >= 0)
        for (uint32_t i = 0; i < there; i++) alone_can |= !strcmp(has[i].extensionName, reach[2]);
    if (!alone_can) reach[2] = reach[3];
#elif defined(__ANDROID__)
    const char *reach[] = {VK_KHR_SURFACE_EXTENSION_NAME, VK_KHR_ANDROID_SURFACE_EXTENSION_NAME, VK_EXT_DEBUG_UTILS_EXTENSION_NAME};
#else
    const char *reach[] = {VK_KHR_SURFACE_EXTENSION_NAME, VK_KHR_XLIB_SURFACE_EXTENSION_NAME, VK_EXT_DEBUG_UTILS_EXTENSION_NAME};
#endif
    const char *checks[] = {"VK_LAYER_KHRONOS_validation"};
    const char *check = getenv("ORION_GPU_CHECK");
    VkInstanceCreateInfo info = {VK_STRUCTURE_TYPE_INSTANCE_CREATE_INFO, NULL, 0, &app, check && *check == '1' ? 1 : 0, checks, with_window ? 3 + alone_can : 1, with_window ? reach : reach + 2 + alone_can};
    const char *names = getenv("ORION_GPU_NAMES");
    naming = orion_names_on() && pvkCreateInstance(&info, NULL, &instance) == VK_SUCCESS;
    info.enabledExtensionCount--;
    if (!naming && pvkCreateInstance(&info, NULL, &instance) != VK_SUCCESS) return fail("the graphics driver would not start%s", with_window ? " for a window" : "");
#define VK_FIND(name) \
    if (!(p##name = (PFN_##name)find(instance, #name))) return fail("the graphics driver is too old: it lacks %s", #name);
    VK_INSTANCE(VK_FIND)
    if (naming) {
        name_set = (PFN_vkSetDebugUtilsObjectNameEXT)find(instance, "vkSetDebugUtilsObjectNameEXT");
        label_begin = (PFN_vkCmdBeginDebugUtilsLabelEXT)find(instance, "vkCmdBeginDebugUtilsLabelEXT");
        label_end = (PFN_vkCmdEndDebugUtilsLabelEXT)find(instance, "vkCmdEndDebugUtilsLabelEXT");
        naming = name_set && label_begin && label_end;
        names_out = naming && names && *names == '1';
    }
    if (with_window) {
        has_window = 1;
        VK_SURFACE(VK_FIND)
#ifdef __ANDROID__
        surface_open = (PFN_vkCreateAndroidSurfaceKHR)find(instance, "vkCreateAndroidSurfaceKHR");
        if (!surface_open || surface_make() != VK_SUCCESS) return fail("the graphics driver cannot draw in this window");
#else
        if (surface_make() != VK_SUCCESS) return fail("the graphics driver cannot draw in this window");
#endif
    }
    if (!card_choose()) return fail("no graphics card here has Vulkan 1.1; a newer driver may help");
    pvkGetPhysicalDeviceMemoryProperties(physical, &memories);
    float first = 1;
    VkDeviceQueueCreateInfo line = {VK_STRUCTURE_TYPE_DEVICE_QUEUE_CREATE_INFO, NULL, 0, family, 1, &first};
    /* What is read outside a list is nothing, and what is written there goes nowhere. */
    VkPhysicalDeviceFeatures features = {0};
    features.robustBufferAccess = VK_TRUE;
    pvkGetPhysicalDeviceFeatures(physical, &able);
    /* Mesa's software card (26.2) mixes what is left over in the pixel beside into a slanted look at a picture inside
       an `if`, and then four pixels go black. Only tests are drawn on it. */
    if (card.deviceType == VK_PHYSICAL_DEVICE_TYPE_CPU) able.samplerAnisotropy = VK_FALSE;
    features.textureCompressionBC = able.textureCompressionBC;
    features.textureCompressionASTC_LDR = able.textureCompressionASTC_LDR;
    features.textureCompressionETC2 = able.textureCompressionETC2;
    features.samplerAnisotropy = able.samplerAnisotropy;
    features.pipelineStatisticsQuery = able.pipelineStatisticsQuery;
    features.fullDrawIndexUint32 = able.fullDrawIndexUint32;
    const char *swap[3] = {VK_KHR_SWAPCHAIN_EXTENSION_NAME};
    uint32_t wanted = with_window ? 1 : 0;
    if (naming && card_has(VK_KHR_SHADER_NON_SEMANTIC_INFO_EXTENSION_NAME)) swap[wanted++] = VK_KHR_SHADER_NON_SEMANTIC_INFO_EXTENSION_NAME;
    alone_can = alone_can && with_window && card_has("VK_EXT_full_screen_exclusive");
    if (alone_can) swap[wanted++] = "VK_EXT_full_screen_exclusive";
    VkDeviceCreateInfo want = {VK_STRUCTURE_TYPE_DEVICE_CREATE_INFO, NULL, 0, 1, &line, 0, NULL, wanted, swap, &features};
    upscale_device(find, &want, &features);
    if (pvkCreateDevice(physical, &want, NULL, &device) != VK_SUCCESS) return fail("%s would not start", card.deviceName);
#define VK_FIND_ON(name) \
    if (!(p##name = (PFN_##name)pvkGetDeviceProcAddr(device, #name))) return fail("the graphics driver is too old: it lacks %s", #name);
    VK_DEVICE(VK_FIND_ON)
    if (with_window) { VK_SWAP(VK_FIND_ON) }
    pvkGetDeviceQueue(device, family, 0, &queue);
    kept_open();
    call_it(VK_OBJECT_TYPE_QUEUE, (uint64_t)(uintptr_t)queue, "drawing and counting");
    for (int i = 0; i < MOMENTS; i++) {
        VkCommandPoolCreateInfo pool = {VK_STRUCTURE_TYPE_COMMAND_POOL_CREATE_INFO, NULL, VK_COMMAND_POOL_CREATE_RESET_COMMAND_BUFFER_BIT, family};
        must(pvkCreateCommandPool(device, &pool, NULL, &moments[i].pool), "start");
        VkFenceCreateInfo fence = {VK_STRUCTURE_TYPE_FENCE_CREATE_INFO, NULL, 0};
        must(pvkCreateFence(device, &fence, NULL, &moments[i].fence), "start");
        VkSemaphoreCreateInfo sign = {VK_STRUCTURE_TYPE_SEMAPHORE_CREATE_INFO, NULL, 0};
        must(pvkCreateSemaphore(device, &sign, NULL, &moments[i].ready), "start");
    }
    VkSamplerCreateInfo sampler = {VK_STRUCTURE_TYPE_SAMPLER_CREATE_INFO};
    sampler.magFilter = sampler.minFilter = VK_FILTER_LINEAR;
    sampler.addressModeU = sampler.addressModeV = sampler.addressModeW = VK_SAMPLER_ADDRESS_MODE_CLAMP_TO_EDGE;
    must(pvkCreateSampler(device, &sampler, NULL, &smooth), "start");
    sampler.compareEnable = VK_TRUE;
    sampler.compareOp = VK_COMPARE_OP_LESS_OR_EQUAL;
    must(pvkCreateSampler(device, &sampler, NULL, &past), "start");
    sampler.compareEnable = VK_FALSE;
    for (int i = 0; i < 2; i++) deep_pass[i] = deep_pass_make(i);
    sampler.addressModeU = sampler.addressModeV = sampler.addressModeW = VK_SAMPLER_ADDRESS_MODE_REPEAT;
    sampler.mipmapMode = VK_SAMPLER_MIPMAP_MODE_LINEAR;
    sampler.maxLod = VK_LOD_CLAMP_NONE;
    aslant_can = able.samplerAnisotropy;
    for (int i = 0; i < 5; i++) {
        float most = (float)(1 << i);
        sampler.anisotropyEnable = i && able.samplerAnisotropy;
        sampler.maxAnisotropy = card.limits.maxSamplerAnisotropy < most ? card.limits.maxSamplerAnisotropy : most;
        must(pvkCreateSampler(device, &sampler, NULL, &aslant[i]), "start");
    }
    for (int i = 0; i < 24; i++) {
        pass_for[i / 12][i / 4 % 3][i % 4] = pass_make(i / 12, i / 4 % 3, i % 4, 0);
        if (i % 4 != FLAT) smooth_pass_for[i / 12][i / 4 % 3][i % 4] = pass_make(i / 12, i / 4 % 3, i % 4, 1);
    }
    upscale_opened();
    screen_picture = thing_new(THING_PICTURE);
    picture_make(thing_at(screen_picture), (uint32_t)(w > 0 ? w : 1), (uint32_t)(h > 0 ? h : 1), 0);
    gpu_begin(w, h);
    return 1;
}

i64 gpu_close(void) {
    if (!device) return 0;
    makers_end();
    upscale_close();
    pvkDeviceWaitIdle(device);
    for (i64 i = 1; i < thing_count; i++) {
        thing_end(&things[i]);
        row_done(row_number(i)); /* what still stands for it is not to end one of the next card's */
    }
    for (int i = 0; i < MOMENTS; i++) {
        moment *m = &moments[i];
        for (int k = 0; k < m->dead_count; k++) thing_end(&m->dead[k]);
        for (int k = 0; k < m->ring_count; k++) {
            pvkDestroyBuffer(device, m->rings[k].buffer, NULL);
            pvkFreeMemory(device, m->rings[k].memory, NULL);
        }
        for (int k = 0; k < m->set_count; k++) pvkDestroyDescriptorPool(device, m->sets[k], NULL);
        if (m->clock) pvkDestroyQueryPool(device, m->clock, NULL);
        if (m->counter) pvkDestroyQueryPool(device, m->counter, NULL);
        pvkDestroyFence(device, m->fence, NULL);
        pvkDestroySemaphore(device, m->ready, NULL);
        pvkDestroyCommandPool(device, m->pool, NULL);
        if (m->stamp_clock) pvkDestroyQueryPool(device, m->stamp_clock, NULL);
        free(m->passes);
        free(m->parts);
        free(m->dead);
        free(m->rings);
        free(m->sets);
        memset(m, 0, sizeof *m);
    }
    for (int i = 1; i <= SIDES; i++) beside_ends(i);
    for (int i = 0; i < 16; i++)
        if (swap_done[i]) pvkDestroySemaphore(device, swap_done[i], NULL);
    if (swapchain) pvkDestroySwapchainKHR(device, swapchain, NULL);
    pvkDestroySampler(device, smooth, NULL);
    for (int i = 0; i < 5; i++) pvkDestroySampler(device, aslant[i], NULL);
    pvkDestroySampler(device, past, NULL);
    for (int i = 0; i < 2; i++) pvkDestroyRenderPass(device, deep_pass[i], NULL);
    for (int i = 0; i < 24; i++) {
        pvkDestroyRenderPass(device, pass_for[i / 12][i / 4 % 3][i % 4], NULL);
        if (i % 4 != FLAT) pvkDestroyRenderPass(device, smooth_pass_for[i / 12][i / 4 % 3][i % 4], NULL);
    }
    upscale_closed();
    if (made_before) pvkDestroyPipelineCache(device, made_before, NULL);
    made_before = VK_NULL_HANDLE;
    pvkDestroyDevice(device, NULL);
    if (surface) pvkDestroySurfaceKHR(instance, surface, NULL);
    pvkDestroyInstance(instance, NULL);
    free(lent);
    lent = NULL;
    lent_room = lent_next = lent_now = 0;
    used_count = 0;
    free(things);
    things = NULL;
    thing_count = thing_room = free_count = rows_used = 0;
    device = VK_NULL_HANDLE;
    return 0;
}
