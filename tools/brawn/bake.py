"""Makes a person that `flesh` draws and `motion` moves: python3 bake.py <folder with MakeHuman's files> <out> [how many ways]

Writes <out>.flesh and <out>.manne. The body is MakeHuman's base mesh, its targets and its
weights, all CC0; the muscles are from `anatomy_of_people.py`."""
import struct
import sys
import time
import numpy as np
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation as Turn, Slerp
import igl
from man import BONES, M, Man, nrm
import rig as horse_rig
import bake_flesh

SIZES = [60000, 17000, 3600]


def frames(m, out, hangs=.015):
    """The same bones as `read_manne` in `orbs/mannequin` wants them: a build, and where each was and how it was turned.
    The body was made with its arms out: when they hang, the shoulders come `hangs` metres down, and in."""
    B = m.B
    at = dict(zip(BONES, m.rest))
    sh, hi, foot = B["uarm"][0], B["thigh"][0], B["foot"][0]
    mid = np.array([0, sh[1] + .018, sh[2]])
    top = m.v[:, 1].max()
    toes = m.v[(m.v[:, 0] > 0) & (m.v[:, 1] < .05)][:, 2]
    nums = [top, hi[0] * .95, -.018, 0, *(at["waist"] - at["hips"]), *(mid - at["waist"]), *((sh - mid) * [.955 - 2.2 * hangs, 1, 1] - [0, hangs, 0]), *(at["head"] - mid),
            B["thigh"][2], B["shin"][2], foot[1], toes.max() - toes.min(), B["uarm"][2], B["farm"][2], B["hand"][2], top - at["head"][1], *(at["neck"] - mid)]
    of = dict(shoulder="uarm", elbow="farm", twist="farm", grip="hand", curl="hand", hip="thigh", knee="shin", toes="foot")
    for b in BONES:
        f = np.eye(3)
        if b[-2:] in ("_l", "_r"):
            f = B[of.get(b[:-2], b[:-2])][1]
            if b.endswith("_r"): f = M @ f @ M
        nums += [*at[b], *Turn.from_matrix(f).as_quat()]
    open(out, "wb").write(b"MANNE001" + struct.pack(f"<3i{len(nums)}i", len(nums), len(BONES), 0, *[round(x * 1e6) for x in nums]))


class Rig(horse_rig.Rig):
    """People bend at other places than horses."""

    def by_chance(self, r):
        near = lambda a, b: (lambda x: x * abs(x) ** .3 * (b if x > 0 else -a))(r.uniform(-1, 1))
        d = np.radians
        out = {"hips": Turn.identity()}
        out["chest"] = Turn.from_euler("xyz", d([near(-20, 35), near(-30, 30), near(-18, 18)]))
        out["head"] = out["chest"] * Turn.from_euler("xyz", d([near(-30, 35), near(-45, 45), near(-20, 20)]))
        for s, k in (("_l", 1), ("_r", -1)):
            up = self.h.limb["upper"]; fore = self.h.limb["fore"]
            side = np.array([1, k, k])
            u, f = nrm(up[1] - up[0]), nrm(fore[1] - fore[0])
            hinge = nrm(np.cross(u, up[2]))
            # Hanging, or reaching ahead or up; and turned about itself.
            arm = Turn.from_rotvec(side * u * d(near(-35, 35))) if k > 0 else Turn.from_rotvec(-(M @ u) * d(near(-35, 35)))
            arm = Turn.from_euler("zx", d([k * near(-55, 85), near(-110, 45)])) * arm
            out["uarm" + s] = out["chest"] * arm
            bend = hinge if k > 0 else -(M @ hinge)
            out["farm" + s] = out["uarm" + s] * Turn.from_rotvec(bend * d(near(-42, 85)))
            ax = f if k > 0 else -(M @ f)
            out["hand" + s] = out["farm" + s] * Turn.from_rotvec(ax * d(near(-60, 60))) * Turn.from_rotvec(bend * d(near(-30, 40)))
            out["thigh" + s] = Turn.from_euler("yzx", d([near(-25, 25), k * near(-16, 28), near(-95, 28)]))
            out["shin" + s] = out["thigh" + s] * Turn.from_euler("x", d(abs(near(-125, 125))))
            out["foot" + s] = out["shin" + s] * Turn.from_euler("x", d(near(-28, 45)))
        return out

    def held(self, turns):
        h = self.h
        half = lambda a, b: Slerp([0, 1], Turn.concatenate([a, b]))(.5)
        t = dict(turns)
        t["waist"], t["neck"] = half(t["hips"], t["chest"]), half(t["chest"], t["head"])
        for s in ("_l", "_r"):
            t["shoulder" + s] = half(t["chest"], t["uarm" + s] * self.twist(t["chest"].inv() * t["uarm" + s], "uarm" + s, "farm" + s).inv())
            t["elbow" + s] = half(t["uarm" + s], t["farm" + s])
            t["hip" + s] = half(t["hips"], t["thigh" + s]); t["knee" + s] = half(t["thigh" + s], t["shin" + s])
            t["twist" + s] = t["farm" + s] * self.twist(t["farm" + s].inv() * t["hand" + s], "farm" + s, "hand" + s)
            t["grip" + s] = t["curl" + s] = t["hand" + s]; t["toes" + s] = t["foot" + s]
        how = np.array([t[b].as_matrix() for b in BONES])
        at = h.rest.copy()
        for i, u in enumerate(h.up):
            if u >= 0:
                # What only bends half goes along with what it sits on.
                at[i] = at[u] + how[self.carries(i, u)] @ (h.rest[i] - h.rest[u])
        return at, how

    def twist(self, turn, a, b):
        """how much of a turn is about the bone itself, that goes from `a` to `b`"""
        along = nrm(self.h.rest[self.h.index[b]] - self.h.rest[self.h.index[a]])
        q = turn.as_quat()
        return Turn.from_quat([*(along * (q[:3] @ along)), q[3] + 1e-9])

    def carries(self, i, u):
        return self.h.index["chest"] if BONES[u] == "waist" else u

    def core(self, v):
        # The same for every corner: what lies under the muscles goes with the bones.
        return lambda p, at, how: np.full(len(p), .014)


def finer(m):
    """the mesh once finer and rounder, with its shares"""
    all_ = np.concatenate([m.v, m.share], 1)
    parts = [igl.loop(np.ascontiguousarray(all_[:, i:i + 3]), m.t) for i in range(0, all_.shape[1], 3)]
    x = np.concatenate([p[0] for p in parts], 1)
    return x[:, :3], parts[0][1], x[:, 3:]


def main(folder, out, many=130):
    t0 = time.time()
    m = Man("male", 1.0, -.35, .5, folder)
    frames(m, out + ".manne")
    r = Rig(m)
    v, t, share = finer(m)
    n = nrm(igl.per_vertex_normals(v, t))
    A = horse_rig.neighbours(len(v), t)
    # Between two muscles the skin lies lower, and over their bellies higher.
    I = m.index
    hard = np.clip(share[:, [I[b] for b in ("head", "hand_l", "hand_r", "grip_l", "grip_r", "curl_l", "curl_r", "foot_l", "foot_r", "toes_l", "toes_r")]].sum(1) * 1.5, 0, 1)
    soft = horse_rig.even(A, 1 - hard, 10)
    d = m.far(v, start=np.full(len(v), .012))
    lift = horse_rig.even(A, d, 90) - horse_rig.even(A, d, 3)
    v = v + n * (np.clip(lift * 1.5, -.007, .006) * soft)[:, None]
    n = nrm(igl.per_vertex_normals(v, t))
    print("skin", len(v), len(t), round(time.time() - t0))
    np.savez("/tmp/h/man_skin.npz", v=v, t=t, share=share)
    levels = []
    for size in SIZES:
        a, b = bake_flesh.fewer(v, t, size)
        far, i = cKDTree(v).query(a, k=3)
        c = 1 / (far + 1e-6); c /= c.sum(1, keepdims=True)
        levels.append([a, b, nrm(np.einsum("nk,nkj->nj", c, n[i])), None])
    levels = [[a, b, k, bake_flesh.open_to_light(a, k, v, t)] for a, b, k, _ in levels]
    a, b, k, _ = levels[0]
    far, i = cKDTree(v).query(a, k=3)
    c = 1 / (far + 1e-6); c /= c.sum(1, keepdims=True)
    share = np.einsum("nk,nkj->nj", c, share[i])
    share = np.where(share < np.sort(share, 1)[:, -4:-3], 0, share); share /= share.sum(1, keepdims=True)
    soft = np.einsum("nk,nk->n", c, soft[i])
    A = horse_rig.neighbours(len(a), b)
    full, weigh = horse_rig.learn(r, a, k, share, A, soft, many)
    lean = horse_rig.slopes(a, k, b, full)
    lean = horse_rig.even(A, np.moveaxis(lean, 2, 1).reshape(len(a), -1), 1).reshape(len(a), 2 * len(r.m), 3)
    # How far the flesh swings: least where bone is right under the skin.
    each, _ = m.each(a)
    deep = np.clip((m.wt[:, 1][m.first[:-1] + np.diff(m.first) // 2][np.argmin(each, 1)] - .008) / .03, 0, 1) * np.exp(-np.maximum(each.min(1), 0) / .012)
    loose = horse_rig.even(A, deep * soft, 10) * .55
    by = horse_rig.even(A, np.exp(-np.maximum(each, 0) / .012) + 1e-6, 6)
    bake_flesh.write(out + ".flesh", m, r, levels, a, share, full, lean, weigh, by, loose)
    print(round(time.time() - t0), "s")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], *map(int, sys.argv[3:4]))
