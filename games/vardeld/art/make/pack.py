# Puts every picture that the others have made on one sheet, each without the empty air round it, and writes what lies where:
# art/all.jpg, art/all_seen.png with how much is seen through, art/all_lean.jpg and art/all.cuts. A line in all.cuts is the name, how many beside each other, how many rows,
# the size of a whole picture in metres, how far over the feet its middle is, and then for each picture x y wide high left top.
import glob, json
from stage import *
FX = {"soft": 1, "spark": 1, "ring": 1, "disc": 1, "flame": 12, "smoke": 4, "bow": 6, "hit": 1, "bolt": 1}
WIDE = 2048
told = {}
for p in glob.glob(TMP + "/told_*.json"):
    who = os.path.basename(p)[5:-5]
    for k, v in json.load(open(p)).items(): told[k if who == "things" else f"{who}_{k}"] = v
for k, n in FX.items(): told[k] = {"count": n, "rows": 1, "wide": 1, "high": 1, "over": 0}
bits = []
for name in sorted(told):
    t = told[name]; c = np.asarray(Image.open(f"{TMP}/{name}.png").convert("RGBA")); fx = name in FX
    l = np.zeros(c.shape[:2] + (3,), np.uint8) + np.array([128, 128, 255], np.uint8) if fx else np.asarray(Image.open(f"{TMP}/{name}_lean.png").convert("RGB"))
    if name.startswith(("grass", "heather")): l = np.where(np.array([1, 1, 0], bool), 128 + (l.astype(int) - 128) // 4, l).astype(np.uint8)  # lit from all sides, as grass is
    h, w = c.shape[0] // t["rows"], c.shape[1] // t["count"]; t["px"] = (w, h); t["at"] = []
    for r in range(t["rows"]):
        for i in range(t["count"]):
            a, b = c[r * h:(r + 1) * h, i * w:(i + 1) * w], l[r * h:(r + 1) * h, i * w:(i + 1) * w]
            m = a[..., 3] > 3; ys, xs = np.where(m.any(1))[0], np.where(m.any(0))[0]
            y0, y1, x0, x1 = ys[0], ys[-1] + 1, xs[0], xs[-1] + 1
            bits.append((name, len(t["at"]), a[y0:y1, x0:x1], b[y0:y1, x0:x1])); t["at"].append([0, 0, x1 - x0, y1 - y0, x0, y0])
bits.sort(key=lambda b: (-b[2].shape[0], -b[2].shape[1]))
# Rows of the tallest first, and lower ones fill up what is left of a row.
G = 2; shelves = []; high = 0
for name, i, a, b in bits:
    h, w = a.shape[0] + G * 2, a.shape[1] + G * 2
    s = next((s for s in shelves if s[1] >= h and s[2] + w <= WIDE), None)
    if not s: s = [high, h, 0]; shelves.append(s); high += h
    told[name]["at"][i][:2] = [s[2] + G, s[0] + G]; s[2] += w
col = np.zeros((high, WIDE, 4), np.uint8); lean = np.zeros((high, WIDE, 3), np.uint8) + np.array([128, 128, 0], np.uint8)
for name, i, a, b in bits:
    x, y = told[name]["at"][i][:2]; h, w = a.shape[:2]
    # What is seen through takes the colour of what is beside it, so that no dark rim comes of smoothing.
    a = a.copy(); seen = a[..., 3] > 8
    for _ in range(3):
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            s = np.roll(np.roll(seen, dx, 1), dy, 0) & ~seen; q = np.roll(np.roll(a[..., :3], dx, 1), dy, 0); a[..., :3][s] = q[s]; seen |= s
    a[..., :3][~seen] = 0
    col[y:y + h, x:x + w] = a; lean[y:y + h, x:x + w] = b
Image.fromarray(col[..., :3]).save(OUT + "/all.jpg", quality=92, subsampling=0); Image.fromarray(col[..., 3]).save(OUT + "/all_seen.png", optimize=True); Image.fromarray(lean).save(OUT + "/all_lean.jpg", quality=90, subsampling=0)
with open(OUT + "/all.cuts", "w") as f:
    for k in sorted(told):
        t = told[k]; f.write(f"{k} {t['count']} {t['rows']} {t['px'][0]} {t['px'][1]} {t['wide']:.4f} {t['high']:.4f} {t['over']:.4f}" + "".join(" " + " ".join(map(str, q)) for q in t["at"]) + "\n")
print(col.shape, sum(os.path.getsize(p) for p in glob.glob(OUT + "/*.*")) / 1e6, "MB")
