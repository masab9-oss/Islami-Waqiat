"""Own sound bed (no library, so no claims): quiet pad and soft bell notes, places (river, wind, birds, stone, fire), low hits and whooshes.
bed(total, amb=[(t0, t1, kind)], hits=[(t, kind)]) -> stereo float32 at 48 kHz"""
import numpy as np
SR = 48000; R = np.random.default_rng(7)


def band(n, lo, hi):
    f = np.fft.rfft(R.standard_normal(n)); q = np.fft.rfftfreq(n, 1 / SR); f *= 1 / (1 + (q / hi) ** 4) * (1 - 1 / (1 + (q / max(lo, 1)) ** 4)); x = np.fft.irfft(f, n)
    return (x / (np.std(x) + 1e-9)).astype(np.float32)


def slow(n, sec, lo, hi):
    k = max(3, int(n / SR / sec) + 2); return np.interp(np.arange(n), np.linspace(0, n, k), R.uniform(lo, hi, k)).astype(np.float32)


def fade(x, a, b):
    a, b = min(len(x), int(a * SR)), min(len(x), int(b * SR)); x[:a] *= np.linspace(0, 1, a) ** 2; x[len(x) - b:] *= np.linspace(1, 0, b) ** 2; return x


def add(out, t, x, g=1.0, pan=0.0):
    i = max(0, int(t * SR)); x = x[:max(0, out.shape[0] - i)]; out[i:i + len(x), 0] += x * g * (1 - max(0, pan)); out[i:i + len(x), 1] += x * g * (1 + min(0, pan))


def note(f, sec, a=2.5, r=3.5, h=(1, .32, .12, .05)):
    t = np.arange(int(sec * SR)) / SR; x = sum(v * np.sin(2 * np.pi * f * (k + 1) * t * (1 + .0007 * k) + R.uniform(0, 6)) for k, v in enumerate(h)); return fade((x * (1 + .12 * np.sin(2 * np.pi * .18 * t + R.uniform(0, 6)))).astype(np.float32), a, r)


def music(total):
    out = np.zeros((int(total * SR), 2), np.float32); hz = lambda m: 440 * 2 ** ((m - 69) / 12); bar = 10.0
    ch = [(38, 57, 62, 65), (34, 58, 62, 65), (41, 57, 60, 65), (36, 55, 60, 64), (38, 57, 62, 65), (31, 58, 62, 67), (34, 58, 62, 65), (33, 57, 61, 64)]; bell = [74, 77, 81, 79, 72, 76]
    for n in range(int(total / bar) + 1):
        for k, m in enumerate(ch[n % len(ch)]):
            for p in (-.5, .5):
                add(out, n * bar - 1.2, note(hz(m) * (1 + p * .0022), bar + 3.4), (.30, .16, .15, .12)[k], p)
        for q in range(3):                                    # few soft bell notes
            if R.random() < .62:
                t = np.arange(int(3.4 * SR)) / SR; f = hz(int(R.choice(bell))); x = (np.sin(2 * np.pi * f * t) + .25 * np.sin(2 * np.pi * f * 2.01 * t) * np.exp(-t * 3)) * np.exp(-t * 1.5); x[:480] *= np.linspace(0, 1, 480)
                add(out, n * bar + q * 3.33 + R.uniform(0, 1.2), x.astype(np.float32), .085, float(R.uniform(-.6, .6)))
    n = int(2.6 * SR); ir = R.standard_normal((n, 2)) * np.exp(-np.arange(n) / SR * 2.4)[:, None]; ir /= np.sqrt((ir ** 2).sum(0)); N = 1 << int(np.ceil(np.log2(len(out) + n)))
    wet = np.stack([np.fft.irfft(np.fft.rfft(out[:, c], N) * np.fft.rfft(ir[:, c], N), N)[:len(out)] for c in (0, 1)], 1).astype(np.float32); x = out * .6 + wet * .5; return x / np.sqrt((x ** 2).mean())


def place(kind, sec):
    n = int(sec * SR); x = np.zeros((n, 2), np.float32)
    if kind == "rio":
        for c in (0, 1):
            x[:, c] = band(n, 350, 2600) * slow(n, .35, .55, 1) + .5 * band(n, 90, 500) * slow(n, 1.5, .4, 1)
    elif kind == "vento":
        for c in (0, 1):
            x[:, c] = band(n, 60, 420) * slow(n, 2.2, .3, 1.2)
    elif kind == "aves":
        for c in (0, 1):
            x[:, c] = .22 * band(n, 200, 1500) * slow(n, 3, .4, 1)
        for _ in range(int(sec * .7)):
            t0 = R.uniform(0, max(.1, sec - 1)); f = R.uniform(2600, 4600)
            for k in range(R.integers(2, 6)):
                m = int(R.uniform(.05, .11) * SR); t = np.arange(m) / SR; add(x, t0 + k * .13, (np.sin(2 * np.pi * (f * t + R.uniform(-5000, 5000) * t * t)) * np.hanning(m)).astype(np.float32), float(R.uniform(.25, .7)), float(R.uniform(-.8, .8)))
    elif kind == "pedra":                                     # stone on stone
        t0 = .3
        while t0 < sec - .3:
            m = int(.09 * SR); t = np.arange(m) / SR; add(x, t0, (band(m, 900, 5200) * np.exp(-t * 70) + np.sin(2 * np.pi * R.uniform(1500, 2100) * t) * np.exp(-t * 55)).astype(np.float32), float(R.uniform(1.2, 2.2)), float(R.uniform(-.3, .3))); t0 += float(R.choice([.34, .38, .42, 1.1], p=[.35, .3, .2, .15]))
        for c in (0, 1):
            x[:, c] += .25 * band(n, 60, 420)
    elif kind == "obra":                                      # far engines of a building site
        t = np.arange(n) / SR; e = sum(np.sin(2 * np.pi * f * t + 1.5 * np.sin(2 * np.pi * .4 * t)) for f in (47, 71, 94)).astype(np.float32)
        for c in (0, 1):
            x[:, c] = .5 * e + .5 * band(n, 80, 700) * slow(n, .8, .4, 1.1)
    elif kind == "gente":                                     # far crowd: many soft voices-like bands
        for c in (0, 1):
            x[:, c] = sum(band(n, f, f * 1.6) * slow(n, .22, 0, 1) ** 2 for f in (260, 420, 700, 1100))
    return fade(x[:, 0], 1.2, 1.2)[:, None] * [[1, 0]] + fade(x[:, 1], 1.2, 1.2)[:, None] * [[0, 1]]


def hit(kind):
    if kind == "boom":
        t = np.arange(int(3 * SR)) / SR; x = np.sin(2 * np.pi * (36 * t + 26 * (1 - np.exp(-t * 9)) / 9)) * np.exp(-t * 1.7) + .12 * band(len(t), 40, 500) * np.exp(-t * 6); return x.astype(np.float32) * .9
    if kind == "whoosh":
        n = int(1.1 * SR); e = np.sin(np.linspace(0, np.pi, n)) ** 3; return (band(n, 500, 3200) * e * .16).astype(np.float32)
    t = np.arange(int(.5 * SR)) / SR; return (np.sin(2 * np.pi * 880 * t) * np.exp(-t * 14) * .10 + np.sin(2 * np.pi * 1320 * t) * np.exp(-t * 18) * .05).astype(np.float32)   # tick


def bed(total, amb, hits, m=.030, a=.020, h=.30):
    out = music(total) * m; lv = {"rio": 1, "vento": .9, "aves": 1.1, "pedra": 1.3, "obra": 1, "gente": .8}
    for t0, t1, k in amb:
        x = place(k, t1 - t0); i = int(t0 * SR); x = x[:len(out) - i]; out[i:i + len(x)] += x * a * lv[k]
    for t, k in hits:
        x = hit(k); add(out, t, x, h)
    f = int(3 * SR); out[-f:] *= np.linspace(1, 0, f)[:, None]; return out.astype(np.float32)


if __name__ == "__main__":
    import sys, wave, time
    s = time.time(); x = bed(60, [(0, 12, "rio"), (12, 24, "aves"), (24, 34, "pedra"), (34, 45, "gente"), (45, 60, "vento")], [(5, "boom"), (20, "whoosh"), (30, "tick")])
    print(time.time() - s, x.shape, "rms dB", 20 * np.log10(np.sqrt((x ** 2).mean())), "peak", np.abs(x).max(), "nan", np.isnan(x).any())
