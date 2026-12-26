"""Heads with faces, hands, and hair, with their pictures out of MakeHuman's.

python heads.py tiles"""

import sys
from PIL import Image
from sheet import simpler, only, lap, smooth, normals, ss
from body import *
from scipy.spatial import cKDTree

SKINS, SCALE = "/skins/textures/", 0.5
# Where in a picture of skin things are: left, low, right, high.
FACE = (0.635, 0.16, 0.985, 0.82)
CHEST = (0.0, 0.62, 0.76, 1.0)
HANDS = (0.36, 0.0, 0.77, 0.205)


def picture(path, colour=False):
    im = Image.open(path)
    return np.asarray(im.convert("RGBA"), np.float32) / 255


def crop(im, box, scale):
    h, w = im.shape[:2]
    a = im[int((1 - box[3]) * h) : int((1 - box[1]) * h), int(box[0] * w) : int(box[2] * w)]
    p = Image.fromarray((a * 255).astype(np.uint8))
    return np.asarray(p.resize((round(p.width * scale), round(p.height * scale)), Image.LANCZOS), np.float32)[::-1] / 255


def evened(im, over):
    """skin as how far it is from its own middle, so that anybody's colour can be laid on it"""
    x = im[..., :3] ** 2.2
    m = x[over].mean((0, 1))
    # Half of it only as light and dark, or black hair on dark skin turns blue.
    x = 0.5 * x / m + 0.5 * (x.mean(2, keepdims=True) / m.mean())
    return np.concatenate([np.clip(0.62 * x, 0, 1) ** (1 / 2.2), im[..., 3:]], 2), m


def welded(v, w, more, f, ft, uv):
    """one corner for each place on the body and in the picture"""
    pair = np.stack([f.ravel(), ft.ravel()], 1)
    k, ix = np.unique(pair, axis=0, return_inverse=True)
    return v[k[:, 0]], w[k[:, 0]], more[k[:, 0]], uv[k[:, 1]], ix.reshape(f.shape), k[:, 0]


def save(out, name, v, t, w, more, uv, pic, N, slot):
    np.savez_compressed(f"{out}/{name}.npz", v=v, t=t, w=w, more=more, uv=uv[t], colour=(pic * 255).astype(np.uint8), Nv=N, slot=slot)
    print(name, len(t), pic.shape, flush=True)


def skin_part(b, v, faces, facest, box, count, uv0=VT, more=None):
    f, ft = triangles_pair(faces, facest)
    N = normals(v, f)
    cv, cw, cm, uv, t, src = welded(v, WEIGHTS, more, f, ft, uv0)
    t, _ = simpler(t, cv, N[src], count)
    cv, t, cw, cm, uv, n = only(cv, t, cw, cm, uv, N[src])
    uv = (uv - box[:2]) / (np.array(box[2:]) - box[:2])
    return cv, t, cw, cm, uv, n


def triangles_pair(q, qt):
    q, qt = np.asarray(q), np.asarray(qt)
    a = np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]])
    b = np.concatenate([qt[:, [0, 1, 2]], qt[:, [0, 2, 3]]])
    ok = (a[:, 0] != a[:, 1]) & (a[:, 1] != a[:, 2]) & (a[:, 0] != a[:, 2])
    return a[ok], b[ok]


def with_head(b, s):
    """the body with one of the heads"""
    h = head_of(b.sex, s)
    h = h - joints(h)["head"] + b.at["head"]
    # The neck goes over into the body's own.
    f = ss(b.at["neck"][1] - 0.02, b.at["neck"][1] + 0.05, b.v[:, 1])[:, None]
    return b.v * (1 - f) + h * f


def main():
    out = sys.argv[1]
    F, FT = GROUP["body"], GROUPT["body"]
    cuv = VT[FT].mean(1)
    inside = lambda box: ((cuv > box[:2]) & (cuv < box[2:])).all(1)
    is_hand = inside(HANDS)
    big = person("male", old=0.3, muscle=0.3, weight=0.9) - person("male", old=0.3, muscle=0.3, weight=0.05)
    tones = {}
    for sex in ("male", "female"):
        b = Body(sex)
        much = person(sex, (1, 0, 0), 0.3, 0.3, 0.9) - person(sex, (1, 0, 0), 0.3, 0.3, 0.05)
        much = np.einsum("vb,bij,vj->vi", WEIGHTS, b.M[:, :3, :3], much)
        head = b.at["head"]
        held = WEIGHTS[:, [I[x + s] for x in ("uarm", "elbow", "farm", "twist", "hand", "grip", "curl") for s in ("_l", "_r")]].sum(1)
        # Beside the face in the picture lie a part of an arm and of a foot.
        is_face = inside((0.63, 0.15, 1.0, 0.83)) & (held[F].mean(1) < 0.05) & (b.v[F].mean(1)[:, 1] > b.at["neck"][1] - 0.05)
        skin = picture(PACK + SKINS + PEOPLE[sex][1]["skin"])
        whole, _ = evened(skin, (slice(400, 700), slice(700, 1300)))
        # Hands, forearms, and the chest that a wide neck shows: one skin for each sex.
        farm = WEIGHTS[:, [I[x + s] for x in ("farm", "twist", "hand", "grip", "curl") for s in ("_l", "_r")]].sum(1)
        cv, t, cw, cm, uv, n = skin_part(b, b.v, F[is_hand], FT[is_hand], HANDS, 1100, more=much)
        # Fingers are of a length and bend: more triangles for them would show little.
        save(out, f"{sex}_hands", cv, t, cw, cm, uv, crop(whole, HANDS, 0.75), n, np.zeros(len(t), int))
        rest = (~is_face & ~is_hand) & inside(CHEST)
        c = b.v[F].mean(1)
        near = np.hypot(c[:, 0], (c[:, 2] - head[2] + 0.05)) < 0.21
        chest = rest & (farm[F].mean(1) < 0.2) & (c[:, 1] > b.at["neck"][1] - 0.20) & near & (WEIGHTS[F][:, :, [I["uarm_l"], I["uarm_r"]]].sum((1, 2)) < 2.0)
        fore = rest & (farm[F].mean(1) > 0.05)
        tile = crop(whole, CHEST, 0.28)
        cv, t, cw, cm, uv, n = skin_part(b, b.v, F[chest], FT[chest], CHEST, 500, more=much)
        save(out, f"{sex}_chest", cv, t, cw, cm, uv, tile, n, np.zeros(len(t), int))
        cv, t, cw, cm, uv, n = skin_part(b, b.v, F[fore], FT[fore], CHEST, 320, more=much)
        save(out, f"{sex}_forearms", cv, t, cw, cm, uv, tile, n, np.zeros(len(t), int))
        # --- Heads ---
        for i, s in enumerate(PEOPLE[sex]):
            v = with_head(b, s)
            pic = picture(PACK + SKINS + s["skin"])
            y, x = slice(int((1 - 0.60) * 2048), int((1 - 0.36) * 2048)), slice(int(0.86 * 2048), int(0.95 * 2048))
            even, tone = evened(pic, (y, x))
            tones[f"{sex}_{i}"] = tone.tolist()
            parts = []
            cv, t, cw, cm, uv, n = skin_part(b, v, F[is_face], FT[is_face], FACE, 2300, more=much)
            tile = crop(even, FACE, SCALE)
            H, W = tile.shape[:2]
            # Under it a strip for eyes, brows and lashes.
            strip = np.zeros((130, W, 4), np.float32)
            eye = picture((PACK if s["eyes"] != "brown" else DATA) + f"/eyes/materials/{s['eyes']}_eye.png")
            brow = picture(f"{PACK}/eyebrows/{s['brow']}/{s['brow']}.png")
            lash = picture(f"{PACK}/eyelashes/eyelashes02/eyelashes02.png")
            brow[..., :3] = 0.55
            eye[..., 3] = 1
            size = (128, 112, 112)
            full = np.concatenate([strip, tile], 0)
            uv = (uv * [W, H] + [0, 130]) / [W, H + 130]
            parts.append((cv, t, cw, cm, uv, n, 0))
            left = 1
            for (im, name, count, slot), n_px in zip(((eye, "eyes/low-poly/low-poly", 140, 2), (brow, f"eyebrows/{s['brow']}/{s['brow']}", 130, 1), (lash, "eyelashes/eyelashes02/eyelashes02", 170, 1)), size):
                full[1 : 1 + n_px, left : left + n_px] = crop(im, (0, 0, 1, 1), n_px / im.shape[0])
                thing = worn(name)
                p = laid(thing, v)
                a, at = triangles_pair(thing[0], thing[1])
                pair, ix = np.unique(np.stack([a.ravel(), at.ravel()], 1), axis=0, return_inverse=True)
                tt = ix.reshape(-1, 3)
                pp, pu = p[pair[:, 0]], thing[2][pair[:, 1]]
                nn = normals(p, a)[pair[:, 0]]
                tt, _ = simpler(tt, pp, nn, count)
                pp, tt, pu, nn = only(pp, tt, pu, nn)
                pw = np.zeros((len(pp), len(BONES)))
                pw[:, I["head"]] = 1
                parts.append((pp, tt, pw, np.zeros_like(pp), (pu * n_px + [left, 1]) / [W, H + 130], nn, slot))
                left += n_px + 2
            at, V, T, Wt, M, U, NN, S = 0, [], [], [], [], [], [], []
            for cv, t, cw, cm, uv, n, slot in parts:
                V.append(cv); T.append(t + at); Wt.append(cw); M.append(cm); U.append(uv); NN.append(n)  # fmt: skip
                S.append(np.full(len(t), slot))
                at += len(cv)
            save(out, f"{sex}_head{i}", *map(np.concatenate, (V, T, Wt, M, U)), full, np.concatenate(NN), np.concatenate(S))
        # --- Hair, on the head that all of a sex have under their faces ---
        for name, count, scale in HAIR[sex]:
            thing = worn(f"hair/{name}/{name}")
            base = head_of(sex, dict(PEOPLE[sex][1], much=0.0, weight=0.0))
            base = base - joints(base)["head"] + head
            p = laid(thing, base)
            a, at = triangles_pair(thing[0], thing[1])
            pair, ix = np.unique(np.stack([a.ravel(), at.ravel()], 1), axis=0, return_inverse=True)
            tt = ix.reshape(-1, 3)
            pp, pu = p[pair[:, 0]], thing[2][pair[:, 1]]
            # Lit as the head under it, more than as each lock.
            mid = head + [0, 0.07, -0.02]
            nn = nrm(normals(p, a)[pair[:, 0]] * 0.5 + nrm(pp - mid) * 0.8)
            tt, _ = simpler(tt, pp, nn, count, error=0.6, about=0.1)
            pp, tt, pu, nn = only(pp, tt, pu, nn)
            stem = {"afro01": "afro"}.get(name, name)
            im = picture(f"{PACK}/hair/{name}/{stem}_diffuse.png")
            low, high = np.clip(pu.min(0) - 0.004, 0, 1), np.clip(pu.max(0) + 0.004, 0, 1)
            tile = crop(im, (*low, *high), scale)
            there = tile[..., 3] > 0.5
            g = tile[..., :3].mean(2) ** 2.2
            g = np.clip(0.5 * (g / max(g[there].mean(), 1e-4)) ** 0.75, 0, 1) ** (1 / 2.2)
            tile = np.concatenate([np.repeat(g[..., None], 3, 2), tile[..., 3:]], 2)
            w = np.zeros((len(pp), len(BONES)))
            w[:, I["head"]] = 1
            # Long hair lies on the shoulders.
            f = ss(b.at["neck"][1] + 0.02, b.at["neck"][1] - 0.09, pp[:, 1])
            w[:, I["head"]] -= f
            w[:, I["chest"]] = f
            save(out, f"{sex}_{name}", pp, tt, w, np.zeros_like(pp), (pu - low) / (high - low), tile, nn, np.zeros(len(tt), int))
    import json

    json.dump(tones, open(f"{out}/tones.json", "w"))


HAIR = {
    "male": [("short01", 1300, 0.22), ("short02", 1300, 0.24), ("short03", 1000, 0.22), ("short04", 1000, 0.22), ("afro01", 1100, 0.22)],
    "female": [("long01", 1600, 0.3), ("ponytail01", 1700, 0.24), ("braid01", 1700, 0.24), ("bob02", 1200, 0.24), ("afro01", 1100, 0.22)],
}  # fmt: skip

if __name__ == "__main__":
    main()
