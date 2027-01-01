"""Makes the knight, the rotling and the root king of kits/horde, and the warden of games/darkwood: python figures.py <UAL1.glb> <UAL2.glb> <out folder> [name]

Each is a soft union of tubes round the bones of UAL's mannequin (Quaternius, CC0), whose movements it does. The net,
the picture on it and the way it faces are all worked out from that union. Needs numpy, scipy, numba, scikit-image and bpy."""
import io, json, os, struct, sys, time
import numpy as np
from numba import njit, prange
from scipy.spatial import cKDTree
from form import _far, _one, spline, FINE

# `found` asks for this by its name, also when it is what was started.
sys.modules["figures"] = sys.modules[__name__]

# Where the figures and cloths lie that others have made and let us use: `figures` and `cloth`.
FOUND = os.environ.get("FOUND", "/mnt/project-files/free-models")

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
CLOAK = [(f"cloak_{r}{i}", "chest" if i == 0 else f"cloak_{r}{i - 1}", (x * (1 if i == 0 else .18), .150 if i == 0 else -.235, -.212 if i == 0 else -.028)) for r, x in (("a", -.15), ("b", 0), ("c", .15)) for i in range(6)]

# The sword is its own bone, so that it can be in the hand or at the hip: `sheath` is the mouth of what it goes down in, hung by the left hip as
# knights had it, and `sheath_end` the way it goes. It is made pointing out from the body, so that it grows together with neither cloak nor leg. What begins with `hang_` swings from the belt. The game holds them all.
GEAR = [("sword", "hand_r", (0, 0, 0)), ("sheath", "hips", (.245, .030, .075)), ("sheath_end", "sheath", (.600, -.800, 0)),
        ("hang_purse", "hips", (-.185, .004, -.105)), ("hang_knife", "hips", (-.222, .010, .035)), ("hang_vials", "hips", (-.105, .006, .168)), ("hang_charms", "hips", (.085, .006, .172))]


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
        self.parts, self.pieces = [], []
        # Where the joints are in the figure as it is made, and how each is turned from there to how the mannequin has it: see `boned` in found.py.
        self.here, self.turns = self.rest, np.tile(np.eye(3), (len(NAMES), 1, 1))

    def at(self, name): return self.here[INDEX[name]]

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
    m = (k == "cloth") | (k == "hide") | (k == "strap"); h[m] = .003 * rough(P[m], 22, 3) + .0008 * noise(P[m] * 260)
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
    m = k == "fur"; c[m] = mix(np.array([.009, .008, .008]), np.array([.034, .032, .032]), np.clip(noise(P[m] * [150, 34, 150]) * .9 + .25 * big[m] - .15, 0, 1))
    m = k == "rune"; c[m] = np.array([.30, .72, 1.]); glow[m] = .85
    m = k == "gilt"; c[m] = np.array([.72, .50, .20]) * (.7 + .5 * small[m, None]); shine[m] = .95
    m = k == "mail"; c[m] = np.array([.26, .26, .27]) * (.45 + .8 * np.abs(np.sin(P[m, 1] * 420) * np.sin((P[m, 0] + P[m, 2]) * 420)))[:, None]; shine[m] = .7
    m = k == "rings"; c[m] = np.array([.105, .105, .112]) * (.35 + .9 * np.abs(np.sin(P[m, 1] * 420) * np.sin((P[m, 0] + P[m, 2]) * 420)))[:, None] * (.7 + .5 * big[m, None]); shine[m] = .62
    m = k == "cloth"; c[m] = np.array([.62, .62, .62]) * (.72 + .5 * big[m, None]) * (.85 + .3 * small[m, None])
    m = k == "hide"; c[m] = np.array([.17, .10, .06]) * (.6 + .8 * big[m, None]); shine[m] = .22
    m = k == "strap"; c[m] = np.array([.015, .0108, .0088]) * (.6 + .8 * big[m, None]) * (.8 + .4 * small[m, None]); shine[m] = .04 + .12 * step(.5, .8, small[m])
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


def warden(library):
    """Whoever plays: a man in dark plate with his helm shut, a mantle of fur, a heavy cloak, a long sword and a hand that is marked for magic.
    The harness is "Knight (Final)" by Daniel Grynningstjerna (CC-BY) and the sword "Bastard Sword" by avhatar (CC-BY)."""
    from found import Found, Piece, boned, ends_of, held_by, cloak, as_a_sword, fabric
    f = Figure(library, {}, 7)
    f.moss, f.heart, f.heart_size = -2, np.zeros(3), 0
    body = Found(f"{FOUND}/figures/knight.glb", 1.9)
    boned(f, body, {"hips": (0, .505, -.012), "waist": (0, .57, -.012), "belly": (0, .63, -.012), "chest": (0, .695, -.012), "neck": (0, .80, -.02), "head": (0, .842, -.005),
                    "shoulder": (.012, .79, -.01), "arm": (.115, .775, -.037), "fore": (.163, .638, -.050), "hand": (.181, .535, -.018), "grip": (.176, .483, .012), "curl": (.165, .455, .022),
                    "thigh": (.055, .515, -.005), "shin": (.0725, .318, -.003), "foot": (.095, .07, -.052), "toes": (.105, .02, .045)})
    a, b = f.at("fore_l"), f.at("hand_l"); way = b - a

    waves = rough

    def marked(P, of, c, rough, metal, glow):
        # Dark, so that he is a shape against the sky; and the marks of magic, cut into the plates of the left forearm.
        grey = c.mean(1, keepdims=True); c = (grey + (c - grey) * .30) * np.where(of == "Metal", .74, np.where(of == "skinFace", .04, .85))[:, None]
        # Worn by more than one winter: rubbed bright where plate meets plate, scored by blades, brown where water has stood, and mud on the greaves.
        plate = of == "Metal"; big, small = waves(P, 7, 3), waves(P, 70, 2)
        meets = np.exp(-((P[:, 1] - 1.42) / .16) ** 2) + np.exp(-((P[:, 1] - .56) / .10) ** 2) + np.exp(-((P[:, 1] - 1.02) / .10) ** 2)
        rubbed = np.clip(scratched(P) * step(.30, .55, big) + step(.60, .80, small * .7 + big * .35) * (.25 + .5 * np.clip(meets, 0, 1)), 0, 1) * plate
        c = mix(c, np.array([.40, .41, .43]), rubbed * .75); rough_now = np.clip(rough - .16 * rubbed, .12, 1)
        rust = step(.60, .78, big * .66 + small * .42) * plate * (1 - rubbed)
        c = mix(c, np.array([.115, .058, .030]), rust * .60); rough_now = np.maximum(rough_now, .78 * rust); metal = metal * (1 - .7 * rust)
        mud = step(.50, .62, waves(P, 19, 4) * .85 + step(.75, .02, P[:, 1]) * .26) * step(.80, .50, P[:, 1])
        c = mix(c, np.array([.105, .078, .054]), mud * .80); rough = np.maximum(rough_now, .92 * mud); metal = metal * (1 - .9 * mud)
        # Steel that has been out for years is no mirror: a smooth one shows nothing but blue sky. Brass keeps its colour.
        steel = metal * plate * (1 - np.clip((c.max(1) - c.min(1)) / (c.mean(1) + .01) - .6, 0, .4) / .4)
        rough = rough + metal * (np.clip(.34 + .62 * rough + .16 * (big - .5), 0, .95) - rough)
        c = mix(c, c.mean(1, keepdims=True) * np.array([1.10, 1.07, 1.0]), steel)
        u = ((P - a) @ way) / (way @ way); off = P - a - u[:, None] * way; out = off[:, 0] / np.maximum(np.linalg.norm(off, axis=1), 1e-6)
        on = (u > .08) & (u < .86) & (out > .3) & (np.linalg.norm(off, axis=1) < .12)
        z = off[:, 2] - .010 * np.sin(u * 15); line = step(.0022, .0010, np.abs(z)); tick = np.abs((u * 9) % 1 - .5) / 9 * np.linalg.norm(way)
        line = np.maximum(line, step(.0018, .0008, np.abs(tick - np.abs(z) * .6)) * step(.017, .013, np.abs(z))) * on
        return c * (1 - line[:, None]) + np.array([.45, .82, 1.]) * line[:, None], rough, metal * (1 - line), line * .9

    def apart(v, d):
        # The hands hang close by the thighs, and neither may take from the other.
        low, out = (v[:, 1] < 1.26) & (v[:, 1] > .60), np.abs(v[:, 0]) > .236
        for i, name in enumerate(NAMES):
            arm = name[:-2] in ("arm", "fore", "hand", "grip", "curl", "shoulder")
            d[low & (out if not arm else ~out), i] = 99
    f.pieces.append(Piece(body, held_by(body.v, body.t, NAMES, f.here, ends_of(f), f.wide, only=apart)[0], marked))
    h, w, b, c, n, e = (f.at(k) for k in ("hips", "waist", "belly", "chest", "neck", "head"))
    ahead = (0, 0, 1)
    # A belt that hangs round the hips, with a purse, a vial and a dagger.
    f.add("strap", .003, [("hips", h + [.212 * np.sin(a), .040 - .050 * np.sin(a), .003 + .176 * np.cos(a)], .020, .008) for a in np.linspace(0, 6.283, 17)])
    f.add("gilt", .003, [("hips", h + [-.030, .046, .180], .023, .010), ("hips", h + [.026, .036, .180], .023, .010)], ahead)
    # A purse with a flap and a knot behind, a dagger with two round plates at the right side, three vials before, and what the dead have left:
    # teeth and a ring.
    q = f.at("hang_purse")
    f.add("strap", .003, [("hips", q + [0, .012, 0], .012, .006), ("hang_purse", q + [-.004, -.026, 0], .012, .006)], (-1, 0, -.3))
    f.add("strap", .005, [("hang_purse", q + [-.008, -.036, 0], .028, .018), ("hang_purse", q + [-.014, -.078, 0], .042, .028), ("hang_purse", q + [-.012, -.112, 0], .036, .024)], (-1, 0, -.3))
    f.add("strap", .001, [("hang_purse", q + [-.028, -.036, 0], .031, .006), ("hang_purse", q + [-.041, -.070, -.002], .032, .005), ("hang_purse", q + [-.043, -.088, -.004], .014, .004)], (-1, 0, -.3))
    f.add("gilt", .001, [("hang_purse", q + [-.047, -.082, -.005], .006, .004), ("hang_purse", q + [-.047, -.090, -.005], .006, .004)], (-1, 0, -.3))
    q = f.at("hang_knife")
    f.add("strap", .002, [("hips", q + [0, .006, 0], .010, .006), ("hang_knife", q + [-.012, -.030, 0], .010, .007)], (1, 0, 0))
    f.add("strap", .002, [("hang_knife", q + [-.020, -.024, .004], .017, .010), ("hang_knife", q + [-.026, -.140, -.030], .014, .009), ("hang_knife", q + [-.030, -.255, -.058], .006, .005)], (1, 0, 0))
    f.add("dusk", .001, [("hang_knife", q + [-.029, -.225, -.051], .010, .008), ("hang_knife", q + [-.031, -.272, -.062], .005, .005)], (1, 0, 0))
    for y, wide in ((-.012, .021), (.092, .023)): f.add("dusk", .001, [("hang_knife", q + [-.020, y, .006 + y * .22], wide, wide), ("hang_knife", q + [-.020, y + .007, .008 + y * .22], wide, wide)])
    f.add("strap", .001, [("hang_knife", q + [-.020, 0, .006], .0095, .0095), ("hang_knife", q + [-.020, .088, .025], .0095, .0095)])
    q = f.at("hang_vials")
    f.add("strap", .002, [("hips", q + [0, .008, 0], .038, .005), ("hang_vials", q + [0, -.030, .006], .040, .006), ("hang_vials", q + [0, -.056, .008], .040, .006)], (0, 0, 1))
    for x in (-.026, 0, .026):
        f.add("dusk", .001, [("hang_vials", q + [x, -.024, .018], .006, .006), ("hang_vials", q + [x, -.033, .019], .006, .006)])
        f.add("rune" if x == 0 else "gilt", .001, [("hang_vials", q + [x, -.039, .019], .009, .009), ("hang_vials", q + [x, -.080, .021], .0095, .0095)])
        f.add("strap", .001, [("hang_vials", q + [x - .013, -.054, .017], .004, .003), ("hang_vials", q + [x, -.055, .031], .004, .003), ("hang_vials", q + [x + .013, -.054, .017], .004, .003)])
    q = f.at("hang_charms")
    f.add("strap", .001, [("hips", q + [0, .008, 0], .005, .004), ("hang_charms", q + [0, -.045, .006], .004, .004)])
    f.add("gilt", .001, [("hang_charms", q + [.013 * np.sin(a), -.058 + .013 * np.cos(a), .008], .0032, .0032) for a in np.linspace(0, 6.283, 9)])
    for x, long in ((-.012, .050), (0, .064), (.012, .046)): f.add("bone", .001, [("hang_charms", q + [x * .6, -.070, .008], .0050, .0050), ("hang_charms", q + [x, -.070 - long * .6, .012], .0046, .0046), ("hang_charms", q + [x * 1.3, -.070 - long, .006], .002, .002)])
    # What a mantle of fur grows on, higher on the left. The hairs themselves grow in the game (`visage.or`).
    for i, a in enumerate(np.linspace(-2.75, 2.75, 21)):
        top = n + [.085 * np.sin(a), .035, -.012 - .078 * np.cos(a)]
        low = n + [.200 * np.sin(a), -.070 + .035 * np.sin(a), -.015 - .160 * np.cos(a)]
        mid = (top + low) / 2 + [.02 * np.sin(a), .040, -.02 * np.cos(a)]
        f.add("fur", .012, [("neck", top, .020, .020), ("chest", mid, .032, .028), ("chest", low, .020, .016)])
    # The sword lies free under the hand: the game puts it there, or in what hangs at the hip.
    r = f.at("grip_r") + [0, -.5, 0]
    f.here[INDEX["sword"]] = f.rest[INDEX["sword"]] = r

    def written(P, of, c, rough, metal, glow):
        x, z = P[:, 0] - r[0], P[:, 2] - r[2]
        k = (z * 14) % 1; line = step(.0016, .0007, np.abs(np.abs(x) - .0045 * np.abs(k - .5) * 2)) * (z > .16) * (z < .62) * (np.abs(k - .5) < .36)
        return c * .8 * (1 - line[:, None]) + np.array([.45, .82, 1.]) * line[:, None], np.clip(rough * .85, .2, 1), metal * (1 - line), line * .8
    sword = as_a_sword(Found(f"{FOUND}/figures/sword.glb", 1.), r, 1.28)
    f.pieces.append(Piece(sword, np.tile(np.eye(len(NAMES))[INDEX["sword"]], (len(sword.v), 1)), written))
    # What it goes down in when it is put away: by the left hip, with the hilt before it and the point low behind. Bound with leather, shod with metal.
    top, down = f.at("sheath"), f.at("sheath_end") - f.at("sheath"); down = down / np.linalg.norm(down)
    flat = np.array([1., 0, 0]) - down * down[0]; across = np.cross(flat, down)
    on = lambda t, x=0, y=0: ("sheath", top + down * t + across * x + flat * y)
    f.add("strap", .003, [(*on(.004), .040, .0155), (*on(.35), .036, .0145), (*on(.75), .031, .013), (*on(1.03), .018, .010)], flat)
    f.add("dusk", .001, [(*on(-.004), .043, .018), (*on(.075), .041, .0172)], flat); f.add("gilt", .001, [(*on(.080), .043, .0182), (*on(.092), .043, .0182)], flat)
    f.add("dusk", .001, [(*on(.88), .030, .0145), (*on(1.03), .021, .012), (*on(1.055), .006, .006)], flat); f.add("gilt", .001, [(*on(.870), .032, .0155), (*on(.880), .032, .0155)], flat)
    for t in (.20, .23, .26, .29, .56, .59, .62): f.add("strap", .001, [(*on(t), .0400 - .010 * t, .0185), (*on(t + .012), .0400 - .010 * t, .0185)], flat)
    f.add("rune", .0005, [(*on(.045, -.018, -.0175), .0022, .002), (*on(.030, 0, -.0185), .003, .002), (*on(.045, .018, -.0175), .0022, .002)], flat)
    # It hangs in two short straps from the low side of the sword belt: one before, at the mouth, and one behind and further down.
    f.add("strap", .002, [("hips", h + [.150, -.004, .092], .013, .006), ("sheath", top + down * .045 + flat * -.018, .013, .006), ("sheath", top + down * .075 + across * -.030, .012, .006)])
    f.add("strap", .002, [("hips", h + [.172, -.012, -.070], .013, .006), ("sheath", top + down * .20 + [-.012, .012, -.030], .013, .006), ("sheath", top + down * .25 + flat * .004, .013, .020)])
    f.add("gilt", .001, [("hips", h + [.158, .004, .098], .012, .008), ("hips", h + [.166, -.014, .090], .012, .008)])
    # The cloak, of heavy wool, muddy where it goes along the ground.
    sheet, by = cloak([[f.at(f"cloak_{x}{i}") for i in range(6)] for x in "abc"], fabric(f"{FOUND}/cloth/rough_linen"))
    hold = np.zeros((len(sheet.v), len(NAMES)))
    for row, i, much in by:
        for x in range(3):
            for y in range(6): hold[:, INDEX[f"cloak_{'abc'[x]}{y}"]] += much * (row == x) * (i == y)

    def dyed(P, of, c, flat, metal, glow):
        grey = c.mean(1, keepdims=True); mud = np.clip(step(.55, .10, P[:, 1]) * (.35 + rough(P, 9)), 0, 1)
        wool = mix(grey * np.array([.140, .112, .112]) * (.8 + .4 * rough(P * [1, .3, 1], 5, 3))[:, None], grey * np.array([.24, .20, .155]), mud)
        # Threadbare where it goes over the shoulder blades, and snow that has caught in the wool.
        bare = step(.52, .74, rough(P * [1, .5, 1], 11, 3)) * step(1.05, 1.40, P[:, 1]) * .5
        snow = step(.40, .78, noise(P * 210) * .55 + rough(P, 24, 4) * .55) * step(1.02, 1.52, P[:, 1] + .22 * (rough(P, 9, 3) - .5))
        wool = mix(mix(wool, grey * np.array([.27, .235, .215]), bare), np.array([.62, .66, .72]), snow * .7)
        return wool, np.clip(flat + .1, .8, 1), metal, glow
    f.pieces.append(Piece(sheet, hold, dyed))
    return f


def met(name, **more):
    """One of those in host.py."""
    def made(library):
        import host
        return getattr(host, name)(library, **more)
    return made


MADE = {
    "rotling": (met("rotling"), 11000, 2048, .0072, {"stand": "Zombie_Idle_Loop", "walk": "Zombie_Walk_Fwd_Loop", "run": "Jog_Fwd_Loop", "rush": "Sprint_Loop", "claw": "Zombie_Scratch", "hook": "Melee_Hook", "leap": "NinjaJump_Start", "hit": "Hit_Chest", "thrown": "Hit_Knockback", "die": "Death01", "rise": "LayToIdle"},
                {"waist": .03, "belly": .04, "chest": .06, "neck": -.22, "head": -.32}),
    "gnarl": (met("gnarl"), 11000, 2048, .0080, {"stand": "Zombie_Idle_Loop", "walk": "Zombie_Walk_Fwd_Loop", "run": "Zombie_Walk_Fwd_Loop", "claw": "Sword_Attack", "hook": "Melee_Hook", "hit": "Hit_Chest", "thrown": "Hit_Knockback", "die": "Death01"},
              {"waist": .02, "belly": .02, "chest": .04, "neck": -.34, "head": -.50}),
    "reed": (met("reed"), 9000, 2048, .0072, {"stand": "Zombie_Idle_Loop", "walk": "Zombie_Walk_Fwd_Loop", "run": "Sprint_Loop", "claw": "Zombie_Scratch", "hook": "Melee_Hook", "hit": "Hit_Chest", "thrown": "Hit_Knockback", "die": "Death01"},
             {"waist": .04, "belly": .06, "chest": .10, "neck": -.26, "head": -.42}),
    "king": (met("king"), 30000, 2048, .0105, {"stand": "Idle_Loop", "walk": "Zombie_Walk_Fwd_Loop", "slam": "Sword_Attack", "sweep": "Zombie_Scratch", "throw": "OverhandThrow", "call": "Spell_Simple_Shoot", "hit": "Hit_Chest", "die": "Death01"},
             {"waist": .04, "belly": .06, "chest": .08, "neck": -.08, "head": -.14}),
    "knight": (met("soldier"), 20000, 2048, .0052, {"stand": "Sword_Idle", "guard": "Idle_Shield_Loop", "walk": "Walk_Loop", "run": "Jog_Fwd_Loop", "charge": "Sprint_Loop", "cut": "Sword_Attack", "cut_a": "Sword_Regular_A", "cut_b": "Sword_Regular_B", "cut_c": "Sword_Regular_C", "combo": "Sword_Regular_Combo", "heavy": "Sword_Heavy_Combo", "bash": "Shield_OneShot", "block": "Sword_Block", "hit": "Hit_Chest", "thrown": "Hit_Knockback", "die": "Death01", "cast": "Spell_Simple_Shoot", "aim": "Spell_Simple_Idle_Loop"}, {}),
    # The same men from farther off, unfolded anew with few triangles: what is made coarser of the near one keeps all its seams.
    "knight_far": (met("soldier", far=True), 3600, 1024, .0058, {"stand": "Sword_Idle", "guard": "Idle_Shield_Loop", "walk": "Walk_Loop", "run": "Jog_Fwd_Loop", "charge": "Sprint_Loop", "cut": "Sword_Attack", "cut_a": "Sword_Regular_A", "cut_b": "Sword_Regular_B", "cut_c": "Sword_Regular_C", "combo": "Sword_Regular_Combo", "heavy": "Sword_Heavy_Combo", "bash": "Shield_OneShot", "block": "Sword_Block", "hit": "Hit_Chest", "thrown": "Hit_Knockback", "die": "Death01", "cast": "Spell_Simple_Shoot", "aim": "Spell_Simple_Idle_Loop"}, {}),
    # Two others who stand among them, or all would be the same man.
    "footman": (met("footman"), 20000, 2048, .0052, {"stand": "Sword_Idle", "guard": "Idle_Shield_Loop", "walk": "Walk_Loop", "run": "Jog_Fwd_Loop", "charge": "Sprint_Loop", "cut": "Sword_Attack", "cut_a": "Sword_Regular_A", "cut_b": "Sword_Regular_B", "cut_c": "Sword_Regular_C", "combo": "Sword_Regular_Combo", "heavy": "Sword_Heavy_Combo", "bash": "Shield_OneShot", "block": "Sword_Block", "hit": "Hit_Chest", "thrown": "Hit_Knockback", "die": "Death01", "cast": "Spell_Simple_Shoot", "aim": "Spell_Simple_Idle_Loop"}, {}),
    "footman_far": (met("footman", far=True), 3600, 1024, .0058, {"stand": "Sword_Idle", "guard": "Idle_Shield_Loop", "walk": "Walk_Loop", "run": "Jog_Fwd_Loop", "charge": "Sprint_Loop", "cut": "Sword_Attack", "cut_a": "Sword_Regular_A", "cut_b": "Sword_Regular_B", "cut_c": "Sword_Regular_C", "combo": "Sword_Regular_Combo", "heavy": "Sword_Heavy_Combo", "bash": "Shield_OneShot", "block": "Sword_Block", "hit": "Hit_Chest", "thrown": "Hit_Knockback", "die": "Death01", "cast": "Spell_Simple_Shoot", "aim": "Spell_Simple_Idle_Loop"}, {}),
    "bearded": (met("soldier", kind=2), 20000, 2048, .0052, {"stand": "Sword_Idle", "guard": "Idle_Shield_Loop", "walk": "Walk_Loop", "run": "Jog_Fwd_Loop", "charge": "Sprint_Loop", "cut": "Sword_Attack", "cut_a": "Sword_Regular_A", "cut_b": "Sword_Regular_B", "cut_c": "Sword_Regular_C", "combo": "Sword_Regular_Combo", "heavy": "Sword_Heavy_Combo", "bash": "Shield_OneShot", "block": "Sword_Block", "hit": "Hit_Chest", "thrown": "Hit_Knockback", "die": "Death01", "cast": "Spell_Simple_Shoot", "aim": "Spell_Simple_Idle_Loop"}, {}),
    "bearded_far": (met("soldier", kind=2, far=True), 3600, 1024, .0058, {"stand": "Sword_Idle", "guard": "Idle_Shield_Loop", "walk": "Walk_Loop", "run": "Jog_Fwd_Loop", "charge": "Sprint_Loop", "cut": "Sword_Attack", "cut_a": "Sword_Regular_A", "cut_b": "Sword_Regular_B", "cut_c": "Sword_Regular_C", "combo": "Sword_Regular_Combo", "heavy": "Sword_Heavy_Combo", "bash": "Shield_OneShot", "block": "Sword_Block", "hit": "Hit_Chest", "thrown": "Hit_Knockback", "die": "Death01", "cast": "Spell_Simple_Shoot", "aim": "Spell_Simple_Idle_Loop"}, {}),
    "hulk": (met("hulk"), 24000, 2048, .0090, {"stand": "Idle_Loop", "walk": "Zombie_Walk_Fwd_Loop", "run": "Jog_Fwd_Loop", "slam": "Sword_Attack", "hook": "Sword_Regular_B", "hit": "Hit_Chest", "broken": "Idle_Shield_Break", "thrown": "Hit_Knockback", "die": "Death01"},
             {"waist": .06, "belly": .06, "chest": .08, "neck": -.10, "head": -.12}),
    "lope": (met("lope"), 18000, 2048, .0066, {"stand": "Crouch_Idle_Loop", "walk": "Crouch_Fwd_Loop", "run": "Sprint_Loop", "claw": "Zombie_Scratch", "hook": "Melee_Hook", "leap": "NinjaJump_Start", "hit": "Hit_Chest", "thrown": "Hit_Knockback", "die": "Death01"},
             {"waist": .06, "belly": .08, "chest": .10, "neck": -.16, "head": -.24}),
    "robber": (met("robber"), 13000, 2048, .0060, {"stand": "Sword_Idle", "rests": "Idle_FoldArms_Loop", "walk": "Walk_Loop", "run": "Jog_Fwd_Loop", "cut_a": "Sword_Regular_A", "cut_b": "Sword_Regular_B", "cut_c": "Sword_Regular_C", "chop": "Sword_Attack", "sweep": "Sword_Heavy_Combo", "lunge": "Sword_Dash", "block": "Sword_Block", "hit": "Hit_Chest", "hit_head": "Hit_Head", "broken": "Idle_Shield_Break", "thrown": "Hit_Knockback", "die": "Death01"}, {}),
    "brute": (met("brute"), 14000, 2048, .0064, {"stand": "Sword_Idle", "rests": "Idle_FoldArms_Loop", "walk": "Walk_Loop", "run": "Jog_Fwd_Loop", "cut_a": "Sword_Regular_A", "cut_b": "Sword_Regular_B", "cut_c": "Sword_Regular_C", "chop": "Sword_Attack", "sweep": "Sword_Heavy_Combo", "lunge": "Sword_Dash", "block": "Sword_Block", "hit": "Hit_Chest", "hit_head": "Hit_Head", "broken": "Idle_Shield_Break", "thrown": "Hit_Knockback", "die": "Death01"}, {}),
    # Those who have a living face, and so no head of their own: see `fireside`.
    **{name: (met(name), many, 4096 if name == "hunter" else 2048, .0060, {"stand": "Idle_Loop", "rests": "Idle_FoldArms_Loop", "talk": "Idle_Talking_Loop", "sit": "Sitting_Idle_Loop", "sit_talk": "Sitting_Talking_Loop", "kneel": "Fixing_Kneeling", "drink": "Consume", "walk": "Walk_Loop", "turn_l": ("Idle_FoldArms_Loop", 76), "turn_r": ("Idle_FoldArms_Loop", -76)}, {}) for name, many in (("hunter", 20000), ("mailed", 24000), ("wanderer", 20000))},
    "warden": (warden, 16000, 4096, .0030, {"stand": "Sword_Idle", "rests": "Idle_Loop", "walk": "Walk_Loop", "run": "Jog_Fwd_Loop", "sprint": "Sprint_Loop", "cut_a": "Sword_Regular_A", "cut_b": "Sword_Regular_B", "cut_c": "Sword_Regular_C", "back_a": "Sword_Regular_A_Rec", "back_b": "Sword_Regular_B_Rec", "chop": "Sword_Attack",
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
def _spots(uv, t, wide):
    """Which triangle each point of the picture is on, and where in it, a little way past its edges too."""
    on, tri = np.zeros((wide, wide), np.uint8), np.zeros((wide, wide), np.int32); at, by = np.zeros((wide, wide), np.float32), np.zeros((wide, wide), np.float32)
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
                tri[y, x] = k; at[y, x] = p; by[y, x] = q
    return on, tri, at, by


# What gleams as metal does: all else is only smooth.
METALS = ("steel", "worn", "dusk", "gilt", "mail", "rings", "rough")


def pictured(f, v, new, t, wide):
    """What is seen at each point of the picture that this has: colour, facing, how rough, how metal and how it glows. `new` is where each corner of each triangle is."""
    on, tri, p, q = _spots(new.reshape(-1, 2), np.arange(len(t) * 3).reshape(-1, 3), wide)
    k = on > 0; w = np.stack([p[k], q[k], 1 - p[k] - q[k]], 1).astype(float); P = (v[t][tri[k]] * w[..., None]).sum(1)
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
    srgb = np.where(c < .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - .055)
    return k, srgb, facing, np.where(f.kind[near[0]] == "fur", 1, .86 - .54 * shine), np.where(np.isin(f.kind[near[0]], METALS), shine, 0), glow


def on_one(layers, wide):
    """All that is painted, on one picture of colours and glow, and one of facings, roughness and metal, with every hole filled from beside it."""
    from scipy import ndimage
    x = np.zeros((wide, wide, 9), "f4"); on = np.zeros((wide, wide), bool)
    for k, c, face, rough, metal, glow in layers:
        x[k] = np.concatenate([c, glow[:, None], face * .5 + .5, rough[:, None], metal[:, None]], 1); on |= k
    fill = ndimage.distance_transform_edt(~on, return_distances=False, return_indices=True)
    x = (np.clip(x[fill[0], fill[1]], 0, 1) * 255 + .5).astype("u1")
    return x[..., :4], x[..., 4:]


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


def turning(f, libraries, name, degrees, bent, long=1.07):
    """To turn on the spot, as often as it is played: the body goes round all the time, and one foot at a time is lifted and put down ahead of it.
    The body is where it is and the foot that stands goes the other way under it: the game turns the body so that this foot stays."""
    _, hips, local = moved(f, libraries, name, bent)
    many = max(int(round(long * RATE)), 1); at = np.arange(many + 1) / many * long
    hips, local = np.repeat(hips[:1], many + 1, 0), np.repeat(local[:1], many + 1, 0)
    whole = np.radians(degrees); up = np.array([0, 1., 0]); u = at / long
    # A little lower where it stands on one leg with the other on its way.
    hips[:, 1] -= .012 * np.sin(2 * np.pi * u) ** 2
    def chain():
        D, P = np.zeros_like(local), np.zeros((many + 1, len(NAMES), 3))
        for i, a in enumerate(UP):
            D[:, i] = local[:, i] if a < 0 else D[:, a] @ local[:, i]
            P[:, i] = hips if a < 0 else P[:, a] + np.einsum("nij,j->ni", D[:, a], f.rest[i] - f.rest[a])
        return D, P
    def frame(a, b):
        a = a / np.linalg.norm(a); b = b - a * (a @ b); b = b / np.linalg.norm(b); return np.stack([a, b, np.cross(a, b)], 1)
    D, P = chain(); middle = (P[0, INDEX["foot_l"]] + P[0, INDEX["foot_r"]]) / 2 * [1, 0, 1]
    for s, begins in (("l", 0.), ("r", .5)):
        thigh, shin, foot = (INDEX[f"{n}_{s}"] for n in ("thigh", "shin", "foot"))
        for k in range(many + 1):
            t = (u[k] - begins) % 1.
            goes = np.clip(t / .44, 0, 1); eased = goes * goes * (3 - 2 * goes)
            angle = whole * (eased - t - .28); turn = about(up, angle)
            h, knee, ankle = P[k, thigh], P[k, shin], P[k, foot]
            to = middle + turn @ (ankle - middle) + up * .055 * np.sin(np.pi * goes) ** 2
            l1, l2 = np.linalg.norm(knee - h), np.linalg.norm(ankle - knee)
            far = min(np.linalg.norm(to - h), (l1 + l2) * .9995); ahead = (to - h) / np.linalg.norm(to - h); to = h + ahead * far
            # The knee goes half as far round as the foot.
            side = about(up, angle * .6) @ (knee - h); side = side - ahead * (ahead @ side)
            if np.linalg.norm(side) < .02: side = about(up, angle * .6) @ np.array([0, 0, 1.]); side = side - ahead * (ahead @ side)
            side /= np.linalg.norm(side); c = (l1 * l1 + far * far - l2 * l2) / (2 * l1 * far)
            new = h + ahead * l1 * c + side * l1 * np.sqrt(max(1 - c * c, 0))
            front, now = np.array([0, 0, 1.]), about(up, angle * .6) @ np.array([0, 0, 1.])
            D2 = frame(new - h, now) @ frame(knee - h, front).T @ D[k, thigh]
            D3 = frame(to - new, now) @ frame(ankle - knee, front).T @ D[k, shin]
            local[k, thigh] = D[k, 0].T @ D2; local[k, shin] = D2.T @ D3; local[k, foot] = D3.T @ turn @ D[k, foot]
    # The head and the chest look where it is going.
    for n, much in (("belly", .10), ("neck", .14)): local[:, INDEX[n]] = about(up, whole * much) @ local[:, INDEX[n]]
    return at, hips, local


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
    """The two pictures as .jpg, and a third half as wide: red how much it glows, green how rough it is and blue how metal, as glTF has the last two."""
    from PIL import Image
    def jpg(x, quality, **more):
        b = io.BytesIO(); x.save(b, "JPEG", quality=quality, optimize=True, **more); return b.getvalue()
    third = Image.fromarray(np.stack([colours[..., 3], facings[..., 3], facings[..., 4]], -1)).reduce(2)
    return [jpg(Image.fromarray(colours[..., :3]), 88), jpg(Image.fromarray(facings[..., :3]), 82, subsampling=0), jpg(third, 88, subsampling=0)]


def write(out, v, n, uv, t, bones, much, f, moves, pictures):
    blob, views, acc = bytearray(), [], []

    def put(x, kind, comp, **more):
        while len(blob) % 4: blob.append(0)
        views.append({"buffer": 0, "byteOffset": len(blob), "byteLength": x.nbytes}); blob.extend(x.tobytes())
        acc.append({"bufferView": len(views) - 1, "componentType": comp, "count": len(x), "type": kind, **more}); return len(acc) - 1
    # From where a joint is in the figure as it was made, turned as it is there, to where the mannequin has it.
    ibm = np.tile(np.eye(4), (len(NAMES), 1, 1)); ibm[:, :3, :3] = np.swapaxes(f.turns, 1, 2); ibm[:, 3, :3] = -np.einsum("nij,nj->ni", f.turns, f.here)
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
    f = how(libraries[0]); f.parts = [(("steel" if k == "blade" else k), *rest) for k, *rest in f.parts]
    V, T, U, N, held_, paint, dyed = [], [], [], [], [], [], []
    if f.parts:
        f.lay(); v, t = net(f, size); print(name, len(f.parts), "parts,", len(t), "faces", round(time.time() - began))
        v, uv, t = unfolded(v, t, many); print("unfolded", len(v), len(t), round(time.time() - began))
        V.append(v); T.append(t); U.append(uv[t]); N.append(slope(f, v)[t]); held_.append(held(f, v, t)); paint.append(lambda new, v=v, t=t: pictured(f, v, new, t, wide))
        dyed.append(np.repeat(f.kind[f.nearest(v[t].mean(1))[0]] == "cloth", 3))
    for p in f.pieces:
        top = np.argsort(-p.holds, 1)[:, :4]; much = np.take_along_axis(p.holds, top, 1); much /= much.sum(1, keepdims=True)
        V.append(p.v); T.append(p.t); U.append(p.uv); N.append(p.n); held_.append((top, much)); paint.append(lambda new, p=p: p.paint(new, wide)); dyed.append(np.array([p.dyed is not None and p.dyed in n for n in p.f.names])[p.f.m].repeat(3))
    first = np.cumsum([0] + [len(v) for v in V]); count = np.cumsum([0] + [len(t) for t in T])
    v, t, uv, n, dyed = np.concatenate(V), np.concatenate([t + a for t, a in zip(T, first)]), np.concatenate(U), np.concatenate(N).reshape(-1, 3), np.concatenate(dyed)
    if f.pieces:
        from found import laid_out
        uv = laid_out(v, t, uv); print("laid out", len(t), round(time.time() - began))
    pictures = on_one([p(uv[a:b]) for p, a, b in zip(paint, count[:-1], count[1:])], wide); print("painted", round(time.time() - began))
    bones, much = (np.concatenate(x) for x in zip(*held_))
    # Cloth of what is made here takes the colour of whoever wears it, and all else is as it is painted: 3 to the right on the sheet.
    t = t.reshape(-1); uv = np.clip(uv.reshape(-1, 2), .0002, .9998); n = n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
    key = np.concatenate([t[:, None], np.round(uv * 16384).astype(int), np.round(n * 40).astype(int), dyed[:, None]], 1)
    _, pick, back = np.unique(key, axis=0, return_index=True, return_inverse=True)
    uv = uv + np.where(dyed, 0, 3)[:, None] * [1, 0]
    moves = {k: moved(f, libraries, m, bent) if isinstance(m, str) else turning(f, libraries, *m, bent) for k, m in does.items()}
    # glTF has the first row of a picture at 0, as the picture was painted here.
    write(f"{folder}/{name}.glb", v[t[pick]], n[pick], uv[pick], back.reshape(-1, 3), bones[t[pick]], much[t[pick]], f, moves, pictures)
    print("written", len(pick), "corners", round(time.time() - began), "s")


if __name__ == "__main__":
    libraries = [Library(sys.argv[1]), Library(sys.argv[2])]
    for name in sys.argv[4:] or [m for m in MADE if m != "warden"]: make(name, libraries, sys.argv[3])
