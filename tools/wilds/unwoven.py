"""What hangs inside the giant of red threads: the ribs and long bones of a giant deer that stand like a man, and the skull of a stag with its antlers.
`python unwoven.py ../../kits/unwoven/bones.glb`, about a minute. The joints are the places of the kit, and who made the scans is in its README."""
import pickle, subprocess, sys, tempfile
import numpy as np
from scipy.interpolate import CubicSpline
from bones import HERE, Body, stretched, turn_to
from figures import FOUND

OUT = tempfile.mkdtemp(); subprocess.run([sys.executable, f"{HERE}/scans.py", "giant", f"{FOUND}/carrion", OUT], check=True, stdout=subprocess.DEVNULL)
DEER, SKULL = pickle.load(open(f"{OUT}/giant.pkl", "rb"))
CROWN, CHEST, WAIST, ARM, FORE, HAND = (np.array(x, float) for x in ((0, 7.55, .35), (0, 6.35, .10), (0, 3.9, 0), (1.55, 6.35, .10), (3.2, 4.7, 1.0), (2.9, 2.9, 2.4)))
OTHER = np.array([-1, 1, 1.]); joints = {"crown": CROWN, "chest": CHEST, "waist": WAIST}
for s, m in (("_l", 1), ("_r", OTHER)): joints |= {"arm" + s: ARM * m, "fore" + s: FORE * m, "hand" + s: HAND * m}
body = Body(joints, {}, scale=.22); r = np.random.default_rng(3); BONE = (.86, False, .95)

middle = [x["fv"].mean(0) for x in DEER]; low = [x["fv"].min(0) for x in DEER]; high = [x["fv"].max(0) for x in DEER]
where = lambda f: [i for i in range(len(DEER)) if f(middle[i], low[i], high[i])]
near = lambda *p: min(range(len(DEER)), key=lambda i: np.linalg.norm(middle[i] - p))


def upright(P):
    """The deer's back goes up and its belly forward, and it is as broad as a man."""
    return np.stack([P[:, 0] * 3.1, (P[:, 2] + .15) * 2.25 + 5.42, (.80 - P[:, 1]) * 1.75 - .05], 1)


for i in where(lambda c, a, b: abs(c[0]) < .02 and c[2] < .38 and b[0] < .5): body.put(DEER[i], upright, "chest" if middle[i][2] > -.62 else "waist", BONE)
for i in where(lambda c, a, b: .03 < abs(c[0]) and np.abs([a[0], b[0]]).max() < .27 and c[1] > .55 and -.72 < c[2] < .33 and b[1] - a[1] > .3): body.put(DEER[i], upright, "chest", BONE)
for side in (.215, -.215): body.put(DEER[near(side, .74, .13)], lambda P: upright(P) * [1.25, 1, 1] + [0, .1, -.15], "chest", BONE)
# The neck: from between the shoulders up into the skull.
line = CubicSpline(np.linspace(0, 1, 4), [[0, 6.35, -.62], [0, 6.85, -.62], [0, 7.35, -.42], [0, 7.72, -.10]]); neck = sorted(where(lambda c, a, b: abs(c[0]) < .02 and c[2] >= .38 and b[1] < 1.10 and b[2] < 1.3), key=lambda i: middle[i][2])
for n, i in enumerate(neck):
    u = (n + .5) / len(neck); R = turn_to([0, .45, 1], line(u, 1)); body.put(DEER[i], lambda P: (P - middle[i]) @ R.T * 1.5 + line(u), "chest" if u < .5 else "crown", BONE)
lean = np.array([[1, 0, 0], [0, np.cos(.12), -np.sin(.12)], [0, np.sin(.12), np.cos(.12)]])
body.put(SKULL, lambda P: (P - [0, 20, 0]) @ lean.T * .0072 + CROWN + [.04, .05, .05], "crown", (.92, False, .75))
for s, m in (("_l", 1), ("_r", OTHER)):
    lay = lambda x, a, b, thick, first, hold, paint=BONE: body.put(DEER[x], (lambda to: lambda P: to(P) * m)(stretched(DEER[x], a, b, thick, np.array(first))), hold + s, paint)
    lay(near(.18, .70, -.90), ARM + [-.05, .1, -.05], FORE + [-.05, .05, -.03], 3.0, (.18, .93, -.9), "arm"); lay(near(.24, .24, -.81), FORE, HAND + [0, .1, -.08], 3.0, (.24, .47, -.81), "fore")
    for i in range(5):
        a = -1.15 + .55 * i; out = np.array([np.sin(a), 0, np.cos(a)]); k = .92 + .16 * r.random(); p = [HAND + out * d * k + [0, y, 0] for d, y in ((.07, .06), (.42, .19), (.66, -.06), (.76, -.42), (.74, -.98 - .15 * r.random()))]
        lay(near(.235, -.14, -.80), p[0], p[1], 1.25, (.235, .03, -.8), "hand"); lay(near(.29, -.345, -.08), p[1], p[2], 1.35, (.29, -.30, -.08), "hand"); lay(near(.255, -.34, -.73), p[2], p[3], 1.3, (.255, -.29, -.73), "hand")
        lay(near(.21, -.42, -.67), p[3], p[4], 1.35, (.21, -.38, -.67), "hand", (.8, True, .2))
body.written(sys.argv[1], margin=.0010)
