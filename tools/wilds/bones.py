"""What is put together out of bones: `Body` holds the pieces of a figure whose joints are named here and not those of a man, paints bone, and writes it all as
one skinned .glb. carrion.py and unwoven.py are made with it."""
import os, subprocess, sys, tempfile, time
from types import SimpleNamespace as NS
import numpy as np
from PIL import Image
from scipy.spatial import cKDTree
import figures
from figures import mix, on_one, rough, step, write
from found import laid_out, painted

HERE = os.path.dirname(os.path.abspath(__file__)); T0 = time.time()
unit = lambda x: x / np.maximum(np.linalg.norm(x, axis=-1, keepdims=True), 1e-12)


def turn_to(a,b):
    a,b=unit(np.array(a,float)),unit(np.array(b,float)); w=np.cross(a,b); c=a@b; K=np.array([[0,-w[2],w[1]],[w[2],0,-w[0]],[-w[1],w[0],0]]); return np.eye(3)+K+K@K/(1+c+1e-9)


def ends(x):
    p=x["v"]-x["v"].mean(0); _,_,vt=np.linalg.svd(p,full_matrices=False); s=p@vt[0]; lo,hi=x["v"][s<np.quantile(s,.04)].mean(0),x["v"][s>np.quantile(s,.96)].mean(0); return lo,hi


def stretched(x,a,b,thick,first):
    """Laid between a and b. `first` is a point of the skeleton near the end that goes to a."""
    lo,hi=ends(x); 
    if np.linalg.norm(lo-first)>np.linalg.norm(hi-first): lo,hi=hi,lo
    R=turn_to(hi-lo,b-a); k=np.linalg.norm(b-a)/np.linalg.norm(hi-lo); d=unit(b-a)
    def to(P): q=(P-lo)@R.T; al=(q@d)[:,None]*d; return a+al*k+(q-al)*thick
    return to


class Body:
    """`joints`: where each is, by its name, a mother before her children, and `ups` who is whose mother. `wide` is how wide its sheet is painted, twice what it is written as. `scale`: how
    much finer the stains lie than on what is as large as a bird."""

    def __init__(self, joints, ups, wide=4096, scale=1.):
        self.J, self.PIV, self.UPS, self.wide, self.scale, self.pieces, self.I = list(joints), joints, ups, wide, scale, [], {k: i for i, k in enumerate(joints)}

    def one(self, name, n):
        h = np.zeros((n, len(self.J))); h[:, self.I[name]] = 1; return h

    def bone_paint(self, tone, horn=False, wet=0., fine=None):
        def bone(new, pc):
            k, at, of, c, face, ro, me = painted(pc.f, new, self.wide); q = at * self.scale; b, s = rough(q, 18, 3), rough(q, 120, 2)
            if fine is not None:
                tr, nn, real, axis = fine; dd, i = tr.query(at, k=6); w = (1 / (dd + 1e-5)) * ((nn[i] * face[:, None]).sum(2) > .25); some = w.sum(1) > 0; face[some] = unit((nn[i[some]] * w[some][..., None]).sum(1))
            if horn: c = mix(np.array([.018, .015, .014]), np.array([.10, .075, .05]), np.clip(s * .9 - .15, 0, 1)); return k, c, face, np.clip(.30 + .4 * b, 0, 1), np.zeros(len(c)), np.zeros(len(c))
            c = mix(np.array([.52, .465, .385]), np.array([.33, .265, .19]), np.clip(b * 1.2 - .1, 0, 1)) if real is None else (lambda f: (f.mean(1, keepdims=True) * [1.12, 1, .84] * .58 + f * .42) * .92)(real[i[:, :3]].mean(1))
            c = mix(c * tone, np.array([.095, .055, .032]), step(.52, .78, s * .55 + b * .5) * (.8 if real is None else .55)); blood = step(.50, .72, rough(q + 5, 24, 3)) * wet; c = mix(c, np.array([.12, .030, .020]), blood * .85)
            # It has dried and split along its length, here and there.
            q2 = q - (q @ axis)[:, None] * axis * .86; crack = step(.93, .985, 1 - np.abs(rough(q2 + 2, 42, 3) - .5) * 2) * step(.50, .62, rough(q + 11, 13, 2)); c = mix(c, np.array([.045, .030, .022]), crack * (.75 if real is None else .2))
            return k, c, face, np.clip(.74 + .20 * b - .20 * blood, 0, 1), np.zeros(len(c)), np.zeros(len(c))
        return bone

    def put(self, x, to, hold, paint):
        """`to`: how the points of the bone `x` go over. `hold` is a joint, or what says how much each of them has of a corner."""
        v, fv = to(x["v"]), to(x["fv"]); e = 1e-3 * np.ptp(x["v"], 0).max(); nn = unit(to(x["v"] + x["n"] * e) - v); fnn = unit(to(x["fv"] + x["fn"] * e) - fv)
        p = v[x["t"]]; g = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]); turned = (g * nn[x["t"]].mean(1)).sum() < 0; t = x["t"][:, ::-1] if turned else x["t"]; uv = x["uv"][:, ::-1] if turned else x["uv"]
        f = NS(v=v, t=t, uv=uv, n=nn[t], m=np.zeros(len(t), int), sheets=[{"colour": np.ones(3), "rough": .6, "metal": 0., "facing": None}], names=["bone"])
        self.pieces.append(NS(v=v, t=t, uv=uv, n=f.n, hold=hold(v) if callable(hold) else self.one(hold, len(v)), f=f, paint=self.bone_paint(*paint, fine=(cKDTree(fv), fnn, x.get("fc"), np.linalg.svd(fv[:: max(1, len(fv) // 2000)] - fv.mean(0), full_matrices=False)[2][0])) if isinstance(paint, tuple) else paint)); return self.pieces[-1]

    def written(self, out, flesh=.70, margin=.0008, dark=.30):
        """On one sheet, painted, darker where little of the sky is seen, and written. What is no bone is made lighter by `flesh`."""
        P = self.pieces; first = np.cumsum([0] + [len(p.v) for p in P]); count = np.cumsum([0] + [len(p.t) for p in P]); cat = np.concatenate
        v, t, uv, n, H = cat([p.v for p in P]), cat([p.t + a for p, a in zip(P, first)]), cat([p.uv for p in P]), cat([p.n for p in P]).reshape(-1, 3), cat([p.hold for p in P])
        uv = laid_out(v, t, uv, margin=margin)

        def light(x, p): k, c, *r = x; return (k, np.clip(c, 0, 1) ** (1. if p.paint.__name__ == "bone" else flesh), *r)
        colours, facings = on_one([light(p.paint(uv[a:b], p), p) for p, a, b in zip(P, count[:-1], count[1:])], self.wide)
        t = t.reshape(-1); uv = uv.reshape(-1, 2); key = np.concatenate([t[:, None], np.round(uv * 1e6), np.round(n * 1e3)], 1).astype(np.int64); _, pick, back = np.unique(key, axis=0, return_index=True, return_inverse=True)
        H = H[t[pick]]; top = np.argsort(-H, 1)[:, :4]; much = np.take_along_axis(H, top, 1); much /= much.sum(1, keepdims=True); at = np.array([self.PIV[k] for k in self.J], float); many = len(self.J)
        figures.NAMES = self.J; figures.UP = [self.J.index(self.UPS[k]) if k in self.UPS else -1 for k in self.J]; figures.BONES = [(k, self.UPS.get(k), None) for k in self.J]
        still = {"still": (np.array([0, 1.]), np.tile(at[0], (2, 1)), np.tile(np.eye(3), (2, many, 1, 1)))}; f = NS(turns=np.tile(np.eye(3), (many, 1, 1)), here=at, rest=at)
        put = lambda pictures: write(out, v[t[pick]], n[pick], np.clip(uv[pick], .0002, .9998) + [3, 0], back.reshape(-1, 3), top, much, f, still, pictures)
        put((colours, facings)); seen = tempfile.mktemp(suffix=".npy"); subprocess.run([sys.executable, f"{HERE}/scans.py", "open", out, seen], check=True, stdout=subprocess.DEVNULL)
        a = np.asarray(Image.fromarray(np.load(seen).astype("f4")).resize((self.wide, self.wide), Image.BILINEAR)); os.remove(seen); colours = colours.copy(); colours[..., :3] = np.clip(colours[..., :3] * np.clip(dark + (1.1 - dark) * np.clip(a, 0, 1), 0, 1.05)[..., None], 0, 255)
        half = lambda x: np.stack([np.asarray(Image.fromarray(x[..., i]).reduce(2)) for i in range(x.shape[2])], -1); put((half(colours), half(facings))); print("corners", len(pick), "triangles", len(t) // 3, round(time.time() - T0), "s")
