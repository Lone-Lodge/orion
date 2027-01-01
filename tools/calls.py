"""Cuts single sounds out of free recordings (CC0, of the collection FSD50K; who made them stands in the READMEs) and packs them in one file.

    python3 -I tools/calls.py <folder with the clips> wilds packs/nature_sounds/assets/calls.ogg
    python3 -I tools/calls.py <folder with the clips> iron games/darkwood/iron.ogg

They lie after each other, and a comment `KEYS` tells where: the pitch is the number of its name in the list, counted from 1.
Needs numpy, scipy and ffmpeg.
"""
import subprocess, sys
import numpy as np
from scipy.signal import butter, istft, sosfiltfilt, stft

RATE = 44100

# name, how loud, and then its cuts: which clip, from and to in seconds, what is taken away under and over, how many dB of what always hisses is taken away.
PACKS = {
    "wilds": [
        ("howl", 0.12, [(398430, 0.9, 7.9, 180, 0, 0), (399184, 0, 3.4, 250, 0, 0)]),
        ("growl", 0.12, [(261149, 0, 1.95, 60, 0, 0), (261149, 2.25, 3.75, 60, 0, 0), (341178, 0.1, 1.9, 60, 0, 0)]),
        ("snarl", 0.14, [(270590, 0.1, 1.55, 80, 0, 0), (341178, 2.4, 3.9, 80, 0, 0)]),
        ("yelp", 0.12, [(155317, 6.45, 7.15, 250, 0, 0), (155317, 4.65, 5.4, 250, 0, 0)]),
        ("caw", 0.1, [(66763, 0.2, 1.0, 500, 0, 14), (66763, 1.1, 1.95, 500, 0, 14), (346318, 0.3, 2.6, 400, 0, 10)]),
        ("owl", 0.1, [(72718, 0.5, 7.2, 350, 3500, 0), (72718, 7.8, 12.2, 350, 3500, 0), (415153, 0.3, 1.8, 350, 3500, 10)]),
        ("woodpecker", 0.1, [(434196, 2.9, 5.6, 300, 2200, 16), (389304, 0.7, 2.3, 250, 5000, 0), (389304, 6.6, 8.3, 250, 5000, 0)]),
        ("creak", 0.1, [(95264, 7.9, 9.5, 300, 0, 12), (95264, 14.8, 15.8, 300, 0, 12)]),
        ("twig", 0.1, [(354102, 0.25, 0.75, 120, 0, 0), (354103, 0.95, 1.4, 120, 0, 0), (322415, 0.18, 0.7, 120, 0, 0), (164472, 0.1, 0.4, 100, 0, 0)]),
        ("snort", 0.12, [(400702, 5.9, 7.0, 70, 0, 6), (400702, 17.4, 18.6, 70, 0, 6), (184503, 0.25, 1.5, 90, 0, 0)]),
        ("blow", 0.1, [(275388, 0.45, 1.2, 120, 6000, 0), (275388, 1.35, 2.0, 120, 6000, 0), (275388, 2.05, 2.7, 120, 6000, 0)]),
        ("neigh", 0.12, [(149024, 3.35, 5.3, 200, 0, 0), (385947, 4.8, 6.9, 300, 0, 12)]),
    ],
    "iron": [
        ("anvil", 0.1, [(386105, 0, 2.0, 150, 0, 0), (386106, 0, 0.75, 150, 0, 0), (386100, 0, 0.72, 150, 0, 0)]),
        ("clash", 0.12, [(n, 0, 0.9, 200, 9000, 0) for n in (326782, 326795, 326800, 326838, 326841, 326848, 326850, 326851)]),
        ("harness", 0.08, [(127555, a, a + 0.22, 150, 0, 0) for a in (0.62, 1.28, 1.73, 2.15, 2.74, 3.21, 3.51, 3.93)]),
        ("bell", 0.12, [(219047, 0.08, 3.75, 120, 0, 0)]),
    ],
}


def without_hiss(x, much):
    """What is there all the time is taken down by `much` dB, and what rises over it is left."""
    f, t, z = stft(x, RATE, nperseg=2048, noverlap=1536)
    a = np.abs(z)
    floor = np.quantile(a, 0.2, axis=1, keepdims=True) * 1.6
    over = np.clip((a - floor) / (floor * 1.5 + 1e-12), 0, 1)
    over = (over + np.roll(over, 1, 1) + np.roll(over, -1, 1)) / 3
    least = 10 ** (-much / 20)
    return istft(z * (least + (1 - least) * over), RATE, nperseg=2048, noverlap=1536)[1][: len(x)]


def cut(folder, clip, a, b, low, high, hiss, loud):
    y = subprocess.run(["ffmpeg", "-v", "error", "-i", f"{folder}/{clip}.wav", "-ac", "1", "-ar", str(RATE), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    x = np.frombuffer(y, "<f4").astype(float)
    x = sosfiltfilt(butter(2, low, "high", fs=RATE, output="sos"), x)
    if high:
        x = sosfiltfilt(butter(2, high, "low", fs=RATE, output="sos"), x)
    if hiss:
        x = without_hiss(x, hiss)
    x = x[int(a * RATE): int(b * RATE)].copy()
    n = min(int(0.12 * (b - a) * RATE), int(0.15 * RATE))
    x[:90 if a == 0 or b - a < 1 else 1500] *= np.linspace(0, 1, 90 if a == 0 or b - a < 1 else 1500)
    x[-n:] *= np.cos(np.linspace(0, np.pi / 2, n)) ** 2
    # As loud as each other in the tenth of a second where they are loudest, as the ear weighs it.
    heard = sosfiltfilt(butter(1, 250, "high", fs=RATE, output="sos"), x)
    k = RATE // 10
    power = np.sqrt(np.convolve(heard ** 2, np.ones(k) / k, "valid").max())
    return x * min(loud / power, 0.85 / np.abs(x).max())


folder, pack, to = sys.argv[1:4]
sound, keys, at = [], [], 0
for g, (name, loud, cuts) in enumerate(PACKS[pack]):
    for c in cuts:
        x = cut(folder, *c, loud)
        keys.append(f"{g + 1}:1:{at}:{at + len(x)}:0")
        sound += [x, np.zeros(300)]
        at += len(x) + 300
        print(f"{name} {c[0]}: {len(x) / RATE:.2f} s, peak {np.abs(x).max():.2f}")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", str(RATE), "-ac", "1", "-i", "-", "-c:a", "libvorbis", "-q:a", "2", "-map_metadata", "-1", "-fflags", "+bitexact", "-metadata", "KEYS=" + ",".join(keys), to],
               input=(np.concatenate(sound) * 32767).astype(np.int16).tobytes(), check=True)
print(f"{len(keys)} of them, {at / RATE:.1f} s: {', '.join(n for n, _, _ in PACKS[pack])}")
