/* lost_surface.c - stands where the Vulkan driver is looked for, hands everything on to the real
 * one, and after the sixth picture shown says that the window's surface is lost, until a new one is made. */
#include <dlfcn.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define LOST (-1000000000)
typedef void (*any)(void);
static any (*instance_real)(void *, const char *);
static any (*device_real)(void *, const char *);
static int (*open_real)(void *, const void *, const void *, void *);
static int (*able_real)(void *, void *, void *);
static int (*next_real)(void *, void *, unsigned long, void *, void *, unsigned *);
static int (*show_real)(void *, const void *);
static int is_lost, opened, shown;

static int open_one(void *instance, const void *where, const void *with, void *surface) {
    if (opened++) fprintf(stderr, "surface made anew\n");
    is_lost = 0;
    return open_real(instance, where, with, surface);
}
static int able(void *card, void *surface, void *can) { return is_lost ? LOST : able_real(card, surface, can); }
static int next(void *device, void *chain, unsigned long wait, void *ready, void *fence, unsigned *which) {
    return is_lost ? LOST : next_real(device, chain, wait, ready, fence, which);
}
static int show(void *queue, const void *what) {
    int r = show_real(queue, what);
    if (++shown == 6) is_lost = 1;
    return is_lost ? LOST : r;
}

#define STANDS(real, ours, called) if (it && !strcmp(name, called)) { *(any *)&real = it; return (any)ours; }

static any device_find(void *device, const char *name) {
    any it = device_real(device, name);
    STANDS(next_real, next, "vkAcquireNextImageKHR")
    STANDS(show_real, show, "vkQueuePresentKHR")
    return it;
}

any vkGetInstanceProcAddr(void *instance, const char *name) {
    if (!instance_real) instance_real = (any (*)(void *, const char *))dlsym(dlopen(getenv("REAL_VULKAN"), RTLD_NOW), "vkGetInstanceProcAddr");
    any it = instance_real(instance, name);
    STANDS(open_real, open_one, "vkCreateXlibSurfaceKHR")
    STANDS(able_real, able, "vkGetPhysicalDeviceSurfaceCapabilitiesKHR")
    STANDS(device_real, device_find, "vkGetDeviceProcAddr")
    return it;
}
