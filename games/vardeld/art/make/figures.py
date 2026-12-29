# The figures of Vardeld and their moves: five sides of each, for the other three are the same turned about.
import json
from stage import *

SIDES = [0, 45, 90, 135, 180]
rad = math.radians

def ease(x): return x * x * (3 - 2 * x)
def keyed(keys, t):
    """keys: [(when, {joint: (x, y, z) in degrees or a number})]"""
    for (a, p), (b, q) in zip(keys, keys[1:]):
        if t <= b:
            k = ease((t - a) / (b - a))
            names = set(p) | set(q)
            out = {}
            for n in names:
                u, v = p.get(n, 0), q.get(n, 0)
                if isinstance(u, tuple) or isinstance(v, tuple):
                    u = u if isinstance(u, tuple) else (0, 0, 0); v = v if isinstance(v, tuple) else (0, 0, 0)
                    out[n] = tuple(x + (y - x) * k for x, y in zip(u, v))
                else: out[n] = u + (v - u) * k
            return out
    return dict(keys[-1][1])

class Cloth:
    """A cloak: rows of points round the back of a figure from `top` down to `low`, that sways and is blown."""
    def __init__(self, m, parent, top, low, r0, r1, opens=70, rows=9, n=26, torn=0.0, seed=0, thick=0.02):
        self.a = (top, low, r0, r1, opens, rows, n, torn, seed)
        fs = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(rows - 1) for i in range(n - 1)]
        self.o = mesh([(0, 0, 0)] * (rows * n), fs, m, parent)
        x = self.o.modifiers.new("t", "SOLIDIFY"); x.thickness = thick
        self.set(0, 0, 0)
    def set(self, blown, swing, phase, lift=0):
        top, low, r0, r1, opens, rows, n, torn, seed = self.a
        vs = []
        for j in range(rows):
            f = j / (rows - 1)
            for i in range(n):
                g = i / (n - 1)
                ang = rad(-90 + opens / 2 + g * (360 - opens))
                r = r0 + (r1 - r0) * f ** 0.8
                r *= 1 + 0.10 * f * math.sin(ang * 5 + phase) + 0.05 * f * math.sin(ang * 9 - phase)
                x, y = math.cos(ang) * r, math.sin(ang) * r
                back = max(0, math.sin(ang)) * 0.6 + 0.4
                y += blown * f ** 1.5 * back
                x += swing * f ** 1.4 + 0.03 * f * math.sin(phase + f * 4)
                z = top + (low - top) * f + abs(blown) * 0.45 * f ** 2 * back + lift * f
                if j == rows - 1 and torn: z += torn * abs(math.sin(i * 2.4 + seed)) 
                vs.append((x, y, z))
        for v, p in zip(self.o.data.vertices, vs): v.co = p
        self.o.data.update()

class Man:
    """Somebody on two legs. A limb hangs down from its joint, and x turns it forwards when it is below 0."""
    def __init__(self, hip=0.86, wide=0.17, leg=0.42, arm=0.31, back=0.50):
        self.root = joint(); self.hip = hip
        self.body = joint((0, 0, hip), self.root)
        self.spine = joint((0, 0, 0.05), self.body)
        self.head = joint((0, 0, back), self.spine)
        self.arm_r = joint((-wide - 0.07, 0, back - 0.10), self.spine); self.fore_r = joint((0, 0, -arm), self.arm_r); self.hand = joint((0, 0, -arm), self.fore_r)
        self.arm_l = joint((wide + 0.07, 0, back - 0.10), self.spine); self.fore_l = joint((0, 0, -arm), self.arm_l); self.hand_l = joint((0, 0, -arm), self.fore_l)
        self.leg_r = joint((-wide * 0.6, 0, 0), self.body); self.shin_r = joint((0, 0, -leg), self.leg_r)
        self.leg_l = joint((wide * 0.6, 0, 0), self.body); self.shin_l = joint((0, 0, -leg), self.leg_l)
    def pose(self, p, side):
        for n in ("spine", "head", "arm_r", "fore_r", "hand", "arm_l", "fore_l", "hand_l", "leg_r", "shin_r", "leg_l", "shin_l"):
            v = p.get(n, (0, 0, 0)); getattr(self, n).rotation_euler = [rad(x) for x in v]
        self.body.rotation_euler = [rad(x) for x in p.get("body", (0, 0, 0))]
        self.body.location = (0, p.get("ahead", 0), self.hip + p.get("up", 0))
        self.root.rotation_euler = (0, 0, rad(side + p.get("turn", 0)))

def stride(t, big=42, lean=12, bob=0.05, arms=36, knee=70):
    a = t * math.tau; s = math.sin(a)
    return {"leg_r": (-big * s, 0, 0), "leg_l": (big * s, 0, 0), "shin_r": (knee * max(0, math.cos(a)) + 8, 0, 0), "shin_l": (knee * max(0, -math.cos(a)) + 8, 0, 0),
            "arm_r": (arms * s, 0, 0), "arm_l": (-arms * s, 0, 0), "fore_r": (-35, 0, 0), "fore_l": (-55, 0, 0),
            "spine": (lean, 0, 7 * s), "up": bob * abs(math.cos(a)) - bob, "head": (-lean * 0.6, 0, -7 * s)}

# --- The watchman ---
class Watch(Man):
    ppm = 64
    size = {"idle": (1.7, 1.8, 0.95), "run": (1.8, 1.9, 1.0), "dash": (2.0, 2.3, 1.2), "one": (2.2, 2.5, 1.6), "two": (2.2, 2.5, 1.6), "three": (2.2, 2.8, 1.7), "falls": (2.0, 1.9, 2.0)}
    count = {"idle": 6, "run": 8, "dash": 2, "one": 5, "two": 5, "three": 6, "falls": 6}
    def __init__(self):
        super().__init__()
        cloak = mat("cloak", "#93402f", rough=0.22, scale=6); dark = mat("dark", "#4b3a3c", rough=0.15); skin = mat("skin", "#e9b48c"); leather = mat("leather", "#7a5233", rough=0.2)
        iron = mat("iron", "#9aa0ab", rough=0.15); edge = mat("edge", "#ffc06a", glow=0.9); fire = mat("fire", "#ffb648", glow=1); trim = mat("trim", "#e2b054"); boot = mat("boot", "#3a2c2a", rough=0.2)
        for leg, shin in ((self.leg_r, self.shin_r), (self.leg_l, self.shin_l)):
            limb(0.42, 0.105, 0.08, dark, leg); limb(0.36, 0.085, 0.075, boot, shin); ball((0.085, 0.15, 0.07), boot, shin, (0, -0.06, -0.40)); lathe([(0.09, 0), (0.115, 0.02), (0.115, 0.06), (0.09, 0.08)], leather, shin, (0, 0, -0.08))
        lathe([(0.17, -0.12), (0.21, 0), (0.185, 0.14), (0.225, 0.34), (0.20, 0.46), (0.08, 0.52)], dark, self.spine, squash=(1, 0.78))
        lathe([(0.215, 0), (0.22, 0.04), (0.215, 0.08)], leather, self.spine, (0, 0, 0.03), squash=(1, 0.82)); box((0.09, 0.04, 0.08), trim, self.spine, (0, -0.18, 0.07))
        # The coat below the belt, in front.
        lathe([(0.26, -0.34), (0.235, -0.18), (0.20, 0.04)], cloak, self.spine, squash=(1, 0.85))
        for arm, fore, k in ((self.arm_r, self.fore_r, -1), (self.arm_l, self.fore_l, 1)):
            ball((0.13, 0.13, 0.12), cloak, arm, (0, 0, 0)); limb(0.31, 0.085, 0.075, cloak, arm); limb(0.29, 0.08, 0.065, leather, fore); ball(0.085, boot, fore, (0, 0, -0.33))
        lathe([(0.27, -0.10), (0.25, 0.0), (0.17, 0.08), (0.12, 0.10)], cloak, self.spine, (0, 0, 0.44), squash=(1, 0.85))   # the collar
        lathe([(0.12, 0), (0.165, 0.03), (0.165, 0.08), (0.12, 0.11)], trim, self.spine, (0, 0, 0.47))
        # The head in its hood, with a point behind.
        ball((0.155, 0.16, 0.17), skin, self.head, (0, -0.03, 0.15))
        for k in (-1, 1): ball((0.024, 0.02, 0.034), boot, self.head, (k * 0.058, -0.185, 0.155))
        ball((0.10, 0.05, 0.045), mat("beard", "#7b4b2a", rough=0.2), self.head, (0, -0.15, 0.065))
        vs, fs, n, rows = [], [], 20, 8
        for j in range(rows):
            f = j / (rows - 1)
            for i in range(n):
                a = i / n * math.tau; r = 0.215 * math.cos(f * 1.45) ** 0.6 + 0.015
                vs.append((math.cos(a) * r, -0.13 + f * 0.40 + (0.05 if j == 0 else 0) * -math.sin(a) * 0, math.sin(a) * r * 1.08 + 0.16 + f * f * 0.02))
        fs = [(j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n) for j in range(rows - 1) for i in range(n)] + [tuple(range((rows - 1) * n, rows * n))]
        hood = mesh(vs, fs, cloak, self.head); x = hood.modifiers.new("t", "SOLIDIFY"); x.thickness = 0.03
        ball((0.12, 0.05, 0.12), cloak, self.head, (0, 0.235, 0.18))
        self.cloak = Cloth(cloak, self.spine, 0.50, -0.62, 0.19, 0.42, opens=110)
        # A lantern of fire at the belt.
        lamp = joint((0.23, -0.10, 0.0), self.spine); ball((0.075, 0.075, 0.09), fire, lamp)
        for z in (-0.09, 0.09): lathe([(0.055, -0.015), (0.085, 0), (0.055, 0.015)], iron, lamp, (0, 0, z))
        for k in range(4): box((0.014, 0.014, 0.18), iron, lamp, (0.078 * math.cos(k * math.pi / 2 + 0.8), 0.078 * math.sin(k * math.pi / 2 + 0.8), 0), round=0.004)
        # The blade: dark iron with fire along its edge.
        w = self.hand
        lathe([(0.024, -0.12), (0.028, 0.16)], leather, w); ball(0.042, trim, w, (0, 0, 0.17)); box((0.07, 0.25, 0.05), trim, w, (0, 0, -0.13))
        blade = [(0, -0.075, -0.15), (0, -0.10, -0.75), (0, 0.02, -1.08), (0, 0.075, -0.75), (0, 0.06, -0.15)]
        vs = [(k * 0.022, y, z) for k in (-1, 1) for _x, y, z in blade]
        mesh(vs, [(0, 1, 2, 3, 4), (9, 8, 7, 6, 5)] + [(i, i + 5, (i + 1) % 5 + 5, (i + 1) % 5) for i in range(5)], iron, w, soft=False)
        e = [(-0.075, -0.17), (-0.10, -0.75), (0.02, -1.09), (0.0, -0.98), (-0.06, -0.74), (-0.045, -0.17)]
        vs = [(k * 0.027, y - 0.006, z) for k in (-1, 1) for y, z in e]
        mesh(vs, [tuple(range(6)), tuple(range(11, 5, -1))] + [(i, i + 6, (i + 1) % 6 + 6, (i + 1) % 6) for i in range(6)], edge, w, soft=False)
    def act(self, move, i, n, side):
        t = i / n
        rest = {"arm_r": (-6, 0, -30), "fore_r": (-30, 0, 0), "hand": (-22, 0, 0), "arm_l": (-8, 0, 10), "fore_l": (-30, 0, 0), "spine": (4, 0, -6), "leg_r": (6, 0, -6), "leg_l": (-10, 0, 6), "shin_r": (6, 0, 0), "shin_l": (10, 0, 0)}
        blown, swing, lift, ph = 0.03, 0, 0, t * math.tau
        if move == "idle":
            b = math.sin(ph); p = dict(rest); p["up"] = 0.008 * b - 0.01; p["spine"] = (4 + 1.5 * b, 0, -6); p["arm_r"] = (-6 + 2 * b, 0, -30); swing = 0.02 * b
        elif move == "run":
            p = stride(t, 46, 17, 0.06, 26, 78); p["arm_r"] = (30 + 12 * math.sin(ph), 0, 24); p["fore_r"] = (-14, 0, 0); p["hand"] = (52, 0, 0); blown = 0.42 + 0.05 * math.sin(2 * ph); swing = 0.05 * math.sin(ph); lift = 0.05; ph *= 2
        elif move == "dash":
            p = {"spine": (42, 0, 0), "head": (-34, 0, 0), "leg_r": (48, 0, 0), "shin_r": (22, 0, 0), "leg_l": (-62, 0, 0), "shin_l": (62, 0, 0), "arm_r": (40, 0, 20), "fore_r": (-8, 0, 0), "hand": (30, 0, 0), "arm_l": (-40, 0, 0), "fore_l": (-50, 0, 0), "up": -0.20 - 0.03 * i}
            blown = 0.85; lift = 0.30; ph = i * 2
        elif move in ("one", "two"):
            k = 1 if move == "one" else -1
            a, b = (-125, 105) if k == 1 else (110, -120)
            legs = {"leg_r": (30, 0, 0), "shin_r": (14, 0, 0), "leg_l": (-38, 0, 0), "shin_l": (36, 0, 0), "up": -0.09, "ahead": -0.06}
            q = lambda y, sp, pit: {**legs, "spine": (15, 0, sp), "arm_r": (pit, 0, y), "fore_r": (-6, 0, 0), "hand": (0, 0, 0), "arm_l": (-30, 0, -sp + 30), "fore_l": (-60, 0, 0), "head": (-10, 0, -sp * 0.7)}
            ks = [(0, q(a - 30 * k, -34 * k, -74)), (0.25, q(a + 60 * k, -14 * k, -84)), (0.5, q(-10, 14 * k, -80)), (0.75, q(b - 30 * k, 34 * k, -78)), (1, q(b, 38 * k, -66))]
            p = keyed(ks, i / (n - 1)); blown = 0.16; swing = -0.18 * k * math.sin(i / (n - 1) * math.pi); ph = i
        elif move == "three":
            f = i / (n - 1)
            q = lambda pit, sp, up, ahead, fore=-10: {"spine": (sp, 0, 0), "arm_r": (pit, 0, 14), "fore_r": (fore, 0, 0), "arm_l": (pit + 4, 0, -24), "fore_l": (fore - 14, 0, 0), "leg_r": (34, 0, 0), "shin_r": (22, 0, 0), "leg_l": (-46, 0, 0), "shin_l": (48, 0, 0), "up": up, "ahead": ahead, "head": (-sp * 0.7, 0, 0)}
            p = keyed([(0, q(-190, -16, 0.10, 0.08, -50)), (0.2, q(-200, -20, 0.16, 0.06, -60)), (0.42, q(-120, 14, 0.02, -0.08)), (0.6, q(-52, 40, -0.22, -0.18)), (1, q(-46, 38, -0.22, -0.18))], f); blown = 0.10 + 0.35 * max(0, 0.5 - f); lift = 0.35 * (f > 0.35) * (1 - f)
            ph = i
        else:
            f = i / (n - 1)
            p = keyed([(0, rest), (0.35, {"spine": (26, 0, 0), "head": (24, 0, 0), "leg_r": (20, 0, 0), "shin_r": (80, 0, 0), "leg_l": (-60, 0, 0), "shin_l": (100, 0, 0), "up": -0.38, "arm_r": (10, 0, 0), "arm_l": (-10, 0, 0)}),
                (0.6, {"spine": (36, 0, 0), "head": (34, 0, 0), "leg_r": (10, 0, 0), "shin_r": (92, 0, 0), "leg_l": (6, 0, 0), "shin_l": (92, 0, 0), "up": -0.46, "arm_r": (0, 0, 0), "arm_l": (0, 0, 0)}),
                (1, {"hand": (0, 0, 0), "body": (84, 0, 0), "spine": (6, 0, 0), "head": (0, 0, 30), "leg_r": (4, 0, 0), "shin_r": (10, 0, 0), "leg_l": (0, 0, 0), "shin_l": (18, 0, 0), "up": -0.70, "ahead": -0.35, "arm_r": (-150, 0, 0), "arm_l": (-40, 0, 0)})], f); blown = 0.05
        self.pose(p, side); self.cloak.set(blown, swing, ph, lift)

# --- What comes out of the dark. Their eyes are all that is seen of them until there is light. ---
def eyes(head, at, apart, size, m, turn=0):
    for k in (-1, 1): ball((size, size * 0.6, size * 0.75), m, head, (k * apart, at[0], at[1]), (0, k * turn, 0))

def ragged(m, parent, top, low, r0, r1, n=22, teeth=0.16, seed=0, squash=(1, 1), rough=0.25):
    """A coat of moss or rags, longer here than there."""
    rows, vs = 7, []
    for j in range(rows):
        f = j / (rows - 1)
        for i in range(n):
            a = i / n * math.tau
            k = 1 + rough * noise.noise(Vector((math.cos(a) * 2 + seed, math.sin(a) * 2, f * 2.5)))
            r = (r0 + (r1 - r0) * math.sin(f * 1.5)) * k
            z = top + (low - top) * f - (teeth * ((i * 7 + seed) % 3) / 2 if j == rows - 1 else 0)
            vs.append((math.cos(a) * r * squash[0], math.sin(a) * r * squash[1], z))
    fs = [(j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n) for j in range(rows - 1) for i in range(n)] + [tuple(range(n))]
    o = mesh(vs, fs, m, parent); x = o.modifiers.new("t", "SOLIDIFY"); x.thickness = 0.03; return o

class Imp(Man):
    """Vaette: small, bent, with long arms and a cap of moss and twigs."""
    size = {"walks": (0.9, 1.3, 0.75), "hits": (1.05, 1.5, 0.9)}
    count = {"walks": 6, "hits": 5}
    def __init__(self):
        super().__init__(hip=0.40, wide=0.13, leg=0.20, arm=0.27, back=0.30)
        moss = mat("moss", "#4d6150", rough=0.35, scale=11); hide = mat("hide", "#6d6a73", rough=0.25); bark = mat("bark", "#5a4738", rough=0.3); eye = mat("eye", "#c8fff0", glow=1); claw = mat("claw", "#d8d2bc")
        for leg, shin in ((self.leg_r, self.shin_r), (self.leg_l, self.shin_l)):
            limb(0.20, 0.07, 0.05, hide, leg); limb(0.16, 0.05, 0.05, hide, shin); ball((0.075, 0.13, 0.05), hide, shin, (0, -0.05, -0.18))
        lathe([(0.12, -0.10), (0.19, 0.02), (0.20, 0.16), (0.15, 0.30), (0.05, 0.35)], hide, self.spine, squash=(1, 0.9)); ragged(moss, self.spine, 0.33, -0.10, 0.14, 0.27, seed=1)
        for arm, fore in ((self.arm_r, self.fore_r), (self.arm_l, self.fore_l)):
            limb(0.27, 0.055, 0.045, hide, arm); limb(0.25, 0.05, 0.05, hide, fore); ball(0.075, hide, fore, (0, 0, -0.27))
            for k in range(3): lathe([(0.022, 0), (0.002, -0.13)], claw, fore, ((k - 1) * 0.045, -0.02, -0.31), n=6, turn=(rad(-14), 0, 0))
        ball((0.20, 0.19, 0.165), hide, self.head, (0, -0.05, 0.08)); lathe([(0.055, 0), (0.035, 0.10), (0.004, 0.17)], hide, self.head, (0, -0.21, 0.07), n=10, turn=(rad(100), 0, 0))
        eyes(self.head, (-0.205, 0.13), 0.085, 0.042, eye, 18)
        lathe([(0.27, 0), (0.235, 0.08), (0.15, 0.24), (0.06, 0.42), (0.01, 0.56)], moss, self.head, (0, 0.0, 0.13), rough=0.3, seed=3, turn=(rad(-24), rad(6), 0))
        for k in (-1, 1): lathe([(0.018, 0), (0.012, 0.16), (0.002, 0.28)], bark, self.head, (k * 0.12, 0.02, 0.28), n=6, turn=(rad(-30), rad(k * 38), 0)); lathe([(0.06, 0), (0.05, 0.10), (0.002, 0.24)], hide, self.head, (k * 0.17, 0.0, 0.10), n=8, turn=(0, rad(k * 78), 0))
    def act(self, move, i, n, side):
        t = i / n
        if move == "walks":
            p = stride(t, 48, 26, 0.05, 30, 60); p["spine"] = (30, 10 * math.sin(t * math.tau), 0); p["head"] = (-26, -8 * math.sin(t * math.tau), 0); p["arm_r"] = (-34 + 26 * math.sin(t * math.tau), 0, -20); p["arm_l"] = (-34 - 26 * math.sin(t * math.tau), 0, 20)
        else:
            q = lambda pit, sp, up, ahead: {"spine": (sp, 0, 0), "head": (-sp * 0.8, 0, 0), "arm_r": (pit, 0, -16), "arm_l": (pit, 0, 16), "fore_r": (-24, 0, 0), "fore_l": (-24, 0, 0), "leg_r": (30, 0, 0), "leg_l": (-34, 0, 0), "shin_r": (20, 0, 0), "shin_l": (40, 0, 0), "up": up, "ahead": ahead}
            p = keyed([(0, q(-120, 0, -0.04, 0.06)), (0.35, q(-185, -24, 0.02, 0.10)), (0.6, q(-90, 34, -0.02, -0.16)), (1, q(-40, 46, -0.08, -0.20))], i / (n - 1))
        self.pose(p, side)

class Hound:
    """Skuggvarg: four legs, a mane that stands up, and it leaps."""
    size = {"walks": (1.5, 1.6, 1.15), "hits": (1.55, 1.75, 1.15)}
    count = {"walks": 6, "hits": 4}
    def __init__(self):
        fur = mat("fur", "#565d74", rough=0.35, scale=8); mane = mat("mane", "#353a4e", rough=0.3); eye = mat("eye2", "#a8e8ff", glow=1); claw = mat("claw", "#d8d2bc")
        self.root = joint(); self.body = joint((0, 0, 0.62), self.root); self.chest = joint((0, -0.28, 0), self.body); self.rump = joint((0, 0.30, 0), self.body)
        ball((0.20, 0.30, 0.22), fur, self.chest); ball((0.155, 0.36, 0.16), fur, self.body); ball((0.165, 0.22, 0.18), fur, self.rump)
        self.neck = joint((0, -0.20, 0.08), self.chest); limb(0.26, 0.15, 0.11, fur, self.neck).rotation_euler = (rad(-125), 0, 0)
        self.head = joint((0, -0.26, 0.19), self.neck); self.head.scale = (1.3, 1.25, 1.3); ball((0.125, 0.15, 0.115), fur, self.head); lathe([(0.085, 0), (0.06, 0.14), (0.035, 0.24), (0.005, 0.27)], fur, self.head, (0, -0.08, -0.01), n=10, turn=(rad(100), 0, 0))
        self.jaw = joint((0, -0.08, -0.05), self.head); lathe([(0.055, 0), (0.04, 0.12), (0.005, 0.20)], mane, self.jaw, n=8, turn=(rad(105), 0, 0))
        for k in (-1, 1):
            lathe([(0.05, 0), (0.035, 0.10), (0.002, 0.23)], mane, self.head, (k * 0.075, 0.05, 0.07), n=6, turn=(rad(-24), rad(k * 16), 0)); lathe([(0.012, 0), (0.001, -0.07)], claw, self.head, (k * 0.035, -0.25, -0.07), n=5)
        eyes(self.head, (-0.125, 0.055), 0.066, 0.03, eye, 20)
        for k in range(16):
            f = k / 15; y = -0.30 + f * 0.72
            for s in (-1, 0, 1): lathe([(0.055, 0), (0.03, 0.12), (0.002, (0.30 - 0.15 * f) * (1 if s == 0 else 0.8))], mane, self.body, (s * 0.075, y, 0.14 - 0.03 * abs(s)), n=5, turn=(rad(-52 - 12 * math.sin(k * 2.1)), rad(s * 34), 0))
        self.tail = joint((0, 0.18, 0.06), self.rump)
        lathe([(0.05, 0), (0.095, 0.20), (0.075, 0.40), (0.004, 0.66)], mane, self.tail, n=10, turn=(rad(-115), 0, 0), rough=0.3)
        self.legs = []
        for x, y, p in ((-0.12, -0.05, self.chest), (0.12, -0.05, self.chest), (-0.11, 0.05, self.rump), (0.11, 0.05, self.rump)):
            a = joint((x, y, -0.06), p); b = joint((0, 0, -0.27), a); limb(0.27, 0.095, 0.055, fur, a); limb(0.24, 0.05, 0.036, fur, b); ball((0.055, 0.085, 0.04), mane, b, (0, -0.03, -0.26)); self.legs.append((a, b))
    def act(self, move, i, n, side):
        t = i / n * math.tau
        self.root.rotation_euler = (0, 0, rad(side))
        if move == "walks":
            self.body.location = (0, 0, 0.60 + 0.07 * math.sin(t)); self.body.rotation_euler = (rad(7 * math.cos(t)), 0, 0)
            for k, (a, b) in enumerate(self.legs):
                front = k < 2; ph = t + (0.5 if k % 2 else 0) + (0 if front else 2.4); s = math.sin(ph)
                a.rotation_euler = (rad(-52 * s), 0, 0); b.rotation_euler = (rad((-1 if front else 1) * 0 + 50 * max(0, math.cos(ph))), 0, 0)
            self.neck.rotation_euler = (rad(14 - 6 * math.sin(t)), 0, 0); self.head.rotation_euler = (rad(-6), 0, 0); self.jaw.rotation_euler = (rad(14), 0, 0); self.tail.rotation_euler = (rad(20 + 12 * math.sin(t)), 0, 0)
        else:
            up = [-0.17, 0.10, 0.20, 0.02][i]; pit = [8, -24, -4, 20][i]; fr = [-20, -78, -88, -40][i]; bk = [-34, 40, 66, 20][i]
            self.body.location = (0, [0.10, 0, -0.05, -0.05][i], 0.60 + up); self.body.rotation_euler = (rad(pit), 0, 0)
            for k, (a, b) in enumerate(self.legs): a.rotation_euler = (rad(fr if k < 2 else bk), 0, 0); b.rotation_euler = (rad([62, 26, 6, 14][i]), 0, 0)
            self.neck.rotation_euler = (rad([24, 0, 6, 10][i]), 0, 0); self.head.rotation_euler = (rad([-20, 10, 0, -6][i]), 0, 0); self.jaw.rotation_euler = (rad([6, 34, 46, 4][i]), 0, 0); self.tail.rotation_euler = (rad([0, -20, -30, 0][i]), 0, 0)

class Ghast:
    """Gast: a shroud without feet, with thin arms, that throws the dark from far away."""
    size = {"walks": (0.95, 1.9, 0.55), "hits": (1.0, 2.0, 0.6)}
    count = {"walks": 6, "hits": 5}
    def __init__(self):
        rag = mat("rag", "#6b7f8a", rough=0.3, scale=7); dark = mat("hollow", "#1c2230"); eye = mat("eye3", "#9dffd8", glow=1); bone = mat("bone", "#cfd0c4", rough=0.12)
        self.root = joint(); self.body = joint((0, 0, 0.95), self.root); self.head = joint((0, -0.02, 0.44), self.body)
        self.rag = Cloth(rag, self.body, 0.40, -0.72, 0.15, 0.30, opens=2, torn=0.24, seed=2, n=30)
        self.veil = Cloth(rag, self.body, 0.46, -0.05, 0.13, 0.33, opens=60, torn=0.14, seed=4, n=26)
        ball((0.17, 0.18, 0.21), rag, self.head, (0, 0.02, 0.05)); ball((0.125, 0.07, 0.155), dark, self.head, (0, -0.135, 0.03)); eyes(self.head, (-0.20, 0.07), 0.05, 0.032, eye, -14); ball((0.034, 0.02, 0.055), eye, self.head, (0, -0.205, -0.045))
        lathe([(0.12, 0), (0.06, 0.12), (0.004, 0.30)], rag, self.head, (0, 0.10, 0.17), n=10, turn=(rad(-62), 0, 0))
        self.arms = []
        for k in (-1, 1):
            a = joint((k * 0.21, -0.02, 0.32), self.body); b = joint((0, 0, -0.30), a); limb(0.30, 0.05, 0.03, rag, a, bulge=1.3); limb(0.28, 0.026, 0.02, bone, b)
            for q in range(4): lathe([(0.014, 0), (0.012, -0.10), (0.001, -0.20)], bone, b, ((q - 1.5) * 0.024, 0, -0.28), n=5, turn=(rad(-20), rad((q - 1.5) * 13), 0))
            self.arms.append((k, a, b))
    def act(self, move, i, n, side):
        t = i / n * math.tau; f = i / (n - 1)
        self.root.rotation_euler = (0, 0, rad(side)); b = math.sin(t)
        if move == "walks": pit, fold, tilt, up = -26 - 8 * b, -46, 12, 0.05 * b
        else: pit, fold, tilt, up = [(-60, -70, -4, 0.02), (-150, -40, -18, 0.08), (-165, -30, -22, 0.10), (-86, -4, 24, -0.02), (-60, -14, 18, -0.02)][i]
        self.body.location = (0, 0, 0.98 + up); self.body.rotation_euler = (rad(tilt), 0, 0); self.head.rotation_euler = (rad(-tilt * 0.7), 0, 0)
        self.rag.set(0.22 + 0.05 * b, 0.05 * math.cos(t), t); self.veil.set(0.10, 0.03 * b, t * 1.0 + 1)
        for k, a, e in self.arms: a.rotation_euler = (rad(pit), 0, rad(k * (18 if move == "walks" else 8))); e.rotation_euler = (rad(fold), 0, 0)

class Troll(Man):
    """Bergatroll: a hill that got up, with moss and stones on its back."""
    ppm = 52
    size = {"walks": (1.75, 2.6, 1.15), "hits": (2.0, 3.0, 1.6)}
    count = {"walks": 8, "hits": 6}
    def __init__(self):
        super().__init__(hip=0.78, wide=0.42, leg=0.36, arm=0.56, back=0.86)
        rock = mat("rock", "#7d7f86", rough=0.28, scale=4); moss = mat("moss", "#4d6150", rough=0.35, scale=11); eye = mat("eye4", "#ffd9a0", glow=1); tusk = mat("claw", "#d8d2bc"); hide = mat("hide2", "#6f6860", rough=0.25, scale=4)
        for leg, shin in ((self.leg_r, self.shin_r), (self.leg_l, self.shin_l)):
            limb(0.36, 0.24, 0.20, hide, leg); limb(0.30, 0.21, 0.22, hide, shin); ball((0.25, 0.33, 0.13), rock, shin, (0, -0.07, -0.34), rough=0.3)
        lathe([(0.32, -0.16), (0.50, 0.08), (0.58, 0.36), (0.62, 0.66), (0.46, 0.92), (0.10, 1.02)], hide, self.spine, squash=(1, 0.82), rough=0.16)
        ball((0.60, 0.46, 0.50), rock, self.spine, (0, 0.20, 0.72), rough=0.35, seed=5); ball((0.52, 0.42, 0.26), moss, self.spine, (0, 0.20, 1.06), rough=0.4, seed=2)
        for k, (x, y, z, s) in enumerate([(-0.30, 0.34, 1.10, 0.22), (0.22, 0.42, 1.12, 0.28), (0.0, 0.52, 0.78, 0.26), (-0.42, 0.36, 0.72, 0.20), (0.46, 0.34, 0.74, 0.18)]): ball((s, s * 0.9, s * 1.2), rock, self.spine, (x, y, z), rough=0.6, seed=k * 3, n=9)
        ragged(moss, self.spine, 0.12, -0.36, 0.46, 0.56, seed=4, squash=(1, 0.86), teeth=0.2)
        for arm, fore in ((self.arm_r, self.fore_r), (self.arm_l, self.fore_l)):
            ball((0.30, 0.28, 0.27), rock, arm, rough=0.35, seed=7); limb(0.56, 0.21, 0.18, hide, arm); limb(0.48, 0.20, 0.24, hide, fore); ball((0.30, 0.28, 0.27), rock, fore, (0, -0.02, -0.56), rough=0.4, seed=9)
        ball((0.27, 0.27, 0.24), hide, self.head, (0, -0.30, -0.02), rough=0.12); ball((0.28, 0.14, 0.075), rock, self.head, (0, -0.46, 0.09), rough=0.2); lathe([(0.10, 0), (0.09, 0.10), (0.03, 0.17)], hide, self.head, (0, -0.52, 0.02), n=10, turn=(rad(75), 0, 0)); ball((0.22, 0.13, 0.09), hide, self.head, (0, -0.44, -0.16))
        eyes(self.head, (-0.60, 0.075), 0.125, 0.052, eye)
        for k in (-1, 1): lathe([(0.035, 0), (0.026, 0.10), (0.002, 0.20)], tusk, self.head, (k * 0.13, -0.55, -0.12), n=7, turn=(rad(14), rad(k * 10), 0))
    def act(self, move, i, n, side):
        t = i / n * math.tau
        if move == "walks":
            p = stride(i / n, 30, 14, 0.07, 22, 40); s = math.sin(t); p["spine"] = (14, 7 * s, 9 * s); p["fore_r"] = p["fore_l"] = (-26, 0, 0); p["arm_r"] = (22 * s - 8, 14, -8); p["arm_l"] = (-22 * s - 8, -14, 8)
        else:
            q = lambda pit, sp, up: {"spine": (sp, 0, 0), "head": (-sp * 0.5, 0, 0), "arm_r": (pit, 0, 12), "arm_l": (pit, 0, -12), "fore_r": (-22, 0, 0), "fore_l": (-22, 0, 0), "leg_r": (14, 0, -12), "leg_l": (-16, 0, 12), "shin_r": (12, 0, 0), "shin_l": (20, 0, 0), "up": up}
            p = [q(-80, 4, -0.03), q(-150, -12, 0.02), q(-186, -22, 0.05), q(-120, 22, 0), q(-62, 50, -0.12), q(-58, 46, -0.12)][i]
        self.pose(p, side)

class Mare:
    """Maran: the night itself, with the skull of a horse and antlers, and hands as large as a man."""
    ppm = 40
    size = {"walks": (2.9, 5.3, 1.5), "hits": (3.6, 5.6, 2.6), "calls": (3.6, 6.0, 1.5)}
    count = {"walks": 8, "hits": 7, "calls": 5}
    def __init__(self):
        black = mat("night", "#3a3650", rough=0.35, scale=3); deep = mat("deep", "#221f33", rough=0.2); bone = mat("skull", "#dcd6c2", rough=0.16, scale=6); eye = mat("eye5", "#d9a8ff", glow=1); horn = mat("horn", "#8d7d68", rough=0.25)
        self.root = joint(); self.body = joint((0, 0, 1.7), self.root); self.neck = joint((0, -0.25, 1.25), self.body); self.head = joint((0, -0.62, 0.52), self.neck)
        self.gown = Cloth(black, self.body, 1.15, -1.65, 0.42, 1.25, opens=2, torn=0.6, seed=3, n=44, rows=12, thick=0.05); self.cape = Cloth(deep, self.body, 1.30, -1.30, 0.50, 1.55, opens=95, torn=0.7, seed=5, n=40, rows=12, thick=0.05)
        ball((0.72, 0.55, 0.50), deep, self.body, (0, 0.05, 1.05), rough=0.25)
        limb(0.85, 0.36, 0.22, black, self.neck).rotation_euler = (rad(-132), 0, 0)
        for k in range(11): lathe([(0.10, 0), (0.07, 0.3), (0.004, 0.72)], deep, self.neck, (0.05 * math.sin(k * 2.2), 0.12 - k * 0.07, 0.10 + k * 0.055), n=6, turn=(rad(-60 + k * 3), rad(16 * math.sin(k * 1.9)), 0))
        # The skull.
        lathe([(0.16, -0.10), (0.25, 0.05), (0.235, 0.25), (0.15, 0.50), (0.115, 0.78), (0.135, 0.92), (0.07, 1.00)], bone, self.head, (0, 0.12, 0.04), n=18, turn=(rad(128), 0, 0), squash=(0.86, 1))
        self.jaw = joint((0, -0.02, -0.16), self.head); lathe([(0.12, 0), (0.09, 0.35), (0.07, 0.62), (0.02, 0.70)], bone, self.jaw, n=12, turn=(rad(134), 0, 0), squash=(0.9, 0.5))
        for k in (-1, 1):
            ball((0.085, 0.10, 0.10), mat("hollow", "#14111d"), self.head, (k * 0.17, -0.14, 0.05)); ball((0.045, 0.045, 0.05), eye, self.head, (k * 0.215, -0.19, 0.055)); ball((0.03, 0.05, 0.03), mat("hollow", "#14111d"), self.head, (k * 0.075, -0.70, -0.40))
            # The antlers, branch by branch.
            a = Vector((k * 0.13, 0.08, 0.20)); d = Vector((k * 0.7, 0.35, 0.75)).normalized()
            for s in range(5):
                b = a + d * 0.33; self.bar(a, b, 0.055 - s * 0.009, 0.046 - s * 0.009, horn)
                if s: e = a + Vector((k * 0.12, -0.42, 0.34)).normalized() * (0.46 - 0.05 * s); self.bar(a, e, 0.036 - s * 0.004, 0.004, horn)
                a = b; d = (d + Vector((k * -0.10, -0.10, 0.25))).normalized()
        self.arms = []
        for k in (-1, 1):
            a = joint((k * 0.66, 0, 1.12), self.body); b = joint((0, 0, -0.95), a); h = joint((0, 0, -0.95), b)
            limb(0.95, 0.17, 0.10, black, a); limb(0.95, 0.10, 0.075, black, b); ball((0.15, 0.10, 0.17), bone, h, (0, 0, -0.06))
            for q in range(4): c = joint(((q - 1.5) * 0.075, 0, -0.16), h); c.rotation_euler = (rad(-14), rad((1.5 - q) * 12), 0); limb(0.26, 0.036, 0.028, bone, c, n=8); lathe([(0.03, 0), (0.02, -0.16), (0.001, -0.36)], horn, c, (0, 0, -0.26), n=6, turn=(rad(-16), 0, 0))
            self.arms.append((k, a, b, h))
    def bar(self, a, b, r0, r1, m):
        d = b - a; o = lathe([(r0, 0), (r1, d.length)], m, self.head, a, n=8); o.rotation_mode = "QUATERNION"; o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d)
    def act(self, move, i, n, side):
        t = i / n * math.tau; s = math.sin(t); f = i / (n - 1)
        self.root.rotation_euler = (0, 0, rad(side))
        if move == "walks": v = [10 + 2 * s, 0.06 * s, (-24 + 8 * s, -34), (-24 - 8 * s, -34), 14 - 3 * s, 6 + 4 * s, 0.35]
        elif move == "hits": v = [(4, 0, (-70, -50), (-10, -40), 6, 8, 0.2), (-10, 0.12, (-140, -40), (0, -40), -6, 20, 0.1), (-16, 0.18, (-172, -26), (6, -40), -12, 30, 0.1), (6, 0.05, (-120, -8), (0, -40), 4, 34, 0.4), (34, -0.35, (-66, -4), (14, -30), 6, 30, 0.6), (40, -0.45, (-52, -4), (18, -30), 4, 20, 0.5), (36, -0.40, (-50, -10), (16, -30), 4, 14, 0.4)][i]
        else: v = [(0, 0.1, (-50, -40), (-50, -40), 0, 10, 0.2), (-14, 0.22, (-95, -30), (-95, -30), -14, 30, 0.1), (-22, 0.30, (-138, -20), (-138, -20), -26, 46, 0.1), (-24, 0.32, (-146, -16), (-146, -16), -30, 52, 0.1), (-20, 0.28, (-140, -20), (-140, -20), -24, 48, 0.1)][i]
        tilt, up, r, l, nod, jaw, blown = v
        self.body.location = (0, 0, 1.75 + up); self.body.rotation_euler = (rad(tilt), 0, 0); self.neck.rotation_euler = (rad(nod - tilt * 0.4), 0, 0); self.head.rotation_euler = (rad(-tilt * 0.4), 0, 0); self.jaw.rotation_euler = (rad(jaw), 0, 0)
        for (k, a, b, h), (x, y) in zip(self.arms, (r, l)): a.rotation_euler = (rad(x), 0, rad(k * 24 if move != "hits" else k * 8)); b.rotation_euler = (rad(y), 0, 0); h.rotation_euler = (rad(-10), 0, 0)
        self.gown.set(blown * 0.6, 0.06 * s, t); self.cape.set(blown, 0.08 * math.cos(t), t + 1)

ALL = {"watch": Watch, "imp": Imp, "hound": Hound, "ghast": Ghast, "troll": Troll, "mare": Mare}

def pack(name, moves=None):
    clean(); it = ALL[name](); PPM = getattr(it, "ppm", 72)
    told = {}
    for move, n in it.count.items():
        if moves and move not in moves: continue
        half, up, down = it.size[move]
        rows, leans = [], []
        sides = [45] if move == "falls" else SIDES
        for side in sides:
            a = []
            for i in range(n):
                it.act(move, i, n, side); bpy.context.view_layer.update(); a.append(shoot(half, up, down, PPM=PPM))
            rows.append(np.concatenate([x for x, _ in a], 1)); leans.append(np.concatenate([x for _, x in a], 1))
        c, l = np.concatenate(rows, 0), np.concatenate(leans, 0)
        # As much of it as there is something in, and as far to each side of the feet.
        h, w = c.shape[0] // len(sides), c.shape[1] // n
        solid = c[..., 3].reshape(len(sides), h, n, w).max((0, 2)) > 8
        ys, xs = np.where(solid.any(1))[0], np.where(solid.any(0))[0]
        if ys[0] == 0 or ys[-1] == h - 1 or xs[0] == 0 or xs[-1] == w - 1: print("  CUT OFF:", name, move, ys[0], h - 1 - ys[-1], xs[0], w - 1 - xs[-1])
        x0 = min(xs[0], w - 1 - xs[-1]); y0, y1 = ys[0], ys[-1] + 1
        cut = lambda p: p.reshape(len(sides), h, n, w, 4)[:, y0:y1, :, x0:w - x0].reshape(len(sides) * (y1 - y0), n * (w - 2 * x0), 4)
        Image.fromarray(cut(c)).save(f"{TMP}/{name}_{move}.png", optimize=True)
        Image.fromarray(cut(l)[..., :3]).save(f"{TMP}/{name}_{move}_lean.png", optimize=True)
        told[move] = {"count": n, "rows": len(sides), "wide": (w - 2 * x0) / PPM, "high": (y1 - y0) / PPM, "over": (round(up * PPM) - (y0 + y1) / 2) / PPM}
        print(name, move, cut(c).shape, flush=True)
    p = f"{TMP}/told_{name}.json"
    was = json.load(open(p)) if os.path.exists(p) else {}
    was.update(told); json.dump(was, open(p, "w"), indent=1)

if __name__ == "__main__":
    for a in sys.argv[1:] or ALL:
        name, _, m = a.partition(":"); pack(name, m.split(",") if m else None)
