"""Makes the knight, the rotling and the root king of kits/horde, and the warden of games/darkwood: python figures.py <UAL1.glb> <UAL2.glb> <out folder> [name]

Each is a soft union of tubes round the bones of UAL's mannequin (Quaternius, CC0), whose movements it does. The net,
the picture on it and the way it faces are all worked out from that union. Needs numpy, scipy, numba, scikit-image and bpy."""
import io, json, struct, sys, time
import numpy as np
from numba import njit, prange
from scipy.spatial import cKDTree
from form import _far, _one, spline, FINE

RATE = 15
BONES = [("hips", None, "pelvis"), ("waist", "hips", "spine_01"), ("belly", "waist", "spine_02"), ("chest", "belly", "spine_03"), ("neck", "chest", "neck_01"), ("head", "neck", "Head")]
for s in "lr":
    BONES += [(f"shoulder_{s}", "chest", f"clavicle_{s}"), (f"arm_{s}", f"shoulder_{s}", f"upperarm_{s}"), (f"fore_{s}", f"arm_{s}", f"lowerarm_{s}"), (f"hand_{s}", f"fore_{s}", f"hand_{s}"),
              (f"grip_{s}", f"hand_{s}", f"middle_01_{s}"), (f"curl_{s}", f"grip_{s}", f"middle_02_{s}"),
              (f"thigh_{s}", "hips", f"thigh_{s}"), (f"shin_{s}", f"thigh_{s}", f"calf_{s}"), (f"foot_{s}", f"shin_{s}", f"foot_{s}"), (f"toes_{s}", f"foot_{s}", f"ball_{s}")]
NAMES = [b[0] for b in BONES]
INDEX = {n: i for i, n in enumerate(NAMES)}
UP = [-1 if u is None else INDEX[u] for _, u, _ in BONES]

# A cloak hangs in three rows of bones that no movement knows of: the game lets them swing. Each is said as its place from the one above.
CLOAK = [(f"cloak_{r}{i}", "chest" if i == 0 else f"cloak_{r}{i - 1}", (x * (1 if i == 0 else .18), .115 if i == 0 else -.235, -.165 if i == 0 else -.028)) for r, x in (("a", -.15), ("b", 0), ("c", .15)) for i in range(6)]

# The sword is its own bone, so that it can be in the hand or at the hip: `sheath` is the mouth of what it goes down in, hung by the left hip as
# knights had it, and `sheath_end` the way it goes. It is made pointing out from the body, so that it grows together with neither cloak nor leg. What begins with `hang_` swings from the belt. The game holds them all.
GEAR = [("sword", "hand_r", (0, 0, 0)), ("sheath", "hips", (.212, .030, .075)), ("sheath_end", "sheath", (.600, -.800, 0)),
        ("hang_purse", "hips", (-.150, .010, -.085)), ("hang_knife", "hips", (-.178, .020, .045)), ("hang_vials", "hips", (-.088, .012, .126)), ("hang_charms", "hips", (.070, .010, .130))]


def with_gear():
    """From now on every figure has the bones of a cloak, a sword that can be put away, and what swings from a belt."""
    if "cloak_a0" in INDEX: return
    BONES.extend((n, u, at) for n, u, at in CLOAK + GEAR)
    NAMES[:] = [b[0] for b in BONES]; INDEX.update({n: i for i, n in enumerate(NAMES)})
    UP[:] = [-1 if u is None else INDEX[u] for _, u, _ in BONES]


# --- The movements ---

def mat(q):
    x, y, z, w = np.moveaxis(q / np.linalg.norm(q, axis=-1, keepdims=True), -1, 0)
    return np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w), 2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w), 2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)], -1).reshape(x.shape + (3, 3))


def quat(m):
    from scipy.spatial.transform import Rotation
    q = Rotation.from_matrix(m).as_quat()
    s = np.sign((q[1:] * q[:-1]).sum(1)); s[s == 0] = 1
    q[1:] *= np.cumprod(s)[:, None]
    return q


def about(axis, a):
    from scipy.spatial.transform import Rotation
    return Rotation.from_rotvec(np.asarray(axis, float) * a).as_matrix()


class Library:
    def __init__(self, path):
        b = open(path, "rb").read()
        n = struct.unpack("<I", b[12:16])[0]
        self.j = json.loads(b[20:20 + n]); self.bin = b[28 + n:]
        nodes = self.j["nodes"]
        self.names = [x.get("name") for x in nodes]
        self.under = [-1] * len(nodes)
        for i, x in enumerate(nodes):
            for c in x.get("children", []): self.under[c] = i
        self.order, todo = [], [i for i, u in enumerate(self.under) if u < 0]
        while todo:
            i = todo.pop(); self.order.append(i); todo += nodes[i].get("children", [])
        self.moves = {a["name"]: a for a in self.j["animations"]}

    def read(self, i):
        a = self.j["accessors"][i]; v = self.j["bufferViews"][a["bufferView"]]; k = {"SCALAR": 1, "VEC3": 3, "VEC4": 4}[a["type"]]
        return np.frombuffer(self.bin, np.float32, a["count"] * k, v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(a["count"], k).astype(float)

    def world(self, local, many=1):
        R, P = {}, {}
        for i in self.order:
            x = self.j["nodes"][i]
            q = local.get((i, "rotation"), np.tile(np.array(x.get("rotation", [0, 0, 0, 1]), float), (many, 1)))
            t = local.get((i, "translation"), np.tile(np.array(x.get("translation", [0, 0, 0]), float), (many, 1)))
            m, u = mat(q), self.under[i]
            R[i], P[i] = (m, t) if u < 0 else (R[u] @ m, P[u] + np.einsum("nij,nj->ni", R[u], t))
        turned, places = [], []
        for name, u, b in BONES:
            if isinstance(b, str): i = self.names.index(b); turned.append(R[i]); places.append(P[i])
            else: turned.append(turned[INDEX[u]]); places.append(places[INDEX[u]] + np.array(b))
        return np.stack(turned, 1), np.stack(places, 1)

    def move(self, name):
        a = self.moves[name]
        ts = [self.read(s["input"])[:, 0] for s in a["samplers"]]
        end = max(t[-1] for t in ts); many = max(int(round(end * RATE)), 1); at = np.arange(many + 1) / many * end
        local = {}
        for c in a["channels"]:
            t, x = ts[c["sampler"]], self.read(a["samplers"][c["sampler"]]["output"])
            if a["samplers"][c["sampler"]].get("interpolation") == "CUBICSPLINE": x = x[1::3]
            if c["target"]["path"] == "rotation":
                f = np.sign((x[1:] * x[:-1]).sum(1)); f[f == 0] = 1
                x[1:] *= np.cumprod(f)[:, None]
            local[(c["target"]["node"], c["target"]["path"])] = np.stack([np.interp(at, t, x[:, k]) for k in range(x.shape[1])], 1)
        return self.world(local, many + 1) + (at,)


# --- The body ---

class Figure:
    """Parts laid round bones. `long` is how much longer each bone is than the mannequin's."""

    def __init__(self, library, long={}, seed=1):
        R, P = library.world({})
        self.bind, p = R[0], P[0]
        self.rest = p.copy()
        for i, u in enumerate(UP):
            if u >= 0: self.rest[i] = self.rest[u] + (p[i] - p[u]) * long.get(NAMES[i][:-2] if NAMES[i][-2] == "_" else NAMES[i], 1)
        # It stands on the ground.
        self.lower = (self.rest[INDEX["foot_l"]][1] - p[INDEX["foot_l"]][1])
        self.rest[:, 1] -= self.lower
        self.legs = self.rest[0, 1] / p[0, 1]
        self.r = np.random.default_rng(seed)
        self.parts = []

    def at(self, name): return self.rest[INDEX[name]]

    def between(self, a, b, t): return self.at(a) * (1 - t) + self.at(b) * t

    def add(self, kind, seam, places, out=None):
        """`places`: (bone, x, y, z, wide, thick), with `kind` for what it is made of. `out` is which way its thin side is."""
        self.parts.append((kind, seam, [(b, np.asarray(p, float), w, t) for b, p, w, t in places], out))

    def both(self, kind, seam, places, out=None):
        self.add(kind, seam, places, out)
        flip = np.array([-1, 1, 1.])
        self.add(kind, seam, [(b[:-2] + "_r" if b.endswith("_l") else b, np.asarray(p, float) * flip, w, t) for b, p, w, t in places], None if out is None else np.asarray(out, float) * flip)

    def lay(self):
        first, line, out, wt, bone = [0], [], [], [], []
        for kind, seam, at, way in self.parts:
            l = spline([p for _, p, _, _ in at]); w = np.maximum(spline([(w, t) for _, _, w, t in at]), .002)
            o = np.zeros_like(l)
            o[:] = (0.31, .2, .93) if way is None else way
            b = np.zeros((len(l), len(NAMES)))
            for j in range(len(l)):
                i, u = divmod(j / FINE, 1); i = min(int(i), len(at) - 1); n = min(i + 1, len(at) - 1)
                b[j, INDEX[at[i][0]]] += 1 - u; b[j, INDEX[at[n][0]]] += u
            line.append(l); wt.append(w); out.append(o); bone.append(b); first.append(first[-1] + len(l))
        self.first = np.array(first); self.line, self.wt, self.out, self.bone = map(np.concatenate, (line, wt, out, bone))
        self.kind = np.array([p[0] for p in self.parts]); self.seam = np.array([p[1] for p in self.parts], float)
        a, b = self.first[:-1], self.first[1:]
        self.mids = np.array([(self.line[i:j].min(0) + self.line[i:j].max(0)) / 2 for i, j in zip(a, b)])
        self.reach = np.array([np.linalg.norm(self.line[i:j] - c, axis=1).max() + self.wt[i:j].max() for i, j, c in zip(a, b, self.mids)])

    def far(self, P):
        return _far(P, self.first, self.line, self.out, self.wt, self.seam, self.mids, self.reach, np.full(len(P), .3), .1, np.zeros(len(self.seam), bool))

    def nearest(self, P): return _nearest(P, self.first, self.line, self.out, self.wt, self.mids, self.reach)


@njit(parallel=True, fastmath=True, cache=True)
def _nearest(P, first, line, out, wt, mids, reach):
    """Which part is outermost at each place, how far along it that is, and the angle round it. And the next one's share."""
    n = len(P)
    part, along, turn, dist = np.zeros(n, np.int64), np.zeros(n), np.zeros(n), np.empty(n)
    for i in prange(n):
        best = 1e9
        for m in range(len(mids)):
            if (P[i, 0] - mids[m, 0]) ** 2 + (P[i, 1] - mids[m, 1]) ** 2 + (P[i, 2] - mids[m, 2]) ** 2 > (reach[m] + .1) ** 2: continue
            d, t = _one(P[i, 0], P[i, 1], P[i, 2], line, out, wt, first[m], first[m + 1])
            if d < best: best = d; part[i] = m; along[i] = t
        m = part[i]; j = min(int(along[i]), first[m + 1] - first[m] - 2) + first[m]
        a, b = line[j], line[j + 1]
        ex, ey, ez = b[0] - a[0], b[1] - a[1], b[2] - a[2]
        l = np.sqrt(ex * ex + ey * ey + ez * ez) + 1e-9; ex /= l; ey /= l; ez /= l
        ux, uy, uz = (0., 0., 1.) if abs(ez) < .8 else (1., 0., 0.)
        k = ux * ex + uy * ey + uz * ez; ux -= k * ex; uy -= k * ey; uz -= k * ez
        l2 = np.sqrt(ux * ux + uy * uy + uz * uz); ux /= l2; uy /= l2; uz /= l2
        vx, vy, vz = ey * uz - ez * uy, ez * ux - ex * uz, ex * uy - ey * ux
        qx, qy, qz = P[i, 0] - a[0], P[i, 1] - a[1], P[i, 2] - a[2]
        turn[i] = np.arctan2(qx * vx + qy * vy + qz * vz, qx * ux + qy * uy + qz * uz)
        along[i] = along[i] * l; dist[i] = best
    return part, along, turn, dist


@njit(fastmath=True, cache=True)
def _hash(x, y, z):
    h = (x * 73856093) ^ (y * 19349663) ^ (z * 83492791)
    h = (h ^ (h >> 13)) * 1274126177 & 0x7fffffff
    return ((h ^ (h >> 16)) & 0xffff) / 65535.


@njit(parallel=True, fastmath=True, cache=True)
def noise(P):
    out = np.empty(len(P))
    for i in prange(len(P)):
        x, y, z = np.floor(P[i, 0]), np.floor(P[i, 1]), np.floor(P[i, 2])
        u, v, w = P[i, 0] - x, P[i, 1] - y, P[i, 2] - z
        u = u * u * (3 - 2 * u); v = v * v * (3 - 2 * v); w = w * w * (3 - 2 * w)
        x, y, z = int(x), int(y), int(z); s = 0.
        for a in (0, 1):
            for b in (0, 1):
                for c in (0, 1): s += _hash(x + a, y + b, z + c) * (u if a else 1 - u) * (v if b else 1 - v) * (w if c else 1 - w)
        out[i] = s
    return out


def rough(P, f, n=4):
    return sum(noise(P * f * 2 ** i + 17 * i) * .5 ** i for i in range(n)) / sum(.5 ** i for i in range(n))


def step(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def mix(a, b, t): return a + (b - a) * np.asarray(t)[:, None]


# --- What they are made of: how high it stands there, then its colour, how it gleams and how it glows ---

def bark_height(P, part, along, turn):
    q = np.stack([np.cos(turn) * 2.6 + part * 3.1, np.sin(turn) * 2.6, along * 9], 1)
    ridge = 1 - np.abs(noise(q * 2.1) - .5) * 2
    return .0055 * ridge ** 2 + .003 * rough(P, 60, 3) + .004 * rough(P, 14, 2)


def moss_at(P, N, much): return step(.52, .66, rough(P, 9, 4) * .55 + .45 * np.clip(N[:, 1] * .5 + .5, 0, 1) + much)


def scratched(P):
    """Long thin marks, some one way and some another."""
    return np.maximum(step(.80, .86, noise(P * [22, 260, 30] + 5)), step(.81, .87, noise((P[:, [0, 1, 2]] + P[:, [1, 0, 1]] * [.6, .3, -.6]) * [260, 26, 40])))


def height(f, P, N, near):
    part, along, turn, _ = near
    k = f.kind[part]
    h = np.where(k == "bark", bark_height(P, part, along, turn), 0.)
    m = k == "bone"; h[m] = .002 * rough(P[m], 40, 3)
    m = k == "fur"; h[m] = .004 * noise(P[m] * [150, 34, 150])
    m = (k == "steel") | (k == "gilt"); h[m] = .0011 * rough(P[m], 30, 2) - .0016 * step(.72, .8, noise(P[m] * 90))
    m = k == "worn"
    if m.any(): h[m] = .0008 * rough(P[m], 24, 2) - .0014 * step(.78, .86, noise(P[m] * 60)) - .0004 * scratched(P[m])
    m = k == "linen"; h[m] = .0010 * noise(P[m] * 420)
    m = k == "dusk"; h[m] = .0005 * rough(P[m], 26, 2)
    m = (k == "mail") | (k == "rings"); h[m] = .0022 * np.abs(np.sin(P[m, 1] * 420) * np.sin((P[m, 0] + P[m, 2]) * 420))
    m = (k == "cloth") | (k == "hide") | (k == "pitch"); h[m] = .003 * rough(P[m], 22, 3) + .0008 * noise(P[m] * 260)
    if f.moss > -1:
        mo = np.where(k == "bark", moss_at(P, N, f.moss), 0); h = h + mo * (.006 + .005 * noise(P * 130))
    return h


def looks(f, P, N, near, open_):
    part, along, turn, _ = near
    k = f.kind[part]; n = len(P)
    c, shine, glow = np.zeros((n, 3)), np.zeros(n), np.zeros(n)
    big, small = rough(P, 7, 3), rough(P, 70, 2)

    m = k == "bark"
    if m.any():
        h = bark_height(P[m], part[m], along[m], turn[m]) / .0125
        b = mix(np.array([.055, .038, .028]), np.array([.30, .235, .175]), np.clip(h * 1.25 - .15, 0, 1)) * (.38 + .42 * big[m, None])
        wet = getattr(f, "wet", 0)
        # Hide that has lain in a bog: nearly black, red where it is torn, and it shines.
        if wet: b = mix(np.array([.016, .014, .014]), np.array([.125, .085, .066]), np.clip(h * 1.35 - .25, 0, 1)) * (.5 + .6 * big[m, None]); b = mix(b, np.array([.16, .030, .022]), step(.56, .72, big[m] * .6 + small[m] * .45) * .6)
        mo = moss_at(P[m], N[m], f.moss)
        green = mix(np.array([.045, .06, .018]), np.array([.21, .25, .07]), noise(P[m] * 130) * .6 + .4 * big[m])
        if wet: green = green * np.array([.50, .46, .55])
        c[m] = b * (1 - mo[:, None]) + green * mo[:, None]
        # Deep down between the roots of the chest it burns.
        heart = np.exp(-((P[m] - f.heart) ** 2 / np.array([.022, .035, .03]) * f.heart_size).sum(1)) * step(.80, .45, open_[m]) if f.heart_size else 0
        glow[m] = heart
        shine[m] = .5 * (1 - mo) * step(.1, .7, h) if wet else .1 * step(.6, .9, h)
    m = k == "ember"
    if m.any():
        # Coal: a dark crust, and fire in the cracks of it.
        crack = step(.80, .97, 1 - np.abs(noise(P[m] * 38) - .5) * 2) * .7 + step(.86, .98, 1 - np.abs(noise(P[m] * 75 + 9) - .5) * 2) * .5
        warm = np.clip(crack + .35 * big[m], 0, 1); eyes = P[m, 1] > f.at("neck")[1]
        warm[eyes] = .9
        c[m] = mix(np.array([.30, .03, .004]), np.array([1., .42, .07]), warm); glow[m] = .12 + .88 * warm
    m = k == "bone"; c[m] = mix(np.array([.20, .15, .10]), np.array([.62, .55, .43]), np.clip(big[m] * .8 + small[m] * .5 - .1, 0, 1)); shine[m] = .25
    m = k == "steel"
    if m.any():
        rust = step(.55, .75, big[m] * .6 + small[m] * .5)
        c[m] = mix(np.array([.33, .335, .35]), np.array([.17, .115, .08]), rust * .75) * (.7 + .5 * small[m, None]); shine[m] = 1 - .6 * rust
    m = k == "worn"
    if m.any():
        # Steel that has been used: dull and dark in the hollows, bright where it is scratched and at the edges, brown where water has stood.
        rust = step(.62, .80, big[m] * .62 + small[m] * .46) * step(1.02, .72, open_[m] * .8); bright = np.clip(scratched(P[m]) * .35 * step(.35, .7, big[m]) + step(.98, 1., open_[m]) * small[m] * .22, 0, 1)
        c[m] = mix(mix(np.array([.092, .095, .103]), np.array([.30, .305, .315]), bright), np.array([.13, .070, .040]), rust * .8) * (.78 + .36 * small[m, None]); shine[m] = np.clip(.84 + .15 * bright - .60 * rust - .22 * big[m], 0, 1)
    m = k == "linen"; c[m] = np.array([.50, .47, .39]) * (.60 + .55 * big[m, None]) * (.8 + .3 * small[m, None])
    m = k == "dusk"
    if m.any():
        # Steel that was blued in the fire, worn bright where it is touched.
        worn = step(.60, .95, big[m] * .5 + small[m] * .55) * .6
        c[m] = mix(np.array([.070, .072, .080]), np.array([.25, .25, .265]), worn) * (.88 + .24 * small[m, None]); shine[m] = .86 - .12 * worn
    m = k == "fur"; c[m] = mix(np.array([.018, .018, .020]), np.array([.075, .074, .078]), np.clip(noise(P[m] * [150, 34, 150]) * .9 + .25 * big[m] - .15, 0, 1))
    m = k == "rune"; c[m] = np.array([.30, .72, 1.]); glow[m] = .85
    m = k == "gilt"; c[m] = np.array([.72, .50, .20]) * (.7 + .5 * small[m, None]); shine[m] = .95
    m = k == "mail"; c[m] = np.array([.26, .26, .27]) * (.45 + .8 * np.abs(np.sin(P[m, 1] * 420) * np.sin((P[m, 0] + P[m, 2]) * 420)))[:, None]; shine[m] = .7
    m = k == "rings"; c[m] = np.array([.105, .105, .112]) * (.35 + .9 * np.abs(np.sin(P[m, 1] * 420) * np.sin((P[m, 0] + P[m, 2]) * 420)))[:, None] * (.7 + .5 * big[m, None]); shine[m] = .62
    m = k == "cloth"; c[m] = np.array([.62, .62, .62]) * (.72 + .5 * big[m, None]) * (.85 + .3 * small[m, None])
    m = k == "hide"; c[m] = np.array([.17, .10, .06]) * (.6 + .8 * big[m, None]); shine[m] = .22
    m = k == "pitch"; c[m] = np.array([.062, .043, .034]) * (.6 + .8 * big[m, None]); shine[m] = .26
    m = k == "dark"; c[m] = .012
    m = k == "skin"; c[m] = mix(np.array([.36, .20, .14]), np.array([.60, .39, .29]), np.clip(big[m] * .9 + small[m] * .3 - .1, 0, 1)); shine[m] = .18
    m = k == "wood"; c[m] = np.array([.16, .105, .06]) * (.6 + .7 * noise(P[m] * [240, 240, 22]))[:, None]; shine[m] = .15
    m = k == "rough"
    if m.any():
        # Iron that nobody oils.
        rust = step(.30, .62, big[m] * .6 + small[m] * .5)
        c[m] = mix(np.array([.19, .19, .20]), np.array([.16, .085, .05]), rust) * (.7 + .5 * small[m, None]); shine[m] = .85 - .6 * rust
    # Dirt gathers where little light gets in, and near the ground.
    dirt = np.clip((1 - open_) * .7 + .55 * step(.35, 0, P[:, 1]) * big, 0, 1) * (glow < .3)
    c = mix(c, np.array([.06, .045, .032]), dirt * .75); shine *= 1 - dirt
    # Mud that has splashed up on who walked here.
    if getattr(f, "mud", 0): splash = step(.42, .62, rough(P, 16, 3) * .8 + step(.95, .15, P[:, 1]) * .42 - .10) * step(1.05, .70, P[:, 1]) * (P[:, 1] < 1.05); c = mix(c, np.array([.040, .029, .021]), splash * .6); shine *= 1 - .7 * splash
    return np.clip(c, 0, 1), np.clip(shine, 0, 1), np.clip(glow, 0, 1)


# --- Those who are made here ---

def strands(f, kind, bones, count, off, thick, twist=1.2, ends=.35, seam=.016, over=.0):
    """Roots that wind round the line through `bones`, and thin out at both ends."""
    pts = [f.at(b) if isinstance(b, str) else b[1] for b in bones]; names = [b if isinstance(b, str) else b[0] for b in bones]
    fine = 4
    line = spline(pts, fine)
    side = np.gradient(line, axis=0); side /= np.linalg.norm(side, axis=1, keepdims=True)
    u = np.cross(side, (0.13, .2, .97)); u /= np.linalg.norm(u, axis=1, keepdims=True); v = np.cross(side, u)
    off = np.interp(np.linspace(0, 1, len(line)), np.linspace(0, 1, len(np.atleast_1d(off))), np.atleast_1d(off))
    thick = np.interp(np.linspace(0, 1, len(line)), np.linspace(0, 1, len(np.atleast_1d(thick))), np.atleast_1d(thick))
    for n in range(count):
        a0 = 6.283 * n / count + f.r.uniform(-.3, .3); tw = twist * f.r.uniform(.5, 1.4) * f.r.choice([-1, 1]); big = f.r.uniform(.7, 1.3)
        start = int(f.r.uniform(0, over * len(line))); end = len(line) - int(f.r.uniform(0, over * len(line)))
        places = []
        for i in range(start, end):
            t = i / (len(line) - 1); a = a0 + tw * t * 3.1
            o = off[i] * (1 + .22 * np.sin(n * 2.3 + t * 9))
            p = line[i] + (u[i] * np.cos(a) + v[i] * np.sin(a)) * o
            w = thick[i] * big * (1 - ends * abs(2 * (i - start) / max(end - start - 1, 1) - 1) ** 2)
            places.append((names[min((i + fine // 2) // fine, len(names) - 1)], p, w, w))
        f.add(kind, seam, places)


def branch(f, bone, a, way, long, thick, forks, kind="bark", curl=.35):
    """A dead branch out of `a`, that forks."""
    way = np.asarray(way, float) / np.linalg.norm(way); p = np.array(a, float); places = []
    for i in range(5):
        places.append((bone, p.copy(), thick * (1 - i * .19), thick * (1 - i * .19)))
        way = way + f.r.normal(size=3) * curl * .5 + np.array([0, .16, 0]); way /= np.linalg.norm(way)
        p = p + way * long / 4
    f.add(kind, .012, places)
    if forks:
        for i in range(1, 4):
            w = f.r.normal(size=3) * .75 + way * .8 + np.array([0, .25, 0])
            branch(f, bone, places[i][1], w, long * f.r.uniform(.4, .65), thick * .6 * (1 - i * .12), forks - 1, kind, curl)


def grown(f, much):
    """So many times thicker about their bones, limb by limb, with all that lies on them: another weight on the same frame."""
    for i, (kind, seam, places, out) in enumerate(f.parts):
        new = []
        for b, p, w, t in places:
            k = much.get(b, much.get(b.split("_")[0], 1))
            o = f.at(b); q = np.array(p, float)
            if b.split("_")[0] in ("arm", "fore", "hand", "grip", "curl", "shoulder"): q[1:] = o[1:] + (q[1:] - o[1:]) * k
            else: q[[0, 2]] = o[[0, 2]] + (q[[0, 2]] - o[[0, 2]]) * k
            new.append((b, q, w * k, t * k))
        f.parts[i] = (kind, seam, new, out)
    return f


def gnarl(library):
    """A stump that walks: low and broad, with one arm that has grown far too large."""
    f = rotling(library, {"arm": 1.22, "fore": 1.42, "hand": 1.45, "grip": 1.2, "thigh": .84, "shin": .76, "foot": 1.1, "neck": .45, "head": 1.05, "shoulder": 1.4}, 23, crown=9)
    return grown(f, {"arm_r": 2.1, "fore_r": 2.2, "hand_r": 1.9, "grip_r": 1.8, "curl_r": 1.7, "shoulder_r": 1.6, "arm": 1.3, "fore": 1.25, "chest": 1.5, "belly": 1.6, "waist": 1.6, "hips": 1.35, "thigh": 1.45, "shin": 1.4, "foot": 1.25})


def reed(library):
    """Tall and starved: arms to the ground, and a head that hangs before it."""
    f = rotling(library, {"arm": 1.42, "fore": 1.72, "hand": 1.5, "grip": 1.35, "thigh": 1.2, "shin": 1.24, "foot": 1, "neck": 1.7, "head": .95, "shoulder": .85}, 41, crown=3)
    return grown(f, {"chest": .78, "belly": .62, "waist": .66, "hips": .8, "arm": .8, "fore": .78, "thigh": .8, "shin": .78})


def rotling(library, stretch=None, seed=5, crown=6):
    f = Figure(library, stretch or {"arm": 1.12, "fore": 1.32, "hand": 1.28, "grip": 1.1, "thigh": 1, "shin": .92, "foot": .95, "neck": .75, "head": 1, "shoulder": 1}, seed)
    f.moss, f.heart, f.heart_size, f.wet = -.13, f.at("chest") + [0, .02, .02], 1., 1.
    c, h, w = f.at("chest"), f.at("hips"), f.at("waist")
    # A cage of roots, with embers inside.
    strands(f, "bark", ["hips", "waist", "belly", "chest", ("chest", c + [0, .13, -.01]), ("neck", f.at("neck"))], 11, [.095, .085, .12, .15, .13, .045], [.030, .024, .024, .027, .030, .02], .8, .1)
    f.add("ember", .01, [("belly", f.at("belly") + [0, 0, 0], .05, .05), ("chest", c, .085, .08), ("chest", c + [0, .09, 0], .05, .05)])
    f.add("bark", .03, [("hips", h + [-.085, .02, 0], .07, .06), ("hips", h + [0, .0, 0], .085, .075), ("hips", h + [.085, .02, 0], .07, .06)])
    f.add("bark", .03, [("waist", w + [0, 0, -.06], .035, .03), ("belly", f.at("belly") + [0, 0, -.09], .035, .035), ("chest", c + [0, .02, -.12], .045, .04), ("chest", c + [0, .14, -.10], .06, .05), ("neck", f.at("neck") + [0, .0, -.02], .04, .04)])
    for s, side in (("l", 1), ("r", -1)):
        strands(f, "bark", [("chest", c + [side * .05, .10, 0]), f"shoulder_{s}", f"arm_{s}", f"fore_{s}", f"hand_{s}"], 6, [.03, .05, .046, .032, .028], [.036, .042, .034, .026, .024], 1.5, .15)
        strands(f, "bark", [("hips", f.at(f"thigh_{s}") + [side * .01, .07, 0]), f"thigh_{s}", f"shin_{s}", f"foot_{s}"], 6, [.045, .062, .044, .030], [.034, .044, .034, .026], 1.1, .12)
        # Moss-grown stumps on the shoulders.
        a = f.at(f"arm_{s}")
        f.add("bark", .03, [(f"shoulder_{s}", a + [-side * .06, .03, 0], .055, .05), (f"arm_{s}", a + [side * .03, .045, 0], .075, .06), (f"arm_{s}", a + [side * .10, .02, 0], .045, .04)])
        for i in range(3): branch(f, f"arm_{s}" if i else f"shoulder_{s}", a + [side * (.05 * i - .03), .07, .02 - .04 * i], [side * .5, 1, -.5 + .3 * i], .16 + .10 * f.r.random(), .017, 1)
        # Three long fingers and a thumb, of thorn.
        hnd, g, k = f.at(f"hand_{s}"), f.at(f"grip_{s}"), f.at(f"curl_{s}")
        way = (g - hnd) / np.linalg.norm(g - hnd)
        f.add("bark", .02, [(f"hand_{s}", hnd, .034, .028), (f"hand_{s}", (hnd + g) / 2, .045, .026), (f"grip_{s}", g, .038, .022)], (0, 1, .1))
        for z in (-.034, 0, .034):
            b = g + [0, 0, z]
            f.add("bone", .008, [(f"hand_{s}", b - way * .03, .016, .016), (f"grip_{s}", b + way * .05 + [0, .006, z * .5], .0145, .0145), (f"curl_{s}", b + way * .13 + [0, -.012, z], .011, .011), (f"curl_{s}", b + way * .20 + [0, -.05, z], .004, .004)])
        f.add("bone", .008, [(f"hand_{s}", hnd + way * .03 + [0, 0, .035], .016, .016), (f"hand_{s}", hnd + way * .08 + [0, -.01, .085], .012, .012), (f"hand_{s}", hnd + way * .15 + [0, -.035, .11], .004, .004)])
        # Feet that spread like roots.
        ft, t = f.at(f"foot_{s}"), f.at(f"toes_{s}")
        for x, z in ((-.07, .13), (0, .19), (.07, .13), (.02, -.12)):
            f.add("bark", .02, [(f"foot_{s}", ft + [0, -.01, 0], .036, .036), (f"foot_{s}", np.array([ft[0] + x * .6, .045, ft[2] + z * .55]), .027, .026), (f"toes_{s}" if z > 0 else f"foot_{s}", np.array([ft[0] + x, .018, ft[2] + z]), .013, .014), (f"toes_{s}" if z > 0 else f"foot_{s}", np.array([ft[0] + x * 1.3, .006, ft[2] + z * 1.32]), .004, .005)])
    # A long skull of bark, split where eyes would be, with a crown of broken branches.
    e = f.at("head")
    f.add("bark", .03, [("head", e + [0, .13, -.05], .085, .085), ("head", e + [0, .10, .05], .078, .088), ("head", e + [0, .02, .13], .052, .06), ("head", e + [0, -.06, .19], .024, .03)])
    f.both("bark", .012, [("head", e + [.02, .165, .12], .016, .014), ("head", e + [.055, .145, .105], .018, .015), ("head", e + [.085, .10, .05], .018, .015), ("head", e + [.08, .03, .03], .015, .012)])
    f.both("ember", .002, [("head", e + [.022, .108, .131], .011, .008), ("head", e + [.040, .118, .116], .013, .010), ("head", e + [.058, .115, .094], .008, .008)])
    f.both("bark", .008, [("head", e + [.012, .01, .165], .010, .010), ("head", e + [.045, -.01, .13], .012, .012), ("head", e + [.055, -.02, .06], .013, .013), ("neck", e + [.045, -.04, 0], .02, .02)])
    for i in range(crown):
        a = -1.9 + 3.8 * i / (crown - 1)
        branch(f, "head", e + [.07 * np.sin(a), .19, -.03 - .04 * np.cos(a)], [np.sin(a) * .9, 1, -.65], .22 + .12 * f.r.random(), .019, 1)
    # Lichen and thin roots that hang from the arms and the hips.
    for i in range(16):
        s = "lr"[i % 2]; t = f.r.uniform(.1, 1)
        p = f.between(f"arm_{s}", f"fore_{s}", t) if i < 9 else h + [f.r.uniform(-.11, .11), -.03, f.r.uniform(-.08, .08)]
        b = f"arm_{s}" if i < 9 else "hips"; l = f.r.uniform(.10, .24)
        f.add("bark", .008, [(b, p, .010, .010), (b, p + [f.r.normal() * .01, -l * .5, f.r.normal() * .015], .0075, .0075), (b, p + [f.r.normal() * .02, -l, f.r.normal() * .02], .0035, .0035)])
    return f


def king(library):
    f = Figure(library, {"arm": 1.35, "fore": 1.45, "hand": 1.35, "grip": 1.2, "thigh": .92, "shin": .85, "foot": .9, "belly": 1.15, "chest": 1.25, "neck": .55, "shoulder": 1.45}, 11)
    f.moss, f.heart, f.heart_size = -.035, f.at("chest") + [0, 0, .05], .55
    c, h = f.at("chest"), f.at("hips")
    strands(f, "bark", ["hips", "waist", "belly", "chest", ("chest", c + [0, .17, -.02]), ("neck", f.at("neck"))], 15, [.12, .13, .19, .235, .20, .07], [.042, .036, .036, .042, .046, .03], .7, .1)
    f.add("ember", .01, [("waist", f.at("waist"), .07, .07), ("belly", f.at("belly"), .12, .11), ("chest", c, .16, .14), ("chest", c + [0, .12, 0], .10, .09)])
    f.add("bark", .05, [("hips", h + [-.10, .03, 0], .10, .09), ("hips", h + [0, .02, 0], .12, .10), ("hips", h + [.10, .03, 0], .10, .09)])
    f.add("bark", .06, [("belly", f.at("belly") + [0, 0, -.14], .07, .06), ("chest", c + [0, .06, -.21], .13, .10), ("chest", c + [0, .22, -.20], .15, .12), ("neck", f.at("neck") + [0, .06, -.08], .07, .07)])
    for s, side in (("l", 1), ("r", -1)):
        big = 1.25 if s == "r" else 1.
        strands(f, "bark", [("chest", c + [side * .08, .15, 0]), f"shoulder_{s}", f"arm_{s}", f"fore_{s}", f"hand_{s}"], 8, np.array([.05, .09, .075, .058, .062]) * big, np.array([.05, .06, .05, .042, .046]) * big, 1.3, .1)
        strands(f, "bark", [("hips", f.at(f"thigh_{s}") + [side * .01, .09, 0]), f"thigh_{s}", f"shin_{s}", f"foot_{s}"], 8, [.07, .092, .072, .062], [.05, .058, .05, .046], 1., .1)
        a = f.at(f"arm_{s}")
        f.add("bark", .06, [(f"shoulder_{s}", a + [-side * .12, .06, -.03], .13, .11), (f"arm_{s}", a + [side * .02, .08, -.02], .15, .12), (f"arm_{s}", a + [side * .14, .04, 0], .10, .085)])
        for i in range(6): branch(f, f"arm_{s}" if i % 2 else f"shoulder_{s}", a + [side * (.045 * i - .12), .15, .06 - .05 * (i % 4)], [side * (.25 + .12 * i), 1, -.6 + .2 * (i % 4)], .26 + .22 * f.r.random(), .028, 2)
        hnd, g, k = f.at(f"hand_{s}"), f.at(f"grip_{s}"), f.at(f"curl_{s}")
        way = (g - hnd) / np.linalg.norm(g - hnd)
        f.add("bark", .04, [(f"hand_{s}", hnd, .075 * big, .07 * big), (f"hand_{s}", (hnd + g) / 2, .095 * big, .065 * big), (f"grip_{s}", g, .085 * big, .05 * big)], (0, 1, .1))
        for z in (-.068, -.023, .023, .068):
            b = g + [0, 0, z * big]
            f.add("bark", .012, [(f"hand_{s}", b - way * .04, .032 * big, .032 * big), (f"grip_{s}", b + way * .07 + [0, .01, z * .3], .028 * big, .028 * big), (f"curl_{s}", b + way * .16 + [0, -.02, z * .5], .021 * big, .021 * big), (f"curl_{s}", b + way * .23 + [0, -.075, z * .5], .008, .008)])
        ft = f.at(f"foot_{s}")
        for x, z in ((-.13, .16), (-.03, .25), (.10, .20), (.13, -.02), (-.02, -.18)):
            f.add("bark", .04, [(f"foot_{s}", ft + [0, .0, 0], .065, .065), (f"foot_{s}", np.array([ft[0] + x * .6, .07, ft[2] + z * .55]), .05, .05), (f"toes_{s}" if z > .1 else f"foot_{s}", np.array([ft[0] + x, .03, ft[2] + z]), .027, .028), (f"toes_{s}" if z > .1 else f"foot_{s}", np.array([ft[0] + x * 1.35, .008, ft[2] + z * 1.35]), .006, .008)])
    e = f.at("head") + [0, 0, .06]
    f.add("bark", .04, [("head", e + [0, .13, -.08], .10, .10), ("head", e + [0, .10, .04], .092, .105), ("head", e + [0, -.01, .14], .066, .075), ("head", e + [0, -.13, .19], .032, .04)])
    f.both("bark", .015, [("head", e + [.015, .185, .125], .022, .018), ("head", e + [.06, .165, .115], .025, .02), ("head", e + [.10, .11, .05], .024, .02), ("head", e + [.09, .02, .03], .02, .016)])
    f.both("ember", .002, [("head", e + [.026, .112, .146], .014, .010), ("head", e + [.048, .124, .128], .016, .012), ("head", e + [.070, .122, .100], .010, .010)])
    # A beard of roots.
    for i in range(13):
        x = -.075 + .0125 * i; l = f.r.uniform(.16, .36) * (1 - abs(x) * 5)
        f.add("bark", .012, [("head", e + [x, -.03 - .3 * abs(x), .15 - abs(x)], .017, .017), ("head", e + [x * 1.1, -.03 - l * .5, .185 - abs(x)], .012, .012), ("head", e + [x * 1.3 + f.r.normal() * .02, -.03 - l, .16 - abs(x)], .004, .004)])
    # A crown like the antlers of a stag that has been dead for long.
    for side in (1, -1):
        p, way, places = e + [side * .06, .20, -.04], np.array([side * .75, .85, -.25]), []
        for i in range(7):
            places.append(("head", p.copy(), .036 * (1 - i * .125), .036 * (1 - i * .125)))
            way = way + np.array([side * (.16 if i < 3 else -.26), .05, .10]); way /= np.linalg.norm(way); p = p + way * .115
        f.add("bone", .015, places)
        for i in range(1, 6): branch(f, "head", places[i][1], [side * .25, 1, .55 - .22 * (i % 3)], .30 - .02 * i, .022, 1 if i < 4 else 0, "bone", .22)
    for i in range(40):
        s = "lr"[i % 2]; t = f.r.uniform(.05, 1)
        p, b = (f.between(f"arm_{s}", f"fore_{s}", t) + [0, -.05, 0], f"arm_{s}") if i < 18 else (h + [f.r.uniform(-.17, .17), -.02, f.r.uniform(-.13, .13)], "hips")
        l = f.r.uniform(.14, .42)
        f.add("bark", .01, [(b, p, .017, .017), (b, p + [f.r.normal() * .015, -l * .5, f.r.normal() * .02], .011, .011), (b, p + [f.r.normal() * .03, -l, f.r.normal() * .03], .004, .004)])
    return f


def knight(library):
    """One of the host: mail to the thighs, a surcoat belted over it that falls in folds, plate on the limbs, a pot helm with a cross of brass and a shield
    that comes to a point. The steel is worn, and the cloth has been out in the rain."""
    f = Figure(library, {"arm": 1.12, "shoulder": 1.06}, 3)
    f.moss, f.heart, f.heart_size, f.mud = -2, np.zeros(3), 0, 1
    h, w, b, c, n, e = (f.at(k) for k in ("hips", "waist", "belly", "chest", "neck", "head"))
    ahead = (0, 0, 1)
    ring = lambda p, x, z, bone, thick, kind, tilt=0: f.add(kind, .004, [(bone, p + [x * np.sin(a), tilt * np.cos(a), z * np.cos(a)], thick, thick) for a in np.linspace(0, 6.283, 13)])
    # Mail next to the body, down over the thighs.
    f.add("rings", .02, [("hips", h + [0, -.05, 0], .150, .112), ("waist", w, .142, .106), ("belly", b, .150, .112), ("chest", c, .172, .122), ("chest", c + [0, .12, 0], .148, .098), ("neck", n, .070, .070), ("head", e, .066, .070)], ahead)
    # The surcoat over a breastplate: broad over the breast and drawn in under the belt.
    f.add("cloth", .012, [("hips", h + [0, .02, .004], .158, .122), ("waist", w + [0, -.03, .004], .148, .114), ("waist", w + [0, .010, .004], .146, .112), ("belly", b + [0, 0, .010], .164, .126), ("chest", c + [0, -.02, .016], .184, .142), ("chest", c + [0, .06, .014], .184, .138), ("chest", c + [0, .125, .002], .142, .106), ("chest", c + [0, .160, -.004], .092, .076)], ahead)
    # Creases from the shoulders in to the belt.
    f.both("cloth", .012, [("chest", c + [.120, .08, .106], .008, .008), ("chest", c + [.100, -.03, .136], .011, .011), ("belly", b + [.070, .0, .122], .011, .011), ("waist", w + [.040, .015, .110], .009, .009)])
    f.both("cloth", .012, [("chest", c + [.150, .03, .075], .008, .008), ("belly", b + [.135, .03, .082], .011, .011), ("waist", w + [.095, .015, .080], .010, .010)])
    f.both("cloth", .012, [("chest", c + [.080, .06, -.118], .009, .009), ("belly", b + [.062, .02, -.108], .012, .012), ("waist", w + [.040, .015, -.104], .009, .009)])
    # Below the belt it falls in folds, wider the farther down, open before and behind so that one can stride. Each fold goes with the leg it lies on.
    many = 22
    for i in range(many):
        a = 6.283 * (i + .5) / many; out = np.array([np.sin(a), 0, np.cos(a)]); s = "l" if a < 3.1416 else "r"
        slit = min(abs(np.cos(a)), 1) ** 14; deep = (.012 if i % 2 else -.007); long = .43 + f.r.uniform(-.018, .018)
        leg = f"thigh_{s}"
        at = lambda y, x, z, d: h + [out[0] * (x + d) + slit * .012 * np.sign(out[0]) * (-y / .3), y, out[2] * (z + d) + .004]
        f.add("cloth", .007, [("hips", at(.055, .146, .112, 0), .028, .012), ("hips", at(-.025, .170, .138, deep * .5), .034, .013), (leg, at(-.13, .198, .176, deep), .040, .013), (leg, at(-.27, .212, .198, deep * 1.7), .044, .012), (leg, at(.055 - long, .222, .212, deep * 2.2), .046, .011)], out)
    # The mail shows under the hem.
    f.both("rings", .012, [("thigh_l", f.between("thigh_l", "shin_l", .40), .080, .084), ("thigh_l", f.between("thigh_l", "shin_l", .78), .080, .084)])
    # A belt with a tongue that hangs, a sword belt aslant and what the sword goes down in.
    ring(w + [0, -.025, .004], .152, .117, "waist", .014, "hide")
    f.add("gilt", .002, [("waist", w + [-.020, -.025, .131], .017, .009), ("waist", w + [.020, -.025, .131], .017, .009)], ahead)
    f.add("hide", .002, [("waist", w + [.034, -.030, .134], .012, .005), ("hips", h + [.046, .000, .146], .012, .005), ("hips", h + [.050, -.110, .172], .011, .005)], ahead)
    f.add("hide", .003, [("hips", h + [.172 * np.sin(a), .030 - .050 * np.sin(a), .004 + .136 * np.cos(a)], .016, .007) for a in np.linspace(0, 6.283, 13)])
    q, down = h + [.215, -.020, .060], np.array([.10, -.80, -.58]); down /= np.linalg.norm(down)
    f.add("hide", .003, [("hips", q, .030, .013), ("hips", q + down * .40, .026, .012), ("hips", q + down * .74, .014, .009)], (1, 0, 0))
    for t in (.0, .70): f.add("worn", .001, [("hips", q + down * t, .033 - .018 * t, .016), ("hips", q + down * (t + .05), .032 - .020 * t, .0155)], (1, 0, 0))
    f.add("hide", .005, [("hips", h + [-.168, -.030, .040], .030, .022), ("hips", h + [-.182, -.095, .040], .038, .028)])
    # On the breast a branch with three twigs, sewn on, not dyed.
    m = c + [0, .010, .154]
    on = lambda x, y: m + [x, y, -x * x * 1.3 - max(y - .05, 0) * .35 - max(-y - .03, 0) * .10]
    f.add("linen", .001, [("chest", on(0, y), .0075, .008) for y in (-.075, -.03, .02, .07)], ahead)
    for y, l in ((-.035, .050), (.005, .046), (.040, .034)):
        f.both("linen", .001, [("chest", on(0, y), .006, .008), ("chest", on(l * .55, y + l * .35), .006, .008), ("chest", on(l, y + l * .95), .0045, .008)], ahead)
    # Mail from the helm to the shoulders, and a roll of cloth round the neck.
    f.add("rings", .012, [("head", e + [0, -.005, .004], .082, .094), ("neck", n + [0, .050, 0], .090, .096), ("chest", n + [0, -.005, -.004], .128, .112), ("chest", n + [0, -.045, -.004], .158, .120)], ahead)
    # The helm: a pot of plates that comes to a ridge before, with a flat crown, bands of brass in a cross and a slit that is black.
    f.add("worn", .010, [("head", e + [0, -.055, .016], .083, .104), ("head", e + [0, .02, .014], .096, .116), ("head", e + [0, .11, .008], .103, .120), ("head", e + [0, .180, .000], .094, .110), ("head", e + [0, .200, -.002], .060, .072), ("head", e + [0, .206, -.002], .008, .010)], ahead)
    f.add("worn", .014, [("head", e + [0, -.055, .116], .012, .012), ("head", e + [0, .03, .134], .013, .013), ("head", e + [0, .11, .126], .011, .011), ("head", e + [0, .16, .106], .007, .007)], ahead)
    f.add("gilt", .002, [("head", e + [.107 * np.sin(a), .118, .006 - .124 * np.cos(a)], .0045, .0085) for a in np.linspace(-1.5, 1.5, 11)], (0, 0, -1))
    front = lambda x, y, out=0: e + [x, y, .012 + np.sqrt(max(1 - (x / .106) ** 2, .02)) * .119 + max(.016 - abs(x) * .5, 0) + out]
    f.both("gilt", .002, [("head", front(x, .118, .001), .0095, .005) for x in (0, .03, .06, .088)] + [("head", e + [.106, .118, .005], .005, .0095)], (0, 1, 0))
    f.add("gilt", .002, [("head", front(0, y, .003 - max(y - .12, 0) * .28), .0085, .006) for y in (-.045, .0, .05, .10, .15)], ahead)
    f.both("dark", .0005, [("head", front(x, .090, .003), .0095, .0062) for x in (.020, .045, .068, .086)], (0, 0, 1))
    for x in (.028, .044, .060):
        for y in (.045, .020, -.005): f.add("dark", .0004, [("head", front(x, y, .003), .0040, .005), ("head", front(x, y - .006, .003), .0040, .005)], ahead)
    f.add("worn", .003, [("head", e + [.090 * np.sin(a), .186, -.003 + .105 * np.cos(a)], .006, .006) for a in np.linspace(0, 6.283, 17)])
    f.add("worn", .003, [("head", e + [.092 * np.sin(a), -.052 - .012 * np.cos(a), .016 + .112 * np.cos(a)], .006, .006) for a in np.linspace(0, 6.283, 17)])
    a, fo, hn, g, k = (f.at(x) for x in ("arm_l", "fore_l", "hand_l", "grip_l", "curl_l"))
    # The arms: mail, and plates in straps over it.
    f.both("rings", .02, [("chest", c + [.10, .13, -.01], .068, .068), ("shoulder_l", a + [-.02, 0, 0], .072, .068), ("arm_l", f.between("arm_l", "fore_l", .5), .060, .062), ("fore_l", fo, .052, .054), ("fore_l", f.between("fore_l", "hand_l", .3), .044, .044), ("hand_l", hn, .032, .032)])
    for i in range(3):
        bone = "shoulder_l" if i == 0 else "arm_l"; x = -.040 + .042 * i
        f.both("worn", .003, [(bone, a + [x, .035 - .012 * i, -.088], .030, .008), (bone, a + [x + .012, .106 - .016 * i, 0], .038, .010), (bone, a + [x, .035 - .012 * i, .092], .030, .008)], (.3, 1, 0))
        f.both("worn", .001, [(bone, a + [x + .020, .062 - .012 * i, z * .080], .0052, .0052) for z in (1, .99)]); f.both("worn", .001, [(bone, a + [x + .020, .062 - .012 * i, -z * .080], .0052, .0052) for z in (1, .99)])
    f.both("worn", .004, [("arm_l", f.between("arm_l", "fore_l", .48) + [0, .012, 0], .062, .056), ("arm_l", f.between("arm_l", "fore_l", .76) + [0, .012, 0], .057, .052)])
    f.both("worn", .006, [("fore_l", fo + [-.03, 0, -.03], .043, .043), ("fore_l", fo + [.0, 0, -.045], .052, .036), ("fore_l", fo + [.03, 0, -.03], .043, .043)])
    f.both("worn", .005, [("fore_l", f.between("fore_l", "hand_l", .24), .049, .049), ("fore_l", f.between("fore_l", "hand_l", .6), .046, .044), ("fore_l", f.between("fore_l", "hand_l", .88), .040, .038)])
    for t in (.36, .70): f.both("hide", .002, [("fore_l", f.between("fore_l", "hand_l", t - .015), .0510, .0500), ("fore_l", f.between("fore_l", "hand_l", t + .015), .0505, .0495)] if t < .5 else [("fore_l", f.between("fore_l", "hand_l", t - .015), .0475, .0455), ("fore_l", f.between("fore_l", "hand_l", t + .015), .0465, .0445)])
    f.both("hide", .006, [("hand_l", hn, .040, .036), ("hand_l", (hn + g) / 2, .043, .024), ("grip_l", g, .042, .020)], (0, 1, .1))
    f.both("worn", .003, [("hand_l", hn + [.012, .020, 0], .038, .016), ("hand_l", (hn + g) / 2 + [.010, .014, 0], .040, .013)], (0, 1, 0))
    for z in (-.034, -.011, .012, .035):
        f.both("hide", .003, [("grip_l", g + [-.01, 0, z], .012, .012), ("grip_l", (g + k) / 2 + [0, .003, z], .012, .012), ("curl_l", k + [.0, 0, z], .011, .011), ("curl_l", k + [.04, -.006, z * .9], .009, .009)])
    f.both("hide", .004, [("hand_l", hn + [.03, -.005, .035], .015, .015), ("hand_l", hn + [.065, -.012, .062], .0135, .0135), ("hand_l", hn + [.10, -.02, .066], .010, .010)])
    # The legs.
    t, s, ft, to = (f.at(x) for x in ("thigh_l", "shin_l", "foot_l", "toes_l"))
    f.both("hide", .02, [("thigh_l", t + [0, .02, 0], .080, .084), ("thigh_l", f.between("thigh_l", "shin_l", .5), .072, .076), ("shin_l", s, .057, .060), ("shin_l", f.between("shin_l", "foot_l", .4), .054, .058), ("foot_l", ft, .039, .044)])
    f.both("worn", .008, [("thigh_l", s + [0, .06, .025], .058, .050), ("shin_l", s + [0, 0, .040], .060, .050), ("shin_l", s + [0, -.055, .025], .054, .048)])
    f.both("worn", .004, [("shin_l", s + [.050, .0, .020], .010, .030), ("shin_l", s + [.066, .0, .010], .006, .020)], (1, 0, 0))
    f.both("worn", .006, [("shin_l", f.between("shin_l", "foot_l", .18), .059, .060), ("shin_l", f.between("shin_l", "foot_l", .38) + [0, 0, -.008], .062, .065), ("shin_l", f.between("shin_l", "foot_l", .8), .046, .048), ("foot_l", ft + [0, .02, 0], .048, .051)])
    for t_ in (.34, .70): f.both("hide", .002, [("shin_l", f.between("shin_l", "foot_l", t_ - .012) + [0, 0, -.006], .0655, .0685), ("shin_l", f.between("shin_l", "foot_l", t_ + .012) + [0, 0, -.006], .065, .068)] if t_ < .5 else [("shin_l", f.between("shin_l", "foot_l", t_ - .012), .0545, .0565), ("shin_l", f.between("shin_l", "foot_l", t_ + .012), .0535, .0555)])
    f.both("worn", .008, [("foot_l", np.array([ft[0], .055, ft[2] - .045]), .041, .044), ("foot_l", np.array([ft[0], .055, ft[2] + .04]), .047, .046), ("toes_l", np.array([to[0], .035, to[2]]), .049, .033), ("toes_l", np.array([to[0], .025, to[2] + .09]), .020, .020)], (0, 1, .1))
    broader(f)
    # The sword lies across the right hand.
    r = f.at("grip_r") + [0, -.028, 0]
    f.add("pitch", .002, [("hand_r", r + [0, 0, -.07], .014, .014), ("hand_r", r + [0, 0, .07], .014, .014)])
    f.add("worn", .003, [("hand_r", r + [0, 0, -.10], .022, .022), ("hand_r", r + [0, 0, -.08], .018, .018)])
    f.add("worn", .003, [("hand_r", r + [-.11, 0, .092], .010, .010), ("hand_r", r + [0, 0, .078], .013, .013), ("hand_r", r + [.11, 0, .092], .010, .010)])
    f.add("blade", .001, [("hand_r", r + [0, 0, .08], .028, .0065), ("hand_r", r + [0, 0, .5], .024, .006), ("hand_r", r + [0, 0, .86], .018, .005), ("hand_r", r + [0, 0, .98], .003, .003)], (0, 1, 0))
    # The shield on the left arm: boards bent round it, that come to a point, with a rim, and the same branch on them.
    # It lies aslant of the arm, as one is strapped, so that the point is low both when the arm hangs and when it is held up.
    q = f.between("fore_l", "hand_l", .42) + [0, .080, .02]; low_, side_ = np.array([.80, 0, -.60]), np.array([.60, 0, .80])
    spot = lambda x, up, z: q + side_ * x + [0, up - x * x * .75, 0] - low_ * z
    low = lambda x: -.40 * np.sqrt(max(1 - (abs(x) / .235) ** 1.7, 0)) - .02
    for i in range(9):
        x = (i - 4) * .050
        f.add("cloth", .002, [("fore_l", spot(x, 0, .245), .030, .009), ("fore_l", spot(x, .004, .05), .030, .010), ("fore_l", spot(x, 0, low(x)), .026, .009)], (0, 1, 0))
    rim = [(x, .255) for x in np.linspace(-.225, .225, 7)] + [(x, low(x) - .008) for x in (.226, .205, .165, .11, .05, 0, -.05, -.11, -.165, -.205, -.226)] + [(-.225, .255)]
    f.add("worn", .002, [("fore_l", spot(x, 0, z), .012, .012) for x, z in rim])
    f.add("linen", .001, [("fore_l", spot(0, .0135, z), .013, .0045) for z in (-.27, -.10, .05, .20)], (0, 1, 0))
    for z, l in ((-.14, .13), (-.03, .13), (.07, .10)):
        for side in (1, -1): f.add("linen", .001, [("fore_l", spot(side * x * l, .0135, z + u * l), .010, .0045) for x, u in ((0, 0), (.55, .30), (1, .95))], (0, 1, 0))
    f.add("pitch", .003, [("fore_l", q + [-.05, -.022, -.09], .016, .006), ("fore_l", q + [-.05, -.115, 0], .016, .006), ("fore_l", q + [-.05, -.022, .09], .016, .006)], (0, 1, 0))
    return f


def robber(library, brute=False):
    """One of those who wait by the road: a hood, a cloth over the mouth, patched leather over a long shirt, and a short sword. The brute has no hood
    but a kettle hat, plates of what others have thrown away, and a maul."""
    f = Figure(library, {"arm": 1.14, "shoulder": 1.06} if brute else {}, 13 if brute else 11)
    f.moss, f.heart, f.heart_size = -2, np.zeros(3), 0
    k_ = 1.22 if brute else 1
    h, w, b, c, n, e = (f.at(k) for k in ("hips", "waist", "belly", "chest", "neck", "head"))
    ahead = (0, 0, 1)
    ring = lambda p, x, z, bone, thick, kind, tilt=0: f.add(kind, .004, [(bone, p + [x * np.sin(a), tilt * np.cos(a), z * np.cos(a)], thick, thick) for a in np.linspace(0, 6.283, 13)])
    f.add("hide", .02, [("hips", h + [0, -.05, 0], .145 * k_, .108 * k_), ("waist", w, .140 * k_, .104 * k_), ("belly", b, .152 * k_, .114 * k_), ("chest", c, .170 * k_, .122 * k_), ("chest", c + [0, .12, 0], .148 * k_, .098 * k_), ("neck", n, .064, .064)], ahead)
    f.add("cloth", .014, [("hips", h + [0, .05, 0], .155 * k_, .118 * k_), ("hips", h + [0, -.08, .004], .172 * k_, .136 * k_), ("hips", h + [0, -.24, .008], .190 * k_, .150 * k_)], ahead)
    # Straps across the breast, a belt, a pouch and a knife.
    f.add("pitch", .004, [("chest", c + [x * .15 * k_, .10 - .20 * (x + 1) * .5, (.098 + .034 * (1 - x * x)) * k_ + .012], .022, .009) for x in np.linspace(-1, 1, 7)], ahead)
    ring(w + [0, -.03, .003], .160 * k_, .122 * k_, "waist", .016, "pitch")
    f.add("gilt", .002, [("waist", w + [-.018, -.03, .128 * k_], .016, .009), ("waist", w + [.018, -.03, .128 * k_], .016, .009)], ahead)
    f.add("pitch", .005, [("hips", h + [.150 * k_, -.005, .05], .030, .026), ("hips", h + [.156 * k_, -.075, .05], .038, .030)])
    f.add("pitch", .002, [("hips", h + [-.150 * k_, .03, .05], .016, .010), ("hips", h + [-.165 * k_, -.14, .03], .009, .007)], (1, 0, 0))
    # The head.
    f.add("skin", .010, [("neck", n + [0, .04, .005], .052, .054), ("head", e + [0, .02, .020], .062, .072), ("head", e + [0, .10, .018], .074, .090), ("head", e + [0, .17, .0], .066, .080)], ahead)
    f.add("skin", .006, [("head", e + [0, .098, .104], .010, .010), ("head", e + [0, .066, .122], .014, .014)], ahead)
    f.both("skin", .005, [("head", e + [.012, .108, .098], .012, .010), ("head", e + [.045, .106, .084], .016, .010)], ahead)
    f.both("dark", .001, [("head", e + [.022, .090, .1035], .009, .005), ("head", e + [.040, .090, .095], .008, .005)], ahead)
    f.add("cloth", .010, [("head", e + [0, .052, .040], .074, .092), ("head", e + [0, -.005, .036], .068, .082), ("neck", n + [0, .045, .012], .082, .082), ("chest", n + [0, -.03, .012], .115, .098)], ahead)
    if brute:
        f.add("rough", .006, [("head", e + [0, .130, .004], .094, .110), ("head", e + [0, .185, .0], .088, .102), ("head", e + [0, .232, -.004], .050, .058)], ahead)
        f.add("rough", .003, [("head", e + [.118 * np.sin(a), .122, .004 + .134 * np.cos(a)], .030, .006) for a in np.linspace(0, 6.283, 17)], (0, 1, 0))
        f.add("rough", .008, [("chest", c + [0, -.05, .016], .178 * k_, .130 * k_), ("chest", c + [0, .04, .020], .186 * k_, .138 * k_), ("chest", c + [0, .115, .008], .150 * k_, .112 * k_)], ahead)
    else:
        f.add("hide", .012, [("head", e + [0, .060, -.030], .092, .086), ("head", e + [0, .135, -.022], .098, .104), ("head", e + [0, .195, -.030], .080, .088), ("head", e + [0, .232, -.062], .040, .046), ("head", e + [0, .222, -.110], .014, .016)], ahead)
        f.add("hide", .006, [("head", e + [.094 * np.sin(a), .115 + .098 * np.cos(a), .068 - .020 * abs(np.sin(a))], .015, .022) for a in np.linspace(-2.3, 2.3, 13)], ahead)
    f.add("hide", .015, [("neck", n + [-.10, .02, .02], .040, .034), ("neck", n + [-.08, .035, -.07], .046, .042), ("neck", n + [0, .035, -.115], .056, .046), ("neck", n + [.08, .035, -.07], .046, .042), ("neck", n + [.10, .02, .02], .040, .034)])
    a, fo, hn, g, k = (f.at(x) for x in ("arm_l", "fore_l", "hand_l", "grip_l", "curl_l"))
    f.both("cloth", .02, [("chest", c + [.10, .13, -.01], .068 * k_, .068 * k_), ("shoulder_l", a + [-.02, 0, 0], .070 * k_, .066 * k_), ("arm_l", f.between("arm_l", "fore_l", .5), .058 * k_, .058 * k_), ("fore_l", fo, .050 * k_, .050 * k_), ("fore_l", f.between("fore_l", "hand_l", .35), .046 * k_, .046 * k_)])
    f.both("skin", .015, [("fore_l", f.between("fore_l", "hand_l", .3), .038 * k_, .038 * k_), ("hand_l", hn, .030 * k_, .026 * k_), ("hand_l", (hn + g) / 2, .043, .022), ("grip_l", g, .040, .018)], (0, 1, .1))
    f.both("pitch", .004, [("fore_l", f.between("fore_l", "hand_l", .42), .046 * k_, .046 * k_), ("fore_l", f.between("fore_l", "hand_l", .70), .042 * k_, .040 * k_), ("fore_l", f.between("fore_l", "hand_l", .94), .037 * k_, .034 * k_)])
    for z in (-.034, -.011, .012, .035): f.both("skin", .003, [("grip_l", g + [-.01, 0, z], .011, .011), ("grip_l", (g + k) / 2 + [0, .003, z], .011, .011), ("curl_l", k + [0, 0, z], .010, .010), ("curl_l", k + [.04, -.006, z * .9], .008, .008)])
    f.both("skin", .004, [("hand_l", hn + [.03, -.005, .035], .014, .014), ("hand_l", hn + [.065, -.012, .062], .0125, .0125), ("hand_l", hn + [.10, -.02, .066], .009, .009)])
    # One shoulder has a pad, sewn of what there was.
    p = f.at("arm_l"); plate = "rough" if brute else "pitch"
    for i in range(3): f.add(plate, .003, [("shoulder_l" if i == 0 else "arm_l", p + [-.040 + .042 * i, .040 - .012 * i, -.078 * k_], .032, .010), ("shoulder_l" if i == 0 else "arm_l", p + [-.026 + .044 * i, (.092 - .016 * i) * k_, 0], .038, .012), ("shoulder_l" if i == 0 else "arm_l", p + [-.040 + .042 * i, .040 - .012 * i, .082 * k_], .032, .010)], (.3, 1, 0))
    t, s_, ft, to = (f.at(x) for x in ("thigh_l", "shin_l", "foot_l", "toes_l"))
    f.both("cloth", .02, [("thigh_l", t + [0, .02, 0], .088 * k_, .092 * k_), ("thigh_l", f.between("thigh_l", "shin_l", .5), .078 * k_, .082 * k_), ("shin_l", s_, .062 * k_, .064 * k_), ("shin_l", f.between("shin_l", "foot_l", .3), .058, .062)])
    f.both("pitch", .010, [("shin_l", f.between("shin_l", "foot_l", .22), .062 * k_, .066 * k_), ("shin_l", f.between("shin_l", "foot_l", .5), .056 * k_, .060 * k_), ("shin_l", f.between("shin_l", "foot_l", .85), .047, .050), ("foot_l", ft + [0, .01, 0], .048, .052)])
    f.both("pitch", .010, [("foot_l", np.array([ft[0], .050, ft[2] - .045]), .040, .043), ("foot_l", np.array([ft[0], .050, ft[2] + .04]), .046, .044), ("toes_l", np.array([to[0], .035, to[2] + .02]), .047, .032), ("toes_l", np.array([to[0], .030, to[2] + .08]), .030, .022)], (0, 1, .1))
    r = f.at("grip_r") + [0, -.028, 0]
    if brute:
        f.add("wood", .002, [("hand_r", r + [0, 0, -.34], .015, .015), ("hand_r", r + [0, 0, .30], .017, .017), ("hand_r", r + [0, 0, .86], .019, .019)])
        f.add("rough", .006, [("hand_r", r + [0, -.115, .80], .058, .052), ("hand_r", r + [0, .115, .80], .058, .052)], (0, 0, 1))
        f.add("rough", .003, [("hand_r", r + [0, -.125, .80], .066, .060), ("hand_r", r + [0, -.105, .80], .066, .060)], (0, 0, 1)); f.add("rough", .003, [("hand_r", r + [0, .105, .80], .066, .060), ("hand_r", r + [0, .125, .80], .066, .060)], (0, 0, 1))
    else:
        f.add("pitch", .002, [("hand_r", r + [0, 0, -.07], .014, .014), ("hand_r", r + [0, 0, .07], .014, .014)])
        f.add("rough", .003, [("hand_r", r + [0, 0, -.095], .020, .020), ("hand_r", r + [0, 0, -.078], .017, .017)])
        f.add("rough", .003, [("hand_r", r + [-.075, 0, .078], .010, .010), ("hand_r", r + [.075, 0, .078], .010, .010)])
        f.add("blade", .001, [("hand_r", r + [0, 0, .08], .028, .006), ("hand_r", r + [0, 0, .42], .030, .006), ("hand_r", r + [0, 0, .60], .024, .005), ("hand_r", r + [.012, 0, .72], .003, .003)], (0, 1, 0))
    f.parts = [("pitch" if kind == "hide" else kind, *rest) for kind, *rest in f.parts]
    return f


def brute(library): return robber(library, True)


def warden(library):
    """Whoever plays: a broad man in black plate with his helm shut, a long coat, a mantle of fur, a cloak, a long sword and a hand that is marked for magic."""
    f = Figure(library, {"arm": 1.22, "shoulder": 1.10}, 7)
    f.moss, f.heart, f.heart_size = -2, np.zeros(3), 0
    h, w, b, c, n, e = (f.at(k) for k in ("hips", "waist", "belly", "chest", "neck", "head"))
    ahead = (0, 0, 1)
    ring = lambda p, x, z, bone, thick, kind, tilt=0, many=13: f.add(kind, .004, [(bone, p + [x * np.sin(a), tilt * np.cos(a), z * np.cos(a)], thick, thick) for a in np.linspace(0, 6.283, many)])
    f.add("mail", .02, [("hips", h + [0, -.05, 0], .148, .110), ("waist", w, .138, .102), ("belly", b, .150, .112), ("chest", c, .168, .120), ("chest", c + [0, .12, 0], .145, .096), ("neck", n + [0, -.02, 0], .066, .066)], ahead)
    # A coat with long tails, one before and one behind each leg, so that the legs go free.
    f.add("cloth", .012, [("waist", w + [0, .02, 0], .147, .110), ("hips", h + [0, .02, 0], .160, .120), ("hips", h + [0, -.08, .004], .178, .138)], ahead)
    for side in (1, -1):
        s = "l" if side > 0 else "r"; t = f.at(f"thigh_{s}")
        for z, out, long in ((.122, .12, .50), (-.10, -.12, .60)):
            f.add("cloth", .012, [("hips", h + [side * .085, -.05, z], .088, .017), ("hips", h + [side * .10, -.18, z * 1.18], .092, .013), (f"thigh_{s}", h + [side * .112, -.18 - long * .30, z * 1.36], .094, .011), (f"thigh_{s}", h + [side * .122, -.18 - long * .62, z * 1.5], .090, .010)], (side * .25, 0, np.sign(z)))
        f.add("cloth", .012, [("hips", h + [side * .165, -.04, 0], .012, .09), ("hips", h + [side * .186, -.17, 0], .012, .10), (f"thigh_{s}", h + [side * .20, -.32, 0], .011, .098)], (0, 0, 1))
    # The breast: two plates that meet in a ridge, and a belly of bands.
    f.add("dusk", .010, [("chest", c + [0, -.045, .012], .178, .134), ("chest", c + [0, .03, .016], .186, .146), ("chest", c + [0, .10, .006], .168, .124), ("chest", c + [0, .145, -.004], .11, .09)], ahead)
    f.add("dusk", .012, [("chest", c + [0, -.06, .142], .010, .012), ("chest", c + [0, .03, .160], .012, .014), ("chest", c + [0, .115, .126], .008, .010)], ahead)
    for i in range(3): f.add("dusk", .003, [("belly" if i < 2 else "waist", b + [x * .155, -.005 - .045 * i + .012 * abs(x), .118 * np.sqrt(max(1 - x * x * .92, .05)) + .012], .026, .008) for x in np.linspace(-1, 1, 7)], (0, .35, 1))
    f.both("gilt", .002, [("chest", c + [.012, .112, .132], .004, .004), ("chest", c + [.07, .088, .136], .0045, .0045), ("chest", c + [.125, .035, .112], .0045, .0045), ("chest", c + [.155, -.03, .070], .004, .004)])
    # The mark on the breast: a star over a branch, that glows a little.
    m = c + [0, .035, .176]
    for a in (0, .785, 1.571, 2.356):
        l = .030 if a in (0, 1.571) else .017
        f.add("rune", .001, [("chest", m + [-np.cos(a) * l, -np.sin(a) * l, 0], .0022, .003), ("chest", m, .0042, .004), ("chest", m + [np.cos(a) * l, np.sin(a) * l, 0], .0022, .003)], ahead)
    # Belts: one round the waist and one that hangs, with a purse, a vial and a dagger.
    ring(w + [0, -.015, .003], .158, .120, "waist", .016, "hide")
    f.add("hide", .003, [("hips", h + [.172 * np.sin(a), .040 - .055 * np.sin(a), .003 + .134 * np.cos(a)], .017, .008) for a in np.linspace(0, 6.283, 13)])
    f.add("gilt", .003, [("waist", w + [-.024, -.015, .126], .020, .012), ("waist", w + [.024, -.015, .126], .020, .012)], ahead)
    # A purse with a flap and a knot behind, a dagger with two round plates at the right side, three vials before, and what the dead have left:
    # teeth and a ring.
    q = f.at("hang_purse")
    f.add("hide", .003, [("hips", q + [0, .012, 0], .012, .006), ("hang_purse", q + [-.004, -.026, 0], .012, .006)], (-1, 0, -.3))
    f.add("hide", .005, [("hang_purse", q + [-.008, -.036, 0], .028, .018), ("hang_purse", q + [-.014, -.078, 0], .042, .028), ("hang_purse", q + [-.012, -.112, 0], .036, .024)], (-1, 0, -.3))
    f.add("hide", .001, [("hang_purse", q + [-.028, -.036, 0], .031, .006), ("hang_purse", q + [-.041, -.070, -.002], .032, .005), ("hang_purse", q + [-.043, -.088, -.004], .014, .004)], (-1, 0, -.3))
    f.add("gilt", .001, [("hang_purse", q + [-.047, -.082, -.005], .006, .004), ("hang_purse", q + [-.047, -.090, -.005], .006, .004)], (-1, 0, -.3))
    q = f.at("hang_knife")
    f.add("hide", .002, [("hips", q + [0, .006, 0], .010, .006), ("hang_knife", q + [-.012, -.030, 0], .010, .007)], (1, 0, 0))
    f.add("hide", .002, [("hang_knife", q + [-.020, -.024, .004], .017, .010), ("hang_knife", q + [-.026, -.140, -.030], .014, .009), ("hang_knife", q + [-.030, -.255, -.058], .006, .005)], (1, 0, 0))
    f.add("dusk", .001, [("hang_knife", q + [-.029, -.225, -.051], .010, .008), ("hang_knife", q + [-.031, -.272, -.062], .005, .005)], (1, 0, 0))
    for y, wide in ((-.012, .021), (.092, .023)): f.add("dusk", .001, [("hang_knife", q + [-.020, y, .006 + y * .22], wide, wide), ("hang_knife", q + [-.020, y + .007, .008 + y * .22], wide, wide)])
    f.add("hide", .001, [("hang_knife", q + [-.020, 0, .006], .0095, .0095), ("hang_knife", q + [-.020, .088, .025], .0095, .0095)])
    q = f.at("hang_vials")
    f.add("hide", .002, [("hips", q + [0, .008, 0], .038, .005), ("hang_vials", q + [0, -.030, .006], .040, .006), ("hang_vials", q + [0, -.056, .008], .040, .006)], (0, 0, 1))
    for x in (-.026, 0, .026):
        f.add("dusk", .001, [("hang_vials", q + [x, -.024, .018], .006, .006), ("hang_vials", q + [x, -.033, .019], .006, .006)])
        f.add("rune" if x == 0 else "gilt", .001, [("hang_vials", q + [x, -.039, .019], .009, .009), ("hang_vials", q + [x, -.080, .021], .0095, .0095)])
        f.add("hide", .001, [("hang_vials", q + [x - .013, -.054, .017], .004, .003), ("hang_vials", q + [x, -.055, .031], .004, .003), ("hang_vials", q + [x + .013, -.054, .017], .004, .003)])
    q = f.at("hang_charms")
    f.add("hide", .001, [("hips", q + [0, .008, 0], .005, .004), ("hang_charms", q + [0, -.045, .006], .004, .004)])
    f.add("gilt", .001, [("hang_charms", q + [.013 * np.sin(a), -.058 + .013 * np.cos(a), .008], .0032, .0032) for a in np.linspace(0, 6.283, 9)])
    for x, long in ((-.012, .050), (0, .064), (.012, .046)): f.add("bone", .001, [("hang_charms", q + [x * .6, -.070, .008], .0050, .0050), ("hang_charms", q + [x, -.070 - long * .6, .012], .0046, .0046), ("hang_charms", q + [x * 1.3, -.070 - long, .006], .002, .002)])
    # What a mantle of fur grows on, higher on the left. The hairs themselves grow in the game (`visage.or`).
    for i, a in enumerate(np.linspace(-2.75, 2.75, 21)):
        top = n + [.085 * np.sin(a), .035, -.012 - .078 * np.cos(a)]
        low = n + [.200 * np.sin(a), -.070 + .035 * np.sin(a), -.015 - .160 * np.cos(a)]
        mid = (top + low) / 2 + [.02 * np.sin(a), .040, -.02 * np.cos(a)]
        f.add("fur", .012, [("neck", top, .020, .020), ("chest", mid, .032, .028), ("chest", low, .020, .016)])
    helm(f, e)
    # Mail that hangs from the helm to the shoulders, a hood that lies on the back of the neck, and a scarf.
    f.add("mail", .012, [("head", e + [0, -.005, .004], .080, .092), ("neck", n + [0, .055, 0], .086, .092), ("neck", n + [0, .01, -.004], .105, .102)], ahead)
    f.add("cloth", .015, [("neck", n + [-.09, .045, .03], .026, .026), ("neck", n + [-.075, .05, -.06], .034, .034), ("neck", n + [0, .045, -.105], .046, .042), ("neck", n + [.075, .05, -.06], .034, .034), ("neck", n + [.09, .045, .03], .026, .026)])
    ring(n + [0, .055, .010], .078, .084, "neck", .020, "cloth", .012)
    a, fo, hn, g, k = (f.at(x) for x in ("arm_l", "fore_l", "hand_l", "grip_l", "curl_l"))
    f.both("mail", .02, [("chest", c + [.10, .13, -.01], .066, .066), ("shoulder_l", a + [-.02, 0, 0], .070, .066), ("arm_l", f.between("arm_l", "fore_l", .5), .054, .054), ("fore_l", fo, .046, .046), ("fore_l", f.between("fore_l", "hand_l", .5), .042, .042), ("hand_l", hn, .032, .032)])
    # Four broad plates on each shoulder, the left ones larger.
    for side, many, big in ((1, 4, 1.36), (-1, 4, 1.22)):
        s = "l" if side > 0 else "r"; p = f.at(f"arm_{s}")
        for i in range(many):
            bone = f"shoulder_{s}" if i == 0 else f"arm_{s}"; x = side * (-.045 + .040 * i)
            f.add("dusk", .003, [(bone, p + [x, (.045 - .012 * i) * big, -.080 * big], .032, .010), (bone, p + [x + side * .014, (.098 - .017 * i) * big, 0], .038, .012), (bone, p + [x, (.045 - .012 * i) * big, .085 * big], .032, .010)], (side * .3, 1, 0))
        q = p + [side * .02, .098 * big, 0]
        f.add("gilt", .002, [(f"arm_{s}", q + [side * .055, -.055, z * .078 * big] if abs(z) > .5 else q + [side * .072, -.026, z * .078 * big], .0045, .0045) for z in (-1, -.4, .4, 1)])
    # The left one has a rim that stands up, to turn a blade from the neck.
    p = f.at("arm_l")
    f.add("dusk", .004, [("shoulder_l", p + [-.055, .085, -.075], .008, .022), ("shoulder_l", p + [-.062, .150, -.005], .008, .034), ("shoulder_l", p + [-.055, .085, .075], .008, .022)], (1, .1, 0))
    f.both("cloth", .008, [("arm_l", f.between("arm_l", "fore_l", .35), .060, .060), ("arm_l", f.between("arm_l", "fore_l", .60), .060, .060), ("arm_l", f.between("arm_l", "fore_l", .84), .052, .052)])
    f.both("dusk", .006, [("fore_l", fo + [-.03, 0, -.03], .042, .042), ("fore_l", fo + [.0, 0, -.045], .050, .036), ("fore_l", fo + [.03, 0, -.03], .042, .042)])
    f.both("dusk", .005, [("fore_l", f.between("fore_l", "hand_l", .20), .048, .048), ("fore_l", f.between("fore_l", "hand_l", .6), .046, .044), ("fore_l", f.between("fore_l", "hand_l", .90), .041, .039)])
    for t in (.32, .62): f.both("hide", .002, [("fore_l", f.between("fore_l", "hand_l", t - .015), .0505, .0495), ("fore_l", f.between("fore_l", "hand_l", t + .015), .0505, .0495)])
    f.both("dusk", .006, [("hand_l", hn, .043, .037), ("hand_l", (hn + g) / 2, .044, .024), ("grip_l", g, .042, .020)], (0, 1, .1))
    for z in (-.034, -.011, .012, .035):
        f.both("dusk", .003, [("grip_l", g + [-.01, 0, z], .012, .012), ("grip_l", (g + k) / 2 + [0, .003, z], .012, .012), ("curl_l", k + [.0, 0, z], .011, .011), ("curl_l", k + [.04, -.006, z * .9], .009, .009)])
    f.both("hide", .004, [("hand_l", hn + [.03, -.005, .035], .015, .015), ("hand_l", hn + [.065, -.012, .062], .0135, .0135), ("hand_l", hn + [.10, -.02, .066], .010, .010)])
    # The marked hand: a line of light down the left forearm, over the back of the hand, and a ring in its palm.
    f.add("rune", .001, [("fore_l", f.between("fore_l", "hand_l", t) + [0, .0485 - .008 * t, .010 * np.sin(t * 14)], .0035, .003) for t in (.10, .2, .3, .4, .5, .6, .7, .8, .9)], (0, 1, 0))
    f.add("rune", .001, [("hand_l", hn + [.03, .034, 0], .003, .003), ("hand_l", (hn + g) / 2 + [0, .027, .006], .0045, .003), ("grip_l", g + [-.01, .022, 0], .002, .003)], (0, 1, 0))
    q = (hn + g) / 2 + [0, -.024, 0]
    f.add("rune", .001, [("hand_l", q + [.017 * np.cos(x), 0, .017 * np.sin(x)], .003, .003) for x in np.linspace(0, 6.283, 9)])
    t, s, ft, to = (f.at(x) for x in ("thigh_l", "shin_l", "foot_l", "toes_l"))
    f.both("hide", .02, [("thigh_l", t + [0, .02, 0], .076, .080), ("thigh_l", f.between("thigh_l", "shin_l", .5), .070, .074), ("shin_l", s, .057, .060), ("shin_l", f.between("shin_l", "foot_l", .4), .054, .058), ("foot_l", ft, .039, .044)])
    f.both("dusk", .005, [("thigh_l", f.between("thigh_l", "shin_l", .42) + [0, 0, .014], .078, .078), ("thigh_l", f.between("thigh_l", "shin_l", .85) + [0, 0, .012], .067, .066)])
    f.both("dusk", .008, [("thigh_l", s + [0, .05, .025], .056, .050), ("shin_l", s + [0, 0, .038], .060, .052), ("shin_l", s + [0, -.05, .025], .053, .049)])
    f.both("dusk", .006, [("shin_l", f.between("shin_l", "foot_l", .14), .060, .060), ("shin_l", f.between("shin_l", "foot_l", .38) + [0, 0, -.008], .063, .066), ("shin_l", f.between("shin_l", "foot_l", .8), .047, .049), ("foot_l", ft + [0, .02, 0], .049, .052)])
    for t_ in (.30, .66): f.both("hide", .002, [("shin_l", f.between("shin_l", "foot_l", t_ - .012) + [0, 0, -.006], .066, .069), ("shin_l", f.between("shin_l", "foot_l", t_ + .012) + [0, 0, -.006], .066, .069)] if t_ < .5 else [("shin_l", f.between("shin_l", "foot_l", t_ - .012), .056, .058), ("shin_l", f.between("shin_l", "foot_l", t_ + .012), .055, .057)])
    f.both("dusk", .008, [("foot_l", np.array([ft[0], .055, ft[2] - .045]), .041, .044), ("foot_l", np.array([ft[0], .055, ft[2] + .04]), .047, .047), ("toes_l", np.array([to[0], .035, to[2]]), .049, .034), ("toes_l", np.array([to[0], .025, to[2] + .10]), .016, .020)], (0, 1, .1))
    # The sword: long, with a groove that is written in, and a guard that bends toward the point.
    # It is made lying free under the hand, so that nothing of it grows together with the fingers: the game puts it in them.
    r = f.at("grip_r") + [0, -.5, 0]
    f.rest[INDEX["sword"]] = r
    f.add("hide", .002, [("sword", r + [0, 0, -.15], .0125, .0125), ("sword", r + [0, 0, -.03], .0145, .0145), ("sword", r + [0, 0, .07], .0135, .0135)])
    f.add("gilt", .003, [("sword", r + [0, 0, -.190], .010, .010), ("sword", r + [0, 0, -.172], .022, .022), ("sword", r + [0, 0, -.152], .012, .012)])
    f.add("gilt", .003, [("sword", r + [-.135, 0, .125], .007, .007), ("sword", r + [-.07, 0, .088], .011, .010), ("sword", r + [0, 0, .080], .015, .014), ("sword", r + [.07, 0, .088], .011, .010), ("sword", r + [.135, 0, .125], .007, .007)])
    f.add("blade", .001, [("sword", r + [0, 0, .08], .030, .0068), ("sword", r + [0, 0, .55], .026, .0062), ("sword", r + [0, 0, .98], .019, .0052), ("sword", r + [0, 0, 1.10], .003, .003)], (0, 1, 0))
    for y in (1, -1):
        for i in range(7):
            z = .15 + .072 * i
            f.add("rune", .0004, [("sword", r + [-.006 * (1 if i % 2 else -1), y * .0066, z], .0022, .0022), ("sword", r + [.006 * (1 if i % 2 else -1), y * .0066, z + .026], .0022, .0022), ("sword", r + [-.004, y * .0064, z + .044], .0018, .0018)], (0, 1, 0))
    # What it goes down in when it is put away: by the left hip, with the hilt before it and the point low behind. Bound with leather, shod with metal.
    top, down = f.at("sheath"), f.at("sheath_end") - f.at("sheath"); down = down / np.linalg.norm(down)
    flat = np.array([1., 0, 0]) - down * down[0]; across = np.cross(flat, down)
    on = lambda t, x=0, y=0: ("sheath", top + down * t + across * x + flat * y)
    f.add("hide", .003, [(*on(.004), .040, .0155), (*on(.35), .036, .0145), (*on(.75), .031, .013), (*on(1.03), .018, .010)], flat)
    f.add("dusk", .001, [(*on(-.004), .043, .018), (*on(.075), .041, .0172)], flat); f.add("gilt", .001, [(*on(.080), .043, .0182), (*on(.092), .043, .0182)], flat)
    f.add("dusk", .001, [(*on(.88), .030, .0145), (*on(1.03), .021, .012), (*on(1.055), .006, .006)], flat); f.add("gilt", .001, [(*on(.870), .032, .0155), (*on(.880), .032, .0155)], flat)
    for t in (.20, .23, .26, .29, .56, .59, .62): f.add("hide", .001, [(*on(t), .0400 - .010 * t, .0185), (*on(t + .012), .0400 - .010 * t, .0185)], flat)
    f.add("rune", .0005, [(*on(.045, -.018, -.0175), .0022, .002), (*on(.030, 0, -.0185), .003, .002), (*on(.045, .018, -.0175), .0022, .002)], flat)
    # It hangs in two short straps from the low side of the sword belt: one before, at the mouth, and one behind and further down.
    f.add("hide", .002, [("hips", h + [.150, -.004, .092], .013, .006), ("sheath", top + down * .045 + flat * -.018, .013, .006), ("sheath", top + down * .075 + across * -.030, .012, .006)])
    f.add("hide", .002, [("hips", h + [.172, -.012, -.070], .013, .006), ("sheath", top + down * .20 + [-.012, .012, -.030], .013, .006), ("sheath", top + down * .25 + flat * .004, .013, .020)])
    f.add("gilt", .001, [("hips", h + [.158, .004, .098], .012, .008), ("hips", h + [.166, -.014, .090], .012, .008)])
    # Spurs with a wheel, over the heel: a knight has them for the horse.
    for side in (1, -1):
        s_ = "l" if side > 0 else "r"; k = f.at(f"foot_{s_}"); heel = np.array([k[0], .085, k[2] - .060])
        f.add("gilt", .001, [(f"foot_{s_}", heel + [.050 * np.sin(a), -.006 + .010 * np.cos(a), .050 - .064 * np.cos(a)], .0065, .004) for a in np.linspace(-1.7, 1.7, 9)])
        f.add("gilt", .001, [(f"foot_{s_}", heel + [0, .004, -.012], .005, .005), (f"foot_{s_}", heel + [0, .010, -.052], .004, .004)])
        for a in (0, 1.047, 2.094): f.add("gilt", .0005, [(f"foot_{s_}", heel + [0, .011 + .017 * np.cos(a), -.056 + .017 * np.sin(a)], .0024, .0024), (f"foot_{s_}", heel + [0, .011, -.056], .0042, .003), (f"foot_{s_}", heel + [0, .011 - .017 * np.cos(a), -.056 - .017 * np.sin(a)], .0024, .0024)], (1, 0, 0))
    # The cloak: nine strips that overlap, each between the rows of bones it hangs in.
    rows = [[f.at(f"cloak_{x}{i}") for i in range(6)] for x in "abc"]
    for j in range(9):
        u = j / 4; i0 = min(int(u), 1); v = u - i0; near = "abc"[min(int(round(u)), 2)]
        places = []
        for i in range(6):
            p = rows[i0][i] * (1 - v) + rows[i0 + 1][i] * v
            p = p + [(u - 1) * .010 * i, 0, -.012 * np.cos(j * 3.1416) - .018 * (1 - (u - 1) ** 2)]
            places.append((f"cloak_{near}{i}", p, .040 + .0085 * i, .0085 - .0004 * i))
        places[0] = (places[0][0], places[0][1], .034, .012)
        end = places[-1]; places.append((end[0], end[1] + [0, -.13 - .04 * f.r.random(), -.012], .070, .0062))
        f.add("cloth", .010, places, ((u - 1) * .25, 0, -1))
    broader(f)
    return f


def helm(f, e):
    """A shut helm: a skull drawn back to a point, a brow over a slit, a snout like a ploughshare with holes to breathe by, a comb and two vanes swept back."""
    up = (0, 1, .15); on = lambda x, y, out=0: e + [x, y, .010 + np.sqrt(max(1 - (x / .108) ** 2, .02)) * .121 + out]
    f.add("dusk", .010, [("head", e + [0, -.020, .012], .078, .094), ("head", e + [0, .055, .012], .096, .118), ("head", e + [0, .125, .006], .101, .122), ("head", e + [0, .190, -.008], .086, .106), ("head", e + [0, .238, -.028], .050, .064), ("head", e + [0, .262, -.048], .010, .016)], (0, 0, 1))
    # The snout: a keel, and a cheek on each side that goes down to a point under the chin.
    f.add("dusk", .012, [("head", on(0, .082, .004), .012, .012), ("head", on(0, .035, .024), .014, .020), ("head", on(0, -.020, .022), .013, .020), ("head", on(0, -.070, -.012), .007, .012)], (0, 0, 1))
    f.both("dusk", .012, [("head", on(.040, .070, -.002), .036, .012), ("head", on(.038, .015, .000), .036, .014), ("head", on(.026, -.045, -.010), .022, .012)], (.45, 0, 1))
    f.both("dusk", .003, [("head", on(x, .078 - x * .10, .006), .0045, .006) for x in (.004, .035, .065, .092)], up)
    # The brow stands out over the slit, and the slit is black.
    f.both("dusk", .004, [("head", on(x, .124 + .10 * x, .010 - .05 * x), .012, .009) for x in (0, .035, .070, .098)], (0, .5, 1))
    f.both("dark", .0005, [("head", on(x, .098 + .02 * x, .0055), .0115, .005) for x in (.008, .035, .062, .086)], (0, 0, 1))
    for x, y in ((.026, .046), (.040, .040), (.054, .034), (.030, .022), (.044, .016), (.030, -.002)): f.both("dark", .0004, [("head", on(x, y, .008), .0036, .005), ("head", on(x, y - .010, .0075), .0036, .005)], (.45, 0, 1))
    f.both("gilt", .0015, [("head", on(x, .137 + .10 * x, .008 - .05 * x), .0028, .0028) for x in (0, .035, .070, .098)])
    # What one knows him by from afar: a comb from the brow over the crown and down behind, and a collar of steel that flares at the neck.
    f.add("dusk", .006, [("head", e + [0, .160, .114], .006, .014), ("head", e + [0, .226, .060], .007, .026), ("head", e + [0, .262, -.010], .007, .034), ("head", e + [0, .262, -.070], .006, .026)], (0, .9, .4))
    f.add("dusk", .006, [("head", e + [0, .262, -.062], .006, .026), ("head", e + [0, .210, -.096], .007, .026), ("head", e + [0, .130, -.112], .007, .018), ("head", e + [0, .060, -.100], .005, .008)], (0, .4, -1))
    f.both("gilt", .002, [("head", e + [.098, .105, .030], .010, .010), ("head", e + [.108, .105, .030], .007, .007)])
    f.add("dusk", .008, [("head", e + [.104 * np.sin(a), -.022 + .012 * np.cos(a), -.020 - .118 * np.cos(a)], .020, .007) for a in np.linspace(-1.75, 1.75, 11)], (0, 1, -.6))


def broader(f):
    """A man's weight on the bones: arms, breast and legs grow out from the line of their bones, and all that lies on them goes along."""
    much = {"arm": 1.17, "fore": 1.13, "chest": 1.07, "belly": 1.04, "thigh": 1.07, "shin": 1.06}
    for i, (kind, seam, places, out) in enumerate(f.parts):
        new = []
        for b, p, w, t in places:
            limb = b.split("_")[0]; k = much.get(limb, 1)
            if k > 1 and not (kind == "cloth" and limb == "thigh"):
                o = f.at(b); q = p.copy()
                if limb in ("arm", "fore"): q[1:] = o[1:] + (p[1:] - o[1:]) * k
                else: q[[0, 2]] = o[[0, 2]] + (p[[0, 2]] - o[[0, 2]]) * k
                p, w, t = q, w * k, t * k
            new.append((b, p, w, t))
        f.parts[i] = ("pitch" if kind == "hide" else kind, seam, new, out)


# name: (how, how many triangles, how wide its picture is, how fine the net is, movements, what is bent all the time)
MADE = {
    "rotling": (rotling, 11000, 1024, .0072, {"stand": "Zombie_Idle_Loop", "walk": "Zombie_Walk_Fwd_Loop", "run": "Jog_Fwd_Loop", "rush": "Sprint_Loop", "claw": "Zombie_Scratch", "hook": "Melee_Hook", "leap": "NinjaJump_Start", "hit": "Hit_Chest", "thrown": "Hit_Knockback", "die": "Death01", "rise": "LayToIdle"},
                {"waist": .05, "belly": .08, "chest": .12, "neck": -.10, "head": -.16}),
    "gnarl": (gnarl, 11000, 1024, .0080, {"stand": "Zombie_Idle_Loop", "walk": "Zombie_Walk_Fwd_Loop", "run": "Zombie_Walk_Fwd_Loop", "claw": "Sword_Attack", "hook": "Melee_Hook", "hit": "Hit_Chest", "thrown": "Hit_Knockback", "die": "Death01"},
              {"waist": .10, "belly": .12, "chest": .20, "neck": -.16, "head": -.24}),
    "reed": (reed, 9000, 1024, .0072, {"stand": "Zombie_Idle_Loop", "walk": "Zombie_Walk_Fwd_Loop", "run": "Sprint_Loop", "claw": "Zombie_Scratch", "hook": "Melee_Hook", "hit": "Hit_Chest", "thrown": "Hit_Knockback", "die": "Death01"},
             {"waist": .12, "belly": .16, "chest": .20, "neck": -.02, "head": -.34}),
    "king": (king, 30000, 2048, .0105, {"stand": "Idle_Loop", "walk": "Zombie_Walk_Fwd_Loop", "slam": "Sword_Attack", "sweep": "Zombie_Scratch", "throw": "OverhandThrow", "call": "Spell_Simple_Shoot", "hit": "Hit_Chest", "die": "Death01"},
             {"waist": .04, "belly": .06, "chest": .08, "neck": -.08, "head": -.14}),
    "knight": (knight, 20000, 2048, .0052, {"stand": "Sword_Idle", "guard": "Idle_Shield_Loop", "walk": "Walk_Loop", "run": "Jog_Fwd_Loop", "charge": "Sprint_Loop", "cut": "Sword_Attack", "cut_a": "Sword_Regular_A", "cut_b": "Sword_Regular_B", "cut_c": "Sword_Regular_C", "combo": "Sword_Regular_Combo", "heavy": "Sword_Heavy_Combo", "bash": "Shield_OneShot", "block": "Sword_Block", "hit": "Hit_Chest", "thrown": "Hit_Knockback", "die": "Death01", "cast": "Spell_Simple_Shoot", "aim": "Spell_Simple_Idle_Loop"}, {}),
    # The same men from farther off, unfolded anew with few triangles: what is made coarser of the near one keeps all its seams.
    "knight_far": (knight, 3600, 1024, .0058, {"stand": "Sword_Idle", "guard": "Idle_Shield_Loop", "walk": "Walk_Loop", "run": "Jog_Fwd_Loop", "charge": "Sprint_Loop", "cut": "Sword_Attack", "cut_a": "Sword_Regular_A", "cut_b": "Sword_Regular_B", "cut_c": "Sword_Regular_C", "combo": "Sword_Regular_Combo", "heavy": "Sword_Heavy_Combo", "bash": "Shield_OneShot", "block": "Sword_Block", "hit": "Hit_Chest", "thrown": "Hit_Knockback", "die": "Death01", "cast": "Spell_Simple_Shoot", "aim": "Spell_Simple_Idle_Loop"}, {}),
    "robber": (robber, 13000, 1024, .0060, {"stand": "Sword_Idle", "rests": "Idle_FoldArms_Loop", "walk": "Walk_Loop", "run": "Jog_Fwd_Loop", "cut_a": "Sword_Regular_A", "cut_b": "Sword_Regular_B", "cut_c": "Sword_Regular_C", "chop": "Sword_Attack", "sweep": "Sword_Heavy_Combo", "lunge": "Sword_Dash", "block": "Sword_Block", "hit": "Hit_Chest", "hit_head": "Hit_Head", "broken": "Idle_Shield_Break", "thrown": "Hit_Knockback", "die": "Death01"}, {}),
    "brute": (brute, 14000, 1024, .0064, {"stand": "Sword_Idle", "rests": "Idle_FoldArms_Loop", "walk": "Walk_Loop", "run": "Jog_Fwd_Loop", "cut_a": "Sword_Regular_A", "cut_b": "Sword_Regular_B", "cut_c": "Sword_Regular_C", "chop": "Sword_Attack", "sweep": "Sword_Heavy_Combo", "lunge": "Sword_Dash", "block": "Sword_Block", "hit": "Hit_Chest", "hit_head": "Hit_Head", "broken": "Idle_Shield_Break", "thrown": "Hit_Knockback", "die": "Death01"}, {}),
    "warden": (warden, 34000, 4096, .0046, {"stand": "Sword_Idle", "rests": "Idle_Loop", "walk": "Walk_Loop", "run": "Jog_Fwd_Loop", "sprint": "Sprint_Loop", "cut_a": "Sword_Regular_A", "cut_b": "Sword_Regular_B", "cut_c": "Sword_Regular_C", "back_a": "Sword_Regular_A_Rec", "back_b": "Sword_Regular_B_Rec", "chop": "Sword_Attack",
        "sweeps": "Sword_Heavy_Combo", "lunge": "Sword_Dash", "guard": "Sword_Block", "roll": "Roll", "aim": "Spell_Simple_Enter", "cast": "Spell_Simple_Shoot", "throw": "OverhandThrow", "hit": "Hit_Chest", "hit_head": "Hit_Head", "broken": "Idle_Shield_Break", "thrown": "Hit_Knockback", "rise": "LayToIdle", "die": "Death01",
        "drinks": "Consume", "picks": "PickUp_Table", "opens": "Chest_Open", "climbs": "ClimbUp_1m", "uses": "Interact", "kneels": "Fixing_Kneeling"}, {}),
}

# Who is seen close by moves in twice as many pictures a second.
OFTEN = {"warden": 30}


def net(f, size):
    from skimage.measure import marching_cubes
    low, high = f.line.min(0) - f.wt.max() - .02, f.line.max(0) + f.wt.max() + .02
    low = np.maximum(low, [-9, -.03, -9])
    n = np.ceil((high - low) / size).astype(int)
    # Coarse first: only where the skin can be is it worked out in full.
    P = np.stack(np.meshgrid(*[low[i] + size * 4 * np.arange(n[i] // 4 + 2) for i in range(3)], indexing="ij"), -1)
    rough_ = f.far(P.reshape(-1, 3)).reshape(P.shape[:3])
    near = np.repeat(np.repeat(np.repeat(np.abs(rough_) < size * 9, 4, 0), 4, 1), 4, 2)
    d = np.repeat(np.repeat(np.repeat(rough_, 4, 0), 4, 1), 4, 2)
    at = np.argwhere(near)
    d[near] = f.far(low + size * at)
    v, t, _, _ = marching_cubes(d.astype("f4"), 0., allow_degenerate=False)
    v = low + size * v; t = t[:, ::-1]
    # The largest piece, and none of the loose crumbs.
    import trimesh
    m = trimesh.Trimesh(v, t, process=True)
    if m.volume < 0: m.invert()
    keep = [p for p in m.split(only_watertight=False) if len(p.faces) > 300]
    m = trimesh.util.concatenate(keep)
    return np.asarray(m.vertices), np.asarray(m.faces)


def slope(f, P, e=.0012):
    g = np.stack([f.far(P + np.eye(3)[i] * e) - f.far(P - np.eye(3)[i] * e) for i in range(3)], 1)
    return g / np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-9)


def unfolded(v, t, many):
    """Fewer triangles, and where each corner is on the picture."""
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True)
    me = bpy.data.meshes.new("m"); me.from_pydata(v.tolist(), [], t.tolist()); o = bpy.data.objects.new("m", me)
    bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.objects.active = o; o.select_set(True)
    m = o.modifiers.new("d", "DECIMATE"); m.ratio = min(many / len(t), 1); bpy.ops.object.modifier_apply(modifier="d")
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=1.25, island_margin=.003, area_weight=0)
    bpy.ops.object.mode_set(mode="OBJECT")
    me = o.data; me.calc_loop_triangles()
    vs = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", vs)
    uv = np.empty(len(me.loops) * 2); me.uv_layers[0].data.foreach_get("uv", uv)
    li = np.empty(len(me.loop_triangles) * 3, "i4"); me.loop_triangles.foreach_get("loops", li)
    vi = np.empty(len(me.loops), "i4"); me.loops.foreach_get("vertex_index", vi)
    uv = uv.reshape(-1, 2); vs = vs.reshape(-1, 3)
    key = np.concatenate([vi[li][:, None], np.round(uv[li] * 8192).astype(int)], 1)
    u, first, back = np.unique(key, axis=0, return_index=True, return_inverse=True)
    return vs[u[:, 0]], uv[li][first], back.reshape(-1, 3)


@njit(cache=True)
def _paint(uv, t, v, wide):
    at, on = np.zeros((wide, wide, 3)), np.zeros((wide, wide), np.uint8)
    for k in range(len(t)):
        a, b, c = uv[t[k, 0]] * wide - .5, uv[t[k, 1]] * wide - .5, uv[t[k, 2]] * wide - .5
        area = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
        if abs(area) < 1e-9: continue
        for y in range(max(int(min(a[1], b[1], c[1])) - 1, 0), min(int(max(a[1], b[1], c[1])) + 2, wide - 1) + 1):
            for x in range(max(int(min(a[0], b[0], c[0])) - 1, 0), min(int(max(a[0], b[0], c[0])) + 2, wide - 1) + 1):
                p = ((b[0] - x) * (c[1] - y) - (b[1] - y) * (c[0] - x)) / area
                q = ((c[0] - x) * (a[1] - y) - (c[1] - y) * (a[0] - x)) / area
                r = 1 - p - q; e = .7 / np.sqrt(abs(area))
                if min(p, q, r) < -min(e, .5): continue
                inside = min(p, q, r) >= 0
                if on[y, x] == 2 or (on[y, x] == 1 and not inside): continue
                on[y, x] = 2 if inside else 1
                at[y, x] = p * v[t[k, 0]] + q * v[t[k, 1]] + r * v[t[k, 2]]
    return at, on


def pictured(f, v, uv, t, wide):
    from scipy import ndimage
    at, on = _paint(uv, t, v, wide)
    k = on > 0; P = at[k]
    # Out to the skin that the net only comes near to.
    for _ in range(2): P = P - f.far(P)[:, None] * slope(f, P)
    N = slope(f, P); near = f.nearest(P)
    up = np.where(np.abs(N[:, 1:2]) < .9, [[0, 1., 0]], [[1., 0, 0]]); a = np.cross(up, N); a /= np.linalg.norm(a, axis=1, keepdims=True); b = np.cross(N, a)
    e = .0016 if wide > 1024 else .0024
    h = height(f, P, N, near)
    ha, hb = (height(f, P + w * e, N, f.nearest(P + w * e)) for w in (a, b))
    lean = np.clip((np.stack([ha, hb], 1) - h[:, None]) / e, -1.3, 1.3)
    facing = N - a * lean[:, :1] - b * lean[:, 1:]; facing /= np.linalg.norm(facing, axis=1, keepdims=True)
    open_ = np.clip(1.12 * (1 - sum(np.clip(g - f.far(P + N * g), 0, g) / g * w for g, w in ((.015, .25), (.04, .35), (.09, .4)))), 0, 1)
    c, shine, glow = looks(f, P, N, near, open_)
    c = c * (.35 + .65 * open_[:, None]) * (1 - np.clip(glow, 0, 1)[:, None]) + c * glow[:, None]
    fill = ndimage.distance_transform_edt(~k, return_distances=False, return_indices=True)
    def sheet(x):
        out = np.zeros((wide, wide, x.shape[1])); out[k] = x
        return out[fill[0], fill[1]]
    srgb = lambda x: np.where(x < .0031308, x * 12.92, 1.055 * np.maximum(x, 1e-9) ** (1 / 2.4) - .055)
    paint = np.concatenate([sheet(srgb(c)), sheet(glow[:, None])], 2)
    face = np.concatenate([sheet(facing * .5 + .5), sheet(shine[:, None])], 2)
    return [(np.clip(x, 0, 1) * 255 + .5).astype("u1") for x in (paint, face)]


def held(f, v, t):
    """Which four bones have each corner, and how much."""
    from rig import neighbours, even
    seam = .014
    d, al = _all(v, f.first, f.line, f.out, f.wt)
    least = d.min(1); share = np.zeros((len(v), len(NAMES)))
    for i in range(len(f.parts)):
        w = np.exp(-(d[:, i] - least) / seam); k = np.flatnonzero(w > .003)
        j = f.first[i] + al[k, i]; a = np.minimum(np.floor(j).astype(int), f.first[i + 1] - 1); u = (j - a)[:, None]; b = np.minimum(a + 1, f.first[i + 1] - 1)
        share[k] += w[k, None] * (f.bone[a] * (1 - u) + f.bone[b] * u)
    share /= share.sum(1, keepdims=True)
    # Corners in the same place on two sides of a cut go together.
    u, back = np.unique(np.round(v * 1e5).astype(int), axis=0, return_inverse=True); back = back.ravel()
    one = np.zeros((len(u), len(NAMES))); one[back] = share
    one = even(neighbours(len(u), back[t]), one, 3)
    top = np.argsort(-one, 1)[:, :4]; much = np.take_along_axis(one, top, 1); much /= much.sum(1, keepdims=True)
    return top[back], much[back]


@njit(parallel=True, fastmath=True, cache=True)
def _all(P, first, line, out, wt):
    d, a = np.empty((len(P), len(first) - 1)), np.empty((len(P), len(first) - 1))
    for i in prange(len(P)):
        for m in range(len(first) - 1): d[i, m], a[i, m] = _one(P[i, 0], P[i, 1], P[i, 2], line, out, wt, first[m], first[m + 1])
    return d, a


def moved(f, libraries, name, bent):
    lib = next(l for l in libraries if name in l.moves)
    R, P, at = lib.move(name)
    D = R @ np.swapaxes(f.bind, -1, -2)[None]
    side = np.array([1., 0, 0])
    whole = np.tile(np.eye(3), (len(at), 1, 1)); by = [whole] * len(NAMES)
    local = np.zeros_like(D)
    for i, u in enumerate(UP):
        local[:, i] = D[:, i] if u < 0 else np.swapaxes(D[:, u], -1, -2) @ D[:, i]
        if NAMES[i] in bent: local[:, i] = local[:, i] @ about(side, bent[NAMES[i]])
    hips = P[:, 0] * f.legs
    # It stays where it is: the game takes it along.
    drift = np.linspace(0, 1, len(at))[:, None] * (hips[-1] - hips[0]) * [1, 0, 1] if "Loop" in name else 0
    return at, hips - drift, local


def as_jpg(colours, facings):
    """The two pictures as .jpg, and a third half as wide of what lay in their alphas: red how much it glows, blue how much it is metal
    and green how rough it is, as glTF has the last two."""
    from PIL import Image
    def jpg(x, quality, **more):
        b = io.BytesIO(); x.save(b, "JPEG", quality=quality, optimize=True, **more); return b.getvalue()
    glow, metal = (Image.fromarray(x[..., 3]).reduce(2) for x in (colours, facings))
    rough = metal.point(lambda m: int(255 * (.82 - .5 * m / 255)))
    return [jpg(Image.fromarray(colours[..., :3]), 88), jpg(Image.fromarray(facings[..., :3]), 78, subsampling=0), jpg(Image.merge("RGB", (glow, rough, metal)), 88, subsampling=0)]


def write(out, v, n, uv, t, bones, much, f, moves, pictures):
    blob, views, acc = bytearray(), [], []

    def put(x, kind, comp, **more):
        while len(blob) % 4: blob.append(0)
        views.append({"buffer": 0, "byteOffset": len(blob), "byteLength": x.nbytes}); blob.extend(x.tobytes())
        acc.append({"bufferView": len(views) - 1, "componentType": comp, "count": len(x), "type": kind, **more}); return len(acc) - 1
    ibm = np.tile(np.eye(4), (len(NAMES), 1, 1)); ibm[:, 3, :3] = -f.rest
    skin = put(ibm.astype("<f4"), "MAT4", 5126)
    m8 = np.floor(much * 255).astype(int); m8[np.arange(len(m8)), much.argmax(1)] += 255 - m8.sum(1)
    order = {"POSITION": put(v.astype("<f4"), "VEC3", 5126, min=v.min(0).tolist(), max=v.max(0).tolist()), "NORMAL": put(n.astype("<f4"), "VEC3", 5126), "TEXCOORD_0": put(uv.astype("<f4"), "VEC2", 5126),
             "JOINTS_0": put(bones.astype("u1"), "VEC4", 5121), "WEIGHTS_0": put(m8.astype("u1"), "VEC4", 5121, normalized=True)}
    index = put(t.reshape(-1).astype("<u4"), "SCALAR", 5125)
    acts = []
    for name, (at, hips, local) in moves.items():
        when = put(at.astype("<f4"), "SCALAR", 5126, min=[0.], max=[float(at[-1])])
        sam, cha = [], []
        def lead(node, path, x, kind):
            sam.append({"input": when, "output": put(x.astype("<f4"), kind, 5126), "interpolation": "LINEAR"}); cha.append({"sampler": len(sam) - 1, "target": {"node": node, "path": path}})
        lead(0, "translation", hips, "VEC3")
        for i in range(len(NAMES)): lead(i, "rotation", quat(local[:, i]), "VEC4")
        acts.append({"name": name, "samplers": sam, "channels": cha})
    images = []
    for x in as_jpg(*pictures):
        while len(blob) % 4: blob.append(0)
        views.append({"buffer": 0, "byteOffset": len(blob), "byteLength": len(x)}); blob.extend(x); images.append({"bufferView": len(views) - 1, "mimeType": "image/jpeg"})
    nodes = []
    for i, (name, u, _) in enumerate(BONES):
        x = {"name": name, "translation": (f.rest[i] - (f.rest[UP[i]] if u else 0)).tolist()}
        kids = [k for k, p in enumerate(UP) if p == i]
        if kids: x["children"] = kids
        nodes.append(x)
    nodes.append({"name": "wear_body", "mesh": 0, "skin": 0})
    while len(blob) % 4: blob.append(0)
    j = {"asset": {"version": "2.0", "generator": "tools/wilds"}, "scene": 0, "scenes": [{"nodes": [0, len(nodes) - 1]}], "nodes": nodes, "skins": [{"joints": list(range(len(NAMES))), "inverseBindMatrices": skin}],
         "meshes": [{"name": "body", "primitives": [{"attributes": order, "indices": index, "material": 0}]}],
         "materials": [{"name": "body", "pbrMetallicRoughness": {"baseColorTexture": {"index": 0}, "metallicRoughnessTexture": {"index": 2}, "metallicFactor": 1, "roughnessFactor": 1}, "normalTexture": {"index": 1}}],
         "textures": [{"source": 0}, {"source": 1}, {"source": 2}], "images": images, "animations": acts, "accessors": acc, "bufferViews": views, "buffers": [{"byteLength": len(blob)}]}
    s = json.dumps(j, separators=(",", ":")).encode(); s += b" " * (-len(s) % 4)
    with open(out, "wb") as o:
        o.write(struct.pack("<4sII", b"glTF", 2, 28 + len(s) + len(blob)) + struct.pack("<I4s", len(s), b"JSON") + s + struct.pack("<I4s", len(blob), b"BIN\0") + blob)


def make(name, libraries, folder):
    began = time.time()
    global RATE
    how, many, wide, size, does, bent = MADE[name]
    RATE = OFTEN.get(name, 15)
    if name == "warden": with_gear()
    f = how(libraries[0]); f.parts = [(("steel" if k == "blade" else k), *rest) for k, *rest in f.parts]; f.lay()
    v, t = net(f, size); print(name, len(f.parts), "parts,", len(t), "faces", round(time.time() - began))
    v, uv, t = unfolded(v, t, many); print("unfolded", len(v), len(t), round(time.time() - began))
    n = slope(f, v)
    pictures = pictured(f, v, uv, t, wide); print("painted", round(time.time() - began))
    bones, much = held(f, v, t)
    # Cloth takes the colour of whoever wears it, and all else is as it is painted: 3 to the right on the sheet.
    kind = f.kind[f.nearest(v[t].mean(1))[0]]
    key = np.stack([t.reshape(-1), np.repeat(kind == "cloth", 3)], 1)
    u, back = np.unique(key, axis=0, return_inverse=True)
    pick, dyed = u[:, 0], u[:, 1] == 1
    uv = np.clip(uv[pick], .0005, .9995) * [1, 1]; uv[~dyed, 0] += 3
    moves = {k: moved(f, libraries, m, bent) for k, m in does.items()}
    # glTF has the first row of a picture at 0, as the picture was painted here.
    write(f"{folder}/{name}.glb", v[pick], n[pick], uv, back.reshape(-1, 3), bones[pick], much[pick], f, moves, pictures)
    print("written", round(time.time() - began), "s")


if __name__ == "__main__":
    libraries = [Library(sys.argv[1]), Library(sys.argv[2])]
    for name in sys.argv[4:] or [m for m in MADE if m != "warden"]: make(name, libraries, sys.argv[3])
