/* slow_card.c - stands where the Vulkan driver is looked for, hands everything on to the real
 * one, and takes a third of a second for every shader, as a driver does that has not seen it before.
 * It says so each time, so that they can be counted. */
#include <dlfcn.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

typedef void (*any)(void);
typedef int (*maker)(void *, void *, unsigned, const void *, const void *, void *);
static any (*instance_real)(void *, const char *);
static any (*device_real)(void *, const char *);
static maker look_real, work_real;

static void slow(void) {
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
    return it;
}

any vkGetInstanceProcAddr(void *instance, const char *name) {
    if (!instance_real) instance_real = (any (*)(void *, const char *))dlsym(dlopen(getenv("REAL_VULKAN"), RTLD_NOW), "vkGetInstanceProcAddr");
    any it = instance_real(instance, name);
    if (!it || strcmp(name, "vkGetDeviceProcAddr")) return it;
    device_real = (any (*)(void *, const char *))it;
    return (any)device_find;
}
