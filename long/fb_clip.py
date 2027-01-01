#!/usr/bin/env python3
"""30-40 s Facebook clip of a Seerah episode (Masab 29 Dec): big question in the first 2 s, answer at the end.
    python3 long/fb_clip.py EP.mp4 NN OUT.mp4 SLOT      SLOT = index in long/epNN.json "fb_clips":
      {"q": ["row 1", "row 2"], "beats": ["8.0", "8.1", ...], "caption": "first caption line", "kw": "a | b | c"}
"beats" = scene.beat numbers in the json, in story order; the last one must hold the answer.
No AI, no new voice: the script's beats are located in the finished episode by its pauses + picture changes."""
import json, os, re, subprocess, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import qcard


def align(video, scenes):
    beats = [(f"{i}.{k}", b["text"]) for i, s in enumerate(scenes) for k, b in enumerate(s["beats"])]
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", video, "-vf", "fps=10,scale=64:36,format=gray", "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
    v = np.frombuffer(raw, np.uint8).reshape(-1, 36, 64)[:, :26].astype(float)      # without the caption band
    d = np.zeros(len(v))
    for t in range(6, len(v) - 6):                                                  # how much the picture changes around t
        a, b = v[t - 6].ravel(), v[t + 6].ravel()
        d[t] = 1 - np.corrcoef(a, b)[0, 1] if a.std() > 1 and b.std() > 1 else 1
    err = subprocess.run(["ffmpeg", "-i", video, "-vn", "-af", "silencedetect=noise=-36dB:d=0.25", "-f", "null", "-"], capture_output=True, text=True).stderr
    sil = list(zip([float(x) for x in re.findall(r"silence_start: ([\d.]+)", err)], [float(x) for x in re.findall(r"silence_end: ([\d.]+)", err)]))
    T, n = len(v) / 10, np.array([len(x[1]) + 6 for x in beats], float)
    rate, K, J = T / n.sum(), len(beats) - 1, len(sil)
    chg = [max(d[max(0, int(s * 10) - 4):int(e * 10) + 5]) for s, e in sil]
    dp, bk, pt = np.full((K + 1, J + 1), 1e9), np.zeros((K + 1, J + 1), int), [0] + [(s + e) / 2 for s, e in sil]
    dp[0, 0] = 0
    for k in range(1, K + 1):
        ex = rate * n[k - 1]
        for j in range(k, J + 1):
            q0 = max(0, j - 14); pr = [dp[k - 1, q] + abs(pt[j] - pt[q] - ex) / ex * 4 for q in range(q0, j)]
            q = int(np.argmin(pr)); dp[k, j], bk[k, j] = pr[q] + 3 * (1 - min(1, chg[j - 1] / .35)), q0 + q
    ex = rate * n[K]; j = int(np.argmin([dp[K, j] + abs(T - pt[j] - ex) / ex * 4 for j in range(J + 1)])); cut = []
    for k in range(K, 0, -1):
        cut.append(j); j = bk[k, j]
    cut = cut[::-1]; out = {}
    for i, (name, text) in enumerate(beats):
        a, b = sil[cut[i - 1] - 1][1] if i else 0.0, sil[cut[i] - 1][0] if i < K else T
        out[name] = (a, b, len(text) / max(.1, b - a), chg[cut[i] - 1] if i < K else 1)
    return out


def main():
    src, ep, out, slot = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4])
    st = json.load(open(f"{HERE}/ep{ep}.json", encoding="utf-8")); c = st["fb_clips"][slot]
    al = align(src, st["scenes"]); usual = float(np.median([x[2] for x in al.values()]))
    for b in c["beats"]:
        a, e, r, g = al[b]; print("beat", b, round(a, 1), round(e, 1), "letters/s", round(r, 1), "picture change", round(g, 2))
        if not .65 * usual < r < 1.45 * usual or g < .2:
            raise SystemExit(f"beat {b}: place in the video not certain, no clip")
    piece, vf, af = [], [], []
    for k, b in enumerate(c["beats"]):
        a, e = al[b][:2]; nxt = min([x[0] for x in al.values() if x[0] > e - .01], default=e + 9)      # never into the next beat's words
        a, e = a - .06 if a > .1 else .15, min(e + (.22 if k < len(c["beats"]) - 1 else .5), max(e + .05, nxt - .12))
        L = e - a; piece.append(L); hold = max(.35 if k == 0 else 0, 1.2 - a)          # the episode opens from black and scenes fade in: hold the first full picture, voice untouched
        vf.append(f"[0:v]trim={a + hold:.3f}:{e:.3f},setpts=PTS-STARTPTS" + (f",tpad=start_duration={hold:.3f}:start_mode=clone" if hold else "") + f"[v{k}]")
        af.append(f"[0:a]atrim={a:.3f}:{e:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.03,afade=t=out:st={L - .06:.3f}:d=0.06[a{k}]")
    total, m = sum(piece), len(piece)
    if not 27 <= total <= 40:
        raise SystemExit(f"clip is {total:.1f} s, must be 27-40")
    wide = 1440 if any(st["scenes"][int(b.split('.')[0])].get("quran") for b in c["beats"]) else 1600      # an ayah on screen must fit whole
    h = qcard.card(c["q"], out + ".q.png", True); qcard.line(c["q"], out + ".l.png", True)
    fc = ";".join(vf + af) + ";" + "".join(f"[v{k}][a{k}]" for k in range(m)) + f"concat=n={m}:v=1:a=1[c][s];[c]split[x][y];" \
        "[x]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=30:2,eq=brightness=-0.12[bg];" \
        f"[y]scale={wide}:-2,crop=1080:ih[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2+60[z];" \
        f"[z][1:v]overlay=(W-w)/2:{int(330 - h / 2)}:enable='lt(t,2.4)'[u];[u][2:v]overlay=(W-w)/2:230:enable='gte(t,2.4)'[o]"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", src, "-i", out + ".q.png", "-i", out + ".l.png", "-filter_complex", fc, "-map", "[o]", "-map", "[s]",
                    "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-maxrate", "8M", "-bufsize", "16M", "-pix_fmt", "yuv420p", "-r", "30",
                    "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", out], check=True)
    # 1 Jan (Masab): low nasheed behind every clip; silent while the verse itself is read (card beat of a "quran" scene)
    import nasheed_bed
    quiet, t = [], 0
    for b, L in zip(c["beats"], piece):
        i, k = map(int, b.split(".")); sc = st["scenes"][i]
        if sc.get("quran") and (sc["beats"][k].get("visual") or {}).get("type") == "card":
            quiet.append((t, t + L - .1))
        t += L
    os.replace(out, out + ".voice.mp4"); nasheed_bed.add(out + ".voice.mp4", out, quiet); os.remove(out + ".voice.mp4")
    print("nasheed silent at", quiet)
    os.remove(out + ".q.png"); os.remove(out + ".l.png"); print("done", out, round(total, 1), "s")


if __name__ == "__main__":
    main()
