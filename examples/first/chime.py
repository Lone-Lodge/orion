# Makes chime.wav: python3 chime.py
import math, os, struct, wave

RATE = 22050
NOTES = [(0, 880), (0.09, 1318.5), (0.18, 1760)]


def at(t):
    return sum(math.exp(-(t - s) * 5) * (math.sin(math.tau * f * (t - s)) + 0.3 * math.sin(math.tau * f * 2.76 * (t - s)) * math.exp(-(t - s) * 9)) * min((t - s) * 300, 1) for s, f in NOTES if t > s)


with wave.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'chime.wav'), 'wb') as f:
    f.setnchannels(1)
    f.setsampwidth(2)
    f.setframerate(RATE)
    f.writeframes(b''.join(struct.pack('<h', round(math.tanh(at(i / RATE) * 0.4) * 28000)) for i in range(round(RATE * 1.4))))
