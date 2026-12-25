#!/usr/bin/env python3
"""The two files of a surface, out of the pictures that Poly Haven and ambientCG give away.

    python3 orbs/texture/make/surface.py brick colours.jpg bumps.jpg rough.jpg [shade.jpg]

`bumps` is the one for OpenGL (nor_gl, NormalGL). `shade` is how much light gets down between
the bumps (ao, AmbientOcclusion); in a picture called `arm` it is red and how rough is green.
Writes brick.jpg and brick_bumps.jpg beside lib.or, 1024 pixels wide. Needs numpy and Pillow.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

SIDE = 1024
name, colours, bumps, rough = sys.argv[1:5]
shade = sys.argv[5] if len(sys.argv) > 5 else None
here = Path(__file__).resolve().parent.parent


def smaller(plane, side=SIDE):
    """Each new pixel is the middle of those it covers."""
    n = plane.shape[0] // side
    return plane[: side * n, : side * n].reshape(side, n, side, n, -1).mean((1, 3)) if n > 1 else plane


def read(path, whole=False):
    """0 to 1, by pixel and colour; what is `whole` has 16 bits in one colour."""
    image = Image.open(path)
    if image.mode.startswith("I"):
        plane = np.asarray(image, np.float32) / 65535
        return np.repeat(plane[:, :, None], 3, 2)
    return np.asarray(image.convert("RGB"), np.float32) / 255


arm = "arm" in Path(rough).stem.lower()
roughness = smaller(read(rough)[:, :, 1:2])
light = smaller(read(colours) ** 2.2)
if arm or shade:
    # The engine finds out itself what large things keep the light from, so only some of it.
    light *= 0.4 + 0.6 * smaller(read(rough)[:, :, :1] if arm else read(shade)[:, :, :1])
# What is lighter or darker over a large part of the photograph shows as stripes once it lies
# beside itself, so that goes; `varied` in the orb gives a wall stains that do not repeat.
across, up = np.meshgrid(*[np.fft.fftfreq(light.shape[0]) * light.shape[0]] * 2)
wide = np.exp(-(across**2 + up**2) / (2 * 3.0**2))[:, :, None]
stains = np.fft.ifft2(np.fft.fft2(light, axes=(0, 1)) * wide, axes=(0, 1)).real
light *= light.mean((0, 1)) / np.maximum(stains, 0.004)
lean = smaller(read(bumps) * 2 - 1)
lean /= np.maximum(np.linalg.norm(lean, axis=2, keepdims=True), 1e-6)

def write(path, planes):
    pixels = (np.clip(planes, 0, 1) * 255 + 0.5).astype(np.uint8)
    # Every pixel keeps its own colour: red, green and blue here are three things of their own.
    Image.fromarray(pixels).save(path, quality=88, subsampling=0)
    print(path, path.stat().st_size // 1024, "KB")


write(here / f"{name}.jpg", light ** (1 / 2.2))
write(here / f"{name}_bumps.jpg", np.concatenate([lean[:, :, :2] * 127 / 255 + 128 / 255, roughness], 2))
