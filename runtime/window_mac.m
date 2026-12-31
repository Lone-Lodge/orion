/* window_mac.m - the window on a Mac. */
#import <Cocoa/Cocoa.h>
#import <CoreHaptics/CoreHaptics.h>
#import <GameController/GameController.h>
#import <QuartzCore/CAMetalLayer.h>
#include <time.h>
#include "screen.h"

static NSWindow *window;
static CAMetalLayer *layer;
static int width, height, still_open;
static double scale = 1;
static const char *says = "";
#define HAS_DEEDS
#include "screen_events.h"
#include "pads.h"

static int wnd_seen(void) {
    if (window.isKeyWindow && NSApp.isActive) return SEEN_FRONT;
    return window.occlusionState & NSWindowOcclusionStateVisible ? SEEN_BESIDE : SEEN_NOT;
}
static double wnd_hertz(void) {
    if (@available(macOS 12.0, *)) return (double)window.screen.maximumFramesPerSecond;
    return 0;
}

const char *wnd_says(void) { return orion_text_from_c(says); }
void *wnd_handle(int which) { return which ? (__bridge void *)window : (__bridge void *)layer; }
i64 wnd_width(void) { return width; }
i64 wnd_height(void) { return height; }
double wnd_scale(void) { return scale; }

/* A Mac's own numbers for its keys. */
static int key_of(unsigned short code) {
    static const unsigned char keys[128] = {
        LETTER('a'), LETTER('s'), LETTER('d'), LETTER('f'), LETTER('h'), LETTER('g'), LETTER('z'), LETTER('x'), LETTER('c'), LETTER('v'),
        KEY_LESS, LETTER('b'), LETTER('q'), LETTER('w'), LETTER('e'), LETTER('r'), LETTER('y'), LETTER('t'), KEY_0 + 1, KEY_0 + 2,
        KEY_0 + 3, KEY_0 + 4, KEY_0 + 6, KEY_0 + 5, KEY_EQUALS, KEY_0 + 9, KEY_0 + 7, KEY_MINUS, KEY_0 + 8, KEY_0,
        KEY_BRACKET_RIGHT, LETTER('o'), LETTER('u'), KEY_BRACKET_LEFT, LETTER('i'), LETTER('p'), KEY_ENTER, LETTER('l'), LETTER('j'), KEY_QUOTE,
        LETTER('k'), KEY_SEMICOLON, KEY_BACKSLASH, KEY_COMMA, KEY_SLASH, LETTER('n'), LETTER('m'), KEY_PERIOD, KEY_TAB, KEY_SPACE,
        KEY_BACKQUOTE, KEY_BACKSPACE, 0, KEY_ESCAPE, KEY_SUPER, KEY_SUPER, KEY_SHIFT, KEY_CAPS_LOCK, KEY_ALT, KEY_CONTROL,
        KEY_RIGHT_SHIFT, KEY_RIGHT_ALT, KEY_RIGHT_CONTROL, 0, 0, KEY_PAD_PERIOD, 0, KEY_PAD_TIMES, 0, KEY_PAD_PLUS,
        0, 0, 0, 0, 0, KEY_PAD_DIVIDE, KEY_PAD_ENTER, 0, KEY_PAD_MINUS, 0,
        0, 0, KEY_PAD_0, KEY_PAD_0 + 1, KEY_PAD_0 + 2, KEY_PAD_0 + 3, KEY_PAD_0 + 4, KEY_PAD_0 + 5, KEY_PAD_0 + 6, KEY_PAD_0 + 7,
        0, KEY_PAD_0 + 8, KEY_PAD_0 + 9, 0, 0, 0, KEY_F1 + 4, KEY_F1 + 5, KEY_F1 + 6, KEY_F1 + 2,
        KEY_F1 + 7, KEY_F1 + 8, 0, KEY_F1 + 10, 0, 0, 0, 0, 0, KEY_F1 + 9,
        0, KEY_F1 + 11, 0, 0, KEY_INSERT, KEY_HOME, KEY_PAGE_UP, KEY_DELETE, KEY_F1 + 3, KEY_END,
        KEY_F1 + 1, KEY_PAGE_DOWN, KEY_F1, KEY_LEFT, KEY_RIGHT, KEY_DOWN, KEY_UP, 0,
    };
    return code < 128 ? keys[code] : 0;
}

static void read_size(void) {
    NSView *view = window.contentView;
    scale = window.backingScaleFactor;
    int w = (int)(view.bounds.size.width * scale), h = (int)(view.bounds.size.height * scale);
    layer.contentsScale = scale;
    if (w == width && h == height) return;
    width = w;
    height = h;
    layer.drawableSize = CGSizeMake(w, h);
    event_add(EV_RESIZE, 0, w, h);
}

@interface OrionWindowEars : NSObject <NSWindowDelegate>
@end
@implementation OrionWindowEars
- (BOOL)windowShouldClose:(NSWindow *)w {
    (void)w;
    event_add(EV_CLOSE, 0, 0, 0);
    still_open = 0;
    return NO;
}
- (void)windowDidResize:(NSNotification *)n { (void)n; read_size(); }
- (void)windowDidChangeBackingProperties:(NSNotification *)n { (void)n; read_size(); }
- (void)windowDidBecomeKey:(NSNotification *)n { (void)n; event_add(EV_FOCUS, 0, 0, 0); }
- (void)windowDidResignKey:(NSNotification *)n { (void)n; event_add(EV_BLUR, 0, 0, 0); }
@end
static OrionWindowEars *ears;

i64 wnd_title(const char *title) {
    window.title = [NSString stringWithUTF8String:title] ?: @"";
    return 0;
}

i64 wnd_open(const char *title, i64 wide, i64 high) {
    @autoreleasepool {
        [NSApplication sharedApplication];
        [NSApp setActivationPolicy:NSApplicationActivationPolicyRegular];
        window = [[NSWindow alloc] initWithContentRect:NSMakeRect(0, 0, (double)wide, (double)high)
                                             styleMask:NSWindowStyleMaskTitled | NSWindowStyleMaskClosable | NSWindowStyleMaskMiniaturizable | NSWindowStyleMaskResizable
                                               backing:NSBackingStoreBuffered
                                                 defer:NO];
        if (!window) return says = "macOS would not open a window", 0;
        window.releasedWhenClosed = NO;
        ears = [OrionWindowEars new];
        window.delegate = ears;
        layer = [CAMetalLayer layer];
        window.contentView.layer = layer;
        window.contentView.wantsLayer = YES;
        wnd_title(title);
        still_open = 1;
        read_size();
        window_place old;
        int hidden = follow_is_next();
        if (follow_takes_over(&old)) window_put(&old);
        else [window center];
        if (!hidden) [window makeKeyAndOrderFront:nil];
        [NSApp finishLaunching];
        if (!hidden) {
            [NSApp activateIgnoringOtherApps:YES];
            follow_place(1);
        }
    }
    return 1;
}

/* A mouse that is kept is hidden and stays where it is, and says only how it was moved. */
static int keeps, kept_now;

i64 wnd_keep_mouse(i64 on) {
    keeps = on != 0;
    return 0;
}

i64 wnd_mouse_is_kept(void) { return kept_now; }

/* While another window is in front the mouse is free. */
static void look_with_mouse(int front) {
    int keep = keeps && front;
    if (keep == kept_now) return;
    kept_now = keep;
    CGAssociateMouseAndMouseCursorPosition(!keep);
    if (keep) [NSCursor hide];
    else [NSCursor unhide];
}

/* Not told here yet: a menu shows no choice for them. */
i64 wnd_screens(void) { return 0; }
i64 wnd_screen_width(i64 i) { (void)i; return 0; }
i64 wnd_screen_height(i64 i) { (void)i; return 0; }
i64 wnd_screen(void) { return 0; }
i64 wnd_to_screen(i64 i) { (void)i; return 0; }
i64 wnd_size(i64 wide, i64 high) { (void)wide, (void)high; return 0; }

i64 wnd_ways(void) { return 2; }
i64 wnd_fill(i64 on) {
    if (window && ((window.styleMask & NSWindowStyleMaskFullScreen) != 0) != (on != 0)) [window toggleFullScreen:nil];
    return 0;
}

static void window_where(window_place *p) {
    NSRect r = window.frame;
    p->x = (int)r.origin.x;
    p->y = (int)r.origin.y;
    p->wide = (int)r.size.width;
    p->high = (int)r.size.height;
    p->typed_in = window.isKeyWindow;
}

static void window_put(const window_place *p) {
    [window setFrame:NSMakeRect(p->x, p->y, p->wide, p->high) display:NO];
}

static void window_appear(const window_place *p) {
    if (p->typed_in) {
        [window makeKeyAndOrderFront:nil];
        [NSApp activateIgnoringOtherApps:YES];
    } else [window orderFrontRegardless];
}

i64 wnd_copy(const char *text) {
    @autoreleasepool {
        [NSPasteboard.generalPasteboard clearContents];
        return [NSPasteboard.generalPasteboard setString:[NSString stringWithUTF8String:text] ?: @"" forType:NSPasteboardTypeString];
    }
}

static void read_event(NSEvent *e) {
    NSPoint p = e.locationInWindow;
    int x = (int)(p.x * scale), y = height - (int)(p.y * scale);
    /* The title bar and the edges are the system's. */
    int inside = e.window == window && x >= 0 && y >= 0 && x < width && y < height;
    switch (e.type) {
    case NSEventTypeKeyDown:
        if (!e.ARepeat) event_add(EV_KEY_DOWN, key_of(e.keyCode), x, y);
        if (e.modifierFlags & NSEventModifierFlagCommand) {
            NSString *letter = e.charactersIgnoringModifiers.lowercaseString;
            NSString *there = [letter isEqualToString:@"v"] ? [NSPasteboard.generalPasteboard stringForType:NSPasteboardTypeString] : nil;
            if (there) event_paste(there.UTF8String, strlen(there.UTF8String));
            if (letter.length == 1) event_command([letter characterAtIndex:0] - 'a' + 1u);
            break;
        }
        for (NSUInteger i = 0; i < e.characters.length; i++) {
            unsigned c = [e.characters characterAtIndex:i];
            if (c >= 0xD800 && c < 0xDC00 && i + 1 < e.characters.length) c = 0x10000 + ((c - 0xD800) << 10) + ([e.characters characterAtIndex:++i] - 0xDC00);
            /* From F700 on a Mac keeps its arrows and the like. */
            if (c >= 32 && c != 127 && !(c >= 0xF700 && c < 0xF900)) event_text(c);
        }
        break;
    case NSEventTypeKeyUp: event_add(EV_KEY_UP, key_of(e.keyCode), x, y); break;
    case NSEventTypeFlagsChanged: {
        static unsigned char down[128];
        if (e.keyCode < 128) event_add((down[e.keyCode] ^= 1) ? EV_KEY_DOWN : EV_KEY_UP, key_of(e.keyCode), x, y);
        break;
    }
    case NSEventTypeMouseMoved: case NSEventTypeLeftMouseDragged: case NSEventTypeRightMouseDragged: case NSEventTypeOtherMouseDragged:
        if (kept_now) event_add(EV_LOOK, 0, (int)(e.deltaX * scale), (int)(e.deltaY * scale));
        else event_add(EV_MOUSE_MOVE, 0, x, y);
        break;
    case NSEventTypeLeftMouseDown: case NSEventTypeRightMouseDown: case NSEventTypeOtherMouseDown:
        if (inside) event_add(EV_MOUSE_DOWN, (int)e.buttonNumber + 1, x, y);
        break;
    case NSEventTypeLeftMouseUp: case NSEventTypeRightMouseUp: case NSEventTypeOtherMouseUp:
        event_add(EV_MOUSE_UP, (int)e.buttonNumber + 1, x, y);
        break;
    case NSEventTypeScrollWheel: {
        double step = e.hasPreciseScrollingDeltas ? 3 : 120;
        event_add(EV_WHEEL, 0, (int)(-e.scrollingDeltaX * step), (int)(e.scrollingDeltaY * step));
        break;
    }
    default: break;
    }
}

/* ---- Pads ----
 * macOS knows them all, what they can and their light and triggers too. All on one thread, once
 * for each picture. */
typedef struct {
    GCController *is;
    CHHapticEngine *engine[2];
    id<CHHapticPatternPlayer> shakes[2];
    unsigned char force[2];
    double heard;
} pad_device;
static pad_device pad_devices[PADS];
static void pads_lock(void) {}
static void pads_unlock(void) {}
static void pads_wake(void) {}
static void phone_shakes(double strength, int ms) { (void)strength, (void)ms; }
static double pads_ms(void) { return (double)clock_gettime_nsec_np(CLOCK_UPTIME_RAW) / 1e6; }

static int kind_of_pad(GCController *c) {
    if ([c.extendedGamepad isKindOfClass:GCDualShockGamepad.class]) return PAD_DUALSHOCK;
    if ([c.extendedGamepad isKindOfClass:GCXboxGamepad.class]) return PAD_XBOX;
    if (@available(macOS 11.3, *)) if ([c.extendedGamepad isKindOfClass:GCDualSenseGamepad.class]) return PAD_DUALSENSE;
    return PAD_OTHER;
}

static pad_now read_pad(GCController *c, int kind) {
    GCExtendedGamepad *g = c.extendedGamepad;
    pad_now is = {.kind = kind, .battery = -1};
    is.stick[0] = g.leftThumbstick.xAxis.value, is.stick[1] = g.leftThumbstick.yAxis.value;
    is.stick[2] = g.rightThumbstick.xAxis.value, is.stick[3] = g.rightThumbstick.yAxis.value;
    is.pull[0] = g.leftTrigger.value, is.pull[1] = g.rightTrigger.value;
    const int down[] = {g.buttonA.pressed, g.buttonB.pressed, g.buttonX.pressed, g.buttonY.pressed, g.leftShoulder.pressed, g.rightShoulder.pressed,
                        g.leftTrigger.value > 0.3, g.rightTrigger.value > 0.3, g.buttonOptions.pressed, g.buttonMenu.pressed,
                        g.leftThumbstickButton.pressed, g.rightThumbstickButton.pressed,
                        g.dpad.up.pressed, g.dpad.down.pressed, g.dpad.left.pressed, g.dpad.right.pressed};
    for (int i = 0; i < 16; i++) if (down[i]) is.down |= 1u << i;
    if (c.haptics) is.can |= CAN_SHAKE;
    if (c.light) is.can |= CAN_LIGHT;
    GCControllerDirectionPad *finger[2] = {nil, nil};
    if (kind == PAD_DUALSHOCK) {
        GCDualShockGamepad *d = (GCDualShockGamepad *)g;
        finger[0] = d.touchpadPrimary, finger[1] = d.touchpadSecondary;
        if (d.touchpadButton.pressed) is.down |= 1u << B_TOUCH_PAD;
    }
    if (@available(macOS 11.3, *)) if (kind == PAD_DUALSENSE) {
        GCDualSenseGamepad *d = (GCDualSenseGamepad *)g;
        finger[0] = d.touchpadPrimary, finger[1] = d.touchpadSecondary;
        if (d.touchpadButton.pressed) is.down |= 1u << B_TOUCH_PAD;
        is.can |= CAN_PUSH;
    }
    /* It says no more of a finger than where it is, and the middle when there is none. */
    for (int i = 0; i < 2; i++) if (finger[i]) {
        double x = finger[i].xAxis.value, y = finger[i].yAxis.value;
        is.can |= CAN_TOUCH;
        is.finger[i] = x != 0 || y != 0;
        is.at[i][0] = (x + 1) / 2, is.at[i][1] = (1 - y) / 2;
    }
    GCMotion *m = c.motion;
    if (m) {
        if (m.sensorsRequireManualActivation && !m.sensorsActive) m.sensorsActive = YES;
        is.can |= CAN_TURN;
        is.turn[0] = m.rotationRate.x, is.turn[1] = m.rotationRate.y, is.turn[2] = m.rotationRate.z;
        is.rest[0] = -m.acceleration.x, is.rest[1] = -m.acceleration.y, is.rest[2] = -m.acceleration.z;
    }
    if (c.battery) is.battery = (int)(c.battery.batteryLevel * 100);
    sticks_down(&is);
    return is;
}

/* One motor, 0 the deep and 1 the fine, shakes with that force until it is told otherwise. */
static void shake_motor(pad_device *d, int motor, unsigned char force) {
    if (d->force[motor] == force) return;
    d->force[motor] = force;
    [d->shakes[motor] stopAtTime:0 error:nil];
    d->shakes[motor] = nil;
    if (!force || !d->is.haptics) return;
    if (!d->engine[motor]) {
        d->engine[motor] = [d->is.haptics createEngineWithLocality:motor ? GCHapticsLocalityRightHandle : GCHapticsLocalityLeftHandle];
        if (![d->engine[motor] startAndReturnError:nil]) d->engine[motor] = nil;
    }
    NSArray *how = @[[[CHHapticEventParameter alloc] initWithParameterID:CHHapticEventParameterIDHapticIntensity value:force / 255.0f],
                     [[CHHapticEventParameter alloc] initWithParameterID:CHHapticEventParameterIDHapticSharpness value:motor ? 0.8f : 0.2f]];
    CHHapticEvent *event = [[CHHapticEvent alloc] initWithEventType:CHHapticEventTypeHapticContinuous parameters:how relativeTime:0 duration:30];
    CHHapticPattern *pattern = [[CHHapticPattern alloc] initWithEvents:@[event] parameters:@[] error:nil];
    if (pattern && d->engine[motor]) d->shakes[motor] = [d->engine[motor] createPlayerWithPattern:pattern error:nil];
    [d->shakes[motor] startAtTime:0 error:nil];
}

static void push_trigger(GCController *c, int side, const unsigned char push[11]) {
    if (@available(macOS 11.3, *)) {
        if (![c.extendedGamepad isKindOfClass:GCDualSenseGamepad.class]) return;
        GCDualSenseGamepad *g = (GCDualSenseGamepad *)c.extendedGamepad;
        GCDualSenseAdaptiveTrigger *t = side ? g.rightTrigger : g.leftTrigger;
        int from = 0, to = 9, where = push[1] | push[2] << 8;
        while (from < 9 && !(where >> from & 1)) from++;
        while (to > from && !(where >> to & 1)) to--;
        float strength = ((push[0] == 0x25 ? push[3] : push[3 + from * 3 / 8] >> from * 3 % 8 | push[4 + from * 3 / 8] << (8 - from * 3 % 8)) & 7) / 8.0f + 0.125f;
        if (push[0] == 0x21) [t setModeFeedbackWithStartPosition:from / 9.0f resistiveStrength:strength];
        else if (push[0] == 0x25) [t setModeWeaponWithStartPosition:from / 9.0f endPosition:to / 9.0f resistiveStrength:strength];
        else if (push[0] == 0x26) [t setModeVibrationWithStartPosition:from / 9.0f amplitude:strength frequency:push[9] / 255.0f];
        else [t setModeOff];
    }
}

static void pads_send(void) {
    for (int i = 0; i < PADS; i++) {
        pad_device *d = &pad_devices[i];
        pad_do what, before = pads[i].done;
        double until;
        if (!d->is || !pad_has_news(&pads[i], pads_ms(), &what, &until)) continue;
        shake_motor(d, 0, what.deep);
        shake_motor(d, 1, what.fine);
        if (what.asked & ASKED_LIGHT && d->is.light) d->is.light.color = [[GCColor alloc] initWithRed:what.light[0] / 255.0f green:what.light[1] / 255.0f blue:what.light[2] / 255.0f];
        if (what.asked & ASKED_PLAYER) d->is.playerIndex = what.player < 1 || what.player > 4 ? GCControllerPlayerIndexUnset : (GCControllerPlayerIndex)(what.player - 1);
        for (int side = 0; side < 2; side++)
            if (what.asked & (side ? ASKED_PUSH_RIGHT : ASKED_PUSH_LEFT) && memcmp(what.push[side], before.push[side], 11)) push_trigger(d->is, side, what.push[side]);
    }
}

static void pads_read(void) {
    NSArray<GCController *> *all = GCController.controllers;
    for (int i = 0; i < PADS; i++)
        if (pad_devices[i].is && ![all containsObject:pad_devices[i].is]) {
            pad_devices[i] = (pad_device){0};
            pad_gone(i);
        }
    for (GCController *c in all) {
        int i = 0;
        if (!c.extendedGamepad) continue;
        while (i < PADS && pad_devices[i].is != c) i++;
        if (i == PADS && (i = pad_free()) < 0) continue;
        double now = pads_ms();
        pad_devices[i].is = c;
        pad_now is = read_pad(c, kind_of_pad(c));
        pad_said(i, &is, now - pad_devices[i].heard);
        pad_devices[i].heard = now;
    }
}

i64 wnd_pump(void) {
    if (!window) return 0;
    @autoreleasepool {
        window.acceptsMouseMovedEvents = YES;
        for (;;) {
            NSEvent *e = [NSApp nextEventMatchingMask:NSEventMaskAny untilDate:nil inMode:NSDefaultRunLoopMode dequeue:YES];
            if (!e) break;
            read_event(e);
            /* A key that nobody takes makes a Mac beep, so those stay here. */
            if ((e.type != NSEventTypeKeyDown && e.type != NSEventTypeKeyUp) || (e.modifierFlags & NSEventModifierFlagCommand)) [NSApp sendEvent:e];
        }
    }
    @autoreleasepool {
        pads_read();
        pads_tell(window.isKeyWindow);
        look_with_mouse(window.isKeyWindow);
        pads_send();
    }
    return goes_on();
}

i64 wnd_is_maximised(void) { return window && window.isZoomed; }

i64 wnd_does(i64 what) {
    if (!window) return 0;
    if (what == DOES_MINIMISE) [window miniaturize:nil];
    if (what == DOES_MAXIMISE) [window zoom:nil];
    if (what == DOES_CLOSE) [ears windowShouldClose:window];
    return 0;
}

i64 wnd_close(void) {
    still_open = 0;
    one_more = 0;
    pads_in_front = 0;
    pads_send();
    [window orderOut:nil];
    window = nil;
    return 0;
}
