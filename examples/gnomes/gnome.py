# Makes gnome.glb in Blender: blender -b -P gnome.py
# A gnome a bit over a metre tall with its hat, of one mesh with bones, that dances, walks, waves,
# cheers and stands. Its shape keys are what makes each one somebody: Stout, Slim, TallHat,
# BigNose and LongBeard, and Smile, Blink and Surprise for the face. It looks towards -y here,
# which is +z in the file.
import bpy, bmesh, math, os
import numpy as np
from mathutils import Matrix, Quaternion, Vector

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.scene.render.fps = 24
TAU = 2 * math.pi


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def bell(x, at, wide):
    return np.exp(-((x - at) / wide) ** 2)


def along(rows, t):
    xs = [r[0] for r in rows]
    return np.interp(t, xs, [r[1] for r in rows])


# --- The picture: where each kind of thing lies in it, from the upper left, 0 to 1 ---

WOOL, HAT, BEARD, SKIN = (0, 0, 1, .36), (0, .36, 1, .6), (0, .6, .5, .86), (.5, .6, .75, .86)
LEATHER, KNIT, SLEEVE, FUR, EYE = (.75, .6, 1, .72), (.75, .72, 1, .86), (0, .86, .5, 1), (.5, .86, .75, 1), (.75, .86, 1, 1)
SIZE = 1024
colour = np.zeros((SIZE, SIZE, 3))
high = np.zeros((SIZE, SIZE))
rough = np.full((SIZE, SIZE), .9)
chance = np.random.default_rng(4)


def cloud(shape, across, down):
    # Soft noise that goes round sideways.
    g = chance.random((down + 1, across))
    y, x = np.linspace(0, down, shape[0], endpoint=False), np.linspace(0, across, shape[1], endpoint=False)
    yi, xi = y.astype(int), x.astype(int)
    fy, fx = (y - yi)[:, None], (x - xi)[None]
    fy, fx = fy * fy * (3 - 2 * fy), fx * fx * (3 - 2 * fx)
    a = g[yi][:, xi] * (1 - fx) + g[yi][:, (xi + 1) % across] * fx
    b = g[yi + 1][:, xi] * (1 - fx) + g[yi + 1][:, (xi + 1) % across] * fx
    return a * (1 - fy) + b * fy


def region(rect):
    x0, y0, x1, y1 = (round(v * SIZE) for v in rect)
    where = (slice(y0, y1), slice(x0, x1))
    h, w = y1 - y0, x1 - x0
    v, u = np.mgrid[0:h, 0:w]
    return where, (u + .5) / w, (v + .5) / h


def rgb(*c):
    return np.array(c, float)


def felt(rect, base, strong=.12):
    where, u, v = region(rect)
    n = cloud(u.shape, 24, 8) * .6 + cloud(u.shape, 90, 30) * .4
    fine = chance.random(u.shape)
    colour[where] = base * (1 - strong + 2 * strong * n + .05 * (fine - .5))[..., None]
    high[where] = n * 1.2 + fine * .35
    return where, u, v


def stitches(rect, across, down):
    # Knitted: rows of small v.
    where, u, v = region(rect)
    x, y = u * across % 1, v * down
    y = (y + np.abs(x - .5) * .9) % 1
    return where, u, v, np.sin(np.pi * y) ** .6 * np.sin(np.pi * (x * 2 % 1)) ** .5


# The coat, from its neck and down: grey wool with a woven border, a belt and a buckle.
where, u, v = felt(WOOL, rgb(.29, .35, .42))
c, h = colour[where], high[where]
edge = (v > .80) & (v < .95)
row = (v - .80) / .15
zig = np.abs((u * 32 % 1) - .5) * 2
white = edge & ((np.abs(row - .25 - .5 * zig) < .13) | (np.abs(row - .06) < .05) | (np.abs(row - .94) < .05))
c[edge] = c[edge] * 0 + rgb(.55, .1, .09) * (1 + .2 * (cloud(u.shape, 90, 30)[edge][:, None] - .5))
c[white] = rgb(.9, .86, .76)
h[edge] += 1.2
h[white] += 1.2
front = np.abs(u - .5)
seam = (front < .0035) & (v < .56)
h[seam] -= 4
for at in (.16, .32, .48):
    r = np.hypot((u - .515) * 1.05, (v - at) * .36 * .9)
    knob = r < .011
    c[knob] = rgb(.72, .55, .3)
    h[knob] += 5 * np.sqrt(np.clip(1 - (r[knob] / .011) ** 2, 0, 1))
belt = (v > .58) & (v < .67)
c[belt] = rgb(.2, .115, .06) * (1 + .3 * (cloud(u.shape, 60, 60)[belt][:, None] - .5))
h[belt] = 4 + cloud(u.shape, 90, 60)[belt] * .7
rough[where][belt] = .55
frame = (front < .034) & (v > .565) & (v < .685) & ~((front < .022) & (v > .595) & (v < .655))
c[frame] = rgb(.86, .66, .27)
h[frame] = 8
rough[where][frame] = .35

felt(HAT, rgb(.66, .075, .06), .16)
where, u, v = region(HAT)
c = colour[where]
band = (v > .76) & (v < .85)
star = band & (np.abs(((v - .76) / .09) - .5) + np.abs((u * 26 % 1) - .5) < .42)
c[star] = rgb(.92, .86, .72)

where, u, v = region(BEARD)
strand = np.zeros(u.shape)
for many, much in ((13, 1), (31, .8), (74, .55)):
    bend = u * many + 1.3 * np.sin(v * 5 + u * 9) + cloud(u.shape, 7, 5) * 1.5
    strand += much * np.abs(np.sin(bend * np.pi))
strand /= 2.35
colour[where] = rgb(.86, .84, .79) * (.7 + .36 * strand)[..., None]
high[where] = strand * 7
rough[where] = .75

where, u, v = felt(SKIN, rgb(.86, .6, .47), .05)
high[where] *= .25
rough[where] = .55
# Red cheeks to both sides of the front, which is the middle.
for side in (-1, 1):
    red = np.exp(-((u - .5 - side * .13) / .06) ** 2 - ((v - .53) / .1) ** 2)[..., None]
    colour[where] = colour[where] * (1 - .55 * red) + rgb(.84, .3, .24) * .55 * red

felt(LEATHER, rgb(.23, .13, .07), .25)
rough[region(LEATHER)[0]] = .6
where, u, v, s = stitches(KNIT, 16, 14)
colour[where] = rgb(.62, .13, .1) * (.68 + .42 * s)[..., None]
high[where] = s * 4
where, u, v = felt(SLEEVE, rgb(.29, .35, .42))
where, u, v = region(FUR)
n = cloud(u.shape, 40, 24) * .5 + cloud(u.shape, 90, 60) * .5
colour[where] = rgb(.88, .85, .79) * (.72 + .4 * n)[..., None]
high[where] = n * 6
# Eyes look out from the middle of theirs.
where, u, v = region(EYE)
r = np.hypot(u - .5, v - .5)
c = np.ones(u.shape + (3,)) * rgb(.93, .9, .86)
iris = r < .2
c[iris] = rgb(.2, .36, .5) * (.8 + .5 * np.abs(np.sin(np.arctan2(v - .5, u - .5) * 14)))[iris][:, None]
c[(r > .175) & iris] *= .45
c[r < .1] = .015
c[np.hypot(u - .56, v - .43) < .035] = 1
colour[where] = c
high[where] = 0
rough[where] = .12

lean_x, lean_y = (np.roll(high, 1, 1) - np.roll(high, -1, 1)) / 2, (np.roll(high, 1, 0) - np.roll(high, -1, 0)) / 2
bumps = np.stack([lean_x * .55, -lean_y * .55, np.ones_like(high)], -1)
bumps /= np.linalg.norm(bumps, axis=-1, keepdims=True)


def picture(name, pixels, data):
    image = bpy.data.images.new(name, SIZE, SIZE, is_data=data)
    rows = np.ones((SIZE, SIZE, 4), np.float32)
    rows[..., :3] = np.clip(pixels, 0, 1)[::-1]
    image.pixels.foreach_set(rows.ravel())
    image.pack()
    return image


# --- The shape: pieces, each a net of points that a function lays out ---

corners, faces, laid, held, moved = [], [], [], [], {}
KEYS = ('Stout', 'Slim', 'TallHat', 'BigNose', 'LongBeard', 'Smile', 'Blink', 'Surprise')


def piece(at, across, down, rect, holds, round_it=True):
    # `at(u, v, much)` answers points; `much` how much there is of each shape. `holds(p, u, v)`
    # how much each bone has of a point.
    first = sum(len(c) for c in corners)
    us = np.arange(across) / across if round_it else np.linspace(0, 1, across + 1)
    vs = np.linspace(0, 1, down + 1)
    wide = len(us)
    v, u = (x.ravel() for x in np.meshgrid(vs, us, indexing='ij'))
    none = dict.fromkeys(KEYS, 0.0)
    p = np.stack(at(u, v, none), -1)
    corners.append(p)
    for k in KEYS:
        moved.setdefault(k, []).append(np.stack(at(u, v, {**none, k: 1.0}), -1))
    held.append(holds(p, u, v))
    x0, y0, x1, y1 = rect
    x0, x1, y0, y1 = x0 + .004, x1 - .004, y0 + .004, y1 - .004
    for i in range(down):
        for j in range(across):
            quad = [(j, i), (j + 1, i), (j + 1, i + 1), (j, i + 1)]
            faces.append([first + b * wide + (a % wide if round_it else a) for a, b in quad])
            laid.append([(x0 + (x1 - x0) * a / across, 1 - (y0 + (y1 - y0) * b / down)) for a, b in quad])


def one_bone(name):
    return lambda p, u, v: {name: np.ones(len(p))}


def egg(middle, radii, u, v):
    # Its poles are above and below, and its front is where u is a half.
    a, b = u * TAU, v * math.pi
    return [middle[0] - np.sin(a) * np.sin(b) * radii[0], middle[1] + np.cos(a) * np.sin(b) * radii[1], middle[2] + np.cos(b) * radii[2]]


def tube(line, wide, u, v):
    # `line` is a list of points, `wide` how thick it is at each part of the way.
    line = np.array(line, float)
    t = np.linspace(0, 1, len(line))
    middle = np.stack([np.interp(v, t, line[:, k]) for k in range(3)], -1)
    ahead = np.stack([np.interp(np.clip(v + .05, 0, 1), t, line[:, k]) - np.interp(np.clip(v - .05, 0, 1), t, line[:, k]) for k in range(3)], -1)
    ahead /= np.linalg.norm(ahead, axis=1, keepdims=True)
    side = np.cross(ahead, [0, 1, 0.001])
    side /= np.linalg.norm(side, axis=1, keepdims=True)
    over = np.cross(side, ahead)
    r = along(wide, v)[:, None]
    p = middle + (side * np.cos(u * TAU)[:, None] + over * np.sin(u * TAU)[:, None]) * r
    return [p[:, 0], p[:, 1], p[:, 2]]


def stout(much):
    return much['Stout'] * .5 - much['Slim'] * .24


def coat(u, v, much):
    a = u * TAU
    z = along([(0, .57), (.1, .55), (.92, .175), (.96, .165), (1, .2)], v)
    r = along([(0, .075), (.05, .1), (.14, .135), (.34, .16), (.56, .168), (.58, .176), (.67, .178), (.69, .172), (.85, .195), (.94, .212), (.97, .2), (1, .09)], v)
    r = r * (1 + .035 * np.sin(a * 9 + 1) * smooth(.66, .95, v) + .014 * np.sin(a * 5 + v * 9) * smooth(.12, .4, v))
    r = r * (1 + stout(much) * bell(z, .36, .15))
    return [-np.sin(a) * r, np.cos(a) * r * .88, z]


def coat_holds(p, u, v):
    chest = smooth(.33, .47, p[:, 2])
    hem = smooth(.3, .17, p[:, 2]) * .45
    left = smooth(-.08, .08, p[:, 0])
    return {'spine': chest, 'thigh.L': (1 - chest) * hem * left, 'thigh.R': (1 - chest) * hem * (1 - left), 'hips': (1 - chest) * (1 - hem)}


piece(coat, 96, 72, WOOL, coat_holds)


def head(u, v, much):
    x, y, z = egg((0, 0, .655), (.135, .13, .125), u, v)
    for side in (-1, 1):
        cheek = bell(x, side * .068, .035) * bell(z, .637 + .012 * much['Smile'], .032) * (y < 0)
        y = y - cheek * (.014 + .014 * much['Smile'] + .01 * much['Stout'])
    return [x * (1 + .07 * much['Stout'] - .07 * much['Slim']), y, z]


piece(head, 48, 32, SKIN, one_bone('head'))


def nose(u, v, much):
    k = much['BigNose']
    x, y, z = egg((0, -.142 - .028 * k, .655 - .016 * k), (.031 + .02 * k, .034 + .03 * k, .029 + .021 * k), u, v)
    return [x, y, z + .006 * much['Smile']]


piece(nose, 28, 18, (.5, .6, .56, .68), one_bone('head'))

for side in (-1, 1):
    eye = np.array((side * .046, -.1, .692))

    def ball(u, v, much):
        # Its picture lies on the side that looks out.
        a, b = u * TAU, v * 1.9
        return [eye[0] + np.sin(a) * np.sin(b) * .024, eye[1] - np.cos(b) * .024, eye[2] + np.cos(a) * np.sin(b) * .024]

    def lid(high_one):
        def at(u, v, much):
            open_at, shut_at = (46, -22) if high_one else (-48, -24)
            edge = open_at + (shut_at - open_at) * much['Blink'] + (-10 if high_one else 24) * much['Smile'] + (14 if high_one else -4) * much['Surprise']
            turn = np.radians((115 if high_one else -115) * (1 - v) + edge * v)
            r = .0268 - .0012 * v
            ring = r * np.sin(np.pi * u)
            return [eye[0] + r * np.cos(np.pi * u), eye[1] - ring * np.cos(turn), eye[2] + ring * np.sin(turn)]
        return at

    first = len(faces)
    piece(ball, 20, 10, EYE, one_bone('head'))
    # The picture goes out from the middle and not along the net.
    for n in range(first, len(faces)):
        i, j = divmod(n - first, 20)
        x0, y0, x1, y1 = EYE
        laid[n] = [((x0 + x1) / 2 + (x1 - x0) * .48 * b / 10 * math.sin(a / 20 * TAU), 1 - ((y0 + y1) / 2 - (y1 - y0) * .48 * b / 10 * math.cos(a / 20 * TAU))) for a, b in ((j, i), (j + 1, i), (j + 1, i + 1), (j, i + 1))]
    piece(lid(True), 16, 8, (.51, .62, .55, .66), one_bone('head'), False)
    piece(lid(False), 16, 6, (.51, .62, .55, .66), one_bone('head'), False)

    def brow(u, v, much):
        up = .024 * much['Surprise'] + .004 * much['Smile']
        line = [(side * .012, -.128, .717 + up * .8), (side * .045, -.135, .729 + up), (side * .082, -.108, .716 + up)]
        return tube(line, [(0, .001), (.12, .011), (.5, .0155), (.9, .008), (1, .001)], u, v)

    piece(brow, 12, 14, (.1, .62, .2, .7), one_bone('head'))

    def moustache(u, v, much):
        up = .02 * much['Smile'] - .008 * much['Surprise']
        line = [(side * .002, -.15, .632), (side * .03, -.168, .63), (side * .066, -.158, .613 + up * .5), (side * (.1 + up * .3), -.128, .614 + up)]
        x, y, z = tube(line, [(0, .008), (.2, .021), (.5, .019), (.85, .009), (1, .001)], u, v)
        return [x, y - .025 * much['BigNose'] * bell(x, 0, .04), z - .008 * much['BigNose']]

    piece(moustache, 18, 20, (.02, .62, .48, .72), one_bone('head'))


def beard(u, v, much):
    s = u * 2 - 1
    a = s * 1.72 * (1 - .62 * v ** 1.3)
    top = .61 + .1 * np.abs(s) ** 2.2
    tip = .36 + .17 * np.abs(s) ** 1.6 - .17 * much['LongBeard'] * (1 - .5 * s * s)
    z = top + (tip - top) * v
    r = .136 + .045 * smooth(0, .45, v) + .004 * np.sin(s * 24 + 3 * np.sin(v * 4)) * smooth(.05, .4, v)
    # Out over a belly, and in at its rims, so that there is no gap behind it.
    r = r + (.17 * .95 * stout(much) * bell(z, .36, .24)) * smooth(.2, .7, v) + .03 * much['LongBeard'] * smooth(.3, .8, v)
    r = r - .05 * smooth(.88, 1, np.abs(s)) - .045 * smooth(.9, 1, v) - .02 * smooth(.05, 0, v)
    return [np.sin(a) * r * (1 + .05 * much['Stout']), -np.cos(a) * r, z]


def beard_holds(p, u, v):
    low = smooth(.15, .9, v)
    return {'beard': low * .75, 'spine': low * .25, 'head': 1 - low}


piece(beard, 72, 40, BEARD, beard_holds, False)


def hat(u, v, much):
    # From its tip and down, as its picture.
    a, t = u * TAU, 1 - v
    long = .42 + .3 * much['TallHat']
    r = .147 * (1 - t) ** .85 + .008
    r = r * (1 + .05 * np.sin(t * 34 + 2 * np.sin(a) + a) * (1 - t) * smooth(0, .15, t))
    r = np.where(v == 0, 0, r)
    return [-np.sin(a) * r, .012 + .11 * t ** 2 + np.cos(a) * r, .748 + long * t]


def hat_holds(p, u, v):
    t = 1 - v
    one, two, three = smooth(.1, .4, t), smooth(.38, .68, t), smooth(.66, .95, t)
    return {'head': 1 - one, 'hat1': one * (1 - two), 'hat2': two * (1 - three), 'hat3': three}


piece(hat, 64, 56, HAT, hat_holds)


def roll(u, v, much):
    # A thick rim of fur: round the head, and round itself.
    a, b = u * TAU, v * TAU
    lumps = 1 + .1 * np.sin(a * 17 + np.sin(b) * 2) + .07 * np.sin(a * 29 + b * 2)
    r = .143 + np.cos(b) * .021 * lumps
    return [-np.sin(a) * r, .008 + np.cos(a) * r * .98, .757 + np.sin(b) * .025 * lumps - .012 * np.cos(a)]


piece(roll, 72, 14, FUR, one_bone('head'))


def tuft(u, v, much):
    lumps = 1 + .08 * np.sin(u * TAU * 7) * np.sin(v * math.pi * 6)
    return [x + d for x, d in zip(egg((0, 0, 0), (.034 * lumps, .034 * lumps, .034 * lumps), u, v), (0, .13, 1.178 + .3 * much['TallHat']))]


piece(tuft, 24, 16, FUR, one_bone('hat3'))

for side, name in ((1, 'L'), (-1, 'R')):
    def out(much, p, k):
        return [p[0] + side * .17 * stout(much) * k, p[1], p[2]]

    def sleeve(u, v, much):
        line = [(side * .07, .005, .545), (side * .125, .005, .515), (side * .175, 0, .455), (side * .215, -.008, .4), (side * .262, -.03, .325)]
        x, y, z = tube(line, [(0, .03), (.12, .05), (.3, .052), (.6, .047), (.93, .052), (1, .03)], u, v)
        return [x + side * .17 * stout(much) * bell(z, .4, .2) * smooth(0, .5, v) * .6, y, z]

    def arm_holds(p, u, v, name=name):
        lower, upper = smooth(.45, .68, v), smooth(.0, .3, v)
        return {'spine': 1 - upper, 'arm.' + name: upper * (1 - lower), 'hand.' + name: upper * lower}

    piece(sleeve, 24, 28, SLEEVE, arm_holds)

    def cuff(u, v, much):
        a, b = u * TAU, v * TAU
        lumps = 1 + .1 * np.sin(a * 9 + b)
        ahead, across, over = np.array((side * .5, -.23, -.84)), np.array((side * .86, .1, .5)), np.array((0, .97, -.26))
        r = .044 + np.cos(b) * .014 * lumps
        p = np.array((side * .258, -.028, .331)) + np.outer(np.cos(a) * r, across) + np.outer(np.sin(a) * r, over) + np.outer(np.sin(b) * .017 * lumps, ahead)
        return out(much, p.T, .6 * bell(.33, .4, .2))

    piece(cuff, 28, 10, FUR, one_bone('hand.' + name))
    piece(lambda u, v, much: out(much, egg((side * .285, -.045, .283), (.036, .032, .05), u, v), .6 * bell(.33, .4, .2)), 20, 16, KNIT, one_bone('hand.' + name))
    piece(lambda u, v, much: out(much, egg((side * .262, -.078, .3), (.0155, .021, .026), u, v), .6 * bell(.33, .4, .2)), 14, 10, KNIT, one_bone('hand.' + name))

    def leg_holds(p, u, v, name=name):
        low = smooth(.21, .13, p[:, 2])
        return {'thigh.' + name: 1 - low, 'foot.' + name: low}

    piece(lambda u, v, much: tube([(side * .07, 0, .27), (side * .076, 0, .16), (side * .078, 0, .06)], [(0, .05), (1, .044)], u, v), 20, 10, SLEEVE, leg_holds)

    def boot(u, v, much):
        x, y, z = egg((side * .08, -.045, .052), (.056, .1, .06), u, v)
        toe = np.clip((-.06 - y) / .085, 0, 1)
        return [x, y, np.maximum(z, .004) + .035 * toe ** 2]

    piece(boot, 28, 20, LEATHER, one_bone('foot.' + name))

    def boot_rim(u, v, much):
        a, b = u * TAU, v * TAU
        r = .049 + np.cos(b) * .013 * (1 + .1 * np.sin(a * 9))
        return [side * .078 - np.sin(a) * r, np.cos(a) * r, .125 + np.sin(b) * .016]

    piece(boot_rim, 28, 10, FUR, one_bone('foot.' + name))

mesh = bpy.data.meshes.new('Gnome')
points = np.concatenate(corners)
mesh.from_pydata(points.tolist(), [], faces)
mesh.polygons.foreach_set('use_smooth', [True] * len(faces))
layer = mesh.uv_layers.new(name='UV')
layer.data.foreach_set('uv', np.array(laid, np.float32).ravel())
# All of them out, whichever way each net was laid.
net = bmesh.new()
net.from_mesh(mesh)
bmesh.ops.recalc_face_normals(net, faces=net.faces)
net.to_mesh(mesh)
net.free()
gnome = bpy.data.objects.new('Gnome', mesh)
bpy.context.collection.objects.link(gnome)

look = bpy.data.materials.new('gnome')
look.use_nodes = True
nodes, links = look.node_tree.nodes, look.node_tree.links
shader = nodes['Principled BSDF']


def laid_picture(image, data):
    n = nodes.new('ShaderNodeTexImage')
    n.image = image
    if data:
        image.colorspace_settings.name = 'Non-Color'
    return n


links.new(laid_picture(picture('colour', colour ** .85, False), False).outputs['Color'], shader.inputs['Base Color'])
parts = nodes.new('ShaderNodeSeparateColor')
links.new(laid_picture(picture('rough', np.stack([np.ones_like(rough), rough, np.zeros_like(rough)], -1), True), True).outputs['Color'], parts.inputs['Color'])
links.new(parts.outputs['Green'], shader.inputs['Roughness'])
links.new(parts.outputs['Blue'], shader.inputs['Metallic'])
lean = nodes.new('ShaderNodeNormalMap')
links.new(laid_picture(picture('bumps', bumps * .5 + .5, True), True).outputs['Color'], lean.inputs['Color'])
links.new(lean.outputs['Normal'], shader.inputs['Normal'])
mesh.materials.append(look)

# --- Bones ---

BONES = [('hips', None, (0, 0, .28), (0, 0, .38)), ('spine', 'hips', (0, 0, .38), (0, 0, .56)), ('head', 'spine', (0, 0, .57), (0, 0, .74)),
         ('hat1', 'head', (0, .015, .79), (0, .035, .92)), ('hat2', 'hat1', (0, .035, .92), (0, .07, 1.05)), ('hat3', 'hat2', (0, .07, 1.05), (0, .12, 1.16)),
         ('beard', 'head', (0, -.14, .58), (0, -.17, .4))]
for side, name in ((1, 'L'), (-1, 'R')):
    BONES += [('arm.' + name, 'spine', (side * .115, .005, .52), (side * .2, -.005, .42)), ('hand.' + name, 'arm.' + name, (side * .2, -.005, .42), (side * .29, -.045, .28)),
              ('thigh.' + name, 'hips', (side * .07, 0, .27), (side * .076, 0, .16)), ('foot.' + name, 'thigh.' + name, (side * .076, 0, .16), (side * .08, -.02, .03))]
rig = bpy.data.objects.new('Rig', bpy.data.armatures.new('Rig'))
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode='EDIT')
for name, under, a, b in BONES:
    bone = rig.data.edit_bones.new(name)
    bone.head, bone.tail = a, b
    if under:
        bone.parent = rig.data.edit_bones[under]
bpy.ops.object.mode_set(mode='OBJECT')
gnome.parent = rig
gnome.modifiers.new('Rig', 'ARMATURE').object = rig
first = 0
for own, holds in zip(corners, held):
    for bone, much in holds.items():
        group = gnome.vertex_groups.get(bone) or gnome.vertex_groups.new(name=bone)
        for i in np.nonzero(much > .004)[0]:
            group.add([first + int(i)], float(much[i]), 'REPLACE')
    first += len(own)

gnome.shape_key_add(name='Basis')
for k in KEYS:
    key = gnome.shape_key_add(name=k)
    key.data.foreach_set('co', np.concatenate(moved[k]).astype(np.float32).ravel())
    key.value = 0

# --- Movements: how each bone is turned at a time, in degrees round x, y and z of the whole model ---


def mirror(name, x, y, z):
    return {name + '.L': (x, y, z), name + '.R': (x, -y, -z)}


def dance(t):
    # Hand in hand, two hops to the side: the whole goes twice in two seconds.
    a = t * TAU
    hop = abs(math.sin(a * 2))
    way = math.sin(a)
    side = math.cos(a * 2)
    return {**mirror('arm', 6, -47 - 6 * hop, 0), **mirror('hand', 0, -14 - 8 * hop, 0),
            'hips': (0, 5 * way, 0), 'spine': (3, 5 * way, 6 * way), 'head': (-4 + 5 * hop, -9 * way, -8 * way),
            'hat1': (-5 + 11 * hop, -11 * math.sin(a - .7), 0), 'hat2': (-4 + 14 * hop, -16 * math.sin(a - 1.2), 0), 'hat3': (-2 + 16 * hop, -20 * math.sin(a - 1.7), 0),
            'beard': (7 * hop, -9 * math.sin(a - .8), 0),
            'thigh.L': (-22 * max(side, 0), -13 * max(side, 0), 0), 'foot.L': (26 * max(side, 0), 0, 0), 'thigh.R': (-22 * max(-side, 0), 13 * max(-side, 0), 0), 'foot.R': (26 * max(-side, 0), 0, 0),
            'up': .035 * hop}, {'Smile': .75 + .25 * math.sin(a)}


def walk(t):
    a = t * TAU
    s = math.sin(a)
    return {'thigh.L': (-28 * s, 0, 0), 'thigh.R': (28 * s, 0, 0), 'foot.L': (30 * max(math.cos(a), 0), 0, 0), 'foot.R': (30 * max(-math.cos(a), 0), 0, 0),
            'arm.L': (26 * s, 12, 0), 'arm.R': (-26 * s, -12, 0), 'hand.L': (-18, 0, 0), 'hand.R': (-18, 0, 0),
            'hips': (4, 4 * math.cos(a), 5 * s), 'spine': (2, -5 * math.cos(a), -9 * s), 'head': (-4, 2 * math.cos(a), 5 * s),
            'hat1': (-4 + 5 * math.sin(2 * a), 5 * math.cos(a - .6), 0), 'hat2': (-5 + 7 * math.sin(2 * a - .6), 7 * math.cos(a - 1.1), 0), 'hat3': (-6 + 9 * math.sin(2 * a - 1.2), 9 * math.cos(a - 1.6), 0),
            'beard': (4 * math.sin(2 * a), 5 * math.cos(a - .8), 0), 'up': .014 * abs(math.cos(a))}, {}


def wave(t):
    a = t * TAU
    w = math.sin(a * 4)
    return {'arm.R': (0, 112, 0), 'hand.R': (0, 25 + 24 * w, 0), 'arm.L': (4, 10, 0), 'hand.L': (-8, 0, 0),
            'hips': (0, -2, 0), 'spine': (-2, -4 + math.sin(a), 0), 'head': (-7, 10 + 3 * math.sin(a), 0), 'hat1': (-6, 6 * math.sin(a * 4 - .8) * .5, 0), 'hat2': (-8, 5 * math.sin(a * 4 - 1.3), 0), 'hat3': (-9, 8 * math.sin(a * 4 - 1.8), 0),
            'beard': (0, -5, 0), 'up': 0}, {'Smile': 1}


def cheer(t):
    a = t * TAU
    hop = max(math.sin(a), 0)
    down = max(-math.sin(a), 0)
    return {**mirror('arm', -8, -104 - 14 * hop + 22 * down, 0), **mirror('hand', 0, -26 * hop, 0), 'hips': (3 * down, 0, 0), 'spine': (-6 * hop + 9 * down, 0, 0), 'head': (-12 * hop + 3 * down, 0, 0),
            'hat1': (12 * math.sin(a - 1), 0, 0), 'hat2': (17 * math.sin(a - 1.4), 0, 0), 'hat3': (22 * math.sin(a - 1.8), 0, 0), 'beard': (16 * math.sin(a - 1), 0, 0),
            **mirror('thigh', -14 * down + 6 * hop, -8 * hop, 0), **mirror('foot', 20 * down + 22 * hop, 0, 0), 'up': .19 * hop - .012 * down}, {'Smile': 1, 'Surprise': .7 * hop}


def stand(t):
    a = t * TAU
    return {**mirror('arm', 3, 9 - 1.5 * math.sin(a), 0), **mirror('hand', -12, 0, 0), 'hips': (0, 1.5 * math.sin(a), 0), 'spine': (1.2 * math.sin(a * 2), -1.5 * math.sin(a), 0), 'head': (2 * math.sin(a * 2 - .5), 2 * math.sin(a + 1), 9 * math.sin(a)),
            'hat1': (3 * math.sin(a * 2 - 1), 0, 0), 'hat2': (-6 + 4 * math.sin(a * 2 - 1.5), 0, 0), 'hat3': (-9 + 5 * math.sin(a * 2 - 2), 0, 0), 'beard': (2 * math.sin(a * 2 - 1), 0, 0), 'up': 0}, {'Smile': .15}


rig.animation_data_create()
keys = mesh.shape_keys
keys.animation_data_create()
for bone in rig.pose.bones:
    bone.rotation_mode = 'QUATERNION'
for name, frames, step, how in (('Dance', 48, 3, dance), ('Walk', 24, 2, walk), ('Wave', 48, 2, wave), ('Cheer', 24, 2, cheer), ('Stand', 96, 6, stand)):
    rig.animation_data.action = bpy.data.actions.new(name)
    keys.animation_data.action = bpy.data.actions.new(name + ' face')
    last = {}
    for frame in range(0, frames + 1, step):
        turns, face = how(frame / frames % 1)
        for bone in rig.pose.bones:
            x, y, z = (math.radians(d) for d in turns.get(bone.name, (0, 0, 0)))
            whole = (Matrix.Rotation(z, 3, 'Z') @ Matrix.Rotation(y, 3, 'Y') @ Matrix.Rotation(x, 3, 'X')).to_quaternion()
            own = bone.bone.matrix_local.to_quaternion()
            q = own.inverted() @ whole @ own
            if bone.name in last and q.dot(last[bone.name]) < 0:
                q.negate()
            last[bone.name] = q
            bone.rotation_quaternion = q
            bone.keyframe_insert('rotation_quaternion', frame=frame)
            if bone.name == 'hips':
                bone.location = own.inverted() @ Vector((0, 0, turns['up']))
                bone.keyframe_insert('location', frame=frame)
        for k in KEYS:
            keys.key_blocks[k].value = face.get(k, 0)
            keys.key_blocks[k].keyframe_insert('value', frame=frame)
    for data in (rig.animation_data, keys.animation_data):
        track = data.nla_tracks.new()
        track.name = name
        track.strips.new(name, 0, data.action)
        data.action = None
for bone in rig.pose.bones:
    bone.rotation_quaternion, bone.location = (1, 0, 0, 0), (0, 0, 0)
for k in KEYS:
    keys.key_blocks[k].value = 0
bpy.ops.export_scene.gltf(filepath=os.path.join(os.path.dirname(os.path.abspath(__file__)), 'gnome.glb'), export_format='GLB', export_merge_animation='NLA_TRACK', export_image_format='JPEG', export_jpeg_quality=88, export_force_sampling=False, export_optimize_animation_size=True)
print(len(points), 'points', len(faces) * 2, 'triangles')
