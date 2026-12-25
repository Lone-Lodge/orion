# Makes tune.wav: python3 tune.py
# Sixteen beats, 144 to the minute, which is twice round for the dance of the robot.
import math, os, random, struct, wave

RATE, BEAT = 22050, 60 / 144
total = round(16 * BEAT * RATE)
out = [0.0] * total
random.seed(4)


# What rings on at the end is heard at the start, so that it goes round without a gap.
def add(beat, seconds, loud, sample):
    first = round(beat * BEAT * RATE)
    for i in range(round(seconds * RATE)):
        out[(first + i) % total] += loud * sample(i / RATE)


def pluck(note, fall, bright):
    pitch = 440 * 2 ** ((note - 69) / 12) * math.tau
    return lambda t: min(t * 400, 1) * (math.sin(pitch * t) * math.exp(-t * fall) + bright * math.sin(pitch * 4 * t) * math.exp(-t * fall * 4))


CHORDS = [(45, (69, 72, 76, 81)), (41, (69, 72, 77, 81)), (48, (67, 72, 76, 79)), (43, (67, 71, 74, 79))]
for bar, (low, notes) in enumerate(CHORDS):
    for at, k in ((0, 0), (0.5, 2), (1, 3), (1.75, 1), (2.25, 2), (2.75, 3), (3.25, 1), (3.5, 2)):
        add(bar * 4 + at, 0.7, 0.2, pluck(notes[k], 7, 0.45))
    for at, up in ((0, 0), (1.5, 0), (2, 12), (3.5, 7)):
        add(bar * 4 + at, 0.45, 0.34, pluck(low + up, 5, 0.12))
    for beat in range(4):
        add(bar * 4 + beat, 0.16, 0.42 if beat % 2 == 0 else 0.0, lambda t: math.sin(math.tau * (52 * t + 3.2 * (1 - math.exp(-t * 34)))) * math.exp(-t * 20))
        if beat % 2:
            add(bar * 4 + beat, 0.12, 0.13, lambda t: random.uniform(-1, 1) * math.exp(-t * 34))
        add(bar * 4 + beat + 0.5, 0.05, 0.06, lambda t: random.uniform(-1, 1) * math.exp(-t * 90))

with wave.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tune.wav'), 'wb') as f:
    f.setnchannels(1)
    f.setsampwidth(2)
    f.setframerate(RATE)
    f.writeframes(b''.join(struct.pack('<h', round(math.tanh(x) * 30000)) for x in out))
