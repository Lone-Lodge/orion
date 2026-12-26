/* lost_card.c - stands where the Vulkan driver is looked for, hands everything on to the real
 * one, and says once that the card was lost: when the sixth picture is sent to it. */
#include <dlfcn.h>
#include <stdlib.h>
#include <string.h>

typedef void (*any)(void);
static any (*instance_real)(void *, const char *);
static any (*device_real)(void *, const char *);
static int (*submit_real)(void *, unsigned, const void *, void *);

static int submit(void *queue, unsigned n, const void *work, void *fence) {
    static int sent;
    return ++sent >= 6 && !getenv("ORION_CARD_LOST") ? -4 : submit_real(queue, n, work, fence);
}

static any device_find(void *device, const char *name) {
    any it = device_real(device, name);
    if (!it || strcmp(name, "vkQueueSubmit")) return it;
    submit_real = (int (*)(void *, unsigned, const void *, void *))it;
    return (any)submit;
}

any vkGetInstanceProcAddr(void *instance, const char *name) {
    if (!instance_real) instance_real = (any (*)(void *, const char *))dlsym(dlopen(getenv("REAL_VULKAN"), RTLD_NOW), "vkGetInstanceProcAddr");
    any it = instance_real(instance, name);
    if (!it || strcmp(name, "vkGetDeviceProcAddr")) return it;
    device_real = (any (*)(void *, const char *))it;
    return (any)device_find;
}
