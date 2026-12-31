# Makes acted.face: how a real face moved while somebody said the same few sentences calmly, glad,
# sad, angry, amazed and doubting. The recordings are by Daniel, for a master's thesis about signing
# figures, taken with a phone that reads a face as 52 muscles (MIT, see LICENSE-acted):
#   git clone --depth 1 https://github.com/DaVinkie/thesis-master
#   python3 acted.py thesis-master
# Only how the muscles moved is kept, 30 times a second: no picture, no sound and no shape of the face.
import csv, glob, os, re, struct, sys
import numpy as np

here = os.path.dirname(os.path.abspath(__file__))
lib = open(os.path.join(here, '..', 'lib.or')).read()
names = re.findall(r'"(\w+)"', re.search(r'pull_names = \[(.*?)\]', lib).group(1))
RATE = 30
# In the order of `acted_as` in lib.or, and which takes are of each.
kinds = [['Neutraal'], ['Blij', 'Enthousiast'], ['Verdrietig'], ['Boos'], ['Verrast'], ['Skeptisch']]

# What the phone calls each muscle.
theirs = {'jaw': 'JawOpen', 'jaw_forward': 'JawForward', 'lips_shut': 'MouthClose', 'funnel': 'MouthFunnel', 'pucker': 'MouthPucker',
    'roll_lower': 'MouthRollLower', 'roll_upper': 'MouthRollUpper', 'shrug_lower': 'MouthShrugLower', 'shrug_upper': 'MouthShrugUpper',
    'mouth_left': 'MouthLeft', 'mouth_right': 'MouthRight', 'jaw_left': 'JawLeft', 'jaw_right': 'JawRight'}
pairs = {'smile': 'MouthSmile', 'frown': 'MouthFrown', 'dimple': 'MouthDimple', 'stretch': 'MouthStretch', 'press': 'MouthPress', 'lower_down': 'MouthLowerDown',
    'upper_up': 'MouthUpperUp', 'sneer': 'NoseSneer', 'cheek': 'CheekSquint', 'brow_down': 'BrowDown', 'brow_out': 'BrowOuterUp', 'blink': 'EyeBlink', 'squint': 'EyeSquint', 'wide': 'EyeWide'}
for ours, their in pairs.items():
    for side in ('left', 'right'):
        theirs[f'{ours}_{side}'] = their + side.capitalize()
theirs.update({'puff_left': 'CheekPuff', 'puff_right': 'CheekPuff', 'brow_in_left': 'BrowInnerUp', 'brow_in_right': 'BrowInnerUp'})

def seconds(code):
    h, m, s, f = code.split(':')
    return int(h) * 3600 + int(m) * 60 + int(s) + float(f) / 60

def read_take(path):
    rows = list(csv.reader(open(path)))
    head = rows[0]
    rows = [r for r in rows[1:] if len(r) == len(head)]
    at = np.array([seconds(r[0]) for r in rows])
    at -= at[0]
    values = np.array([[float(x) for x in r[2:]] for r in rows])
    out = np.zeros((int(at[-1] * RATE), len(names)))
    for k, name in enumerate(names):
        if name in theirs:
            # The eyes are not here: a face looks at what is in the game.
            out[:, k] = np.interp(np.arange(len(out)) / RATE, at, values[:, head.index(theirs[name]) - 2])
    return np.clip(out, 0, 1)

def joined(a, b, over=8):
    s = (np.arange(over) + 0.5) / over
    s = (s * s * (3 - 2 * s))[:, None]
    return np.vstack([a[:-over], a[-over:] * (1 - s) + b[:over] * s, b[over:]])

tracks = []
for kind in kinds:
    takes = []
    for path in sorted(glob.glob(os.path.join(sys.argv[1], 'livelink-data/takes-23-05/takes/*/*_cal.csv'))):
        if path.split(os.sep)[-2].split('_')[2] in kind:
            take = read_take(path)
            # Who plays sad may laugh when it is over.
            if kind == ['Verdrietig']:
                laughs = np.nonzero(take[:, names.index('smile_left')] > 0.25)[0]
                if len(laughs):
                    take = take[:max(laughs[0] - 6, 0)] if laughs[0] > 45 else take[laughs[-1] + 6:]
            if len(take) > 45:
                takes.append(take)
    track = takes[0]
    for take in takes[1:]:
        track = joined(track, take)
    # The end goes over in the beginning, so that it can go round.
    round_ = joined(track[-8:], track[:8])
    track = np.vstack([round_, track[8:-8]])
    tracks.append(track)
    print(kind, len(takes), 'takes', '%.1f s' % (len(track) / RATE), {n: round(float(track[:, i].mean()), 2) for i, n in enumerate(names) if track[:, i].mean() > 0.12})
out = struct.pack('<%dI' % (1 + len(tracks)), 0x44544341, *[len(t) for t in tracks])
for t in tracks:
    out += np.round(t * 200).astype(np.uint8).tobytes()
open(os.path.join(here, '..', 'acted.face'), 'wb').write(out)
print(len(out), 'bytes')
