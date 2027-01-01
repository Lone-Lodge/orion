/* gpu_metal.m - the graphics card on a Mac. The functions are those of gpu_vulkan.c;
 * what they do is told in orbs/gpu.
 *
 * Everything is drawn in a picture of the program's own, and that is put in the window
 * when it is shown. What is asked for is written down in one command buffer and sent when
 * the picture is done, or when something has to be read back.
 */
#import <Metal/Metal.h>
#import <QuartzCore/CAMetalLayer.h>
#include "screen.h"

enum { THING_NONE, THING_BUFFER, THING_PICTURE, THING_LOOK, THING_WORK };
#define COLOUR MTLPixelFormatRGBA8Unorm
#define LIGHT MTLPixelFormatRGBA16Float
#define DEPTH MTLPixelFormatDepth32Float
#define SLOTS 30

@interface OrionThing : NSObject
@property int kind;
@property NSUInteger bytes, from; /* from: of a part, where in the buffer of another it begins */
@property(strong) id<MTLBuffer> buffer;
@property(strong) id<MTLTexture> picture, depth, many; /* `many`: every sample of a picture with smooth edges */
/* A look, and the same on a picture of light, made out of `how_made` when it is needed. */
@property BOOL smooth, has_holes;
@property(strong) id<MTLRenderPipelineState> look, bright_look, smooth_look, smooth_bright_look, deep_look;
@property(strong) MTLRenderPipelineDescriptor *how_made;
@property(strong) id<MTLDepthStencilState> order;
@property(strong) id<MTLComputePipelineState> work;
@end
@implementation OrionThing
@end

/* What a slot is given: a list from this place in its buffer, or a picture. */
@interface OrionGift : NSObject
@property(strong) id<MTLBuffer> buffer;
@property(strong) id<MTLTexture> picture;
@property NSUInteger from, bytes;
@property uint32_t count;
@end
@implementation OrionGift
@end

static id<MTLDevice> device;
static id<MTLCommandQueue> queue;
static id<MTLCommandBuffer> commands;
static id<MTLRenderCommandEncoder> pass;
static id<MTLRenderPipelineState> shown;
static CAMetalLayer *layer;
static NSMutableArray<OrionThing *> *things;
static NSMutableArray<NSNumber *> *free_rows; /* rows of `things` with nothing in them */
static NSMutableArray<OrionGift *> *lent;
static OrionGift *gifts[SLOTS];
static OrionThing *screen, *target, *pass_target;
static i64 target_id;
static int part[4];               /* where on it: x, y down from the top, width and height; no width is all */
static MTLClearColor clear_colour;
static int clear_wanted;
static char says[1024];

const char *gpu_says(void) { return orion_text_from_c(says); }
const char *gpu_name(void) { return orion_text_from_c(device ? device.name.UTF8String : ""); }
i64 gpu_language(void) { return 2; }
/* Only a page has a meter of its own to show or hide. */
i64 gpu_meter(i64 wanted) { (void)wanted; return 0; }
i64 gpu_took(void) { return 0; }
const char *gpu_told(i64 closely) { (void)closely; return orion_text_from_c(""); }

static i64 fail(NSString *why) {
    snprintf(says, sizeof says, "%s", why.UTF8String);
    return 0;
}

/* Two pictures may be on their way at once. Each has its own room for what is lent. */
#define MOMENTS 2
static dispatch_semaphore_t moments_free;
static id<MTLBuffer> rings[MOMENTS];
static NSUInteger ring_used;
static int moment_now;

static id<MTLCommandBuffer> written(void) {
    if (!commands) {
        commands = [queue commandBuffer];
        if (getenv("ORION_GPU_CHECK"))
            [commands addCompletedHandler:^(id<MTLCommandBuffer> done) {
              if (done.error) fprintf(stderr, "orion: the graphics card said no: %s\n", done.error.localizedDescription.UTF8String);
            }];
    }
    return commands;
}

static void pass_end(void) {
    [pass endEncoding];
    pass = nil;
    pass_target = nil;
}

static void send(int wait) {
    pass_end();
    id<MTLCommandBuffer> sent = written();
    commands = nil;
    [sent commit];
    if (wait) [sent waitUntilCompleted];
}

/* ---- Lists ---- */

/* An empty list still has to be something: 256 bytes of nothing. */
static NSUInteger list_bytes(const void *list) { return (NSUInteger)(list_length(list) * list_item_bytes(list)); }

static OrionGift *lend(NSUInteger bytes) {
    if (!rings[moment_now] || ring_used + bytes > rings[moment_now].length) {
        /* The commands hold on to the old one for as long as they need it. */
        NSUInteger room = MAX((NSUInteger)1 << 20, MAX(bytes * 2, rings[moment_now].length * 2));
        rings[moment_now] = [device newBufferWithLength:room options:MTLResourceStorageModeShared];
        ring_used = 0;
    }
    OrionGift *g = [OrionGift new];
    g.buffer = rings[moment_now];
    g.from = ring_used;
    g.bytes = bytes;
    ring_used = (ring_used + bytes + 255) / 256 * 256;
    return g;
}

static OrionGift *lend_list(const void *list) {
    NSUInteger there = list_bytes(list);
    OrionGift *g = lend(there ? there : 256);
    char *to = (char *)g.buffer.contents + g.from;
    if (there) memcpy(to, list_items(list), there);
    else memset(to, 0, 256);
    return g;
}

i64 gpu_lend(const void *list) {
    @autoreleasepool {
        [lent addObject:lend_list(list)];
        return -(i64)lent.count;
    }
}

i64 gpu_forget(i64 id), gpu_there(i64 id);
static i64 keep(OrionThing *t) {
    for (i64 id; (id = orion_ended(target_id));) gpu_forget(id);
    if (free_rows.count) {
        i64 row = free_rows.lastObject.longLongValue;
        [free_rows removeLastObject];
        things[(NSUInteger)row] = t;
        return row_begin(row);
    }
    [things addObject:t];
    return row_begin((i64)things.count - 1);
}
static OrionThing *thing_at(i64 id) { return things[(NSUInteger)ROW(id)]; }

static void buffer_fill(OrionThing *t, const void *list) {
    OrionGift *g = lend_list(list);
    pass_end();
    id<MTLBlitCommandEncoder> copy = [written() blitCommandEncoder];
    [copy copyFromBuffer:g.buffer sourceOffset:g.from toBuffer:t.buffer destinationOffset:0 size:(g.bytes + 3) / 4 * 4];
    [copy endEncoding];
    t.bytes = g.bytes;
}

i64 gpu_buffer(const void *list) {
    @autoreleasepool {
        OrionThing *t = [OrionThing new];
        t.kind = THING_BUFFER;
        t.buffer = [device newBufferWithLength:MAX(list_bytes(list) + 4, 256) options:MTLResourceStorageModeShared];
        buffer_fill(t, list);
        return keep(t);
    }
}

i64 gpu_room(i64 bytes) {
    @autoreleasepool {
        OrionThing *t = [OrionThing new];
        t.kind = THING_BUFFER;
        t.bytes = MAX((NSUInteger)bytes, 256);
        t.buffer = [device newBufferWithLength:t.bytes options:MTLResourceStorageModeShared];
        return keep(t);
    }
}

i64 gpu_share(i64 whole, i64 from, i64 bytes) {
    @autoreleasepool {
        OrionThing *t = [OrionThing new];
        t.kind = THING_BUFFER;
        t.bytes = (NSUInteger)bytes;
        t.from = (NSUInteger)from;
        t.buffer = thing_at(whole).buffer;
        return keep(t);
    }
}

i64 gpu_buffer_set(i64 id, const void *list) {
    @autoreleasepool {
        OrionThing *t = thing_at(id);
        NSUInteger bytes = list_bytes(list) + 4;
        if (bytes > t.buffer.length) t.buffer = [device newBufferWithLength:bytes + bytes / 2 options:MTLResourceStorageModeShared];
        buffer_fill(t, list);
        return 0;
    }
}

i64 gpu_buffer_part(i64 which, i64 at, const void *list) {
    if (list_length(list) == 0) return 0;
    @autoreleasepool {
        OrionGift *g = lend_list(list);
        pass_end();
        id<MTLBlitCommandEncoder> copy = [written() blitCommandEncoder];
        [copy copyFromBuffer:g.buffer sourceOffset:g.from toBuffer:thing_at(which).buffer destinationOffset:thing_at(which).from + (NSUInteger)at size:g.bytes];
        [copy endEncoding];
        return 0;
    }
}

/* A piece of the crate `number` (orion_aside.c), laid where it is to be on the card. */
i64 gpu_crate_part(i64 number, i64 from, i64 bytes) {
    @autoreleasepool {
        OrionGift *g = lend((NSUInteger)bytes);
        memcpy((char *)g.buffer.contents + g.from, (const char *)aside_crate_at(number) + from, (size_t)bytes);
        pass_end();
        id<MTLBlitCommandEncoder> copy = [written() blitCommandEncoder];
        [copy copyFromBuffer:g.buffer sourceOffset:g.from toBuffer:thing_at(number).buffer destinationOffset:thing_at(number).from + (NSUInteger)from size:(NSUInteger)bytes];
        [copy endEncoding];
        return 0;
    }
}

i64 gpu_buffer_get(i64 id, void *list) {
    @autoreleasepool {
        OrionThing *t = thing_at(id);
        send(1);
        memcpy((void *)list_items(list), (char *)t.buffer.contents + t.from, MIN(list_bytes(list), t.bytes));
        return 0;
    }
}

/* ---- Pictures ---- */
static OrionThing *picture_make(NSUInteger w, NSUInteger h, MTLPixelFormat kind) {
    OrionThing *t = [OrionThing new];
    MTLTextureDescriptor *d = [MTLTextureDescriptor texture2DDescriptorWithPixelFormat:kind width:w height:h mipmapped:NO];
    d.usage = MTLTextureUsageShaderRead | MTLTextureUsageRenderTarget;
    d.storageMode = MTLStorageModePrivate;
    t.kind = THING_PICTURE;
    t.picture = [device newTextureWithDescriptor:d];
    return t;
}

static void part_set(void) {
    int w = part[2] ? part[2] : (int)target.picture.width, h = part[2] ? part[3] : (int)target.picture.height;
    [pass setViewport:(MTLViewport){part[0], part[1], w, h, 0, 1}];
    [pass setScissorRect:(MTLScissorRect){(NSUInteger)part[0], (NSUInteger)part[1], (NSUInteger)w, (NSUInteger)h}];
}

/* Draws go to the target from here on, on a clean one when that was asked for. */
static void pass_begin(void) {
    if (pass && pass_target == target && !clear_wanted) return;
    pass_end();
    int alone = target.picture.pixelFormat == DEPTH;
    int first = !target.depth;
    if (alone && first) {
        target.depth = target.picture;   /* clean since it was made */
        first = 0;
    }
    if (first) {
        MTLTextureDescriptor *d = [MTLTextureDescriptor texture2DDescriptorWithPixelFormat:DEPTH width:target.picture.width height:target.picture.height mipmapped:NO];
        d.usage = MTLTextureUsageRenderTarget;
        d.storageMode = MTLStorageModePrivate;
        if (target.smooth) {
            d.textureType = MTLTextureType2DMultisample;
            d.sampleCount = 4;
        }
        target.depth = [device newTextureWithDescriptor:d];
        if (target.smooth) {
            d.pixelFormat = target.picture.pixelFormat;
            target.many = [device newTextureWithDescriptor:d];
        }
    }
    MTLRenderPassDescriptor *how = [MTLRenderPassDescriptor renderPassDescriptor];
    if (!alone) how.colorAttachments[0].texture = target.picture;
    how.colorAttachments[0].loadAction = clear_wanted ? MTLLoadActionClear : MTLLoadActionLoad;
    how.colorAttachments[0].storeAction = MTLStoreActionStore;
    if (target.smooth) {
        how.colorAttachments[0].texture = target.many;
        how.colorAttachments[0].resolveTexture = target.picture;
        how.colorAttachments[0].storeAction = MTLStoreActionStoreAndMultisampleResolve;
        if (first) how.colorAttachments[0].loadAction = MTLLoadActionClear;
    }
    how.colorAttachments[0].clearColor = clear_wanted ? clear_colour : MTLClearColorMake(0, 0, 0, 0);
    how.depthAttachment.texture = target.depth;
    how.depthAttachment.loadAction = clear_wanted || first ? MTLLoadActionClear : MTLLoadActionLoad;
    how.depthAttachment.storeAction = MTLStoreActionStore;
    how.depthAttachment.clearDepth = 1;
    pass = [written() renderCommandEncoderWithDescriptor:how];
    pass_target = target;
    clear_wanted = 0;
    part_set();
}

static i64 picture_new(i64 w, i64 h, const void *pixels, MTLPixelFormat kind) {
    @autoreleasepool {
        if (w > 16384 || h > 16384) return fail(@"this card takes pictures up to 16384 pixels wide and high");
        OrionThing *t = picture_make((NSUInteger)w, (NSUInteger)h, kind);
        pass_end();
        if (pixels && list_length(pixels)) {
            OrionGift *g = lend_list(pixels);
            id<MTLBlitCommandEncoder> copy = [written() blitCommandEncoder];
            [copy copyFromBuffer:g.buffer sourceOffset:g.from sourceBytesPerRow:(NSUInteger)w * 4 sourceBytesPerImage:g.bytes sourceSize:MTLSizeMake((NSUInteger)w, (NSUInteger)h, 1)
                       toTexture:t.picture destinationSlice:0 destinationLevel:0 destinationOrigin:MTLOriginMake(0, 0, 0)];
            [copy endEncoding];
        } else {
            MTLRenderPassDescriptor *how = [MTLRenderPassDescriptor renderPassDescriptor];
            if (kind == DEPTH) {
                how.depthAttachment.texture = t.picture;
                how.depthAttachment.loadAction = MTLLoadActionClear;
                how.depthAttachment.storeAction = MTLStoreActionStore;
                how.depthAttachment.clearDepth = 1;
            } else {
                how.colorAttachments[0].texture = t.picture;
                how.colorAttachments[0].loadAction = MTLLoadActionClear;
                how.colorAttachments[0].storeAction = MTLStoreActionStore;
                how.colorAttachments[0].clearColor = MTLClearColorMake(0, 0, 0, 0);
            }
            [[written() renderCommandEncoderWithDescriptor:how] endEncoding];
        }
        return keep(t);
    }
}

i64 gpu_picture(i64 w, i64 h, const void *pixels) { return picture_new(w, h, pixels, COLOUR); }
i64 gpu_light_picture(i64 w, i64 h) { return picture_new(w, h, NULL, LIGHT); }
/* It is its own depth, and has no colours. */
i64 gpu_depth_picture(i64 w, i64 h) { return picture_new(w, h, NULL, DEPTH); }
/* What makes a picture sharp out of few pixels, or shows pictures in between, is for Windows alone. */
i64 gpu_upscaled_picture(i64 w, i64 h) { return gpu_light_picture(w, h); }
i64 gpu_upscalers(void) { return 0; }
i64 gpu_upscale(i64 maker, i64 colour, i64 motion, i64 depth, i64 clear, i64 to, const void *list) { return 0; }
i64 gpu_moves(i64 motion, i64 depth, const void *list) { return 0; }
i64 gpu_scene_done(void) { return 0; }
i64 gpu_between(i64 on) { return 0; }
i64 gpu_prompt(i64 how) { return 0; }
/* Always shown in step here. */
i64 gpu_in_step(i64 on) { return 0; }
i64 gpu_memory(i64 all) { return 0; }
i64 gpu_own_memory(void) { return 0; }
i64 gpu_filtering(i64 most) { return 0; } /* the shaders say it themselves here */
i64 gpu_smooth(i64 id) {
    thing_at(id).smooth = YES;
    return 0;
}

static const MTLPixelFormat layer_formats[PIXELS_COUNT] = {MTLPixelFormatRGBA8Unorm_sRGB, MTLPixelFormatRGBA8Unorm, MTLPixelFormatBC7_RGBAUnorm_sRGB,
                                                            MTLPixelFormatBC5_RGUnorm, MTLPixelFormatASTC_4x4_sRGB, MTLPixelFormatEAC_RG11Unorm,
                                                            MTLPixelFormatBC7_RGBAUnorm, MTLPixelFormatASTC_4x4_LDR};

i64 gpu_takes(i64 format) {
    if (format < PIXELS_BC7) return 1;
    if (format < PIXELS_ASTC || format == PIXELS_BC7_PLAIN) return [device supportsFamily:MTLGPUFamilyMac2];
    return [device supportsFamily:MTLGPUFamilyApple2];
}

/* A window is not shown brighter than white yet. */
i64 gpu_peak(void) { return 1; }

i64 gpu_layers(i64 format, i64 w, i64 h, i64 layers, i64 levels) {
    @autoreleasepool {
        if (w > 16384 || h > 16384 || layers > 2048) return fail(@"this card takes up to 2048 layers of pictures, up to 16384 pixels wide and high");
        OrionThing *t = [OrionThing new];
        MTLTextureDescriptor *d = [MTLTextureDescriptor new];
        d.textureType = MTLTextureType2DArray;
        d.pixelFormat = layer_formats[format];
        d.width = (NSUInteger)w;
        d.height = (NSUInteger)h;
        d.arrayLength = (NSUInteger)layers;
        d.mipmapLevelCount = (NSUInteger)levels;
        d.usage = MTLTextureUsageShaderRead;
        d.storageMode = MTLStorageModePrivate;
        t.kind = THING_PICTURE;
        t.picture = [device newTextureWithDescriptor:d];
        return keep(t);
    }
}

/* One of the smaller versions of one layer, or `high` rows of it from `top` on, out of the kept list `from`. */
i64 gpu_layers_fill(i64 which, i64 format, i64 layer, i64 level, i64 from, i64 at, i64 row, i64 top, i64 high) {
    @autoreleasepool {
        id<MTLTexture> to = thing_at(which).picture;
        NSUInteger w = MAX(to.width >> level, 1), h = (NSUInteger)high, side = (NSUInteger)pixels_side(format);
        pass_end();
        id<MTLBlitCommandEncoder> copy = [written() blitCommandEncoder];
        [copy copyFromBuffer:thing_at(from).buffer sourceOffset:(NSUInteger)at sourceBytesPerRow:(NSUInteger)row
             sourceBytesPerImage:(NSUInteger)row * ((h + side - 1) / side) sourceSize:MTLSizeMake(w, h, 1)
                   toTexture:to destinationSlice:(NSUInteger)layer destinationLevel:(NSUInteger)level destinationOrigin:MTLOriginMake(0, (NSUInteger)top, 0)];
        [copy endEncoding];
        return 0;
    }
}

/* A part of one picture goes on another, as it is. */
i64 gpu_picture_part(i64 to, i64 x, i64 y, i64 from, i64 from_x, i64 from_y, i64 w, i64 h) {
    @autoreleasepool {
        if (clear_wanted) pass_begin();
        pass_end();
        id<MTLBlitCommandEncoder> copy = [written() blitCommandEncoder];
        [copy copyFromTexture:thing_at(from).picture sourceSlice:0 sourceLevel:0 sourceOrigin:MTLOriginMake((NSUInteger)from_x, (NSUInteger)from_y, 0)
                   sourceSize:MTLSizeMake((NSUInteger)w, (NSUInteger)h, 1)
                    toTexture:thing_at(to).picture destinationSlice:0 destinationLevel:0 destinationOrigin:MTLOriginMake((NSUInteger)x, (NSUInteger)y, 0)];
        [copy endEncoding];
        return 0;
    }
}

/* The pixels of a picture, or of the screen for 0, as `list of u32`. */
void *gpu_pixels(i64 which) {
    @autoreleasepool {
        if (clear_wanted) pass_begin();
        id<MTLTexture> from = (which ? thing_at(which) : screen).picture;
        NSUInteger w = from.width, h = from.height;
        void *list = orion_list_make_shaped((i64)(w * h), SHAPE_U32);
        OrionGift *g = lend(w * h * 4);
        pass_end();
        id<MTLBlitCommandEncoder> copy = [written() blitCommandEncoder];
        [copy copyFromTexture:from sourceSlice:0 sourceLevel:0 sourceOrigin:MTLOriginMake(0, 0, 0) sourceSize:MTLSizeMake(w, h, 1)
                     toBuffer:g.buffer destinationOffset:g.from destinationBytesPerRow:w * 4 destinationBytesPerImage:w * h * 4];
        [copy endEncoding];
        send(1);
        memcpy((void *)list_items(list), (char *)g.buffer.contents + g.from, w * h * 4);
        return list;
    }
}

/* ---- Looks and works ---- */
static id<MTLFunction> shader_made(const char *source, NSString *name) {
    NSError *wrong = nil;
    MTLCompileOptions *how = [MTLCompileOptions new];
    how.preserveInvariance = YES;
    id<MTLLibrary> made = [device newLibraryWithSource:[NSString stringWithUTF8String:source] options:how error:&wrong];
    if (!made) fail([NSString stringWithFormat:@"the graphics card would not take a shader: %@", wrong.localizedDescription]);
    return [made newFunctionWithName:name];
}

i64 gpu_look(const char *corners, const char *pixels, const void *corner_words, const void *pixel_words, const char *shapes, i64 how) {
    (void)corner_words, (void)pixel_words, (void)shapes;
    @autoreleasepool {
        OrionThing *t = [OrionThing new];
        t.kind = THING_LOOK;
        MTLRenderPipelineDescriptor *d = [MTLRenderPipelineDescriptor new];
        d.vertexFunction = shader_made(corners, @"corners");
        d.fragmentFunction = shader_made(pixels, @"pixels");
        if (!d.vertexFunction || !d.fragmentFunction) return 0;
        MTLRenderPipelineColorAttachmentDescriptor *over = d.colorAttachments[0];
        over.pixelFormat = COLOUR;
        over.blendingEnabled = how & LOOK_PLAIN ? NO : YES;
        over.sourceRGBBlendFactor = MTLBlendFactorSourceAlpha;
        over.destinationRGBBlendFactor = how & LOOK_LIGHT ? MTLBlendFactorOne : MTLBlendFactorOneMinusSourceAlpha;
        over.sourceAlphaBlendFactor = MTLBlendFactorOne;
        over.destinationAlphaBlendFactor = MTLBlendFactorOneMinusSourceAlpha;
        d.depthAttachmentPixelFormat = DEPTH;
        NSError *wrong = nil;
        t.look = [device newRenderPipelineStateWithDescriptor:d error:&wrong];
        if (!t.look) return fail(wrong.localizedDescription);
        t.how_made = d;
        t.has_holes = (how & LOOK_HOLES) != 0;
        MTLDepthStencilDescriptor *order = [MTLDepthStencilDescriptor new];
        order.depthCompareFunction = how & LOOK_DEEP ? MTLCompareFunctionLessEqual : MTLCompareFunctionAlways;
        order.depthWriteEnabled = how & LOOK_DEEP ? YES : NO;
        t.order = [device newDepthStencilStateWithDescriptor:order];
        return keep(t);
    }
}

i64 gpu_work(const char *turns, const void *words, const char *shapes) {
    (void)words, (void)shapes;
    @autoreleasepool {
        OrionThing *t = [OrionThing new];
        t.kind = THING_WORK;
        id<MTLFunction> f = shader_made(turns, @"turns");
        if (!f) return 0;
        NSError *wrong = nil;
        t.work = [device newComputePipelineStateWithFunction:f error:&wrong];
        return t.work ? keep(t) : fail(wrong.localizedDescription);
    }
}

i64 gpu_give(i64 slot, i64 id, i64 count, i64 bytes) {
    (void)bytes;
    @autoreleasepool {
        OrionGift *g = id < 0 ? lent[(NSUInteger)(-id - 1)] : [OrionGift new];
        if (id >= 0) {
            OrionThing *t = thing_at(id);
            g.buffer = t.buffer;
            g.from = t.from;
            g.picture = t.picture;
        }
        g.count = (uint32_t)count;
        gifts[slot] = g;
        return 0;
    }
}

/* How many items each list has; the shaders find it in place 30. */
static void sizes_read(uint32_t *sizes) {
    for (int i = 0; i < SLOTS; i++) sizes[i] = gifts[i] ? gifts[i].count : 1;
}
/* The slots are filled anew for every draw, and what is not asked for is let go. */
static void gifts_done(void) {
    for (int i = 0; i < SLOTS; i++) gifts[i] = nil;
}

/* A Mac is not told yet that a picture is drawn on only once, or drawn over. */
i64 gpu_fresh(void) { return 0; }
i64 gpu_made(i64 id) { (void)id; return 1; }

i64 gpu_clear(double r, double g, double b, double a, i64 once) {
    (void)once;
    @autoreleasepool {
        clear_colour = MTLClearColorMake(r, g, b, a);
        clear_wanted = 1;
        pass_begin();
        return 0;
    }
}

/* What is drawn from here on, until the next target, goes on this part of it. */
i64 gpu_part(i64 x, i64 y, i64 w, i64 h) {
    @autoreleasepool {
        if (clear_wanted) pass_begin();
        part[0] = (int)x, part[1] = (int)y, part[2] = (int)w, part[3] = (int)h;
        if (pass && pass_target == target) part_set();
        return 0;
    }
}

i64 gpu_target(i64 id) {
    @autoreleasepool {
        /* The background that was asked for is for the one before. */
        if (clear_wanted) pass_begin();
        target = id ? thing_at(id) : screen;
        target_id = id;
        gpu_part(0, 0, 0, 0);
        return 0;
    }
}

static void draw_ready(i64 look) {
    @autoreleasepool {
        OrionThing *t = thing_at(look);
        uint32_t sizes[SLOTS];
        pass_begin();
        int bright = target.picture.pixelFormat == LIGHT;
        id<MTLRenderPipelineState> made = target.smooth ? (bright ? t.smooth_bright_look : t.smooth_look) : target.picture.pixelFormat == DEPTH ? t.deep_look : bright ? t.bright_look : t.look;
        if (!made) {
            NSError *wrong = nil;
            MTLRenderPipelineDescriptor *how = [t.how_made copy];
            how.colorAttachments[0].pixelFormat = bright ? LIGHT : COLOUR;
            how.rasterSampleCount = target.smooth ? 4 : 1;
            if (target.picture.pixelFormat == DEPTH) {
                /* Nothing is coloured, so the pixels are asked only where some of them are not there. */
                how.colorAttachments[0].pixelFormat = MTLPixelFormatInvalid;
                how.colorAttachments[0].blendingEnabled = NO;
                if (!t.has_holes) how.fragmentFunction = nil;
            }
            made = [device newRenderPipelineStateWithDescriptor:how error:&wrong];
            if (!made) {
                fprintf(stderr, "orion: the graphics card would not take a shader: %s\n", wrong.localizedDescription.UTF8String);
                exit(1);
            }
            if (target.smooth && bright) t.smooth_bright_look = made;
            else if (target.smooth) t.smooth_look = made;
            else if (target.picture.pixelFormat == DEPTH) t.deep_look = made;
            else t.bright_look = made;
        }
        [pass setRenderPipelineState:made];
        [pass setDepthStencilState:t.order];
        sizes_read(sizes);
        [pass setVertexBytes:sizes length:sizeof sizes atIndex:30];
        [pass setFragmentBytes:sizes length:sizeof sizes atIndex:30];
        for (NSUInteger i = 0; i < SLOTS; i++) {
            if (gifts[i].picture) {
                [pass setVertexTexture:gifts[i].picture atIndex:i];
                [pass setFragmentTexture:gifts[i].picture atIndex:i];
            } else if (gifts[i]) {
                [pass setVertexBuffer:gifts[i].buffer offset:gifts[i].from atIndex:i];
                [pass setFragmentBuffer:gifts[i].buffer offset:gifts[i].from atIndex:i];
            }
        }
        gifts_done();
    }
}

i64 gpu_draw(i64 look, i64 corners, i64 items) {
    draw_ready(look);
    [pass drawPrimitives:MTLPrimitiveTypeTriangle vertexStart:0 vertexCount:(NSUInteger)corners instanceCount:(NSUInteger)items];
    return 0;
}

i64 gpu_draw_counted(i64 look, i64 counted) {
    draw_ready(look);
    [pass drawPrimitives:MTLPrimitiveTypeTriangle indirectBuffer:thing_at(counted).buffer indirectBufferOffset:thing_at(counted).from];
    return 0;
}

/* `turns`, or when it is below 0 as many as the card has counted in `counted`. */
static void run(i64 work, i64 turns, i64 counted) {
    @autoreleasepool {
        OrionThing *t = thing_at(work);
        uint32_t sizes[SLOTS];
        pass_end();
        id<MTLComputeCommandEncoder> counting = [written() computeCommandEncoder];
        [counting setComputePipelineState:t.work];
        sizes_read(sizes);
        [counting setBytes:sizes length:sizeof sizes atIndex:30];
        for (NSUInteger i = 0; i < SLOTS; i++) {
            if (gifts[i].picture) [counting setTexture:gifts[i].picture atIndex:i];
            else if (gifts[i]) [counting setBuffer:gifts[i].buffer offset:gifts[i].from atIndex:i];
        }
        MTLSize group = MTLSizeMake(64, 1, 1);
        if (turns < 0) [counting dispatchThreadgroupsWithIndirectBuffer:thing_at(counted).buffer indirectBufferOffset:thing_at(counted).from threadsPerThreadgroup:group];
        else [counting dispatchThreadgroups:MTLSizeMake((NSUInteger)(turns + 63) / 64, 1, 1) threadsPerThreadgroup:group];
        [counting endEncoding];
        gifts_done();
    }
}

i64 gpu_run(i64 work, i64 turns) { run(work, turns, 0); return 0; }
/* Not built here: what is drawn goes the usual way. */
i64 gpu_draws_again(void) { return 0; }
i64 gpu_draw_again(i64 look, i64 corners, i64 items, i64 again) { (void)again; return gpu_draw(look, corners, items); }
i64 gpu_draw_counted_again(i64 look, i64 counted, i64 again) { (void)again; return gpu_draw_counted(look, counted); }

i64 gpu_run_counted(i64 work, i64 counted) { run(work, -1, counted); return 0; }

/* The commands hold on to what they use, so it can be let go at once. */
i64 gpu_forget(i64 id) {
    @autoreleasepool {
        id = aside_gone(id);
        if (!gpu_there(id)) return 0;
        if (pass_target == thing_at(id)) pass_end();
        things[(NSUInteger)ROW(id)] = [OrionThing new];
        if (row_done(id)) [free_rows addObject:@(ROW(id))];
        return 0;
    }
}
/* `number` is from here on another number for what the card calls `id`. */
i64 gpu_same_as(i64 number, i64 id) { aside_is(number, row_real(id)); return 0; }
/* A value that gives `id` back when nobody holds it. `on` is that of what it is a part of, or 0. */
void *gpu_stand_for(i64 id, const void *on) { return orion_stand_for(id, (i64)(uintptr_t)on); }
i64 gpu_there(i64 id) { return (NSUInteger)ROW(id) < things.count && row_is(id) ? thing_at(id).kind : 0; }
i64 gpu_kept(void) { return rows_used; }
i64 gpu_changes(i64 id, i64 more) { return changes_of(id, more); }

/* ---- Beginning and end ---- */
i64 gpu_begin(i64 w, i64 h) {
    @autoreleasepool {
        if (w > 0 && h > 0 && (screen.picture.width != (NSUInteger)w || screen.picture.height != (NSUInteger)h)) {
            pass_end();
            screen = picture_make((NSUInteger)w, (NSUInteger)h, COLOUR);
        }
        target = screen;
        target_id = 0;
        for (i64 id; (id = orion_ended(0));) gpu_forget(id);
        part[2] = 0, part[0] = part[1] = 0;
        clear_colour = MTLClearColorMake(0, 0, 0, 1);
        clear_wanted = 1;
        return 0;
    }
}

/* Whether it is time for a picture of something else, and one can be made here: nothing is half drawn, and nothing lent that would be gone after it. */
static double shown_at;
i64 gpu_may_rest(void) { return target_id == 0 && !lent.count && CACurrentMediaTime() - shown_at > 0.02; }
i64 gpu_step_aside(void) { return 0; }
i64 gpu_step_back(i64 w, i64 h) { return gpu_begin(w, h); }
/* Here the screen sets the pace, and nothing is made beside the program. */
i64 gpu_rest(i64 ms) { (void)ms; return 1; }
i64 gpu_coming(i64 id) { (void)id; return 0; }
i64 gpu_rehearse(i64 on) { (void)on; return 0; }
static int is_let_be;
/* Nobody sees the window: what it shows stays, and nothing is drawn onto it this time. */
/* No windows beside the first are opened here yet. */
i64 gpu_show_beside(i64 which, i64 picture) { (void)which, (void)picture; return 0; }
i64 gpu_let_be(void) { is_let_be = 1; return 0; }
i64 gpu_show(void) {
    @autoreleasepool {
        shown_at = CACurrentMediaTime();
        target = screen;
        part[2] = 0, part[0] = part[1] = 0;
        if (clear_wanted) pass_begin();
        pass_end();
        id<CAMetalDrawable> to = layer && !is_let_be ? [layer nextDrawable] : nil;
        if (to) {
            MTLRenderPassDescriptor *how = [MTLRenderPassDescriptor renderPassDescriptor];
            how.colorAttachments[0].texture = to.texture;
            how.colorAttachments[0].loadAction = MTLLoadActionDontCare;
            how.colorAttachments[0].storeAction = MTLStoreActionStore;
            id<MTLRenderCommandEncoder> last = [written() renderCommandEncoderWithDescriptor:how];
            [last setRenderPipelineState:shown];
            [last setFragmentTexture:screen.picture atIndex:0];
            [last drawPrimitives:MTLPrimitiveTypeTriangle vertexStart:0 vertexCount:3];
            [last endEncoding];
            [written() presentDrawable:to];
        }
        is_let_be = 0;
        dispatch_semaphore_t free_again = moments_free;
        [written() addCompletedHandler:^(id<MTLCommandBuffer> done) {
          (void)done;
          dispatch_semaphore_signal(free_again);
        }];
        send(0);
        dispatch_semaphore_wait(moments_free, DISPATCH_TIME_FOREVER);
        moment_now = (moment_now + 1) % MOMENTS;
        ring_used = 0;
        [lent removeAllObjects];
        return 0;
    }
}

/* The picture over all of the window, whatever size that has by now. */
static const char *show_source =
    "#include <metal_stdlib>\n"
    "using namespace metal;\n"
    "struct Spot { float4 at [[position]]; float2 uv; };\n"
    "vertex Spot corners(uint i [[vertex_id]]) { float2 c = float2(i == 1 ? 3 : -1, i == 2 ? 3 : -1); return {float4(c, 0, 1), float2(c.x + 1, 1 - c.y) / 2}; }\n"
    "fragment float4 pixels(Spot s [[stage_in]], texture2d<float> from [[texture(0)]]) { return float4(from.sample(sampler(filter::linear), s.uv).rgb, 1); }\n";

i64 gpu_open(i64 with_window, i64 w, i64 h) {
    @autoreleasepool {
        if (device) return 1;
        device = MTLCreateSystemDefaultDevice();
        if (!device) return fail(@"this Mac has no graphics card that Metal can use");
        queue = [device newCommandQueue];
        things = [NSMutableArray arrayWithObject:[OrionThing new]];
        free_rows = [NSMutableArray array];
        lent = [NSMutableArray array];
        moments_free = dispatch_semaphore_create(MOMENTS - 1);
        if (with_window) {
            layer = (__bridge CAMetalLayer *)wnd_handle(0);
            layer.device = device;
            layer.pixelFormat = MTLPixelFormatBGRA8Unorm;
            MTLRenderPipelineDescriptor *d = [MTLRenderPipelineDescriptor new];
            d.vertexFunction = shader_made(show_source, @"corners");
            d.fragmentFunction = shader_made(show_source, @"pixels");
            d.colorAttachments[0].pixelFormat = layer.pixelFormat;
            NSError *wrong = nil;
            shown = [device newRenderPipelineStateWithDescriptor:d error:&wrong];
            if (!shown) return fail(wrong.localizedDescription);
        }
        return gpu_begin(MAX(w, 1), MAX(h, 1)), 1;
    }
}

i64 gpu_close(void) {
    @autoreleasepool {
        if (!device) return 0;
        send(1);
        gifts_done();
        for (int i = 0; i < MOMENTS; i++) rings[i] = nil;
        for (NSUInteger i = 1; i < things.count; i++) row_done(row_number((i64)i)); /* what still stands for it is not to end one of the next card's */
        things = nil;
        free_rows = nil;
        rows_used = 0;
        lent = nil;
        screen = target = nil;
        shown = nil;
        layer = nil;
        queue = nil;
        device = nil;
        ring_used = 0;
        moment_now = 0;
        return 0;
    }
}
