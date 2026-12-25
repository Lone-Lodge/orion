/* window_mac.m - the window on a Mac. */
#import <Cocoa/Cocoa.h>
#import <QuartzCore/CAMetalLayer.h>
#include "screen.h"

static NSWindow *window;
static CAMetalLayer *layer;
static int width, height, still_open;
static double scale = 1;
static const char *says = "";
#include "screen_events.h"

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
        int hidden = follow_takes_over(&old);
        if (hidden) [window setFrame:NSMakeRect(old.x, old.y, old.wide, old.high) display:NO];
        else {
            [window center];
            [window makeKeyAndOrderFront:nil];
        }
        [NSApp finishLaunching];
        if (!hidden) [NSApp activateIgnoringOtherApps:YES];
    }
    return 1;
}

/* A mouse that is kept is hidden and stays where it is, and says only how it was moved. */
static int kept_now;

i64 wnd_keep_mouse(i64 on) {
    if (kept_now == (on != 0)) return 0;
    kept_now = on != 0;
    CGAssociateMouseAndMouseCursorPosition(!kept_now);
    if (kept_now) [NSCursor hide];
    else [NSCursor unhide];
    return 0;
}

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
    return still_open;
}

i64 wnd_close(void) {
    still_open = 0;
    [window orderOut:nil];
    window = nil;
    return 0;
}
