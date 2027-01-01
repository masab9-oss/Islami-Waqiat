"""Low nasheed behind the serious story videos (Masab 30 Dec): Us Din Kya Hua Tha, Zara Socho / Dimag Lagao. Not Sher Ki Adalat.
1 Jan (Masab): also the Islamic Waqiat page (Seerah clips) and their Instagram copies. There it goes silent while a verse of the Quran is read (quiet=...).
    nasheed_bed.py IN.mp4 OUT.mp4 [A-B ...]     A-B = seconds without nasheed; the picture is copied untouched, the voice stays as it is
The MP3 is licensed (aswati.co "Morning Serenity") and must NEVER be committed: this repo is public. It lives in the project files;
GitHub runs get a small copy from the secrets NASHEED_1, NASHEED_2 ... (base64 pieces of one Opus file).
Level Masab approved on "Abu ka Aakhri Khat": 12.5 dB under the voice, a little fuller in the pauses.
OUT carries the tag comment=nasheed; fb_shorts.py refuses a story-page video without it."""
import base64, os, subprocess, sys
import numpy as np
MP3 = os.environ.get("NASHEED", "/mnt/project-files/abu-ka-aakhri-khat/nasheed/aswati-Morning-Serenity.mp3")
S, UNDER, TAG = 48000, 12.5, "nasheed"
db = lambda q: 20 * np.log10(np.sqrt((q ** 2).mean()) + 1e-9)


def pcm(f):
    return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-vn", "-f", "f32le", "-ac", "1", "-ar", str(S), "-"],
                                        capture_output=True, check=True).stdout, np.float32).copy()


def smooth(x, w):
    """moving average with window w, same length as x (by FFT: np.convolve needs minutes here)"""
    n = len(x) + len(w) - 1; L = 1 << n.bit_length()
    y = np.fft.irfft(np.fft.rfft(x, L) * np.fft.rfft(w / w.sum(), L), L)
    return y[(len(w) - 1) // 2:][:len(x)].astype(np.float32)


def source():
    if os.path.exists(MP3):
        return MP3
    parts = []
    while os.environ.get(f"NASHEED_{len(parts) + 1}"):
        parts.append(os.environ[f"NASHEED_{len(parts) + 1}"].strip())
    if not parts:
        raise SystemExit("nasheed MP3 not found: " + MP3 + " and no NASHEED_1 secret")
    open("/tmp/nasheed.ogg", "wb").write(base64.b64decode("".join(parts)))
    return "/tmp/nasheed.ogg"


def mix(v, s, quiet=()):
    """voice v, nasheed s -> (mix, bed). The nasheed repeats with a 3 s crossfade when the video is longer than it."""
    s = s[int(.05 * S):int(43.2 * S)]; n, X = len(v), 3 * S
    w = np.sin(np.linspace(0, np.pi / 2, X)); step = len(s) - X; bed = np.zeros(n + 2 * len(s), np.float32); k = 0
    while k * step < n:
        y = s.copy(); y[-X:] *= w[::-1]
        if k: y[:X] *= w
        bed[k * step:k * step + len(s)] += y; k += 1
    bed = bed[:n]; a, z = int(.8 * S), int(2.5 * S)
    bed[:a] *= np.linspace(0, 1, a); bed[-z:] *= np.linspace(1, 0, z)
    act = smooth((abs(v) > .02).astype(np.float32), np.ones(S // 4)) > .1
    bed *= 10 ** ((db(v[act]) - UNDER - db(bed)) / 20)
    e = smooth(act[::4].astype(np.float32), np.hanning(S // 4)).repeat(4)[:n]
    bed *= 1.35 - .35 * np.pad(e, (0, n - len(e)), "edge")
    for q0, q1 in quiet:                    # silent from q0 to q1 seconds, 0.5 s fades outside it
        t = np.arange(n) / S
        bed *= np.clip(np.maximum(q0 - t, t - q1) / .5, 0, 1).astype(np.float32)
    m = v + bed; g = min(1, .95 / abs(m).max())
    print(f"voice {db(v[act]):.1f} dB, nasheed {db(bed[act]):.1f} dB, in pauses {db(bed[~act]):.1f} dB, gain {g:.2f}")
    return m * g, bed * g


def add(src, out, quiet=()):
    m, _ = mix(pcm(src), pcm(source()), quiet)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", src, "-f", "f32le", "-ar", str(S), "-ac", "1", "-i", "-", "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-metadata", "comment=" + TAG, "-movflags", "+faststart", out],
                   input=m.astype(np.float32).tobytes(), check=True)


def has(f):
    t = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format_tags=comment", "-of", "csv=p=0", f], capture_output=True, text=True).stdout
    return t.strip() == TAG


if __name__ == "__main__":
    add(*sys.argv[1:3], [tuple(map(float, x.split("-"))) for x in sys.argv[3:]])
