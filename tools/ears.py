#!/usr/bin/env python3
"""Makes orbs/sound/assets/ears.bin: what one ear hears from every way round a head.

    python3 tools/ears.py MIT_KEMAR_normal_pinna.sofa      (needs numpy and h5py)

The measurements are KEMAR's, made by Bill Gardner and Keith Martin at the MIT Media Lab in 1994,
"provided free with no restrictions on use, provided the authors are cited". The file is in
share/ of github.com/hoene/libmysofa.

For each way: how much later than the middle of the head the LEFT ear hears it, in 1/256 samples,
and 48 steps of a filter without delay of its own, at 48000 a second, 8192 is 1. Whole numbers of 16 bits, the
low byte first. The ways are 24 round (15 degrees apart, from straight ahead towards the left) at each of the heights
-40, -20, 0, 20, 40, 60 and 80 degrees, and last the one straight above. The right ear is the left one's mirror.
"""
import sys
import h5py
import numpy as np

TAPS, RATE, LONG = 48, 48000, 1024

with h5py.File(sys.argv[1]) as f:
    given, at, rate = f["Data.IR"][:], f["SourcePosition"][:], float(f["Data.SamplingRate"][0])

# Every measured way as the left ear hears it: the right ear's answers are mirrored in, and the two are averaged.
ways = {}
for ir, (az, el, _) in zip(given, at):
    ways.setdefault((round(az, 1) % 360, round(el)), []).append(ir[0])
    ways.setdefault((round(-az, 1) % 360, round(el)), []).append(ir[1])

freq = np.fft.rfftfreq(LONG, 1 / RATE)


def strength(ir):
    """How loud each pitch is, on the grid of 48000 a second."""
    size = np.abs(np.fft.rfft(ir, 4096))
    return np.interp(freq, np.fft.rfftfreq(4096, 1 / rate), size, right=size[-1])


def onset(ir):
    """When it comes, in samples of 48000: where the low part, under 3000, lies against one without delay."""
    fine = 8
    spec = np.fft.rfft(ir, 4096)
    size = np.maximum(np.abs(spec), 1e-6)
    low = np.fft.rfftfreq(4096, 1 / rate) < 3000
    both = spec * np.conj(without_delay(size, 4096)) * low
    line = np.fft.irfft(both, 4096 * fine)
    best = int(np.argmax(line[: 2048 * fine]))
    return best / fine / rate * RATE


def without_delay(size, long):
    cep = np.fft.irfft(np.log(size), long)
    cep[1 : long // 2] *= 2
    cep[long // 2 + 1 :] = 0
    return np.exp(np.fft.rfft(cep))


table = {way: (np.mean([strength(i) for i in irs], 0), np.mean([onset(i) for i in irs])) for way, irs in ways.items()}

# What all ways have in common is the ear canal and the loudspeaker. It goes, so that nothing is coloured on the whole.
weight = {way: np.cos(np.radians(way[1])) + 0.02 for way in table}
common = np.sqrt(sum(weight[w] * table[w][0] ** 2 for w in table) / sum(weight.values()))
middle = np.mean([table[(az, 0)][1] for az in (0.0, 180.0)])


def nearest(az, el):
    ring = [w for w in table if w[1] == el]
    return min(ring, key=lambda w: abs((w[0] - az + 180) % 360 - 180))


out = []
for el, az in [(el, az) for el in range(-40, 81, 20) for az in range(0, 360, 15)] + [(90, 0)]:
    size, came = table[nearest(az, el)]
    size = np.maximum(size / common, 0.01)
    size[freq < 200] = size[np.searchsorted(freq, 200)]
    ir = np.fft.irfft(without_delay(size, LONG), LONG)[:TAPS]
    ir[-12:] *= np.cos(np.linspace(0, np.pi / 2, 12)) ** 2
    out += [round((came - middle) * 256)] + [round(v) for v in ir * 8192]
    if el in (0, 90) and az % 45 == 0:
        print(f"{az:4} round {el:3} up: {came - middle:6.1f} samples, strength {np.sqrt((ir ** 2).sum()):.2f}")
assert max(map(abs, out)) < 32768
np.array(out, "<i2").tofile("orbs/sound/assets/ears.bin")
print(len(out) * 2, "bytes")
