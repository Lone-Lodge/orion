# Makes orbs/people/skin.png and make/pores.png, which make/tone.py reads: the pictures of skin, laid out as the flat form of ICT-FaceKit.
# Run it again only to change what is taken from there.
#
#   pip install numpy scipy pillow
#   python3 orbs/people/make/skin.py <skins/textures of MakeHuman> <models/gltf/LeePerrySmith of three.js>
#
# skin.png is four skins: a man's and a woman's, and under them the same when old. Colour is how far a place is
# from the mean of that skin, 128 for the same, and the fourth number the small light and dark: folds. From
# MakeHuman's pictures (CC0). pores.png is how high the skin stands, from the head scan "Infinite" by Lee Perry-Smith
# (CC BY 3.0, see ../LICENSE-skin). Only what is smaller than some millimetres is taken: not the form of his face.
import os
import sys

import numpy as np
from PIL import Image, ImageDraw
from scipy.interpolate import RBFInterpolator
from scipy.ndimage import gaussian_filter, map_coordinates

Image.MAX_IMAGE_PIXELS = None
SKIN, PORES = 512, 1536
textures, scan = sys.argv[1:3]
here = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')


# The same places in two pictures: x, y in the flat form of ICT-FaceKit, in thousandths, and x, y there.
# One side of the face and its middle; the other side is its mirror.
def both_sides(places, middle):
    out = []
    for a, b, x, y in places:
        out.append((a, b, x, y))
        if a != 500:
            out.append((1000 - a, b, 2 * middle - x, y))
    return np.array(out, float)


on_scan = both_sides([
    (315, 281, 404, 302), (339, 277, 420, 300), (368, 278, 440, 300), (401, 286, 462, 304), (368, 288, 440, 305),
    (330, 288, 418, 304), (243, 204, 380, 285), (298, 186, 403, 262), (353, 186, 425, 254), (415, 191, 452, 256),
    (460, 198, 480, 262), (500, 277, 510, 293), (500, 320, 510, 330), (500, 350, 510, 358), (500, 393, 510, 392),
    (455, 440, 494.6, 406), (433, 457, 479, 420), (500, 459, 510, 426), (388, 558, 459, 473), (424, 507, 478, 465),
    (469, 490, 500, 459), (500, 490, 510, 460), (406, 615, 475, 488), (444, 637, 492, 495), (500, 641, 510, 496),
    (411, 566, 463, 474), (455, 534, 488, 474), (500, 531, 510, 475), (444, 605, 492, 477), (500, 609, 510, 477),
    (500, 717, 510, 612), (346, 725, 435, 605), (276, 703, 395, 585), (209, 632, 350, 545), (173, 466, 315, 440),
    (140, 289, 300, 330), (500, 90, 510, 150), (300, 90, 400, 150), (150, 60, 250, 100), (500, 900, 510, 730),
    (300, 900, 420, 720), (20, 20, 100, 30),
], 510)
on_skins = both_sides([
    (315, 281, 893, 1712), (339, 277, 908, 1703), (368, 278, 926, 1703), (401, 286, 944, 1716), (368, 288, 926, 1723),
    (330, 288, 908, 1721), (243, 204, 875, 1692), (298, 186, 893, 1675), (353, 186, 912, 1671), (415, 191, 930, 1675),
    (460, 198, 945, 1684), (500, 277, 988, 1705), (500, 320, 988, 1730), (500, 350, 988, 1752), (500, 393, 988, 1775),
    (455, 440, 971, 1799), (433, 457, 962, 1804), (500, 459, 988, 1808), (388, 558, 944, 1858), (424, 507, 962, 1843),
    (469, 490, 979, 1838), (500, 490, 988, 1839), (406, 615, 954, 1880), (444, 637, 969, 1894), (500, 641, 988, 1899),
    (411, 566, 948, 1859), (455, 534, 969, 1853), (500, 531, 988, 1852), (444, 605, 969, 1872), (500, 609, 988, 1873),
    (500, 717, 988, 1945), (346, 725, 915, 1950), (276, 703, 870, 1945), (209, 632, 805, 1905), (173, 466, 775, 1810),
    (140, 289, 765, 1712), (500, 90, 988, 1560), (300, 90, 860, 1570), (150, 60, 740, 1560), (500, 900, 988, 2030),
    (300, 900, 890, 2015),
], 988)


# Where each pixel of a picture `n` wide is found in the other one.
def warp(places, n):
    line = np.linspace(0, 1000, 129)
    x, y = np.meshgrid(line, line)
    f = RBFInterpolator(places[:, :2], places[:, 2:], kernel='thin_plate_spline', smoothing=20)
    grid = f(np.c_[x.ravel(), y.ravel()]).reshape(129, 129, 2)
    return [np.asarray(Image.fromarray(grid[..., k].astype('f')).resize((n, n), 3)) for k in (0, 1)]


def taken(a, way, size):
    a = a.reshape(a.shape[0], a.shape[1], -1)
    return np.stack([map_coordinates(a[..., k], [way[1] * size, way[0] * size], order=1, mode='nearest') for k in range(a.shape[2])], -1)


def inside(corners, n):
    m = Image.new('L', (n * 2, n * 2))
    ImageDraw.Draw(m).polygon([(x * n / 500, y * n / 500) for x, y in corners], fill=255)
    return np.asarray(m.resize((n, n), 3)) / 255


def mirrored(corners):
    return [corners, [(1000 - x, y) for x, y in corners]]


def wider(m, by):
    return gaussian_filter((m > 0.5).astype(float), by) > 0.12


brow = [(225, 215), (240, 175), (350, 155), (480, 175), (480, 225), (415, 232), (300, 225)]

# --- Colour ---
# What the skins show of eyes, brows, nostrils, lips, ears and hair is painted over with the skin round it.
face = inside([(200, 260), (240, 160), (340, 125), (500, 118), (660, 125), (760, 160), (800, 260), (850, 400), (870, 560), (780, 700), (690, 860), (500, 870), (310, 860), (220, 700), (130, 560), (150, 400)], SKIN) > 0.5
hidden = np.zeros((SKIN, SKIN), bool)
for p in mirrored([(295, 283), (340, 270), (400, 276), (412, 288), (400, 294), (330, 296)]):
    hidden |= wider(inside(p, SKIN), 4)
for p in mirrored(brow):
    hidden |= wider(inside(p, SKIN), 3)
for p in mirrored([(435, 430), (480, 430), (485, 462), (430, 465)]):
    hidden |= inside(p, SKIN) > 0.5
hidden |= wider(inside([(365, 558), (410, 495), (500, 475), (590, 495), (635, 558), (585, 640), (500, 660), (415, 640)], SKIN), 4)
kept = face & ~hidden


def filled(a):
    bare = a * kept[..., None]
    there = kept.astype(float)
    out, had = bare.copy(), there.copy()
    for s in (3, 6, 12, 25, 50, 100, 200):
        near = np.stack([gaussian_filter(bare[..., k], s) for k in range(3)], -1)
        much = gaussian_filter(there, s)
        more = (1 - np.clip(had, 0, 1)) * np.clip(much * 8, 0, 1)
        out += near / np.maximum(much, 1e-6)[..., None] * more[..., None]
        had += more
    return out / np.maximum(had, 1e-6)[..., None]


round_eyes = np.zeros((SKIN, SKIN))
for p in mirrored([(200, 150), (480, 150), (490, 230), (440, 300), (330, 320), (200, 300)]):
    round_eyes = np.maximum(round_eyes, gaussian_filter(inside(p, SKIN), 9))
way = warp(on_skins, SKIN)
sheet = np.zeros((2 * SKIN, 2 * SKIN, 4), np.uint8)
for i, name in enumerate(['young_lightskinned_male_diffuse3', 'young_lightskinned_female_diffuse2', 'old_lightskinned_male_diffuse', 'old_lightskinned_female_diffuse']):
    a = taken(np.asarray(Image.open(os.path.join(textures, name + '.png')).convert('RGB').rotate(-90, expand=True)), way, 1).astype(float)
    mean = a[kept].mean(0)
    a = filled(a)
    a = 0.5 * a + 0.5 * gaussian_filter(a, (0.6, 0.6, 0))
    part = a / mean
    # Large light and dark is light and paint, most of all round the eyes.
    large = np.stack([gaussian_filter(part[..., k], 7) for k in range(3)], -1)
    part -= (large - large.mean((0, 1))) * (0.25 + 0.55 * round_eyes)[..., None]
    # What is stained in a picture is less so here.
    grey = part.mean(2, keepdims=True)
    part = grey + (part - grey) * 0.65
    light = a.mean(2) / mean.mean()
    y, x = i // 2 * SKIN, i % 2 * SKIN
    sheet[y:y + SKIN, x:x + SKIN, :3] = np.clip(part * 128, 1, 255)
    sheet[y:y + SKIN, x:x + SKIN, 3] = np.clip(128 + (light - gaussian_filter(light, 7)) * 400, 1, 255)
Image.fromarray(sheet).save(os.path.join(here, 'skin.png'))

# --- Pores ---
high = np.asarray(Image.open(os.path.join(scan, 'Infinite-Level_02_Disp_NoSmoothUV-4096.jpg'))).astype('f')
high = taken(gaussian_filter(high, 0.8), warp(on_scan, PORES), 4)[..., 0]
high -= gaussian_filter(high, 9)
high = np.tanh(high / (np.percentile(abs(high), 90) * 3))
for p in mirrored(brow):
    high *= 1 - 0.8 * np.clip(gaussian_filter(inside(p, PORES), 12), 0, 1)
Image.fromarray(np.clip(128 + high * 127, 0, 255).astype(np.uint8)).save(os.path.join(here, 'make', 'pores.png'), optimize=True)
