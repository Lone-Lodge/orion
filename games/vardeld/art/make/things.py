# What stands on the heath of Vardeld, one picture of each: `python things.py [name ...]`.
import json, random
from stage import *

def stone(size, m, at=(0, 0, 0), seed=0, rough=0.45, n=14, turn=(0, 0, 0)): return ball(size, m, None, at, turn, rough, seed, n)
ROCK = lambda: mat("rock", "#7b7d87", rough=0.3, scale=4)
MOSS = lambda: mat("moss", "#4d6150", rough=0.35, scale=11)
BARK = lambda: mat("bark", "#6a5a52", rough=0.35, scale=7)
CHAR = lambda: mat("char", "#3a3030", rough=0.4)

def monolith(high, wide, seed, runes=False):
    prof = [(wide * 1.05, -0.1), (wide, 0.1), (wide * 0.95, high * 0.5), (wide * 0.8, high * 0.85), (wide * 0.45, high), (0.02, high * 1.03)]
    lathe(prof, ROCK(), n=9, squash=(1, 0.55), rough=0.35, seed=seed, soft=False)
    ball((wide * 1.0, wide * 0.7, 0.12), MOSS(), at=(0, 0, 0.02), rough=0.5, seed=seed); ball((wide * 0.5, wide * 0.35, 0.10), MOSS(), at=(0.02, 0.05, high * 0.97), rough=0.5, seed=seed + 1)
    if runes:
        g = mat("rune", "#8ff0e0", glow=0.8)
        for k, (x, a) in enumerate([(-0.02, 12), (0.04, -20), (-0.03, 30), (0.02, 0)]):
            z = high * (0.30 + 0.14 * k); y = -wide * 0.55 * (0.98 - 0.12 * k)
            box((0.03, 0.05, 0.20), g, at=(x, y, z), turn=(0, 0, 0), round=0.005); box((0.025, 0.05, 0.12), g, at=(x + 0.05, y, z + 0.03), turn=(0, math.radians(40 + a), 0), round=0.005)

def branch(a, d, long, r, depth, rng, m):
    b = a + d * long
    o = lathe([(r, 0), (r * 0.86, long / 2), (r * 0.68, long)], m, None, a, n=8 if r > 0.05 else 5, rough=0.15, seed=rng.random() * 9); o.rotation_mode = "QUATERNION"; o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d)
    if depth == 0: return
    for _ in range(2 if depth < 4 else 1 + (rng.random() < 0.5)):
        e = (d + Vector((rng.uniform(-1, 1), rng.uniform(-0.8, 0.8), rng.uniform(-0.15, 0.55))) * 0.72).normalized()
        branch(b - d * long * 0.03, e, long * rng.uniform(0.62, 0.85), r * 0.64, depth - 1, rng, m)

def dead_tree(seed):
    rng = random.Random(seed); branch(Vector((0, 0, -0.05)), Vector((rng.uniform(-0.15, 0.15), 0, 1)).normalized(), 1.15, 0.19, 5, rng, BARK())
    for k in range(5): a = k / 5 * math.tau + 0.4; lathe([(0.10, 0), (0.06, 0.3), (0.01, 0.62)], BARK(), at=(math.cos(a) * 0.10, math.sin(a) * 0.10, 0.10), n=7, turn=(0, math.radians(104), a))

def pine(high, seed):
    needle = mat("needle", "#3c5a50", rough=0.4, scale=9); rng = random.Random(seed)
    lathe([(0.15, -0.05), (0.11, 0.5), (0.03, high * 0.9)], BARK(), n=8)
    rows = 7
    for j in range(rows):
        f = j / (rows - 1); z = 0.55 + f * (high - 1.15); r = (1 - f) ** 0.85 * high * 0.27 + 0.16; n = 26
        vs = [(0, 0, z + 0.62 - 0.2 * f)]
        for q, (k, dz) in enumerate([(0.45, 0.22), (1, -0.10)]):
            for i in range(n):
                a = i / n * math.tau + j; s = 1 + (0.22 if i % 2 else -0.16) * (q == 1) + rng.uniform(-0.09, 0.09); vs.append((math.cos(a) * r * k * s, math.sin(a) * r * k * s, z + dz - (0.10 if i % 2 and q else 0)))
        fs = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)] + [(1 + i, 1 + n + i, 1 + n + (i + 1) % n, 1 + (i + 1) % n) for i in range(n)]
        mesh(vs, fs, needle)

def grass(seed, many=22, high=0.34, colour="#66705a", spread=0.24):
    m = mat("grass", colour, rough=0.3); rng = random.Random(seed)
    for _ in range(many):
        a = rng.random() * math.tau; r = rng.random() ** 0.7 * spread; h = high * rng.uniform(0.6, 1.2); lean = rng.uniform(0.1, 0.55); x, y = math.cos(a) * r, math.sin(a) * r * 0.8; ox, oy = math.cos(a) * lean * h, math.sin(a) * lean * h
        w = 0.016; mesh([(x - w, y, 0), (x + w, y, 0), (x + ox * 0.45 + w * 0.8, y + oy * 0.45, h * 0.62), (x + ox * 0.45 - w * 0.8, y + oy * 0.45, h * 0.62), (x + ox, y + oy, h)], [(0, 1, 2, 3), (3, 2, 4)], m)

def heather(seed):
    grass(seed, 14, 0.26, "#5b6650", 0.26); m = mat("bloom", "#96608a", rough=0.35, scale=20); rng = random.Random(seed + 5)
    for _ in range(26):
        a = rng.random() * math.tau; r = rng.random() ** 0.6 * 0.27; h = rng.uniform(0.20, 0.36); x, y = math.cos(a) * r, math.sin(a) * r * 0.8
        lathe([(0.012, 0), (0.030, 0.05), (0.024, 0.11), (0.003, 0.16)], m, at=(x * 1.1, y * 1.1, h - 0.10), n=5, turn=(rng.uniform(-0.4, 0.4), rng.uniform(-0.4, 0.4), 0))

def beacon():
    """A cold beacon: a ring of stones, a pile of wood and an iron basket on three legs."""
    rng = random.Random(3); iron = mat("iron", "#5d616c", rough=0.25)
    for k in range(13): a = k / 13 * math.tau; stone((0.24, 0.20, 0.19 + 0.05 * (k % 3)), ROCK(), (math.cos(a) * 1.02, math.sin(a) * 1.02, 0.08), seed=k, turn=(0, 0, a))
    for k in range(9): a = k / 9 * math.tau + 0.2; o = lathe([(0.075, 0), (0.085, 0.6), (0.07, 1.25)], CHAR() if k % 2 else BARK(), at=(math.cos(a) * 0.62, math.sin(a) * 0.62, 0.02), n=8, rough=0.2, seed=k); o.rotation_euler = (0, math.radians(-32), a)
    for k in range(3):
        a = k / 3 * math.tau - math.pi / 2; o = lathe([(0.04, 0), (0.04, 2.2)], iron, at=(math.cos(a) * 0.86, math.sin(a) * 0.86, 0), n=8); o.rotation_euler = (0, math.radians(-15), a)
    for z, r in ((1.55, 0.46), (1.80, 0.54), (2.02, 0.60)): bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=0.035, major_segments=30, minor_segments=6, location=(0, 0, z)); bpy.context.object.data.materials.append(iron); bpy.context.object.data.shade_smooth()
    for k in range(12): a = k / 12 * math.tau; o = lathe([(0.02, 0), (0.02, 0.56)], iron, at=(math.cos(a) * 0.44, math.sin(a) * 0.44, 1.50), n=5); o.rotation_euler = (0, math.radians(16), a)
    ball((0.42, 0.42, 0.14), CHAR(), at=(0, 0, 1.58), rough=0.5, seed=4)

def cairn(seed):
    for k, (s, z) in enumerate([(0.42, 0.14), (0.34, 0.42), (0.26, 0.66), (0.18, 0.86), (0.11, 1.0)]): stone((s, s * 0.9, 0.16), ROCK(), (0.04 * math.sin(k * 2 + seed), 0.03 * math.cos(k * 3), z), seed=seed + k, rough=0.35)
def bones():
    m = mat("bone", "#c9c3ae", rough=0.15)
    for k in range(5): o = lathe([(0.02, 0), (0.026, 0.12), (0.008, 0.34)], m, at=(-0.24 + k * 0.10, 0.06, 0.02), n=6, turn=(math.radians(-38), math.radians(20), 0))
    ball((0.12, 0.15, 0.11), m, at=(0.38, -0.08, 0.09)); lathe([(0.08, 0), (0.05, 0.17), (0.02, 0.24)], m, at=(0.40, -0.16, 0.07), n=8, turn=(math.radians(96), 0, 0))
def stump(): lathe([(0.42, -0.05), (0.32, 0.12), (0.29, 0.42)], BARK(), n=14, rough=0.3, seed=2); lathe([(0.27, 0.425), (0.25, 0.44)], mat("wood", "#a58a68", rough=0.2), n=14); ball((0.3, 0.2, 0.1), MOSS(), at=(0.1, -0.24, 0.1), rough=0.5)

# name: (what makes it, half its width, up, down)
ALL = {
    "stone_a": (lambda: monolith(2.3, 0.46, 1), 1.0, 2.2, 0.8), "stone_b": (lambda: monolith(1.7, 0.42, 6), 1.0, 1.8, 0.8), "stone_c": (lambda: monolith(2.7, 0.5, 11, True), 1.0, 2.6, 0.8),
    "rock_a": (lambda: (stone((0.72, 0.55, 0.5), ROCK(), (0, 0, 0.18), 3), stone((0.34, 0.3, 0.26), ROCK(), (0.72, -0.2, 0.08), 8), ball((0.5, 0.34, 0.14), MOSS(), None, (-0.08, 0.05, 0.58), (0, 0, 0), 0.5, 2)), 1.5, 1.2, 0.9), "rock_b": (lambda: (stone((0.42, 0.36, 0.3), ROCK(), (0, 0, 0.1), 21), ball((0.28, 0.22, 0.09), MOSS(), None, (0, 0.04, 0.34), (0, 0, 0), 0.5, 5)), 0.8, 0.8, 0.6),
    "tree_a": (lambda: dead_tree(4), 2.4, 3.9, 0.8), "tree_b": (lambda: dead_tree(31), 2.4, 3.9, 0.8), "pine_a": (lambda: pine(4.4, 1), 1.9, 3.9, 1.3), "pine_b": (lambda: pine(3.2, 2), 1.5, 3.0, 1.1),
    "grass_a": (lambda: grass(1), 0.7, 0.6, 0.4), "grass_b": (lambda: grass(2, 30, 0.42), 0.7, 0.6, 0.4), "grass_c": (lambda: grass(3, 12, 0.24), 0.6, 0.5, 0.4),
    "heather_a": (lambda: heather(1), 0.7, 0.6, 0.45), "heather_b": (lambda: heather(8), 0.7, 0.6, 0.45),
    "beacon": (beacon, 1.6, 2.6, 1.3), "cairn": (lambda: cairn(1), 0.7, 1.1, 0.6), "bones": (bones, 0.7, 0.5, 0.4), "stump": (stump, 0.8, 0.8, 0.6)}

if __name__ == "__main__":
    here = f"{TMP}/told_things.json"; told = json.load(open(here)) if os.path.exists(here) else {}
    for name in sys.argv[1:] or ALL:
        clean(); f, half, up, down = ALL[name]; f(); c, l = shoot(half, up, down)
        ys, xs = np.where(c[..., 3].max(1) > 8)[0], np.where(c[..., 3].max(0) > 8)[0]; h, w = c.shape[:2]
        if ys[0] == 0 or ys[-1] == h - 1 or xs[0] == 0 or xs[-1] == w - 1: print("  CUT OFF:", name, ys[0], h - 1 - ys[-1], xs[0], w - 1 - xs[-1])
        x0 = min(xs[0], w - 1 - xs[-1]); y0, y1 = ys[0], ys[-1] + 1
        Image.fromarray(c[y0:y1, x0:w - x0]).save(f"{TMP}/{name}.png", optimize=True); Image.fromarray(l[y0:y1, x0:w - x0, :3]).save(f"{TMP}/{name}_lean.png", optimize=True)
        told[name] = {"count": 1, "rows": 1, "wide": (w - 2 * x0) / PPM, "high": (y1 - y0) / PPM, "over": (round(up * PPM) - (y0 + y1) / 2) / PPM}
    json.dump(told, open(here, "w"), indent=1)
