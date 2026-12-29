# Puts a picture from somewhere else, from ChatGPT or drawn by hand, in place of one in the game:
#
#   python3 art/make/take.py run.png watch_run 6
#
# The picture is one row with that many frames beside each other, seen from the side and looking right (looking left is the same turned about), on
# nothing or on one plain colour. Several rows are several views: 6x3 is six frames seen from the front, the side and behind. `--tall 1.4` is
# how many metres high the figure is; without it, it is as high as the one it takes the place of. Then: orbit run
import argparse, os
import numpy as np
from PIL import Image
ART = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WIDE, G, FINE = 2048, 2, 84  # how wide the sheet is, the air round each picture, and how many pixels a metre gets

def read_all():
    col = np.dstack([np.asarray(Image.open(ART + "/all.jpg").convert("RGB")), np.asarray(Image.open(ART + "/all_seen.png").convert("L"))])
    lean = np.asarray(Image.open(ART + "/all_lean.jpg").convert("RGB")); told = {}
    for line in open(ART + "/all.cuts"):
        w = line.split()
        if len(w) < 9: continue
        count, rows, pw, ph = map(int, w[1:5]); at = np.array(w[8:], int).reshape(-1, 6)
        told[w[0]] = dict(count=count, rows=rows, px=(pw, ph), wide=float(w[5]), high=float(w[6]), over=float(w[7]), bits=[(col[y:y + h, x:x + v], lean[y:y + h, x:x + v], l, t) for x, y, v, h, l, t in at])
    return told

def without_ground(im):
    """what is seen of it: a plain colour that reaches the edge is taken away"""
    a = np.asarray(im.convert("RGBA")).copy()
    if (a[..., 3] < 128).mean() > 0.05: return a
    rgb = a[..., :3].astype(int); edge = np.concatenate([rgb[0], rgb[-1], rgb[:, 0], rgb[:, -1]]); ground = np.median(edge, 0); far = np.abs(rgb - ground).sum(2); near = far < 60
    out = np.zeros(near.shape, bool); out[0], out[-1], out[:, 0], out[:, -1] = near[0], near[-1], near[:, 0], near[:, -1]
    while True:
        n = out.copy(); n[1:] |= out[:-1]; n[:-1] |= out[1:]; n[:, 1:] |= out[:, :-1]; n[:, :-1] |= out[:, 1:]; n &= near
        if (n == out).all(): break
        out = n
    # What stands next to the ground is half ground.
    ring = np.zeros_like(out); ring[1:] |= out[:-1]; ring[:-1] |= out[1:]; ring[:, 1:] |= out[:, :-1]; ring[:, :-1] |= out[:, 1:]
    a[..., 3] = np.where(out, 0, np.where(ring, np.clip(far * 255 // 180, 0, 255), 255)); return a

def runs_of(line):
    d = np.diff(np.concatenate([[0], line.astype(int), [0]])); return list(zip(np.where(d == 1)[0], np.where(d == -1)[0]))

def frames_of(a, count, rows):
    """each frame by itself: where there is air between them that decides, and else they are cut evenly"""
    out, h = [], a.shape[0]
    for r in range(rows):
        band = a[r * h // rows:(r + 1) * h // rows]; seen = band[..., 3] > 40; runs = [q for q in runs_of(seen.any(0)) if q[1] - q[0] > a.shape[1] * 0.01]
        if len(runs) != count: runs = [(k * a.shape[1] // count, (k + 1) * a.shape[1] // count) for k in range(count)]
        for x0, x1 in runs:
            f = band[:, x0:x1]; s = f[..., 3] > 40
            if not s.any(): raise SystemExit(f"frame {len(out) + 1} is empty: is it really {count} beside each other and {rows} rows?")
            ys, xs = np.where(s.any(1))[0], np.where(s.any(0))[0]; out.append((f[ys[0]:ys[-1] + 1, xs[0]:xs[-1] + 1], ys[-1]))
    return out

def taken(a, count, rows, old, tall):
    fs = frames_of(a, count, rows)
    if not tall: tall = max(b[0].shape[0] for b in old["bits"]) / old["px"][1] * old["high"]
    scale = tall * FINE / max(f.shape[0] for f, _ in fs); small, per = [], count
    for i, (f, foot) in enumerate(fs):
        row = fs[i // per * per:(i // per + 1) * per]; up = (max(q for _, q in row) - foot) * scale  # one who leaps is off the ground
        pre = f.astype(float); pre[..., :3] *= pre[..., 3:] / 255; size = (max(1, round(f.shape[1] * scale)), max(1, round(f.shape[0] * scale)))
        s = np.asarray(Image.fromarray(pre.clip(0, 255).astype(np.uint8), "RGBA").resize(size, Image.LANCZOS)).astype(float); al = s[..., 3:]; s[..., :3] = np.where(al > 0, s[..., :3] * 255 / np.maximum(al, 1), 0)
        s = s.clip(0, 255).astype(np.uint8); w = s[..., 3].astype(float).sum(0); small.append((s, int((w * np.arange(len(w))).sum() / max(w.sum(), 1)), int(up)))
    half = max(max(m, s.shape[1] - m) for s, m, _ in small) + 2; high = max(s.shape[0] + u for s, _, u in small) + 4; bits = []
    for s, m, u in small: bits.append((s, np.zeros(s.shape[:2] + (3,), np.uint8) + np.array([128, 128, 0], np.uint8), half - m, high - 2 - u - s.shape[0]))
    return dict(count=count, rows=rows, px=(half * 2, high), wide=half * 2 / FINE, high=high / FINE, over=(high / 2 - 2) / FINE, bits=bits)

def write_all(told):
    order = sorted(((k, i) for k in told for i in range(len(told[k]["bits"]))), key=lambda q: (-told[q[0]]["bits"][q[1]][0].shape[0], -told[q[0]]["bits"][q[1]][0].shape[1])); shelves, high, at = [], 0, {}
    for k, i in order:
        b = told[k]["bits"][i][0]; h, w = b.shape[0] + 2 * G, b.shape[1] + 2 * G; s = next((s for s in shelves if s[1] >= h and s[2] + w <= WIDE), None)
        if not s: s = [high, h, 0]; shelves.append(s); high += h
        at[k, i] = (s[2] + G, s[0] + G); s[2] += w
    if high > 8192: raise SystemExit("the sheet is full: make something smaller with --tall or fewer frames")
    col = np.zeros((high, WIDE, 4), np.uint8); lean = np.zeros((high, WIDE, 3), np.uint8) + np.array([128, 128, 0], np.uint8)
    for (k, i), (x, y) in at.items():
        a, l, _, _ = told[k]["bits"][i]; a = a.copy(); seen = a[..., 3] > 8
        for _ in range(3):
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                s = np.roll(np.roll(seen, dx, 1), dy, 0) & ~seen; q = np.roll(np.roll(a[..., :3], dx, 1), dy, 0); a[..., :3][s] = q[s]; seen |= s
        a[..., :3][~seen] = 0; col[y:y + a.shape[0], x:x + a.shape[1]] = a; lean[y:y + a.shape[0], x:x + a.shape[1]] = l
    Image.fromarray(col[..., :3]).save(ART + "/all.jpg", quality=94, subsampling=0); Image.fromarray(col[..., 3]).save(ART + "/all_seen.png", optimize=True); Image.fromarray(lean).save(ART + "/all_lean.jpg", quality=92, subsampling=0)
    with open(ART + "/all.cuts", "w") as f:
        for k in sorted(told):
            t = told[k]; f.write(f"{k} {t['count']} {t['rows']} {t['px'][0]} {t['px'][1]} {t['wide']:.4f} {t['high']:.4f} {t['over']:.4f}" + "".join(f" {at[k, i][0]} {at[k, i][1]} {b[0].shape[1]} {b[0].shape[0]} {b[2]} {b[3]}" for i, b in enumerate(t["bits"])) + "\n")
    print("the sheet is", WIDE, "x", high)

if __name__ == "__main__":
    p = argparse.ArgumentParser(); p.add_argument("picture"); p.add_argument("name"); p.add_argument("frames", nargs="?", default="1"); p.add_argument("--tall", type=float, default=0); o = p.parse_args(); told = read_all()
    if o.name not in told: raise SystemExit(f"there is no `{o.name}`. There are: {' '.join(sorted(told))}")
    n = (o.frames + "x1").split("x"); told[o.name] = taken(without_ground(Image.open(o.picture)), int(n[0]), int(n[1]), told[o.name], o.tall); write_all(told)
