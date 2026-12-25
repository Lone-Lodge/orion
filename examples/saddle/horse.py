"""Makes horse.glb: a painted wooden horse with bones, as the build `horse(1.6)` stands in `motion`.

    python3 horse.py          # needs numpy and Pillow

It is carved out of round cones that melt together. Each corner follows the bones it lies
nearest, and the paint is laid on from the side, as on a real one from Dalarna.
"""
import io, json, struct
import numpy as np
from PIL import Image, ImageDraw

# Where each bone begins and how it is turned (x y z w) when the horse stands: what
# `joints_of` and `pose_of` say. Those that end in _l are there on the right side too.
BONES = {
    "hips": ((0, 1.470, 0), (0, 0, 0, 1)), "chest": ((0, 1.486, 0.512), (0, 0, 0, 1)), "neck": ((0, 1.473, 1.184), (0, 0, 0, 1)), "head": ((0, 2.055, 1.676), (0, 0, 0, 1)),
    "tail_0": ((0, 1.43, -0.56), (0, 0, 0, 1)), "tail_1": ((0, 1.22, -0.80), (0, 0, 0, 1)), "tail_2": ((0, 0.90, -0.92), (0, 0, 0, 1)),
    "hind_0_l": ((0.136, 1.310, -0.032), (-0.2927, 0, 0, 0.9562)), "hind_1_l": ((0.136, 0.873, 0.263), (0.2832, 0, 0, 0.9591)), "hind_2_l": ((0.136, 0.416, -0.032), (0, 0, 0, 1)),
    "fore_0_l": ((0.136, 1.073, 1.184), (0.2042, 0, 0, 0.9789)), "fore_1_l": ((0.136, 0.794, 1.060), (-0.1643, 0, 0, 0.9864)), "fore_2_l": ((0.136, 0.416, 1.184), (0, 0, 0, 1))}

# What it is carved of: the bone, from, to, how thick at each, and how wide against that.
CONES = [
    ("hips", (0, 1.27, -0.30), (0, 1.22, 0.10), 0.295, 0.28, 1.0), ("hips", (0, 1.40, -0.38), (0, 1.36, -0.1), 0.18, 0.2, 1.1),
    ("chest", (0, 1.19, 0.25), (0, 1.17, 0.85), 0.29, 0.31, 0.98), ("chest", (0, 1.13, 1.02), (0, 1.10, 1.20), 0.27, 0.2, 0.95), ("chest", (0, 1.40, 0.75), (0, 1.46, 1.02), 0.12, 0.13, 0.9),
    ("neck", (0, 1.30, 1.14), (0, 1.72, 1.43), 0.245, 0.17, 0.68), ("neck", (0, 1.72, 1.43), (0, 1.99, 1.61), 0.17, 0.135, 0.7),
    ("neck", (0, 1.60, 1.10), (0, 2.03, 1.46), 0.055, 0.07, 0.55),
    ("head", (0, 2.02, 1.66), (0, 1.90, 1.77), 0.125, 0.125, 0.72), ("head", (0, 1.90, 1.79), (0, 1.63, 2.01), 0.1, 0.072, 0.74),
    ("head", (0.062, 2.10, 1.60), (0.082, 2.30, 1.625), 0.042, 0.010, 1), ("head", (0, 2.12, 1.63), (0, 1.99, 1.80), 0.045, 0.02, 0.7),
    ("tail_0", (0, 1.44, -0.52), (0, 1.24, -0.80), 0.05, 0.075, 0.9), ("tail_1", (0, 1.22, -0.81), (0, 0.92, -0.92), 0.08, 0.095, 0.8), ("tail_2", (0, 0.90, -0.92), (0, 0.50, -0.90), 0.095, 0.018, 0.8),
    ("hind_0_l", (0.125, 1.22, -0.12), (0.140, 0.90, 0.20), 0.215, 0.125, 0.75), ("hind_1_l", (0.138, 0.87, 0.20), (0.136, 0.43, -0.04), 0.118, 0.054, 0.85),
    ("hind_2_l", (0.136, 0.42, -0.045), (0.136, 0.13, -0.035), 0.056, 0.044, 0.9), ("hind_2_l", (0.136, 0.12, -0.03), (0.136, 0.02, 0.005), 0.052, 0.078, 0.95),
    ("fore_0_l", (0.125, 1.14, 1.10), (0.138, 0.82, 1.07), 0.165, 0.1, 0.72), ("fore_1_l", (0.138, 0.80, 1.07), (0.136, 0.43, 1.18), 0.09, 0.054, 0.9),
    ("fore_2_l", (0.136, 0.42, 1.185), (0.136, 0.13, 1.175), 0.055, 0.042, 0.9), ("fore_2_l", (0.136, 0.12, 1.18), (0.136, 0.02, 1.215), 0.05, 0.076, 0.95)]

STEP = 0.02
LOW, HIGH = np.array([-0.46, -0.06, -1.16]), np.array([0.46, 2.42, 2.16])
RED, DARK, WHITE, YELLOW, BLUE, GREEN = (196, 44, 20), (34, 26, 24), (246, 238, 218), (240, 178, 40), (24, 74, 128), (30, 104, 72)


def both(name, a, b):
    if a[0] > 0:
        flip = lambda v: (-v[0], v[1], v[2])
        return [(name, a, b), (name[:-2] + "_r" if name.endswith("_l") else name, flip(a), flip(b))]
    return [(name, a, b)]


def far(p, a, b, ra, rb, wide):
    """How far points are from a cone with round ends."""
    s = np.array([1 / wide, 1, 1])
    p, a, b = p * s, np.array(a) * s, np.array(b) * s
    t = np.clip(((p - a) @ (b - a)) / ((b - a) @ (b - a)), 0, 1)
    return (np.linalg.norm(p - a - t[..., None] * (b - a), axis=-1) - ra - (rb - ra) * t) * min(1, wide * 1.15)


ALL = [(n, a, b, *more) for name, one, two, *more in CONES for n, a, b in both(name, one, two)]


def carved(p):
    out = None
    for _, *cone in ALL:
        d = far(p, *cone)
        if out is None:
            out = d
        else:
            k = 0.055 if min(cone[2], cone[3]) > 0.04 else 0.02
            h = np.clip(0.5 + 0.5 * (out - d) / k, 0, 1)
            out = out * (1 - h) + d * h - k * h * (1 - h)
    # It stands on flat hooves.
    return np.maximum(out, -p[..., 1])


def surface():
    """A net over where `carved` is 0: a corner in each cell it goes through."""
    size = np.ceil((HIGH - LOW) / STEP).astype(int)
    grid = np.stack(np.meshgrid(*[LOW[i] + STEP * np.arange(size[i]) for i in range(3)], indexing="ij"), -1)
    d = carved(grid.reshape(-1, 3)).reshape(size)
    inside = d < 0
    cells = size - 1
    corner = lambda a, i, j, k: a[i:i + cells[0], j:j + cells[1], k:k + cells[2]]
    many = sum(corner(inside, i, j, k).astype(int) for i in (0, 1) for j in (0, 1) for k in (0, 1))
    here = (many > 0) & (many < 8)
    number = -np.ones(cells, int)
    number[here] = np.arange(here.sum())
    at = LOW + STEP * (np.argwhere(here) + 0.5)
    for _ in range(6):
        g = slope(at)
        at = at - g * carved(at)[:, None]
    faces = []
    for axis in range(3):
        u, v = (axis + 1) % 3, (axis + 2) % 3
        step = np.eye(3, dtype=int)
        lo = np.moveaxis(inside, axis, 0)
        cross = np.argwhere(np.moveaxis(lo[:-1] != lo[1:], 0, axis))
        cross = cross[(cross[:, u] > 0) & (cross[:, v] > 0) & (cross[:, u] < cells[u]) & (cross[:, v] < cells[v])]
        q = [number[tuple((cross - a * step[u] - b * step[v]).T)] for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))]
        out = inside[tuple(cross.T)]
        q = [np.where(out, q[0], q[0]), np.where(out, q[1], q[3]), q[2], np.where(out, q[3], q[1])]
        faces += [np.stack([q[0], q[1], q[2]], 1), np.stack([q[0], q[2], q[3]], 1)]
    return at, slope(at), np.concatenate(faces)


def slope(p):
    e = 0.004
    g = np.stack([carved(p + e * np.eye(3)[i]) - carved(p - e * np.eye(3)[i]) for i in range(3)], -1)
    return g / np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-9)


# --- The paint: 2 mm a dot, from the side ---

WIDE, TALL, LEFT, TOP = 3.32, 2.44, -1.16, 2.42
DOTS = 500 * 2


def dot(z, y):
    return ((z - LEFT) * DOTS, (TOP - y) * DOTS)


def stroke(d, a, bend, b, thick, colour, full=0.35):
    """One pull of the brush from a to b by way of `bend`: thickest at `full` of the way."""
    a, bend, b = map(np.array, (a, bend, b))
    t = np.linspace(0, 1, 30)[:, None]
    mid = (1 - t) ** 2 * a + 2 * t * (1 - t) * bend + t * t * b
    way = np.gradient(mid, axis=0)
    out = np.stack([-way[:, 1], way[:, 0]], 1) / np.maximum(np.linalg.norm(way, axis=1, keepdims=True), 1e-9)
    x = t[:, 0]
    w = (np.where(x < full, np.sqrt(np.clip(1 - (1 - x / full) ** 2, 0, 1)), 1 - np.clip((x - full) / (1 - full), 0, 1) ** 1.6) * thick / 2)[:, None]
    d.polygon([dot(*p) for p in np.concatenate([mid + out * w, (mid - out * w)[::-1]])], fill=colour)


def band(d, points, thick, colour):
    d.line([dot(*p) for p in points], fill=colour, width=int(thick * DOTS), joint="curve")


def flower(d, z, y, r, petals, colour, middle):
    for i in range(petals):
        a = i / petals * 2 * np.pi
        out = np.array([np.cos(a), np.sin(a)])
        side = np.array([-out[1], out[0]])
        at = np.array([z, y])
        stroke(d, at + out * r * 1.05, at + out * r * 0.6 + side * r * 0.1, at + out * r * 0.2, r * 0.62, colour, 0.3)
        stroke(d, at + out * r * 0.95 + side * r * 0.08, at + out * r * 0.7, at + out * r * 0.45, r * 0.16, WHITE, 0.3)
    x, w = dot(z, y), r * 0.27 * DOTS
    d.ellipse([x[0] - w, x[1] - w, x[0] + w, x[1] + w], fill=middle)


def painted():
    im = Image.new("RGB", (int(WIDE * DOTS), int(TALL * DOTS)), RED)
    d = ImageDraw.Draw(im)
    # Hooves, and white socks.
    d.rectangle([*dot(-1.16, 0.20), *dot(2.16, 0.115)], fill=WHITE)
    d.rectangle([*dot(-1.16, 0.115), *dot(2.16, -0.05)], fill=DARK)
    # The mane, in waves down the neck, and the tail.
    for i in range(13):
        t = i / 12
        z, y = 1.13 + 0.40 * t, 1.60 + 0.52 * t
        stroke(d, (z - 0.08, y + 0.08), (z + 0.02, y + 0.02), (z + 0.07 - 0.03 * t, y - 0.17 + 0.05 * t), 0.058, (WHITE, BLUE, YELLOW)[i % 3], 0.3)
    stroke(d, (1.52, 2.16), (1.70, 2.17), (1.80, 1.98), 0.05, WHITE)
    for i in range(5):
        x = i * 0.034 - 0.07
        stroke(d, (-0.60 + x * 0.6, 1.40 - i * 0.01), (-0.93 + x, 1.22), (-0.92 + x * 0.7, 0.50 + abs(i - 2) * 0.06), 0.036, (WHITE, BLUE, YELLOW, BLUE, WHITE)[i], 0.6)
    # The saddle with its girth, a breast band and the band behind.
    band(d, [(0.62, 1.5), (0.60, 1.2), (0.63, 0.82)], 0.075, WHITE)
    band(d, [(0.62, 1.5), (0.60, 1.2), (0.63, 0.82)], 0.045, BLUE)
    band(d, [(0.75, 1.30), (1.0, 1.24), (1.25, 1.18), (1.45, 1.17)], 0.06, WHITE)
    band(d, [(0.75, 1.30), (1.0, 1.24), (1.25, 1.18), (1.45, 1.17)], 0.032, GREEN)
    band(d, [(0.36, 1.42), (0.05, 1.42), (-0.25, 1.36), (-0.65, 1.14)], 0.05, WHITE)
    band(d, [(0.36, 1.42), (0.05, 1.42), (-0.25, 1.36), (-0.65, 1.14)], 0.026, GREEN)
    for grown, colour in ((0.055, WHITE), (0.028, YELLOW), (0, BLUE)):
        g = grown
        d.polygon([dot(*p) for p in [(0.27 - g, 1.62), (0.27 - g, 1.36 - g), (0.33 - g, 1.17 - g * 0.7), (0.45 - g * 0.5, 1.07 - g), (0.60, 1.03 - g), (0.75 + g * 0.5, 1.07 - g), (0.87 + g, 1.17 - g * 0.7), (0.92 + g, 1.36 - g), (0.92 + g, 1.62)]], fill=colour)
    for side in (-1, 1):
        for k in range(3):
            stroke(d, (0.6 + side * 0.05 * (k + 1), 1.12 + 0.05 * k), (0.6 + side * (0.13 + 0.06 * k), 1.13 + 0.07 * k), (0.6 + side * (0.12 + 0.055 * k), 1.27 + 0.065 * k), 0.036, (WHITE, YELLOW, WHITE)[k], 0.4)
    flower(d, 0.6, 1.25, 0.082, 6, RED, YELLOW)
    # The gourd plant that grows over the thigh and the shoulder.
    for z, y, s, turn in ((-0.27, 1.12, 1.0, 1), (1.05, 1.05, 0.72, -1)):
        for i in range(7):
            a = np.pi * (0.5 + (i - 3) * 0.235)
            out = np.array([np.cos(a), np.sin(a)])
            b = np.array([z, y]) + out * s * (0.25 if i % 2 else 0.29)
            stroke(d, b, b * 0.5 + np.array([z, y]) * 0.5 + np.array([0.05 * np.sign(np.cos(a) + 0.01), 0.03]) * s, (z, y - 0.02 * s), 0.075 * s, (YELLOW, WHITE, GREEN, WHITE, GREEN, WHITE, YELLOW)[i], 0.3)
        for side in (-1, 1):
            stroke(d, (z, y - 0.02 * s), (z + side * 0.17 * s, y - 0.10 * s), (z + side * 0.2 * s, y + 0.05 * s), 0.05 * s, BLUE, 0.5)
            stroke(d, (z, y - 0.03 * s), (z + side * 0.08 * s, y - 0.16 * s), (z + side * 0.17 * s, y - 0.15 * s), 0.036 * s, WHITE, 0.5)
        flower(d, z, y, 0.07 * s, 6, BLUE, YELLOW)
    # The bridle.
    for points in ([(1.62, 2.06), (1.70, 1.97), (1.74, 1.80), (1.80, 1.70)], [(1.79, 1.68), (1.98, 1.80)], [(1.60, 1.98), (1.86, 2.08)]):
        band(d, points, 0.042, WHITE)
        band(d, points, 0.02, BLUE)
    x = dot(1.795, 1.945)
    for r, c in ((0.036, WHITE), (0.026, DARK)):
        d.ellipse([x[0] - r * DOTS, x[1] - r * DOTS, x[0] + r * DOTS, x[1] + r * DOTS], fill=c)
    d.ellipse([x[0], x[1] - 14, x[0] + 11, x[1] - 3], fill=WHITE)
    stroke(d, (1.95, 1.60), (2.0, 1.575), (2.06, 1.60), 0.014, DARK)
    x = dot(2.045, 1.665)
    d.ellipse([x[0] - 11, x[1] - 14, x[0] + 11, x[1] + 14], fill=DARK)
    return im.resize((int(WIDE * DOTS / 2), int(TALL * DOTS / 2)), Image.LANCZOS)


def main():
    at, facing, faces = surface()
    # The order of `steed_bones`: a whole left leg, then the right one.
    names = [n for n in BONES if not n.endswith("_l")]
    for leg in ("hind", "fore"):
        names += [f"{leg}_{i}_{side}" for side in "lr" for i in range(3)]
    # Much of the bone that is nearest, and a little of the next ones.
    near = np.full((len(at), len(names)), 9.0)
    for n, *cone in ALL:
        i = names.index(n)
        near[:, i] = np.minimum(near[:, i], far(at, *cone))
    much = np.exp(-np.maximum(near - near.min(1, keepdims=True), 0) / 0.028)
    for i, n in enumerate(names):
        if n[-2:] in ("_l", "_r"):
            much[:, i] *= np.clip(0.5 + at[:, 0] * (1 if n.endswith("_l") else -1) / 0.05, 0, 1)
    four = np.argsort(-much, 1)[:, :4]
    held = np.take_along_axis(much, four, 1)
    held /= held.sum(1, keepdims=True)
    on = np.stack([(at[:, 2] - LEFT) / WIDE, (TOP - at[:, 1]) / TALL], 1)

    picture = io.BytesIO()
    painted().save(picture, "JPEG", quality=88)
    blob, views, spans, nodes, backs = bytearray(), [], [], [], []

    def put(data):
        while len(blob) % 4:
            blob.append(0)
        views.append({"buffer": 0, "byteOffset": len(blob), "byteLength": len(data)})
        blob.extend(data)
        return len(views) - 1

    def span(a, code, kind, **more):
        spans.append({"bufferView": put(a.tobytes()), "componentType": code, "count": len(a), "type": kind, **more})
        return len(spans) - 1

    for n in names:
        place, turned = BONES[n[:-2] + "_l" if n.endswith("_r") else n]
        place = np.array(place) * ([-1, 1, 1] if n.endswith("_r") else [1, 1, 1])
        x, y, z, w = np.array(turned) / np.linalg.norm(turned)
        m = np.eye(4)
        m[:3, :3] = [[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]
        m[:3, 3] = place
        backs.append(np.linalg.inv(m).T)
        nodes.append({"name": n, "translation": [round(float(v), 4) for v in place], "rotation": [round(float(v), 5) for v in (x, y, z, w)]})
    nodes.append({"name": "horse", "mesh": 0, "skin": 0})
    shape = {"POSITION": span(at.astype("f"), 5126, "VEC3", min=at.min(0).tolist(), max=at.max(0).tolist()), "NORMAL": span(facing.astype("f"), 5126, "VEC3"),
             "TEXCOORD_0": span(on.astype("f"), 5126, "VEC2"), "JOINTS_0": span(four.astype("B"), 5121, "VEC4"), "WEIGHTS_0": span(held.astype("f"), 5126, "VEC4")}
    said = {"asset": {"version": "2.0"}, "scene": 0, "scenes": [{"nodes": list(range(len(nodes)))}], "nodes": nodes,
            "meshes": [{"primitives": [{"attributes": shape, "indices": span(faces.astype("<u4").reshape(-1), 5125, "SCALAR"), "material": 0}]}],
            "skins": [{"joints": list(range(len(names))), "inverseBindMatrices": span(np.array(backs).astype("f"), 5126, "MAT4")}],
            "materials": [{"name": "paint", "pbrMetallicRoughness": {"baseColorTexture": {"index": 0}, "metallicFactor": 0, "roughnessFactor": 0.38}}],
            "textures": [{"source": 0}], "images": [{"bufferView": put(picture.getvalue()), "mimeType": "image/jpeg"}]}
    while len(blob) % 4:
        blob.append(0)
    said.update(accessors=spans, bufferViews=views, buffers=[{"byteLength": len(blob)}])
    said = json.dumps(said, separators=(",", ":")).encode()
    said += b" " * (-len(said) % 4)
    with open("horse.glb", "wb") as f:
        f.write(struct.pack("<4sII", b"glTF", 2, 28 + len(said) + len(blob)) + struct.pack("<I4s", len(said), b"JSON") + said + struct.pack("<I4s", len(blob), b"BIN\0") + blob)
    print(f"horse.glb: {len(at)} corners, {len(faces)} triangles, {28 + len(said) + len(blob)} bytes")


if __name__ == "__main__":
    main()
