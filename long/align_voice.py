"""Place the clean (no-nasheed) voice exactly where the same voice sits in the old video's audio.
Works even when the old video had gaps cut out (ep_trim) or other small timing changes:
every speech piece of the clean voice is found in the old audio by cross-correlation (same
Charon voice samples, nasheed only adds noise) and pasted at that time. Video is never touched.
Usage: python long/align_voice.py clean_audio_or_video old_video out.wav
Exit 1 (and writes nothing) if any piece can't be found with confidence."""
import subprocess, sys
import numpy as np

SR, LO = 48000, 8000
DEC = SR // LO


def load(p):
    pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-vn", "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(pcm, np.int16).astype(np.float32) / 32768


def low(x):
    n = len(x) // DEC
    return x[:n * DEC].reshape(n, DEC).mean(1)


def islands(x):
    fr = int(0.02 * SR); n = len(x) // fr
    db = 20 * np.log10(np.sqrt((x[:n * fr].reshape(n, fr) ** 2).mean(1)) + 1e-9)
    on = db > max(db.max() - 45, -60)
    segs, i = [], 0
    while i < n:
        if on[i]:
            j = i
            while j < n and on[j]: j += 1
            segs.append([i, j]); i = j
        else:
            i += 1
    merged = []
    for s, e in segs:   # pauses < 0.3 s stay inside one piece
        if merged and s - merged[-1][1] < 15: merged[-1][1] = e
        else: merged.append([s, e])
    pad = 3
    return [(max(0, s - pad) * fr, min(len(x), (e + pad) * fr)) for s, e in merged if e - s >= 5]


def find(piece, hay):
    """best offset of piece in hay (both low-rate), normalized correlation score"""
    m = len(piece)
    if len(hay) < m: return 0, 0.0
    L = 1 << int(np.ceil(np.log2(len(hay) + m)))
    c = np.fft.irfft(np.fft.rfft(hay, L) * np.conj(np.fft.rfft(piece, L)), L)[:len(hay) - m + 1]
    e = np.concatenate([[0], np.cumsum(hay.astype(np.float64) ** 2)])
    win = np.sqrt(np.maximum(e[m:] - e[:-m], 1e-12))
    sc = c / (win * np.sqrt((piece.astype(np.float64) ** 2).sum()) + 1e-12)
    k = int(np.argmax(sc))
    return k, float(sc[k])


def main():
    clean, old, out = sys.argv[1:4]
    c, o = load(clean), load(old)
    cl, ol = low(c), low(o)
    res = np.zeros(len(o), np.float32)
    shift, scores, SEARCH = 0, [], 12 * LO
    for s, e in islands(c):
        sl, el = s // DEC, e // DEC
        est = sl + shift
        a = max(0, est - SEARCH); b = min(len(ol), est + (el - sl) + SEARCH)
        k, sc = find(cl[sl:el], ol[a:b])
        scores.append(sc)
        if sc < 0.5:
            print(f"piece at {s / SR:.1f}s not found (score {sc:.2f})"); sys.exit(1)
        shift = a + k - sl
        off = (a + k) * DEC
        piece = c[s:e][:max(0, len(res) - off)]
        res[off:off + len(piece)] = np.where(np.abs(piece) > np.abs(res[off:off + len(piece)]), piece,
                                             res[off:off + len(piece)])
    print(f"pieces {len(scores)}, min score {min(scores):.2f}, median {np.median(scores):.2f}, "
          f"final shift {shift / LO:+.2f}s, clean {len(c) / SR:.2f}s -> old {len(o) / SR:.2f}s")
    pcm = (np.clip(res, -1, 1) * 32767).astype(np.int16).tobytes()
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", str(SR), "-ac", "1", "-i", "-", out],
                   input=pcm, check=True)


if __name__ == "__main__":
    main()
