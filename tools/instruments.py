"""Makes the instruments of packs/instruments out of the recordings in VSCO 2 Community Edition (CC0).

    git clone --filter=blob:none --no-checkout https://github.com/sgossner/VSCO-2-CE vsco
    python3 -I tools/instruments.py vsco packs/instruments/assets [name...]

Each instrument becomes one .ogg with its notes after each other, and a comment `KEYS` that tells where
each is: pitch:hard:from:upto:again. The pitch is measured, not read from the name, so what was
recorded a little flat is played in tune. Needs numpy, scipy and ffmpeg.
"""
import io, os, re, subprocess, sys, warnings
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfiltfilt

warnings.filterwarnings("ignore", category=wavfile.WavFileWarning)
RATE = 44100

# name: what to take, seconds of each, held or not, the least and the greatest pitch, semitones between.
WANTED = {
    "violin": ([(r"ArcoVib_\w+_p\.wav", 0.5), (r"ArcoVib_\w+_f\.wav", 1)], 3.2, True, 190, 1500, 3.4),
    "strings": ([(r"Violin Section/susVib/.*v2\.wav", 1), (r"Viola Section/susvib/.*v2_1\.wav", 1)], 3.4, True, 125, 1000, 2.6),
    "cello": ([(r"Cello Section/susvib/.*v3_1\.wav", 1)], 3.4, True, 60, 360, 2.6),
    "harp": ([(r"Strings/Harp/.*wav", 1)], 3.6, False, 70, 1800, 3.4),
    "flute": ([(r"Flute/susvib/.*_1\.wav", 1)], 2.8, True, 240, 2200, 2.6),
    "horn": ([(r"F Horn/sus/.*v1_1\.wav", 0.5), (r"F Horn/sus/.*v3_1\.wav", 1)], 2.8, True, 80, 700, 3.4),
    "piano": ([(r"Upright Piano/Player_dyn2.*wav", 1)], 3.4, False, 50, 2200, 3.4),
    "timpani": ([(r"Timpani/Timpani\d_Hit_v3_rr2_Sum\.wav", 1)], 2.4, False, 50, 130, 0),
}


def git(repo, *words):
    return subprocess.run(["git", "-C", repo, *words], capture_output=True, check=True).stdout


def read(repo, name):
    rate, x = wavfile.read(io.BytesIO(git(repo, "show", "HEAD:" + name)))
    x = x.astype(np.float64) / (2 ** 31 if x.dtype == np.int32 else 32768)
    if x.ndim > 1:
        x = x.mean(axis=1)
    if rate != RATE:
        y = subprocess.run(["ffmpeg", "-v", "error", "-f", "f64le", "-ar", str(rate), "-ac", "1", "-i", "-", "-ar", str(RATE), "-f", "f64le", "-"], input=x.tobytes(), capture_output=True, check=True).stdout
        x = np.frombuffer(y, np.float64)
    # What rumbles under the lowest note is the room.
    return sosfiltfilt(butter(2, 30, "high", fs=RATE, output="sos"), x)


def begins(x):
    """The sample a little before it is first heard."""
    env = np.convolve(np.abs(x), np.ones(220) / 220, "same")
    return max(int(np.argmax(env > env.max() * 0.04)) - 200, 0)


def pitch_of(x, least, most):
    """Swings a second, by how well it fits itself a period later."""
    n = min(len(x), RATE)
    x = x[:n] - x[:n].mean()
    f = np.fft.rfft(x, 4 * n)
    fit = np.fft.irfft(np.abs(f) ** 2)[: n // 2]
    fit = fit / (n - np.arange(len(fit)))
    lo, hi = int(RATE / most / 1.1), min(int(RATE / least * 1.1), len(fit) - 2)
    top = fit[lo:hi].max()
    # The first that is nearly as good: twice the period fits as well.
    for i in range(lo + 1, hi - 1):
        if fit[i] > 0.88 * top and fit[i] >= fit[i - 1] and fit[i] >= fit[i + 1]:
            break
    # Many periods away it is told finer.
    many = 1
    period = float(i)
    while period * many * 2 < n * 0.3:
        many *= 2
        at = int(round(period * many))
        r = max(int(period * 0.3), 2)
        k = at - r + int(np.argmax(fit[at - r: at + r + 1]))
        a, b, c = fit[k - 1], fit[k], fit[k + 1]
        turn = a - 2 * b + c
        period = (k + (np.clip(0.5 * (a - c) / turn, -0.5, 0.5) if turn else 0)) / many
    return RATE / period


def named(file, name):
    """What the name of the file says it is, 0 where it says nothing. Some count octaves from another C."""
    m = re.search(r"_([A-G])(#?)(\d)_", os.path.basename(file))
    if not m:
        return 0
    up = 0 if name in ("violin", "harp") else 1
    step = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}[m[1]] + len(m[2]) + 12 * (int(m[3]) + up)
    return 440 * 2 ** ((step - 57) / 12)


def pitch_over(x, least, most):
    """The middle one of many moments, so that a bow that shakes is heard where it shakes around."""
    long = int(0.16 * RATE) if least > 100 else int(0.3 * RATE)
    all_of = []
    for at in range(int(0.3 * RATE), max(len(x) - long, int(0.3 * RATE) + 1), int(0.04 * RATE)):
        all_of.append(pitch_of(x[at: at + long], least, most))
    return float(np.median(all_of))


def held(x, seconds):
    """Cuts it so that it can go on for ever, and answers where it begins again."""
    upto = min(len(x) - RATE // 4, int(seconds * RATE))
    fade = int(0.18 * RATE)
    best = (-2, 0)
    end = x[upto - fade: upto]
    for again in range(int(0.75 * RATE), upto - int(0.9 * RATE), 1):
        if (again - int(0.75 * RATE)) % 7:
            continue
        a = x[again - fade: again: 4]
        b = end[::4]
        fit = float(a @ b / np.sqrt((a @ a) * (b @ b) + 1e-12))
        if fit > best[0]:
            best = (fit, again)
    fit, again = best
    for at in range(max(again - 7, fade), again + 8):
        a = x[at - fade: at]
        f = float(a @ end / np.sqrt((a @ a) * (end @ end) + 1e-12))
        if f > fit:
            fit, again = f, at
    out = x[:upto].copy()
    t = np.linspace(0, 1, fade)
    ways = np.sqrt((1 - t) ** 2 + t ** 2 + 2 * t * (1 - t) * max(fit, 0))
    out[-fade:] = (x[upto - fade: upto] * (1 - t) + x[again - fade: again] * t) / ways
    return out, again, fit


def make(repo, names, name, folder):
    what, seconds, holds, least, most, apart = WANTED[name]
    keys, sound, at = [], [], 0
    for rx, hard in what:
        found = []
        for f in names:
            if not re.search(rx, f):
                continue
            x = read(repo, f)
            x = x[begins(x):]
            if len(x) < RATE:
                continue
            says = named(f, name)
            p = pitch_over(x[: int(seconds * RATE)], says / 1.08 if says else least * 0.8, says * 1.08 if says else most * 1.2)
            if p and least <= p <= most:
                found.append((p, f, x))
        found.sort(key=lambda k: k[0])
        last = 0
        for p, f, x in found:
            if apart and last and 12 * np.log2(p / last) < apart:
                continue
            last = p
            again, fit = 0, 0
            if holds:
                x, again, fit = held(x, seconds)
            else:
                x = x[: int(seconds * RATE)].copy()
                over = int(0.6 * len(x))
                x[over:] *= np.cos(np.linspace(0, np.pi / 2, len(x) - over)) ** 2
            x[:60] *= np.linspace(0, 1, 60)
            # As loud as each other where they are loudest.
            window = RATE // 5
            power = np.sqrt(np.convolve(x ** 2, np.ones(window) / window, "valid").max())
            x = x * min(10 ** (-17 / 20) / power, 0.84 / np.abs(x).max())
            sound += [x, np.zeros(400)]
            keys.append(f"{p:.2f}:{hard}:{at}:{at + len(x)}:{at + again if holds else 0}")
            print(f"  {name} {p:8.2f} Hz  {len(x) / RATE:.2f} s  fit {fit:.2f}  {f}")
            at += len(x) + 400
    all_of = (np.concatenate(sound) * 32767).astype(np.int16)
    to = os.path.join(folder, name + ".ogg")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", str(RATE), "-ac", "1", "-i", "-", "-c:a", "libvorbis", "-q:a", "2", "-map_metadata", "-1", "-fflags", "+bitexact", "-metadata", "KEYS=" + ",".join(keys), to], input=all_of.tobytes(), check=True)
    print(f"{name}: {len(keys)} keys, {os.path.getsize(to) // 1024} kB")


if __name__ == "__main__":
    repo, folder = sys.argv[1:3]
    os.makedirs(folder, exist_ok=True)
    names = git(repo, "ls-tree", "-r", "--name-only", "HEAD").decode().splitlines()
    with ProcessPoolExecutor() as many:
        for done in [many.submit(make, repo, names, name, folder) for name in sys.argv[3:] or WANTED]:
            done.result()
