"""Self-made sound effects (numpy synth, no copyright): wind, run, walk, snore, birds, win, whoosh.
Rule (Masab 20 Dec): every action on screen must have its matching sound."""
import numpy as np

SR = 24000
rng = np.random.default_rng(3)


def _bp(x, lo, hi):
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    X[(f < lo) | (f > hi)] = 0
    return np.fft.irfft(X, len(x)).astype(np.float32)


def _n(x):
    return (x / (np.abs(x).max() + 1e-9)).astype(np.float32)


def wind(n):
    t = np.arange(n) / SR
    a = _n(_bp(rng.normal(0, 1, n), 200, 1300))
    b = _n(_bp(rng.normal(0, 1, n), 1200, 4000))
    gust = 0.55 + 0.45 * np.sin(2 * np.pi * 0.37 * t + 1) * np.sin(2 * np.pi * 0.11 * t + 0.5)
    return _n(a * gust + 0.45 * b * gust ** 3)


def _thump(dur, f0, noise):
    t = np.arange(int(SR * dur)) / SR
    return (np.sin(2 * np.pi * f0 * t * (1 - t * 2.5)) * np.exp(-t * 40)
            + noise * rng.normal(0, 1, len(t)) * np.exp(-t * 70)).astype(np.float32)


def _steps(n, rate, f0, noise):
    out = np.zeros(n, np.float32)
    k = _thump(0.14, f0, noise)
    step = int(SR / rate)
    for i in range(0, max(0, n - len(k)), step):
        out[i:i + len(k)] += k * (0.75 + 0.5 * rng.random())
    return _n(out)


def run(n):      # fast light paw patter + rushing air
    return _n(_steps(n, 7.5, 150, 0.6) + 0.35 * wind(n))


def walk(n):     # slow heavy soft steps
    return _steps(n, 1.6, 75, 0.25)


def snore(n):
    t = np.arange(n) / SR
    cyc = (t % 2.8) / 2.8
    env = np.where(cyc < 0.45, np.sin(np.pi * cyc / 0.45), 0) ** 2
    buzz = np.sign(np.sin(2 * np.pi * 62 * t)) * 0.5 + _bp(rng.normal(0, 1, n), 100, 700) * 4
    exhale = np.where((cyc > 0.55) & (cyc < 0.9), np.sin(np.pi * (cyc - 0.55) / 0.35), 0) ** 2
    return _n(_bp(buzz, 50, 900) * env + 0.5 * _n(_bp(rng.normal(0, 1, n), 300, 2000)) * exhale)


def birds(n):
    out = np.zeros(n, np.float32)
    i = int(SR * 0.3)
    while i < n - SR:
        f0 = rng.uniform(2600, 4200)
        for c in range(rng.integers(2, 5)):
            d = int(SR * rng.uniform(0.05, 0.11))
            t = np.arange(d) / SR
            sweep = f0 * (1 + 0.35 * np.sin(np.pi * t / t[-1]))
            out[i:i + d] += np.sin(2 * np.pi * np.cumsum(sweep) / SR) * np.sin(np.pi * t / t[-1])
            i += d + int(SR * 0.04)
        i += int(SR * rng.uniform(0.8, 2.5))
    return _n(out)


def win(n):      # bell + small happy arpeggio at the start
    out = np.zeros(n, np.float32)
    for j, f in enumerate((523.3, 659.3, 784.0, 1046.5)):
        s = int(SR * 0.13 * j)
        t = np.arange(min(n - s, SR * 2)) / SR
        out[s:s + len(t)] += (np.sin(2 * np.pi * f * t) + 0.4 * np.sin(4 * np.pi * f * t)) * np.exp(-t * 3)
    return _n(out)


def whoosh(n):
    t = np.arange(n) / SR
    env = np.exp(-((t - 0.35) / 0.18) ** 2)
    return _n(_bp(rng.normal(0, 1, n), 400, 3000) * env)


FX = {"wind": wind, "run": run, "walk": walk, "snore": snore, "birds": birds, "win": win, "whoosh": whoosh}


def mix(n, segs, segments, ambient=None):
    """Return an sfx track of length n. Each segment may have "sfx": [[name, volume], ...];
    a segment with "wind": 1 always gets wind. ambient = [[name, volume]] for the whole video."""
    out = np.zeros(n, np.float32)
    for (a, b), sg in zip(segs, segments):
        items = list(sg.get("sfx", []))
        if sg.get("wind") and not any(x[0] == "wind" for x in items):
            items.append(["wind", 0.4])
        for it in items:
            name, vol = it[0], it[1]
            s = max(0, int((a - 0.35) * SR))
            e = min(n, int((b + 0.45) * SR)) if name != "win" else min(n, s + SR * 3)
            if len(it) > 2:                       # only the first part of the line (fraction)
                e = s + int((e - s) * it[2])
            if name == "whoosh":
                e = min(n, s + SR)
            L = e - s
            if L <= 0:
                continue
            x = FX[name](L) * vol
            f = min(L // 3, int(SR * 0.3))
            if name not in ("win", "whoosh") and f > 0:
                x[:f] *= np.linspace(0, 1, f)
                x[-f:] *= np.linspace(1, 0, f)
            out[s:e] += x
    for name, vol in (ambient or []):
        out += FX[name](n) * vol
    return out


# ---- more effects for AI-picture kahaniyan ----
def caw(n):
    out = np.zeros(n, np.float32)
    for st in (0.15, 0.75):
        s = int(SR * st)
        d = int(SR * 0.38)
        if s + d > n:
            break
        t = np.arange(d) / SR
        f = 560 * (1 - 0.25 * t / t[-1]) * (1 + 0.03 * np.sin(2 * np.pi * 28 * t))
        ph = 2 * np.pi * np.cumsum(f) / SR
        x = sum(np.sin(k * ph) / k for k in range(1, 14)) + 0.4 * rng.normal(0, 1, d)
        x = _bp(x.astype(np.float32), 700, 3200)
        env = np.minimum(1, t / 0.02) * np.exp(-t * 4)
        out[s:s + d] += _n(x) * env
    return _n(out)


def plop(n):
    out = np.zeros(n, np.float32)
    i = int(SR * 0.2)
    while i < n - SR // 3:
        d = int(SR * 0.09)
        t = np.arange(d) / SR
        drop = np.sin(2 * np.pi * np.cumsum(1100 - 7000 * t) / SR) * np.exp(-t * 35)
        out[i:i + d] += drop
        d2 = int(SR * 0.22)
        t2 = np.arange(d2) / SR
        out[i + d // 2:i + d // 2 + d2] += 0.5 * _bp(rng.normal(0, 1, d2), 1500, 6000) * np.exp(-t2 * 18)
        i += int(SR * rng.uniform(0.55, 0.9))
    return _n(out)


def lock(n):     # key rattles into an old lock, turns with two metal clicks
    out = np.zeros(n, np.float32)
    for at, vol, ring in ((0.30, 0.25, 90), (0.38, 0.2, 90), (0.47, 0.3, 80), (0.85, 0.9, 40), (1.10, 1.0, 28)):
        i, d = int(SR * at), int(SR * 0.16)
        if i + d >= n:
            break
        t = np.arange(d) / SR
        tone = sum(np.sin(2 * np.pi * f * t) for f in (1900, 2750, 4300)) / 3
        out[i:i + d] += vol * (0.6 * tone + 0.8 * _bp(rng.normal(0, 1, d), 900, 6000) / 0.5) * np.exp(-t * ring)
    return _n(out)


def flap(n):
    t = np.arange(n) / SR
    env = (0.5 + 0.5 * np.sin(2 * np.pi * 7.5 * t)) ** 3
    return _n(_bp(rng.normal(0, 1, n), 250, 1800) * env)


def heartbeat(n):
    out = np.zeros(n, np.float32)
    for i in range(0, n - SR // 2, int(SR * 1.05)):
        for off, v in ((0, 1.0), (0.27, 0.7)):
            k = _thump(0.16, 55, 0.05) * v
            j = i + int(SR * off)
            out[j:j + len(k)] += k
    return _n(out)


def chicks(n):
    out = np.zeros(n, np.float32)
    i = int(SR * 0.1)
    while i < n - SR // 2:
        d = int(SR * rng.uniform(0.04, 0.07))
        t = np.arange(d) / SR
        f = rng.uniform(4200, 5600) * (1 + 0.25 * t / t[-1])
        out[i:i + d] += np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / t[-1])
        i += d + int(SR * rng.uniform(0.05, 0.35))
    return _n(out)


def crickets(n):
    t = np.arange(n) / SR
    gate = ((t * 32) % 1 < 0.5) * ((t % 0.9) < 0.35)
    return _n(np.sin(2 * np.pi * 4600 * t) * gate * 0.6)


FX.update({"caw": caw, "plop": plop, "flap": flap, "heartbeat": heartbeat, "chicks": chicks, "crickets": crickets})


def boom(n):     # cinematic low hit at the start
    out = np.zeros(n, np.float32)
    d = min(n, int(SR * 2.5))
    t = np.arange(d) / SR
    out[:d] = (np.sin(2 * np.pi * 48 * t * (1 - 0.15 * t)) * np.exp(-t * 1.6)
               + 0.5 * _bp(rng.normal(0, 1, d), 30, 300) * np.exp(-t * 4))
    return _n(out)


def drone(n):    # soft self-made background pad (no music copyright)
    t = np.arange(n) / SR
    x = sum(np.sin(2 * np.pi * f * t + p) * (0.6 + 0.4 * np.sin(2 * np.pi * l * t))
            for f, p, l in ((110, 0, 0.05), (164.8, 1, 0.07), (220, 2, 0.04), (329.6, 3, 0.09)))
    return _n(_bp(x.astype(np.float32) + 0.2 * rng.normal(0, 1, n).astype(np.float32), 60, 1200))


FX.update({"boom": boom, "drone": drone})
FX["lock"] = lock
