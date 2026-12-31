/* slow_card.c - stands where the Vulkan driver is looked for, hands everything on to the real
 * one, and takes a third of a second for every shader, as a driver does that has not seen it before.
 * It says so each time, so that they can be counted. What it has made it gives away to be kept, as a real card's does and one in
 * software does not, and one that is given that takes no time. */
#include <dlfcn.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

typedef void (*any)(void);
typedef int (*maker)(void *, void *, unsigned, const void *, const void *, void *);
static any (*instance_real)(void *, const char *);
static any (*device_real)(void *, const char *);
static maker look_real, work_real;

static int (*kept_real)(void *, const size_t *, const void *, void *), (*tells_real)(void *, void *, size_t *, void *);
static size_t made_so_far;
static int has_seen;
enum { HEAD = 32 };

/* The fourth and fifth of what is asked are how much was kept, and where that is. */
static int kept_make(void *device, const size_t *asked, const void *room, void *made) {
    size_t less[5];
    memcpy(less, asked, sizeof less);
    if (less[3] > HEAD) has_seen = 1, made_so_far = less[3] - HEAD, less[3] = HEAD;
    return kept_real(device, less, room, made);
}
static int kept_tells(void *device, void *kept, size_t *size, void *bytes) {
    size_t room = *size;
    *size = HEAD;
    int said = tells_real(device, kept, size, bytes);
    *size = HEAD + made_so_far;
    if (bytes) memset((char *)bytes + HEAD, 7, room - HEAD);
    return said;
}

static void slow(void) {
    if (has_seen) return;
    __atomic_add_fetch(&made_so_far, 1, __ATOMIC_RELAXED);
    static const char says[] = "a shader\n";
    if (write(2, says, sizeof says - 1) < 0) return;
    usleep(300000);
}

static int look(void *device, void *kept, unsigned n, const void *asked, const void *room, void *made) {
    slow();
    return look_real(device, kept, n, asked, room, made);
}
static int work(void *device, void *kept, unsigned n, const void *asked, const void *room, void *made) {
    slow();
    return work_real(device, kept, n, asked, room, made);
}

static any device_find(void *device, const char *name) {
    any it = device_real(device, name);
    if (it && !strcmp(name, "vkCreateGraphicsPipelines")) return look_real = (maker)it, (any)look;
    if (it && !strcmp(name, "vkCreateComputePipelines")) return work_real = (maker)it, (any)work;
    if (it && !strcmp(name, "vkCreatePipelineCache")) return kept_real = (int (*)(void *, const size_t *, const void *, void *))it, (any)kept_make;
    if (it && !strcmp(name, "vkGetPipelineCacheData")) return tells_real = (int (*)(void *, void *, size_t *, void *))it, (any)kept_tells;
    return it;
}

any vkGetInstanceProcAddr(void *instance, const char *name) {
    if (!instance_real) instance_real = (any (*)(void *, const char *))dlsym(dlopen(getenv("REAL_VULKAN"), RTLD_NOW), "vkGetInstanceProcAddr");
    any it = instance_real(instance, name);
    if (!it || strcmp(name, "vkGetDeviceProcAddr")) return it;
    device_real = (any (*)(void *, const char *))it;
    return (any)device_find;
}
