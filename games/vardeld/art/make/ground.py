# The ground of Vardeld, in squares that go on into themselves, and all that is light and smoke: `python ground.py`.
from stage import *
rng = np.random.default_rng(7)
N = 512
def cloud(n, beta, seed):
    """Noise that wraps: the higher `beta`, the larger its forms."""
    r = np.random.default_rng(seed); f = np.fft.fftfreq(n)[:, None] ** 2 + np.fft.fftfreq(n)[None] ** 2; f[0, 0] = 1
    z = np.fft.ifft2(np.fft.fft2(r.standard_normal((n, n))) * f ** (-beta / 4)).real; z -= z.mean(); return z / z.std()
def leaning(h, much):
    x = (np.roll(h, 1, 1) - np.roll(h, -1, 1)) * much; y = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * much
    k = np.maximum(1, np.hypot(x, y) / 0.85); return x / k, y / k
def save(name, rgb, h, much, a=None, glow=0):
    x, y = leaning(h, much); a = np.ones(h.shape) if a is None else a
    c = np.concatenate([np.clip(rgb, 0, 1), a[..., None]], -1); l = np.stack([x * .5 + 128 / 255, y * .5 + 128 / 255, np.full(h.shape, glow)], -1)
    Image.fromarray((c[..., :3] * 255 + .5).astype(np.uint8)).save(f"{OUT}/{name}.jpg", quality=92, subsampling=0); Image.fromarray((np.clip(l, 0, 1) * 255 + .5).astype(np.uint8)).save(f"{OUT}/{name}_lean.jpg", quality=90, subsampling=0)
hexed = lambda s: np.array([int(s[i:i + 2], 16) / 255 for i in (1, 3, 5)])
mix = lambda a, b, k: a + (b - a) * np.clip(k, 0, 1)[..., None]
big, mid, fine = cloud(N, 3.4, 1), cloud(N, 2.2, 2), cloud(N, 0.9, 3)
# Turf: blades that lie this way and that, drawn as short strokes.
blades = np.zeros((N, N)); tone = np.zeros((N, N))
yy, xx = np.mgrid[0:N, 0:N]
for _ in range(9000):
    x, y, a, long, s = rng.random() * N, rng.random() * N, -math.pi / 2 + rng.normal() * 0.7, rng.uniform(5, 13), rng.uniform(0.4, 1)
    for t in np.linspace(0, 1, int(long)):
        px, py = int(x + math.cos(a) * t * long) % N, int(y + math.sin(a) * t * long) % N
        blades[py, px] = s * (0.4 + 0.6 * t); tone[py, px] = s
turf = mix(np.broadcast_to(hexed("#4a5145"), (N, N, 3)), hexed("#5e5a4a"), 0.5 + big * 0.4) * (1 + 0.10 * mid + 0.05 * fine)[..., None]
turf = turf * (0.88 + 0.36 * tone)[..., None]
save("turf", turf, mid * 0.5 + fine * 0.10 + blades * 0.9, 0.55)
# Bare earth with pebbles.
earth = mix(np.broadcast_to(hexed("#5a4d45"), (N, N, 3)), hexed("#453c3a"), 0.5 + mid * 0.45) * (1 + 0.07 * fine)[..., None]; h = mid * 0.8 + fine * 0.16
for _ in range(260):
    x, y, r = rng.random() * N, rng.random() * N, rng.uniform(1.5, 6.5) * (0.5 + rng.random()); q = rng.uniform(0.75, 1.3)
    dx = (xx - x + N / 2) % N - N / 2; dy = (yy - y + N / 2) % N - N / 2; d = np.hypot(dx, dy * q) / r; k = np.clip((1 - d) * r, 0, 1)
    h = np.where(d < 1, np.maximum(h, 0.6 + 2.2 * np.sqrt(np.maximum(0, 1 - d * d)) * min(1, r / 5)), h); earth = mix(earth, hexed("#8a8480") * rng.uniform(0.7, 1.05), k)
save("earth", earth, h, 0.5)
# The sixteen edges between them, frayed: turf grows in over the earth. In one row.
E = 96; fray = cloud(256, 1.8, 9)
rows = []
for c in range(16):
    x = (np.arange(E) + .5) / E; y = 1 - x[:, None]; x = x[None]
    under = (1 - x if c & 1 else 0) + (x if c & 2 else 0); over = (1 - x if c & 4 else 0) + (x if c & 8 else 0)
    s = under * (1 - y) + over * y
    # Nothing is frayed at the rim of the tile, where the next one goes on.
    rim = np.minimum(np.minimum(x, 1 - x), np.minimum(y, 1 - y)) * 2
    w = 0.5 + 0.17 * fray[:E, :E] * np.clip(rim * 2.2, 0, 1)
    rows.append(np.clip((np.broadcast_to(s, (E, E)) - w) * 9 + .5, 0, 1) if c not in (0, 15) else np.full((E, E), c / 15))
a = np.concatenate(rows, 1); Image.fromarray((np.concatenate([np.ones(a.shape + (3,)), a[..., None]], -1) * 255 + .5).astype(np.uint8)).save(f"{OUT}/edges.png", optimize=True)

# --- Fire, smoke and light, white, for the game gives them their colour ---
def white(name, a): Image.fromarray((np.concatenate([np.ones(a.shape + (3,)), np.clip(a, 0, 1)[..., None]], -1) * 255 + .5).astype(np.uint8)).save(f"{TMP}/{name}.png")
def field(w, h): y, x = np.mgrid[0:h, 0:w]; return (x + .5) / w * 2 - 1, 1 - (y + .5) / h * 2
x, y = field(64, 64); r = np.hypot(x, y); white("soft", np.clip(1 - r, 0, 1) ** 1.8); white("spark", np.clip(1 - r, 0, 1) ** 1.2 * 2.2)
x, y = field(128, 128); r = np.hypot(x, y); white("ring", np.exp(-((r - .86) / .045) ** 2) + 0.35 * np.clip(r / .86, 0, 1) ** 5 * (r < .86)); white("disc", np.clip((0.97 - r) * 24, 0, 1) * (0.55 + 0.45 * np.clip(r, 0, 1) ** 4))
# Flames: twelve pictures that go round, of noise that rises.
n1, n2 = cloud(128, 2.4, 21), cloud(128, 1.8, 22); F = 12; fl = []
for i in range(F):
    x, y = field(64, 96); u = (x + 1) / 2; v = (y + 1) / 2
    s = lambda n, k, sp: n[((1 - v) * 96 * k + i / F * 128 * sp).astype(int) % 128, (u * 64 * k).astype(int) % 128]
    d = 0.16 * s(n1, 0.9, 1) * v; wide = 0.62 * np.clip(v * 7, 0, 1) ** 0.5 * (1 - v) ** 0.72
    q = 1 - np.abs(x + d) / np.maximum(wide, 0.01); fl.append(np.clip(q * 1.5 + 0.30 * s(n2, 1.1, 2) * v, 0, 1) * np.clip((1 - v) * 4, 0, 1) * np.clip(v * 14, 0, 1))
white("flame", np.concatenate(fl, 1))
# Smoke and dust.
sm = []
for i in range(4): x, y = field(64, 64); r = np.hypot(x, y); sm.append(np.clip(1.15 - r * 1.25 + 0.20 * cloud(64, 2.6, 30 + i), 0, 1) ** 1.3 * np.clip((1 - r) * 4, 0, 1))
white("smoke", np.concatenate(sm, 1))
# What a blade leaves in the air: a bow, sharp outside and thin inside, brightest where the blade is. Six pictures.
bw = []
for i in range(6):
    x, y = field(256, 256); r = np.hypot(x, y); a = np.degrees(np.arctan2(y, x)); f = i / 5; head = -100 + 200 * min(1, 0.30 + f * 1.1); tail = -100 + 200 * max(0, f * 1.15 - 0.35)
    k = np.clip((a - tail) / max(head - tail, 1), 0, 1); on = np.clip((head - a) / 7, 0, 1) * np.clip((a - tail) / 25, 0, 1); inner = 0.94 - 0.46 * np.sin(np.clip(k, 0, 1) * math.pi * 0.62) ** 0.8
    band = np.clip((0.96 - r) * 28, 0, 1) * np.clip((r - inner) / np.maximum(0.96 - inner, 0.02), 0, 1) ** 1.6
    bw.append(band * on * (0.25 + 0.75 * k) * (1 - f * 0.55))
white("bow", np.concatenate(bw, 1) * 1.7)
# Where a blow lands.
x, y = field(96, 96); r = np.hypot(x, y); t = np.arctan2(y, x); white("hit", np.clip(1 - r / (0.30 + 0.68 * np.abs(np.cos(t * 2 + 0.5)) ** 9 + 0.3 * np.abs(np.cos(t * 3 + 1)) ** 14), 0, 1) ** 0.8 * 1.8)
# Something that is thrown by what hates light: a drop with a tail, and an ember.
x, y = field(96, 48); q = np.hypot(np.where(x > 0.35, (x - 0.35) / 0.6, (x - 0.35) / 1.3), y / np.clip(0.9 * (x + 1.05) / 1.4, 0.05, 0.9)); white("bolt", np.clip((1 - q) * 2, 0, 1))
