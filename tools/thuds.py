"""Makes orbs/sound/assets/thuds.ogg out of the footsteps and blows in Kenney's Impact Sounds (CC0).

    python3 -I tools/thuds.py <its folder Audio> orbs/sound/assets

All of them lie after each other in one file, and a comment `KEYS` tells where: the pitch is the number of its
group in `groups` of orbs/sound/thuds.or, counted from 1. Needs numpy, scipy and ffmpeg.
"""
import glob, os, subprocess, sys
import numpy as np
from scipy.signal import butter, sosfiltfilt

RATE = 44100
GROUPS = ["footstep_grass", "footstep_concrete", "footstep_wood", "footstep_snow", "footstep_carpet", "impactPlate_light",
          "impactWood_light", "impactWood_medium", "impactWood_heavy", "impactMetal_light", "impactMetal_medium", "impactMetal_heavy",
          "impactGlass_light", "impactGlass_medium", "impactGlass_heavy", "impactMining", "impactSoft_medium", "impactSoft_heavy",
          "impactPunch_medium", "impactPunch_heavy", "impactPlank_medium"]

source, folder = sys.argv[1:3]
os.makedirs(folder, exist_ok=True)
sound, keys, at = [], [], 0
for g, name in enumerate(GROUPS):
    for f in sorted(glob.glob(os.path.join(source, name + "_*.ogg"))):
        x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-ac", "1", "-ar", str(RATE), "-f", "f32le", "-"], capture_output=True, check=True).stdout, "<f4").astype(float)
        x = sosfiltfilt(butter(2, 45, "high", fs=RATE, output="sos"), np.concatenate([x, np.zeros(2000)]))
        most = np.abs(x).max()
        begins = max(int(np.argmax(np.abs(x) > most * 0.03)) - 90, 0)
        ends = len(x) - int(np.argmax(np.abs(x[::-1]) > most * 0.002))
        x = x[begins:ends]
        # As loud as each other in the tenth of a second where they are loudest, as the ear weighs it: little of what is deep.
        heard = sosfiltfilt(butter(1, 250, "high", fs=RATE, output="sos"), x)
        n = min(RATE // 10, len(x))
        power = np.sqrt(np.convolve(heard ** 2, np.ones(n) / n, "valid").max() * n / (RATE / 10))
        x = x * min(0.075 / power, 0.8 / np.abs(x).max())
        x[:60] *= np.linspace(0, 1, 60)
        x[-400:] *= np.linspace(1, 0, 400)
        keys.append(f"{g + 1}:1:{at}:{at + len(x)}:0")
        sound += [x, np.zeros(300)]
        at += len(x) + 300
to = os.path.join(folder, "thuds.ogg")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", str(RATE), "-ac", "1", "-i", "-", "-c:a", "libvorbis", "-q:a", "2", "-map_metadata", "-1", "-fflags", "+bitexact", "-metadata", "KEYS=" + ",".join(keys), to],
               input=(np.concatenate(sound) * 32767).astype(np.int16).tobytes(), check=True)
print(f"{len(keys)} of them, {at / RATE:.1f} s, {os.path.getsize(to) // 1024} kB, {len(','.join(keys))} letters of keys")
