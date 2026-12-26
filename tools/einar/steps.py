"""Out of what body.py made: his body and its pictures in versions, small ones first, for `kits/einar`.

steps.py <folder with einar.body and the 4096 sheets> <folder to write to>
"""

import os
import sys

import numpy as np
from PIL import Image

folder, out = sys.argv[1:3]
os.makedirs(out, exist_ok=True)
data = open(os.path.join(folder, "einar.body"), "rb").read()
many, pelts = np.frombuffer(data, "<i4", 2, 8)
at = 16 + many * 4
numbers = data[:at]
for k in range(pelts):
    corners, faces = (int(x) for x in np.frombuffer(data, "<i4", 2, at))
    at += 8

    def take(kind, wide, rows=corners):
        global at
        a = np.frombuffer(data, kind, rows * wide, at).reshape(rows, wide)
        at += a.nbytes
        return a

    place, facing, on, bones, much = take("<u2", 3), take("i1", 3), take("<u2", 2), take("u1", 4), take("u1", 4)
    three = take("<u2", 3, faces)
    # Six 32-bit numbers a corner, so that the card can read it as it lies.
    each = np.concatenate([place.view("u1"), (facing.astype("<i2") * 250).view("u1"), on.view("u1"), bones, much], 1)
    ids = three.tobytes()
    name = f"body_{pelts - k}.pelt"
    first = numbers if k == pelts - 1 else b""
    laid = np.array([corners, faces], "<u4").tobytes() + each.tobytes() + ids + b"\0" * (-len(ids) % 4) + first
    open(os.path.join(out, name), "wb").write(laid)
    print(name, len(laid), corners, faces)

for name in ("colour", "facing", "made"):
    sheet = Image.open(os.path.join(folder, f"{name}4096.jpg")).crop((0, 0, 4096, 4096))
    a = np.asarray(sheet, np.float32) / 255
    if name == "colour":
        a = a**2.2
    for k, size in enumerate((128, 512, 2048, 4096)):
        by = 4096 // size
        b = a.reshape(size, by, size, by, 3).mean((1, 3)) if by > 1 else a
        if name == "colour":
            b = b ** (1 / 2.2)
        path = os.path.join(out, f"{name}_{k + 1}.jpg")
        image = Image.fromarray(np.round(b * 255).clip(0, 255).astype("u1"))
        image.save(path, quality=84, subsampling=2 if k else 0, optimize=True)
        print(name, size, os.path.getsize(path))
