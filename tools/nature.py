"""Makes the sounds of nature in packs/nature_sounds out of free recordings (CC0; who made them stands in its README).

    python3 -I tools/nature.py <folder with the recordings> packs/nature_sounds/assets [name...]

Each is cut, freed from the rumble under it, made to go round without a seam and as loud as the others.
Needs numpy, scipy and ffmpeg.
"""
import os, re, subprocess, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy.signal import butter, sosfiltfilt

RATE = 44100

# name: what file, which seconds of it, ears, what is taken away under and over, how loud in LUFS, how good.
# More than one piece are laid after each other, with a pause between where one is told, and with `&` over each other.
LOOPS = {
    "wind": ("wind.ogg", [None], 24, 2, 150, 5000, -26, 0),
    "rain": ("t_rain.ogg", [(1, 21)], 0, 2, 90, 9000, -26, 1),
    "brook": ("r_water3.ogg+r_water2.ogg", [(0.1, 9.6), (0.1, 8.6)], 0, 1, 90, 0, -26, 1),
    "shore": ("v_ocean.ogg", [(1, 35)], 0, 1, 50, 9000, -26, 0),
    "fire": ("v_campfire.ogg", [(4, 32)], 0, 1, 60, 0, -28, 2),
    "crickets": ("t_crickets.mp3", [(0.3, 11.2)], 0, 2, 1500, 0, -28, 2),
    "birds": ("t_birds.ogg", [(0, 30.6)], 0, 2, 900, 0, -27, 2),
    # Two rooms full of people, one over the other.
    "crowd": ("260123.wav&23640.wav", [(0.5, 21.9), (0.2, 15.9)], 0, 2, 130, 5000, -27, 1),
    "drips": ("v_drips.ogg", [(0.5, 36)], 0, 1, 120, 0, -36, 1),
}
CALLS = {
    "robin": ("t_birds.ogg", [(9.7, 12.7, 2.4), (6.6, 7.8, 3.6), (15.35, 17.3, 3.1)], 1500),
    "finch": ("t_birds.ogg", [(8.2, 9.7, 3.9), (12.7, 14.1, 5.2), (19.0, 20.5, 2.9)], 1500),
    "thrush": ("t_birds.ogg", [(21.4, 22.2, 4.6), (24.6, 28.2, 6.8)], 1500),
}
# One that is over when it is over: which seconds, and how many of them it takes to die.
ONCE = {
    "thunder_1": ("v_storm.ogg", 57.85, 68, 4.5, 35, 2600, -20),
    "thunder_2": ("t_thunder.ogg", 0, 5.2, 0.5, 35, 0, -20),
    "thunder_3": ("v_storm.ogg", 98.6, 108, 4, 35, 2200, -20),
}


def read(folder, name, ears):
    y = subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(folder, name), "-ar", str(RATE), "-ac", "2", "-f", "f32le", "-"], capture_output=True, check=True).stdout
    x = np.frombuffer(y, "<f4").reshape(-1, 2).astype(np.float64)
    return x if ears == 2 else x.mean(axis=1, keepdims=True)


def lufs(x):
    y = subprocess.run(["ffmpeg", "-nostats", "-f", "f32le", "-ar", str(RATE), "-ac", str(x.shape[1]), "-i", "-", "-af", "ebur128=peak=true", "-f", "null", "-"], input=x.astype("<f4").tobytes(), capture_output=True).stderr.decode().split("Summary")[-1]
    return float(re.search(r"I:\s+(\S+)", y)[1]) + (3.01 if x.shape[1] == 1 else 0)


def even_piece(x, seconds):
    """The stretch of `seconds` where the loudness goes up and down least without standing still."""
    n = RATE // 2
    e = 10 * np.log10((x[: len(x) // n * n].mean(axis=1).reshape(-1, n) ** 2).mean(axis=1) + 1e-12)
    long = seconds * 2
    best = min(range(4, len(e) - long - 4), key=lambda i: abs(e[i: i + long].std() - 2.5) + abs(np.median(e[i: i + long]) - np.median(e)) * 0.3)
    return best * 0.5, best * 0.5 + seconds


def joined(a, b, fade):
    """b after a, over each other for `fade` samples, as loud in the middle as at the ends."""
    t = np.linspace(0, np.pi / 2, fade)[:, None]
    over = a[-fade:] * np.cos(t) + b[:fade] * np.sin(t)
    return np.concatenate([a[:-fade], over, b[fade:]])


def passed(x, low, high):
    if low:
        x = sosfiltfilt(butter(2, low, "high", fs=RATE, output="sos"), x, axis=0)
    if high:
        x = sosfiltfilt(butter(1, high, "low", fs=RATE, output="sos"), x, axis=0)
    return x


def save(folder, name, x, loud, good):
    x = x * 10 ** ((loud - lufs(x)) / 20)
    # Only the rare crack goes higher, and it is rounded off.
    x = np.where(np.abs(x) > 0.5, np.sign(x) * (0.5 + 0.35 * np.tanh((np.abs(x) - 0.5) / 0.35)), x)
    to = os.path.join(folder, name + ".ogg")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(RATE), "-ac", str(x.shape[1]), "-i", "-", "-c:a", "libvorbis", "-q:a", str(good), "-map_metadata", "-1", "-fflags", "+bitexact", to], input=x.astype("<f4").tobytes(), check=True)
    print(f"{name}: {len(x) / RATE:.1f} s, {x.shape[1]} ears, {os.path.getsize(to) // 1024} kB, peak {20 * np.log10(np.abs(x).max()):.1f}, seam {np.abs(x[0] - x[-1]).max():.4f}")


def loop(source, folder, name):
    files, cuts, seconds, ears, low, high, loud, good = LOOPS[name]
    parts = []
    for file, cut in zip(re.split("[+&]", files), cuts):
        x = read(source, file, ears)
        a, b = cut or even_piece(x, seconds)
        parts.append(x[int(a * RATE): int(b * RATE)])
    out = parts[0]
    fade = int(0.8 * RATE)
    if "&" in files:
        # Over each other, for as long as the shorter one lasts.
        n = min(len(p) for p in parts)
        out, parts = sum(p[:n] / p.std() for p in parts), []
    for p in parts[1:]:
        # The same water at the same strength.
        out = joined(out, p * (out.std() / p.std()), fade)
    out = passed(out, low, high)
    # The end goes over into the beginning.
    fade = int(1.5 * RATE) if len(out) > 15 * RATE else int(0.6 * RATE)
    whole = joined(out, out[:fade * 2], fade)
    out = whole[fade: len(out)]
    save(folder, name, out, loud, good)


def calls(source, folder, name):
    file, cuts, low = CALLS[name]
    x = passed(read(source, file, 1), low, 0)
    out = [np.zeros((RATE // 2, 1))]
    for a, b, rest in cuts:
        p = x[int(a * RATE): int(b * RATE)].copy()
        n = int(0.06 * RATE)
        t = np.linspace(0, 1, n)[:, None]
        p[:n] *= t
        p[-n:] *= t[::-1]
        out += [p * (0.1 / np.sqrt((p ** 2).mean())), np.zeros((int(rest * RATE), 1))]
    save(folder, name, np.concatenate(out), -28, 1)


def once(source, folder, name):
    file, a, b, dies, low, high, loud = ONCE[name]
    x = passed(read(source, file, 1), low, high)[int(a * RATE): int(b * RATE)].copy()
    n = int(dies * RATE)
    x[-n:] *= np.cos(np.linspace(0, np.pi / 2, n))[:, None] ** 2
    x[:400] *= np.linspace(0, 1, 400)[:, None]
    save(folder, name, x, loud, 0)


def make(source, folder, name):
    (loop if name in LOOPS else calls if name in CALLS else once)(source, folder, name)


if __name__ == "__main__":
    source, folder = sys.argv[1:3]
    os.makedirs(folder, exist_ok=True)
    with ProcessPoolExecutor() as many:
        for done in [many.submit(make, source, folder, n) for n in sys.argv[3:] or [*LOOPS, *CALLS, *ONCE]]:
            done.result()
