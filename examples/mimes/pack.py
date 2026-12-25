"""Makes person.glb and zombie.glb out of recordings from mocap.cs.cmu.edu.

    python3 pack.py <a folder with 16_11.bvh and the others below>

The files are the .bvh version by Bruce Hahne, as in github.com/una-dinosauria/cmu-mocap.
Carnegie Mellon University lets anybody use the recordings for anything. Each becomes a
movement of one skeleton, 30 stances a second, with the numbers in 16 bits.
"""
import json, re, struct, sys
import numpy as np

RATE = 30
METRES = 0.056444
KEPT = ("Hips LHipJoint LeftUpLeg LeftLeg LeftFoot LeftToeBase RHipJoint RightUpLeg RightLeg RightFoot RightToeBase "
        "LowerBack Spine Spine1 Neck Neck1 Head LeftShoulder LeftArm LeftForeArm LeftHand RightShoulder RightArm RightForeArm RightHand").split()

# What is taken: the recording, what it is called, and from which second to which.
PERSON = (
    [(f"16_{n}", "walk", 0, 9) for n in [*range(11, 35), 47, 58]]
    + [(f"16_{n}", "run", 0, 9) for n in [*range(35, 47), *range(48, 58)]]
    + [(f"127_{n:02}", "run", 0, 9) for n in range(3, 21)]
    + [(f"104_{n}", "start and stop", 0, 9) for n in ["06", "08", "09", "10", 53, 54, 56, 57]]
    + [("69_06", "walk and turn", 0, 11), ("69_12", "walk and turn", 20, 31), ("69_13", "turn", 0, 11), ("69_16", "turn", 0, 9), ("69_18", "turn", 0, 9),
       ("69_34", "backwards", 0, 11), ("69_38", "backwards", 0, 11), ("69_42", "sideways", 0, 11), ("69_48", "sideways", 0, 11)]
    + [("111_28", "stand", 1, 7)])
ZOMBIE = [("104_41", "zombie", 0, 13), ("104_42", "zombie", 0, 14), ("104_43", "zombie", 0, 14)]


def times(a, b):
    ax, ay, az, aw = np.moveaxis(a, -1, 0)
    bx, by, bz, bw = np.moveaxis(b, -1, 0)
    return np.stack([aw * bx + ax * bw + ay * bz - az * by, aw * by - ax * bz + ay * bw + az * bx,
                     aw * bz + ax * by - ay * bx + az * bw, aw * bw - ax * bx - ay * by - az * bz], -1)


def about(axis, degrees):
    half = np.radians(degrees) / 2
    out = np.zeros((len(half), 4))
    out[:, "XYZ".index(axis)] = np.sin(half)
    out[:, 3] = np.cos(half)
    return out


def read(path):
    """The joints as (name, under, offset), and for each how it is turned and where the hips are."""
    head, numbers = open(path).read().split("MOTION")
    joints, stack, channels, name = [], [], [], None
    for line in head.splitlines():
        word = line.split()
        if not word:
            continue
        if word[0] in ("ROOT", "JOINT", "End"):
            name = word[1] if word[0] != "End" else None
        elif word[0] == "{":
            if name:
                joints.append([name, stack[-1] if stack else -1, None])
            stack.append(len(joints) - 1 if name else -1)
        elif word[0] == "}":
            stack.pop()
        elif word[0] == "OFFSET" and name:
            joints[-1][2] = np.array([float(x) for x in word[1:4]]) * METRES
        elif word[0] == "CHANNELS":
            channels += [(len(joints) - 1, c) for c in word[2:]]
    step = float(re.search(r"Frame Time:\s*(\S+)", numbers)[1])
    rows = np.array([[float(x) for x in l.split()] for l in numbers.split("\n")[3:] if l.strip()])
    at = np.zeros((len(rows), 3))
    turned = np.zeros((len(joints), len(rows), 4))
    turned[:, :, 3] = 1
    for i, (j, c) in enumerate(channels):
        if c.endswith("position"):
            at[:, "XYZ".index(c[0])] = rows[:, i] * METRES
        else:
            turned[j] = times(turned[j], about(c[0], rows[:, i]))
    return joints, at, turned, round(1 / step / RATE)


def pack(folder, takes, out):
    blob, views, spans, movements, nodes = bytearray(), [], [], [], []

    def put(a, kind, **more):
        while len(blob) % 4:
            blob.append(0)
        views.append({"buffer": 0, "byteOffset": len(blob), "byteLength": a.nbytes})
        code = {"f": 5126, "h": 5122}[a.dtype.char]
        spans.append({"bufferView": len(views) - 1, "componentType": code, "count": len(a), "type": kind, **more})
        blob.extend(a.tobytes())
        return len(spans) - 1

    seconds = 0
    for take, called, first, last in takes:
        joints, at, turned, every = read(f"{folder}/{take}.bvh")
        names = [j[0] for j in joints]
        kept = [names.index(k) for k in KEPT]
        if not nodes:
            # The first line of each file is somebody who stands with the arms out.
            for k in kept:
                node = {"name": names[k], "translation": [round(float(x), 5) for x in (joints[k][2] if joints[k][1] >= 0 else [0, at[0][1], 0])],
                        "rotation": [round(float(x), 5) for x in turned[k][0]], "children": []}
                if joints[k][1] >= 0:
                    nodes[KEPT.index(names[joints[k][1]])]["children"].append(len(nodes))
                nodes.append(node)
        # Everybody as tall as the first, so that steps are as long as the legs that take them.
        at = at * (nodes[0]["translation"][1] / at[0][1])
        rows = slice(max(2, first * RATE * every), last * RATE * every, every)
        n = len(at[rows])
        clock = put((np.arange(n) / RATE).astype("f"), "SCALAR", min=[0], max=[(n - 1) / RATE])
        moves = {"name": f"{called} {take}", "samplers": [], "channels": []}

        def move(node, path, a, kind, **more):
            moves["channels"].append({"sampler": len(moves["samplers"]), "target": {"node": node, "path": path}})
            moves["samplers"].append({"input": clock, "output": put(a, kind, **more), "interpolation": "LINEAR"})

        move(0, "translation", at[rows].astype("f"), "VEC3")
        for i, k in enumerate(kept):
            q = turned[k][rows]
            if np.abs(q - turned[k][0]).max() < 0.0005:
                continue
            # The short way from each to the next.
            flips = np.cumprod(np.where(np.r_[1, (q[1:] * q[:-1]).sum(1)] < 0, -1, 1))
            move(i, "rotation", np.round(q * flips[:, None] * 32767).astype("h"), "VEC4", normalized=True)
        movements.append(moves)
        seconds += n / RATE
    for node in nodes:
        if not node["children"]:
            del node["children"]
    while len(blob) % 4:
        blob.append(0)
    said = json.dumps({"asset": {"version": "2.0", "copyright": "The data used in this project was obtained from mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217."},
                       "scene": 0, "scenes": [{"nodes": [0]}], "nodes": nodes, "animations": movements, "accessors": spans, "bufferViews": views,
                       "buffers": [{"byteLength": len(blob)}]}, separators=(",", ":")).encode()
    said += b" " * (-len(said) % 4)
    with open(out, "wb") as f:
        f.write(struct.pack("<4sII", b"glTF", 2, 28 + len(said) + len(blob)) + struct.pack("<I4s", len(said), b"JSON") + said + struct.pack("<I4s", len(blob), b"BIN\0") + blob)
    print(f"{out}: {len(takes)} recordings, {seconds:.0f} seconds, {28 + len(said) + len(blob)} bytes")


if __name__ == "__main__":
    pack(sys.argv[1], PERSON, "person.glb")
    pack(sys.argv[1], ZOMBIE, "zombie.glb")
