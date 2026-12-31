"""The seated kings of `kits/kings`, hewn out of round shapes that melt together, worn and broken.

    python kings.py ../../kits/kings            # about two minutes

Everything is measured on a man of 1.9 m, who sits with his seat at 0.52 and looks along z; the kit makes him as large as he is to be."""
import struct
import sys
import zlib

import fast_simplification
import numpy as np
from scipy.ndimage import map_coordinates
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from skimage.measure import marching_cubes

rng = np.random.default_rng(7)
LATTICE = rng.random((32, 32, 32)).astype(np.float32)


def noise(p, often, turn=0.0):
    """Soft noise from 0 to 1."""
    return map_coordinates(LATTICE, [(p[k] * often + turn * (k + 1) * 3.7) for k in range(3)], order=1, mode="grid-wrap")


def rough(p, often, turn=0.0):
    return noise(p, often, turn) * .57 + noise(p, often * 2.1, turn + 1) * .29 + noise(p, often * 4.3, turn + 2) * .14


def step(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


# --- Shapes: how far a place is from each ---

def egg(p, at, size):
    q = [(p[k] - at[k]) / size[k] for k in range(3)]
    k0 = np.sqrt(q[0] ** 2 + q[1] ** 2 + q[2] ** 2) + 1e-6
    k1 = np.sqrt(sum((q[k] / size[k]) ** 2 for k in range(3))) + 1e-6
    return k0 * (k0 - 1) / k1


def limb(p, a, b, ra, rb, flat=None):
    """From a to b, as thick as `ra` there and `rb` here. `flat` presses it together along one way."""
    a, b = np.array(a, float), np.array(b, float)
    e = b - a
    t = np.clip(sum((p[k] - a[k]) * e[k] for k in range(3)) / (e @ e), 0, 1)
    q = [p[k] - a[k] - t * e[k] for k in range(3)]
    if flat is not None:
        way, much = np.array(flat[0], float), flat[1]
        way /= np.linalg.norm(way)
        along = sum(q[k] * way[k] for k in range(3))
        q = [q[k] + way[k] * along * (1 / much - 1) for k in range(3)]
    return np.sqrt(q[0] ** 2 + q[1] ** 2 + q[2] ** 2) - (ra + (rb - ra) * t)


def box(p, at, half, soft=.01):
    q = [np.abs(p[k] - at[k]) - half[k] + soft for k in range(3)]
    return np.sqrt(sum(np.maximum(v, 0) ** 2 for v in q)) + np.minimum(np.maximum(np.maximum(q[0], q[1]), q[2]), 0) - soft


def melt(a, b, k):
    h = np.maximum(k - np.abs(a - b), 0) / k
    return np.minimum(a, b) - h * h * k / 4


def cut(a, b, k):
    return -melt(-a, b, k)


def turned(p, at, about, by):
    """The places as they are for something turned `by` round the axis `about` through `at`."""
    c, s = np.cos(by), np.sin(by)
    q = [p[k] - at[k] for k in range(3)]
    i, j = [(1, 2), (2, 0), (0, 1)][about]
    out = list(q)
    out[i], out[j] = c * q[i] + s * q[j], c * q[j] - s * q[i]
    return [out[k] + at[k] for k in range(3)]


def folds(x, sharp=1.0):
    """Cloth in folds: round backs with narrow valleys between them, from 0 to 1."""
    return ((np.sqrt(np.sin(x * np.pi) ** 2 + .02) - .1414) / .87) ** (.8 * sharp)


# --- A head, with its middle at 0 and a chin at -0.125 ---

def head_of(p, bearded=True, hood=False, old=1.0):
    x, y, z = p
    s = [np.abs(x), y, z]
    d = egg(p, (0, .028, -.012), (.079, .104, .1))
    d = melt(d, egg(p, (0, -.045, .022), (.058, .075, .066)), .05)
    d = melt(d, egg(p, (0, -.106, .062), (.03, .019, .021)), .03)             # the chin
    d = melt(d, egg(s, (.05, -.012, .056), (.024, .018, .024)), .03)            # the cheekbones
    d = melt(d, limb(s, (.0, .033, .091), (.056, .031, .063), .0125, .0095), .016)  # the brow
    d = cut(d, egg(s, (.033, .008, .098), (.021, .0155, .021)), .014)           # the sockets
    lid = egg(s, (.032, .0075, .0665), (.0185, .0145, .0165))
    d = np.minimum(d, lid)
    d = np.maximum(d, -(np.abs(s[1] - .0035 + 6 * (s[0] - .032) ** 2) + np.maximum(np.abs(s[0] - .032) - .016, 0) - .0013 + np.maximum(.07 - z, 0)))
    d = melt(d, limb(p, (0, .026, .09), (0, -.026, .117), .0085, .0125), .012)   # the nose
    d = melt(d, egg(s, (.0105, -.031, .1), (.0095, .008, .0115)), .007)
    d = melt(d, limb(s, (0, -.0585, .0955), (.024, -.0635, .079), .0072, .0035), .005)  # the lips
    d = melt(d, limb(s, (0, -.0735, .0925), (.019, -.0705, .08), .0084, .0045), .005)
    d = np.maximum(d, -(np.abs(y + .0665 - 1.5 * x * x) + np.maximum(s[0] - .024, 0) - .0016))
    d = cut(d, limb(s, (.021, -.036, .097), (.036, -.062, .081), .0012, .0016), .008)    # lines from the nose down
    for j, b in enumerate((.058, .069, .08)):                                        # and over the brow
        d += .0011 * old * np.exp(-((y - b - .002 * np.sin(x * 60 + j)) / .0022) ** 2) * (s[0] < .05) * (z > .02)
    d = melt(d, limb(s, (.079, .018, -.014), (.077, -.022, -.004), .012, .0085, ((1, 0, .3), .55)), .008)  # the ears
    neck = limb(p, (0, -.07, -.02), (0, -.27, -.045), .058, .078)
    d = melt(d, neck, .03)
    # The hair falls back over the ears and down to the shoulders.
    turn = np.arctan2(x, z + .02)
    if not hood:
        hair = egg(p, (0, .04, -.024), (.092, .108, .108))
        fall = limb(s, (.07, .0, -.045), (.105, -.24, -.05), .05, .062, ((1, 0, 0), .7))
        back = egg(p, (0, -.11, -.075), (.115, .17, .062))
        hair = melt(melt(hair, fall, .03), back, .05)
        face = np.maximum(limb(s, (0, .03, .12), (0, -.2, .15), .067, .1), -(z - .005))
        hair = np.maximum(hair, -limb(p, (0, .018, .1), (0, -.2, .12), .068, .078))
        lock = folds(turn * 5.5 + 1.6 * noise(p, 14) + 2.2 * np.sin(y * 22 + 2 * s[0] * 30) * .25)
        fine = folds(turn * 17 + 3 * noise(p, 22) + np.sin(y * 34) * .5)
        hair -= .0085 * lock + .0028 * fine - .004
        d = melt(d, hair, .006)
    if bearded:
        beard = melt(egg(p, (0, -.115, .048), (.068, .062, .052)), limb(p, (0, -.13, .055), (0, -.33, .075), .05, .02, ((0, 0, 1), .75)), .05)
        beard = melt(beard, limb(s, (.066, -.02, .012), (.044, -.1, .05), .014, .026), .03)
        beard = np.maximum(beard, -egg(p, (0, -.067, .1), (.024, .0125, .03)))
        wave = x * 30 + 1.1 * np.sin(y * 34 + 40 * s[0] * np.sign(x)) + 1.5 * noise(p, 16)
        beard -= .0085 * folds(wave) + .003 * folds(wave * 3.1) - .004
        tash = limb(s, (.004, -.047, .099), (.04, -.079, .08), .0082, .005)
        tash -= .002 * folds(s[0] * 90 - y * 60)
        d = np.minimum(melt(d, beard, .005), tash)
    return d


def crown_of(p, wide=.099, points=9):
    """A broad band with leaves that stand up, and a stone in each."""
    x, y, z = p
    z = (z + .015) / 1.1
    r, a = np.sqrt(x * x + z * z), np.arctan2(x, z)
    out = r - (wide + .09 * np.maximum(y - .06, 0))
    band = np.maximum(np.abs(out) - .009, np.abs(y - .075) - .023)
    for b in (.054, .096):
        band = np.minimum(band, np.sqrt(out ** 2 * .6 + (y - b) ** 2) - .0085)
    part = 2 * np.pi / points
    w = (a + part * 40.5) % part - part / 2
    tall = np.where(np.round((a + part * 40) / part) % 2 == 0, .108, .075)
    up = (y - .092) / tall
    leaf = np.abs(w) * wide - .031 * np.clip(1 - up, 0, 1) ** .6 * (.62 + .5 * np.sin(np.clip(up, 0, 1) * 5.2 + .4) ** 2)
    leaves = np.maximum(np.maximum(leaf, np.abs(out) - .0075 + .004 * up), .09 - y)
    stone = np.sqrt((w * wide) ** 2 + (y - .075) ** 2 + (out - .009) ** 2) - .0115
    return np.minimum(np.minimum(band, leaves * .8), stone)


# --- Who sits there ---

def hand(p, at, way, side, down=.0):
    """A hand that lies over something, its fingers along `way`."""
    way = np.array(way, float) / np.linalg.norm(way)
    across = np.cross(way, (0, 1, 0))
    across /= np.linalg.norm(across)
    at = np.array(at, float)
    low = np.array((0, -1, 0))
    d = limb(p, at - way * .035, at + way * .035, .034, .04, ((0, 1, 0), .5))
    for j in range(4):
        a = at + way * .05 + across * (j - 1.5) * .0215
        b = a + way * (.046 - .005 * abs(j - 1.4)) + low * (.006 + down)
        c = b + way * .025 + low * (.036 + down)
        d = melt(d, np.minimum(limb(p, a, b, .0125, .0118), limb(p, b, c, .0118, .0095)), .007)
    a = at + across * side * .035 - way * .01
    return melt(d, limb(p, a, a + way * .055 + across * side * .02 + low * .012, .0145, .0105), .012)


def king(p, kind):
    x, y, z = p
    s = [np.abs(x), y, z]
    warp = noise(p, 5, kind) - .5
    # The body under it.
    d = egg(p, (0, .72, -.02), (.215, .2, .16))
    d = melt(d, egg(p, (0, 1.03, -.03), (.215, .24, .145)), .12)
    d = melt(d, limb(s, (.05, 1.24, -.05), (.225, 1.185, -.045), .075, .078), .08)
    # Thighs and shins, and the robe between them.
    d = melt(d, limb(s, (.115, .625, .02), (.175, .62, .47), .12, .098), .09)
    legs = limb(s, (.175, .6, .485), (.165, .13, .5), .095, .1)
    robe = box(p, (0, .33, .41), (.235, .31, .115), .08)
    robe = melt(robe, limb(s, (.21, .52, .4), (.255, .06, .42), .07, .13), .1)
    lower = melt(legs, robe, .1)
    below = step(.62, .1, y)
    # It hangs in long folds down from the knees, and in deep bows between them.
    long = folds(x * 13 + 1.5 * warp + .9 * np.sin(y * 3.4 + kind), 1.3)
    between = step(.17, .05, s[0]) * step(.12, .5, y)
    bows = folds((y - 2.6 * x * x) * 11 + .8 * warp)
    lower -= (.038 * long * (.25 + .75 * below) * (1 - .7 * between) + .024 * bows * between - .02) * step(.2, .42, z + .3 * below)
    d = melt(d, lower, .05)
    # Feet that come out under the hem.
    d = np.minimum(d, melt(limb(s, (.15, .045, .52), (.165, .035, .665), .052, .04, ((0, 1, 0), .8)), box(s, (.16, .008, .6), (.06, .018, .12), .012), .02))
    # Folds over the lap, from hip to knee.
    lap = step(.55, .68, y) * step(.0, .1, z) * step(.42, .3, z)
    d -= lap * .017 * folds(z * 12 + s[0] * 9 + 1.4 * warp)
    # The shirt: gathered at the belt, in folds up over the chest.
    chest = step(.8, .86, y) * step(1.24, 1.1, y) * step(-.02, .06, z)
    d -= chest * .011 * folds(x * (19 - 9 * (y - .8)) + 1.2 * warp)
    belt = np.maximum(np.abs(d - .008) - .014, np.maximum(np.abs(y - .8 + .12 * np.maximum(z, 0)) - .028, z - .2))
    d = np.minimum(d, belt)
    d = np.minimum(d, egg(p, (0, .785, .158), (.04, .036, .022)))
    # A cloak over the shoulders and down on both sides of the seat.
    cloak = melt(limb(s, (.0, 1.2, -.11), (.25, 1.13, -.085), .1, .105), limb(s, (.26, 1.1, -.1), (.37, .1, .02), .1, .17, ((1, 0, .2), .72)), .1)
    cloak = melt(cloak, box(p, (0, .6, -.2), (.3, .6, .07), .06), .1)
    fan = np.arctan2(s[0] - .02, 1.45 - y)
    along = (fan * 15 + z * 7 * step(1.2, .3, y) + 1.5 * warp)
    cloak -= .03 * folds(along, 1.2) * step(1.29, 1.0, y) * (.5 + .5 * step(1.1, .3, y)) - .012
    cloak = np.maximum(cloak, -np.maximum(np.maximum(.0 - z, y - 1.2), s[0] - (.17 + .13 * step(1.1, .5, y))))
    d = np.minimum(d, cloak + .001)
    d = np.minimum(d, melt(limb(s, (.085, 1.262, .035), (.0, 1.17, .125), .022, .016), egg(p, (0, 1.165, .13), (.03, .03, .018)), .02))   # its clasp
    # The arms: wide sleeves that hang from them.
    def arm(side, elbow, wrist, d):
        q = [p[0] * side, p[1], p[2]]
        upper = limb(q, (.25, 1.15, -.04), elbow, .085, .075)
        lower_ = limb(q, elbow, wrist, .075, .05)
        e, w = np.array(elbow), np.array(wrist)
        sleeve = limb(q, e * .6 + w * .4 + (0, -.035, 0), w * .86 + e * .14 + (0, -.075, 0), .06, .07, ((1, 0, 0), .55))
        a = melt(melt(upper, lower_, .05), sleeve, .06)
        a -= .014 * folds((q[1] * .8 + q[2] * .9 + q[0] * .4) * 14 + 1.5 * warp) - .004
        a = np.minimum(a, np.maximum(limb(q, w * .93 + e * .07, w, .056, .056), -limb(q, w, w + (w - e), .038, .038)))
        return melt(d, a, .02)

    if kind == 0:
        # He holds a wide bowl in his lap, where a fire once burned.
        d = arm(1, (.335, .87, .05), (.185, .775, .3), d)
        d = arm(-1, (.335, .87, .05), (.185, .775, .3), d)
        r = np.sqrt(x * x + (z - .33) ** 2)
        bowl = np.maximum(np.sqrt(r ** 2 + ((y - .93) * 1.25) ** 2) - .205, y - .875)
        bowl = np.maximum(bowl, -(np.sqrt(r ** 2 + ((y - .945) * 1.3) ** 2) - .185))
        rim = np.sqrt((r - .198) ** 2 + (y - .872) ** 2) - .014
        foot = np.maximum(r - .085, np.abs(y - .715) - .03)
        d = np.minimum(d, np.minimum(np.minimum(bowl, rim), foot))
        for side in (1, -1):
            q = [x * side, y, z]
            d = np.minimum(d, hand(turned(q, (.19, .79, .33), 2, -.75), (.19, .79, .33), (-.12, -.1, 1), -1, .0))
    if kind == 1:
        # One hand on his knee; the other arm has fallen, and so has his head.
        d = arm(1, (.35, .86, .1), (.2, .755, .4), d)
        d = np.minimum(d, hand(p, (.187, .737, .475), (-.03, -.16, 1), -1, .012))
        d = arm(-1, (.345, .88, .06), (.22, .76, .36), d)
        crack = np.minimum(-(x + .2), (1.02 + .35 * (z - .1) - .1 * rough(p, 9) - y)) + .05 * (rough(p, 12, 3) - .5)
        lost = np.minimum(crack, z + .02 * rough(p, 15) - .055)
        inside = egg(p, (0, .72, -.02), (.215, .2, .16))
        there = np.maximum(-lost, -(s[0] - .19 - .02 * rough(p, 18)))
        gone = np.maximum(np.maximum(.175 - (-x), z * -1 + .06), np.maximum(y - 1.06, .735 - y)) + .045 * (rough(p, 11, 5) - .5)
        d = np.maximum(d, -gone)
        d = np.minimum(d, melt(limb(s, (.115, .625, .02), (.175, .62, .47), .118, .096), 1e3 + 0 * x, .01))
        stump = limb(p, (0, 1.2, -.05), (0, 1.45, -.02), .085, .072)
        d = melt(d, stump, .04)
        d = np.maximum(d, (y - 1.355 - .35 * x + .25 * z + .07 * (rough(p, 10, 8) - .5)) * .85)
    if kind == 2:
        # Hooded and bent: both hands on a staff that stands between the knees.
        staff = np.minimum(limb(p, (0, .0, .69), (0, 1.03, .4), .021, .019), egg(p, (0, 1.055, .392), (.044, .044, .044)))
        d = np.minimum(d, staff)
        d = arm(1, (.33, .88, .1), (.09, .935, .375), d)
        d = arm(-1, (.33, .86, .1), (.09, .855, .4), d)
        d = np.minimum(d, hand(turned(p, (.03, .955, .425), 2, .35), (.035, .955, .425), (-1, -.1, .22), -1, .0))
        d = np.minimum(d, hand(turned(p, (-.03, .875, .447), 2, -.35), (-.035, .875, .447), (1, -.1, .22), 1, .0))
    return d


SIT = {0: (0, 1.485, .012, .06), 2: (0, 1.45, .075, .33)}


def seated_head(p, kind):
    """His head where it sits, bent forward a little."""
    a = SIT[kind]
    q = turned(p, (0, a[1] - .18, a[2] - .05), 0, a[3])
    q = [q[0], q[1] - a[1], q[2] - a[2]]
    if kind == 0:
        d = head_of(q)
        return np.minimum(d, crown_of(q))
    d = head_of(q, bearded=True, hood=True)
    # A deep hood round the face, that goes over into the cloak, and a plain ring over it.
    sx = np.abs(q[0])
    out = melt(egg(q, (0, .03, -.03), (.125, .145, .145)), limb([sx, q[1], q[2]], (.045, -.05, -.03), (.12, -.25, -.06), .085, .1), .08)
    out = melt(out, limb(q, (0, .1, .06), (0, .075, .135), .07, .035), .06)
    into = melt(egg(q, (0, -.005, .08), (.088, .125, .15)), limb(q, (0, -.08, .1), (0, -.3, .16), .085, .06), .05)
    turn = np.arctan2(sx, q[2] + .06)
    out -= .012 * folds(turn * 4.6 + 2.2 * q[1] + 1.2 * noise(p, 7)) * step(.1, -.12, q[1]) - .003
    out = cut(out, into, .018)
    d = np.minimum(d, out)
    ring = [q[0], q[1] - .035, q[2] + .012]
    return np.minimum(d, crown_of(ring, .128, 7))


def throne(p, kind):
    x, y, z = p
    s = np.abs(x)
    d = box(p, (0, .235, -.07), (.43, .275, .36), .012)
    d = np.minimum(d, box(p, (0, .03, .2), (.47, .075, .56), .012))          # what his feet stand on
    d = np.minimum(d, box([s, y, z], (.425, .39, -.05), (.05, .3, .33), .015))  # its sides
    back = box(p, (0, .75, -.36), (.4, .75, .085), .015)
    top = np.sqrt(x * x + np.maximum(y - 1.38, 0) ** 2 * 1.4) - .4
    back = np.maximum(np.minimum(back, box(p, (0, 1.4, -.36), (.4, .5, .07), .015)), np.where(y > 1.38, top, -1))
    rim = np.maximum(np.abs(np.where(y > 1.38, top, s - .4) + .035) - .03, np.abs(z + .34) - .11)
    back = np.minimum(back, np.maximum(rim, y - 1.9))
    d = np.minimum(d, back)
    # Panels sunk into the sides, and a row of pointed arches along the foot.
    sunk = np.maximum(np.maximum(np.abs(np.abs(z + .05) - .15) - .11, np.abs(y - .4) - .2), .452 - s)
    d = np.maximum(d, -sunk)
    if kind == 1:
        d = np.maximum(d, y - 1.5 - .5 * x + .2 * (rough(p, 7, 4) - .5))
    if kind == 2:
        d = np.maximum(d, y - 1.74 + .6 * x + .2 * (rough(p, 7, 6) - .5))
    return d


def worn(p, d, often, much, turn):
    """Rain and frost: edges go round, small bits are gone, and a few large ones."""
    d = d + much * (rough(p, often, turn) - .5) * 1.1
    bite = rough(p, often * .45, turn + 9)
    return d + much * 5 * np.maximum(bite - .7, 0) / .3


def grid(low, high, cell):
    n = [int(np.ceil((high[k] - low[k]) / cell)) + 1 for k in range(3)]
    return [a.astype(np.float32) for a in np.meshgrid(*[low[k] + cell * np.arange(n[k]) for k in range(3)], indexing="ij")]


def mesh(shape, low, high, cell, faces, all_round=None):
    """The walls of a shape, with how each corner faces and how open it is to the sky and all round."""
    d = shape(grid(low, high, cell)).astype(np.float32)
    at, f, _, _ = marching_cubes(d, 0, spacing=(cell,) * 3)
    at = at + np.array(low)
    keep = min(faces / len(f), 1)
    at, f = fast_simplification.simplify(at.astype(np.float32), f.astype(np.int64), target_reduction=1 - keep, agg=3)
    # Crumbs that hang in the air are left out.
    of = connected_components(coo_matrix((np.ones(len(f) * 2), (np.r_[f[:, 0], f[:, 1]], np.r_[f[:, 1], f[:, 2]])), shape=(len(at),) * 2), directed=False)[1]
    f = f[np.bincount(of[f[:, 0]])[of[f[:, 0]]] > len(f) / 50]
    used, f = np.unique(f, return_inverse=True)
    at, f = at[used], f.reshape(-1, 3)
    whole = all_round or shape
    P = [at[:, k].astype(np.float32) for k in range(3)]
    h = cell * .8
    side = np.stack([shape([P[j] + (h if j == k else 0) for j in range(3)]) - shape([P[j] - (h if j == k else 0) for j in range(3)]) for k in range(3)], 1)
    side /= np.linalg.norm(side, axis=1, keepdims=True) + 1e-9
    # Which way the faces go round is told by how they face.
    n = np.cross(at[f[:, 1]] - at[f[:, 0]], at[f[:, 2]] - at[f[:, 0]])
    if (n * side[f[:, 0]]).sum() < 0:
        f = f[:, ::-1]
    shut, weight = np.zeros(len(at)), 0
    for far, w in ((.012, 1), (.03, 1), (.07, 1), (.15, .9), (.3, .7)):
        for lean in (0, .55):
            q = [P[k] + side[:, k] * far * (1 - lean * .4) + (far * lean if k == 1 else 0) for k in range(3)]
            shut += w * np.clip(1 - whole(q) / (far * .85), 0, 1)
            weight += w
    return at, side, np.clip(1 - shut / weight, 0, 1) ** 1.2, f


def packed(parts):
    """name, how many corners and faces, then the places in 1/16384 (three i16), how they face (three i8) and how open (u8), and the faces (u16)."""
    out = [struct.pack("<I", len(parts))]
    for name, (at, side, open_, f) in parts.items():
        out.append(name.encode().ljust(8, b" ") + struct.pack("<II", len(at), len(f)))
        out.append(np.round(at * 16384).astype("<i2").tobytes())
        out.append(np.round(side * 127).astype("i1").tobytes())
        out.append(np.round(open_ * 255).astype("u1").tobytes())
        out.append(np.zeros((-len(at) * 10) % 4, "u1").tobytes())
        out.append(f.astype("<u2").tobytes())
        out.append(b"\0" * (len(f) * 6 % 4))
    return b"".join(out)


# --- What they sit in: a hall that has lost its roof ---

ROW = .064  # how high a course of stones is


def laid(p, d, long=.115, deep=.0042, turn=0):
    """Joints between the stones, and stones that have moved a little each for itself."""
    x, y, z = p
    row = np.floor(y / ROW)
    up = np.abs(y / ROW - row - .5)
    at = (x + z) / long + .5 * (row % 2) + .13 * np.sin(row * 12.9 + turn)
    along = np.abs(at - np.floor(at) - .5)
    gap = np.maximum(step(.5 - .055, .5, up), step(.5 - .035, .5, along))
    own = np.modf(np.sin(row * 78.2 + np.floor(at) * 37.7 + turn) * 437.5)[0]
    return d + deep * gap + .0035 * own


def opening(x, y, half, spring):
    """A pointed arch: how far a place is from the edge of its opening, below 0 inside."""
    r = half * 1.62
    bow = np.sqrt((np.abs(x) + r - half) ** 2 + np.maximum(y - spring, 0) ** 2) - r
    return bow


SPAN, SPRING = .36, .64


def arch(p, kind):
    """Two piers and what goes over them. 0 stands but for its crown, and of 1 one side has fallen."""
    x, y, z = p
    hole = opening(x, y, SPAN, SPRING)
    wall = np.maximum(np.maximum(np.abs(x) - .5, np.abs(z) - .072), -hole)
    wall = laid(p, wall, turn=kind)
    # Rings that step out round the opening, and shafts that carry them.
    ring = np.minimum(np.sqrt((hole - .018) ** 2 + (np.abs(z) - .074) ** 2) - .017, np.sqrt((hole + .002) ** 2 + (np.abs(z) - .04) ** 2) - .02)
    ring = np.where(y > SPRING, ring, 9)
    s = np.abs(x)
    shaft = np.minimum(np.sqrt((s - SPAN - .012) ** 2 + (np.abs(z) - .062) ** 2) - .027, np.sqrt((s - SPAN) ** 2 + z ** 2) - .024)
    shaft = np.maximum(shaft, y - SPRING)
    # Each has a head with leaves on it and a foot of two rolls.
    head = np.maximum(np.maximum(s - .53, SPAN - .058 - s), np.abs(z) - .118)
    flare = .042 * (1 - step(SPRING - .1, SPRING - .01, y))
    leaf = .009 * folds((x + z) * 26) * step(SPRING - .11, SPRING - .05, y) * step(SPRING, SPRING - .03, y)
    head = np.maximum(head + flare - leaf, np.abs(y - SPRING + .045) - .055)
    foot = np.maximum(np.maximum(np.maximum(s - .54, SPAN - .06 - s), np.abs(z) - .125) + .02 * step(.03, .1, y), y - .11)
    d = np.minimum(np.minimum(melt(wall, ring, .006), melt(shaft, 9 + 0 * x, .01)), np.minimum(head, foot))
    # A cornice where the roof once lay, and over it nothing but the lowest stones of the next floor.
    d = np.minimum(d, np.maximum(np.maximum(np.abs(x) - .505, np.abs(z) - .098 + .5 * np.maximum(1.165 - y, 0)), np.abs(y - 1.165) - .02))
    jag = .11 * (rough(p, 5.2, 3 + kind) - .5) + .035 * (np.floor(noise(p, 11, kind) * 4) / 4 - .4)
    if kind == 0:
        top = 1.27 - .22 * step(-.1, .5, x) - jag * 2.0
    else:
        top = np.where(x < -.02, 1.24 + 1.3 * (x + .02) * step(-.3, 0, x) * 0 - .9 * np.maximum(x + .33, 0), .47 + .5 * np.maximum(x - .3, 0)) - jag * 1.8
    return np.maximum(d, (y - top) * .75)


def wall_of(p, kind):
    """The wall behind: a blind arch between two flat pillars, and a broken top."""
    x, y, z = p
    d = np.maximum(np.abs(x) - .5, np.abs(z) - .07)
    hole = opening(x, y, .3, .72)
    d = np.maximum(d, -np.maximum(np.maximum(hole, .025 - z), .16 - y))
    d = laid(p, d, turn=5 + kind)
    d = np.minimum(d, np.sqrt((hole - .012) ** 2 + (z - .072) ** 2) - .015 + 9 * (y < .16))
    d = np.minimum(d, np.maximum(np.maximum(np.abs(np.abs(x) - .43) - .05, np.abs(z - .06) - .05), y - 1.3))
    d = np.minimum(d, np.maximum(np.maximum(np.abs(x) - .505, np.abs(z) - .1), np.abs(y - .13) - .024))
    d = np.minimum(d, np.maximum(np.maximum(np.abs(x) - .505, np.abs(z) - .105), np.abs(y - 1.31) - .022))
    jag = .3 * (rough(p, 3.4, 11 + kind) - .5) + .05 * (np.floor(noise(p, 11, kind + 3) * 4) / 4 - .4)
    return np.maximum(d, (y - (1.36 if kind == 0 else 1.02 + .55 * x) - jag) * .75)


def stairs(p):
    """Forty steps, worn hollow in the middle, between two low walls. It goes up along -z."""
    x, y, z = p
    n = 40
    t = np.clip(-z / 1.22, 0, 1)
    k = np.floor(t * n)
    hollow = .006 * np.exp(-(x / .2) ** 2) + .004 * rough(p, 9)
    high = (k + 1) / n * .565 - hollow
    nose = np.maximum(y - high, 0 * y - .02)
    d = np.maximum(np.maximum(nose * .75, np.abs(x) - .52), np.maximum(-1.24 - z, z - .0))
    d = np.maximum(d, -(y + .14 - .565 * t))
    cheek = np.maximum(np.maximum(np.abs(np.abs(x) - .57) - .06, y - .565 * t - .075), np.maximum(-1.25 - z, z - .05))
    cheek = np.maximum(cheek, -(y + .16 - .565 * t))
    post = box([np.abs(x), y, z], (.57, .06, .06), (.075, .16, .075), .01)
    return np.minimum(np.minimum(d, laid(p, cheek, .16)), post)


def paving(p):
    """A square of the floor: large slabs, sunk and tilted each for itself, and a few that are gone."""
    x, y, z = p
    a, b = x / .125 + .35 * np.sin(np.floor(z / .125) * 2.3), z / .125
    i, j = np.floor(a), np.floor(b)
    own = np.modf(np.abs(np.sin(i * 127.1 + j * 311.7)) * 43758.5)[0]
    other = np.modf(np.abs(np.sin(i * 269.5 + j * 183.3)) * 43758.5)[0]
    edge = np.minimum(.5 - np.abs(a - i - .5), .5 - np.abs(b - j - .5)) * .125
    high = .0055 * (own - .5) + (a - i - .5) * .009 * (other - .5) + (b - j - .5) * .009 * (own - .5) - np.where(own > .9, .06, 0)
    crack = np.where(other > .7, np.abs((a - i - .5) * .8 + (b - j - .5) * (own * 2 - 1) + .12 * (rough(p, 12) - .5)), 1)
    top = y - high + .03 * step(.007, 0, edge) + .012 * step(.03, 0, crack)
    return np.maximum(np.maximum(top * .7, -.045 - y), np.maximum(np.abs(x) - .5, np.abs(z) - .5))


def block(p, kind):
    size = ((.075, .042, .05), (.05, .05, .045), (.11, .036, .06))[kind]
    d = box(p, (0, 0, 0), size, .008)
    d = np.maximum(d, (p[0] * .7 + p[1] * .6 + p[2] * .4 - .062 + .03 * (rough(p, 14, kind) - .5)))
    return d + .012 * (rough(p, 17, kind) - .5)


def drum(p):
    """A piece of a pier that lies down: shafts round a core."""
    x, y, z = p
    a = np.arctan2(y, x)
    d = np.sqrt(x * x + y * y) - .085 - .014 * folds(a / np.pi * 4)
    return np.maximum(d, np.abs(z + .3 * x * .3) - .13 + .03 * (rough(p, 12, 6) - .5))


def climbing(shape, low, high, roots, count, seed):
    """Creepers that climb up over a shape from its foot: thin stems, and leaves along them. Corners, facings and faces."""
    r = np.random.default_rng(seed)
    at, side, f = [], [], []

    def grade(q, h=.004):
        P = [np.array([q[k]], np.float32) for k in range(3)]
        g = np.array([(shape([P[j] + (h if j == k else 0) for j in range(3)]) - shape([P[j] - (h if j == k else 0) for j in range(3)]))[0] for k in range(3)])
        return g / (np.linalg.norm(g) + 1e-9), shape(P)[0]

    for root in roots:
        for _ in range(count):
            q = np.array(root, float) + r.normal(0, (.05, .01, .03))
            way = np.array((r.normal(0, .35), 1, r.normal(0, .2)))
            last = None
            for n in range(int(r.integers(25, 95))):
                g, far = grade(q)
                q = q - g * (far - .0035)
                if q[1] > high or np.abs(far) > .08:
                    break
                way = way + r.normal(0, .33, 3) + (0, .12, 0)
                way -= g * (way @ g)
                way /= np.linalg.norm(way) + 1e-9
                # The stem: a flat band.
                over = np.cross(way, g)
                w = .0022 * (1 - n / 110)
                k = len(at)
                at += [q - over * w, q + over * w]
                side += [g, g]
                if last is not None:
                    f += [(last, last + 1, k), (k, last + 1, k + 1)]
                last = k
                for _ in range(2 + (r.random() < .5)):
                    a = r.uniform(0, 6.28)
                    out = way * np.cos(a) + over * np.sin(a)
                    size = r.uniform(.007, .0165)
                    n_ = g + r.normal(0, .45, 3) + (0, .25, 0)
                    n_ /= np.linalg.norm(n_)
                    out = out - n_ * (out @ n_) + (0, -.25, 0)
                    out /= np.linalg.norm(out)
                    wide = np.cross(out, n_)
                    c = q + g * r.uniform(.003, .012) + r.normal(0, .009, 3)
                    k = len(at)
                    at += [c, c + out * size * .45 + wide * size * .52 - n_ * size * .12, c + out * size * 1.25, c + out * size * .45 - wide * size * .52 - n_ * size * .12]
                    side += [n_] * 4
                    f += [(k, k + 1, k + 2), (k, k + 2, k + 3)]
                q = q + way * .012
    return np.array(at), np.array(side), np.ones(len(at)) * .999, np.array(f)


def all_of(quick=False):
    parts = {}
    c = .016 if quick else .0085
    for kind, name in enumerate(("bowl", "fallen", "hooded")):
        body = lambda p, k=kind: worn(p, np.minimum(king(p, k), throne(p, k)), 13, .009, k * 5)
        both = body if kind == 1 else (lambda p, k=kind, b=body: np.minimum(b(p), seated_head(p, k)))
        parts[name] = mesh(body, (-.56, -.06, -.5), (.56, 1.96, .84), c, 12000 if quick else 42000, both)
        if kind != 1:
            top = lambda p, k=kind: worn(p, seated_head(p, k), 20, .0035, k * 3 + 1)
            a = SIT[kind]
            parts[name + "2"] = mesh(top, (-.24, a[1] - .36, a[2] - .25), (.24, a[1] + .31, a[2] + .3), c * .47, 9000 if quick else 22000, both)
    # The head that fell: younger, without a beard, its crown half gone.
    def lost(p):
        d = np.minimum(head_of(p, bearded=False, old=.3), np.maximum(crown_of(p), .5 * p[0] + p[1] - .12 + .05 * rough(p, 14)))
        d = np.maximum(d, (-.17 - p[1] + .2 * p[0] + .06 * (rough(p, 12, 2) - .5)) * .9)
        return worn(p, d, 20, .0045, 4)
    parts["head"] = mesh(lost, (-.2, -.26, -.2), (.2, .24, .2), c * .47, 9000 if quick else 22000)
    few = 4 if quick else 1
    for kind, name in enumerate(("arch", "halfarch")):
        shape = lambda p, k=kind: worn(p, arch(p, k), 15, .006, 20 + k)
        parts[name] = mesh(shape, (-.58, -.02, -.16), (.58, 1.36, .16), c * .75, 28000 // few)
        parts["ivy" + str(kind)] = climbing(shape, 0, 1.2, [(-.44, .02, .1), (.45, .02, -.1)] if kind == 0 else [(-.44, .02, -.1), (-.36, .02, .06), (.45, .02, .09)], 13, 3 + kind)
    for kind, name in enumerate(("wall", "lowwall")):
        parts[name] = mesh(lambda p, k=kind: worn(p, wall_of(p, k), 15, .006, 30 + k), (-.53, -.02, -.13), (.53, 1.6, .15), c * .8, 18000 // few)
    parts["stairs"] = mesh(lambda p: worn(p, stairs(p), 17, .004, 41), (-.68, -.2, -1.28), (.68, .68, .16), c * .8, 26000 // few)
    parts["paving"] = mesh(lambda p: worn(p, paving(p), 21, .003, 42), (-.52, -.05, -.52), (.52, .03, .52), c * .55, 16000 // few)
    for k in range(3):
        parts["block" + str(k)] = mesh(lambda p, k=k: block(p, k), (-.13, -.08, -.08), (.13, .08, .08), .0045, 900)
    parts["drum"] = mesh(lambda p: worn(p, drum(p), 15, .006, 43), (-.13, -.13, -.18), (.13, .13, .18), .006, 3000)
    return parts


if __name__ == "__main__":
    parts = all_of()
    data = packed(parts)
    open(sys.argv[1] + "/kings.bin", "wb").write(data)
    for name, m in parts.items():
        print(name, len(m[0]), "corners", len(m[3]), "faces")
    print(len(data) // 1000, "kB,", len(zlib.compress(data, 9)) // 1000, "kB if it were packed")
