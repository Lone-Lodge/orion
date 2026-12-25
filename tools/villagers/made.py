"""The movements of a villager: those of Quaternius by the names used here, and some made from them."""

from moves import *

UPPER = ["shoulder", "uarm", "elbow", "farm", "twist", "hand", "grip", "curl"]


def copied(m):
    return Move(m.on, m.R.copy(), m.hips.copy(), m.end)


def stretched(m, many):
    """the same movement in another number of pictures"""
    at = np.linspace(0, len(m.R) - 1, many + 1)
    i = np.minimum(at.astype(int), len(m.R) - 2)
    f = (at - i)[:, None, None]
    q, r = quat(m.R[i]), quat(m.R[i + 1])
    r = r * np.sign((q * r).sum(-1, keepdims=True) + 1e-12)
    return Move(m.on, mat(q * (1 - f) + r * f), m.hips[i] * (1 - f[:, 0]) + m.hips[i + 1] * f[:, 0], many / RATE)


def with_arms(low, high):
    """the arms and the head of one movement on the rest of another"""
    h = stretched(high, len(low.R) - 1)
    m = copied(low)
    c = I["chest"]
    for b in ["neck", "head"] + [x + s for x in UPPER for s in ("_l", "_r")]:
        i = I[b]
        m.R[:, i] = low.R[:, c] @ np.swapaxes(h.R[:, c], 1, 2) @ h.R[:, i]
    return m


def moves_of(r, libs):
    find = lambda n: next(l for l in libs if n in l.moves)
    here = lambda n, **k: r.told(find(n), n, **k)
    still = dict(stand=0.025, narrow=0.62)
    b = r.b.at
    M = {
        "stand": here("Idle_Loop", **still), "talk": here("Idle_Talking_Loop", **still),
        "arms": here("Idle_FoldArms_Loop", **still), "no": here("Idle_No_Loop", **still), "nod": here("Yes", **still),
        "point": here("Interact", **still), "pick": here("PickUp_Table", **still), "call": here("Idle_Rail_Call"),
        "lean": here("Idle_Rail_Loop"), "drink": here("Consume", **still), "dance": here("Dance_Loop"),
        "walk": here("Walk_Loop"), "stroll": here("Walk_Formal_Loop"), "carry": here("Walk_Carry_Loop", stand=0.05),
        "run": here("Jog_Fwd_Loop"), "sit": here("Sitting_Idle_Loop"), "sit_talk": here("Sitting_Talking_Loop"),
        "harvest": here("Farm_Harvest", **still),
    }  # fmt: skip
    M["carry"].lean(["neck", "head"], [1, 0, 0], 0.32)
    M["carry"].lean(["waist", "chest"], [1, 0, 0], 0.10)
    M["sit_drink"] = with_arms(stretched(M["sit"], 80), M["drink"])
    size = b["neck"][1] / 1.498
    at = lambda *p: np.array(p) * size
    L, R = "_l", "_r"
    # --- Looking about ---
    m = copied(stretched(M["stand"], 150))
    t = np.linspace(0, 2 * np.pi, 151)
    m.lean(["chest", "neck", "head"], [0, 1, 0], 0.55 * np.sin(t) * (0.6 + 0.4 * np.cos(2 * t)))
    M["look"] = m
    # --- Clapping, standing and sitting ---
    for name, base, claps in (("clap", "stand", 6), ("sit_clap", "sit", 4)):
        m = copied(M[base])
        many = len(m.R)
        t = np.linspace(0, 2 * np.pi * claps, many)
        c = m.places()[:, I["chest"]]
        gap = 0.028 + 0.075 * (0.5 + 0.5 * np.cos(t))
        up = 0.012 * np.cos(t)
        mid = c + at(0, 0.10, 0.30)
        for s, x in ((L, 1), (R, -1)):
            m.reach("arm", s, mid + np.stack([x * (gap + 0.03), up - 0.05 + x * 0.015, 0 * t - 0.05], 1), pole=[x * 0.8, -1, -0.3])
            m.hand(s, nrm(np.array([-x * 0.25, 0.75, 0.62])), [-x * 0.35, 0.45, -0.8])
            m.grip(s, 0.10)
        M[name] = m
    # --- Cheering, one arm in the air ---
    m = copied(stretched(M["stand"], 60))
    t = np.linspace(0, 4 * np.pi, 61)
    c = m.places()[:, I["chest"]]
    m.reach("arm", R, c + at(-0.27, 0.62, 0.12) + np.stack([0.03 * np.sin(t), 0.06 * np.cos(t), 0 * t], 1), pole=[-1, 0.1, 0.2])
    m.hand(R, [0.05, 1, 0.1], [1, 0, 0.1]).grip(R, 0.75)
    m.lean(["chest", "neck", "head"], [1, 0, 0], -0.12 + 0.05 * np.cos(t))
    M["cheer"] = m
    # --- Music ---
    beat = stretched(M["stand"], 96)
    many = 97
    t = np.linspace(0, 2 * np.pi, many)
    sway = lambda m, much=1.0: m.lean(["waist", "chest"], [0, 0, 1], 0.05 * much * np.sin(2 * t)).lean(["head"], [1, 0, 0], 0.10 + 0.07 * much * np.sin(8 * t))
    m = sway(copied(beat))
    c = m.places()[:, I["chest"]]
    m.reach("arm", R, c + at(-0.13, -0.07, 0.235) + np.stack([0.012 * np.sin(8 * t), 0.05 * np.sin(8 * t), 0 * t], 1), pole=[-1, -0.5, -0.2])
    m.hand(R, [0.92, -0.30 + 0, 0.05], [0.25, 0.85, 0.35]).grip(R, 0.45)
    m.reach("arm", L, c + at(0.39, 0.14, 0.17) + np.stack([0.035 * np.sin(t) + 0.02 * np.sign(np.sin(4 * t)), 0.012 * np.sin(t), 0 * t], 1), pole=[1, -1, -0.2])
    m.hand(L, [-0.15, 0.75, 0.65], [0.85, 0.35, -0.2]).grip(L, 0.55 + 0.08 * np.sin(8 * t))
    M["lute"] = m
    m = sway(copied(beat), 0.8)
    P = m.places()
    mouth = P[:, I["head"]] + np.einsum("nij,j->ni", m.R[:, I["head"]], at(0, 0.005, 0.105))
    way = nrm(np.array([0, -0.72, 0.69]))
    for s, x, far in ((L, 1, 0.15), (R, -1, 0.27)):
        on = mouth + way * far * size
        m.reach("arm", s, on + at(x * 0.075, -0.035, -0.05), pole=[x, -0.8, 0])
        m.hand(s, nrm(np.array([-x * 0.62, 0.42, 0.55])), [-x * 0.1, 0.75, -0.65]).grip(s, 0.42 + 0.08 * np.sin(8 * t + x))
    M["flute"] = m
    m = sway(copied(beat), 1.2)
    P = m.places()
    drum = P[:, 0] + at(0.05, 0.17, 0.30)
    for s, x, go in ((L, 1, 8 * t), (R, -1, 8 * t + np.pi)):
        up = 0.085 * np.maximum(np.sin(go), 0) ** 0.7
        m.reach("arm", s, drum + at(x * 0.17, 0.06, -0.10) + np.stack([0 * t, up, 0 * t], 1), pole=[x * 1.2, -0.8, -0.5])
        m.hand(s, np.stack([0 * t - x * 0.45, -0.25 + 5 * up, 0 * t + 0.85], 1), [-x * 0.6, 0.7, -0.1]).grip(s, 0.85)
    M["drum"] = m
    # --- Offering what lies before one ---
    m = copied(stretched(M["talk"], 90))
    t = np.linspace(0, 2 * np.pi, 91)
    c = m.places()[:, I["chest"]]
    much = (0.5 - 0.5 * np.cos(t)) ** 0.8
    rest = m.places()[:, I["hand_r"]]
    to = c + at(-0.30, -0.16, 0.42) + np.stack([0.16 * np.sin(2 * t), 0 * t, 0 * t], 1)
    m.reach("arm", R, rest * (1 - much[:, None]) + to * much[:, None], pole=[-1, -0.8, -0.2])
    m.hand(R, [-0.35, -0.10, 0.9], [-0.9, 0.25, -0.2]).grip(R, 0.12)
    m.lean(["waist", "chest"], [1, 0, 0], 0.16 * much)
    M["offer"] = m
    return M


def with_recorded(M, R):
    """those of real people take the place of what was made for the same thing"""
    for old in ("talk", "look", "walk", "stroll", "run_", "harvest", "sit_talk", "lean"):
        M.pop(old, None)
    # A basket is held as it was made to be, on legs that walk.
    for i in (1, 2):
        legs = R.pop(f"carry_{i}")
        R[f"carry_{i}"] = with_arms(legs, M["carry"])
    M.pop("carry")
    return M | R


def local(m):
    """turns of each bone in the one it hangs from"""
    R = m.R.copy()
    for i in range(len(BONES)):
        if PARENT[i] >= 0:
            R[:, i] = np.swapaxes(m.R[:, PARENT[i]], 1, 2) @ m.R[:, i]
    return quat(R)


def tracks(M, p, acc, every=2):
    out = []
    for name, m in M.items():
        many = len(m.R)
        pick = np.unique(np.round(np.linspace(0, many - 1, (many - 1) // every + 1)).astype(int))
        q = local(m)[pick]
        s = np.sign((q[1:] * q[:-1]).sum(-1))
        q[1:] *= np.cumprod(np.where(s == 0, 1, s), 0)[..., None]
        t = acc((pick / RATE).astype(np.float32), "SCALAR", 5126, min=[0.0], max=[float(pick[-1] / RATE)])
        a = {"name": name, "samplers": [], "channels": []}

        def go(node, path, out_):
            a["samplers"].append({"input": t, "output": out_, "interpolation": "LINEAR"})
            a["channels"].append({"sampler": len(a["samplers"]) - 1, "target": {"node": node, "path": path}})

        go(0, "translation", acc(m.hips[pick].astype(np.float32), "VEC3", 5126))
        for i in range(len(BONES)):
            go(i, "rotation", acc(q[:, i].astype(np.float32), "VEC4", 5126))
        out.append(a)
    return out
