"""Save ki hui Charon awaz ke ek hisse mein jo line(s) missing hain sirf wohi nayi bana kar jor do (24 Dec, Masab:
"sirf missing line aaj wali Charon awaz se bana ke jor do"). Baqi awaz bilkul wahi.

python long/patch_part.py long/ep09.json <part 0-based> <beat,beat (1-based inside part)>
 - Whisper se pata karta hai ke missing lines se pehle wali line kahan khatam aur baad wali kahan shuru hoti hai
 - missing lines gemini-3.8 Charon (apni alag had, Seerah episode keys nahi) se, Whisper check ke saath
 - awaz ki loudness purane hisse jaisi, jor par chhoti khamoshi
 - nayi file usi cache naam par (purani .orig.flac ban kar rehti hai)
"""
import base64, hashlib, json, os, re, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path[:0] = [ROOT, HERE, os.path.join(ROOT, "kahani")]
import gemini_tts  # noqa: E402
import build_from_library as B  # noqa: E402
import one_take  # noqa: E402

SR = 24000


def groups(ep):
    beats = [b for s in ep["scenes"] for b in s["beats"]]
    sc = [si for si, s_ in enumerate(ep["scenes"]) for _ in s_["beats"]]
    out, cur = [], []
    for i, _ in enumerate(beats):
        cur.append(i)
        if sum(len(beats[k]["text"]) for k in cur) > 1300 and (i + 1 == len(beats) or sc[i + 1] != sc[i]):
            out.append(cur); cur = []
    if cur:
        out.append(cur)
    return [[beats[k]["text"] for k in g] for g in out]


def run(*a):
    subprocess.run(a, check=True)


def loud(path):
    r = subprocess.run(["ffmpeg", "-i", path, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r)[-1])


def line_spans(words, texts):
    """har line ka (pehle harf ka waqt, aakhri harf ka waqt) ya None, Whisper ke alfaaz se"""
    import difflib
    heard, times = "", []
    for w, a, b in words:
        n = one_take.norm(w)
        heard += n
        times += [(a, b)] * len(n)
    norm = [one_take.norm(t) for t in texts]
    script = "".join(norm)
    m = [None] * len(script)
    for a, b, size in difflib.SequenceMatcher(None, script, heard, autojunk=False).get_matching_blocks():
        for k in range(size):
            m[a + k] = b + k
    spans, s0 = [], 0
    for n in norm:
        idx = [m[k] for k in range(s0, s0 + len(n)) if m[k] is not None]
        cov = len(idx) / max(1, len(n))
        spans.append((times[idx[0]][0], times[idx[-1]][1], cov) if idx and cov >= 0.55 else None)
        s0 += len(n)
    return spans


def main(ep_path, part, miss):
    ep = json.load(open(ep_path, encoding="utf-8"))
    texts = groups(ep)[part]
    miss = [int(x) - 1 for x in miss.split(",")]
    cache = B._cache_path("\n\n".join(texts), "gemini-2.5-flash-preview-tts")
    orig = cache.replace(".flac", ".orig.flac")
    src = orig if os.path.exists(orig) else cache      # dobara chale to hamesha asal se
    assert os.path.exists(src), src
    run("ffmpeg", "-y", "-v", "error", "-i", src, "-ar", str(SR), "-ac", "1", "/tmp/part.wav")
    words = one_take.hear("/tmp/part.wav")
    sp = line_spans(words, texts)
    for i, s in enumerate(sp):
        print(f"line {i + 1}: {s}  {texts[i][:50]}", flush=True)
    a, b = miss[0] - 1, miss[-1] + 1
    if sp[a] is None or (b < len(texts) and sp[b] is None):
        raise SystemExit("missing lines ke aas paas wali lines bhi nahi milin: jorna mehfooz nahi")
    if any(sp[i] is not None for i in miss):
        print("NOTE: kuch 'missing' line Whisper ko suni di:", [i + 1 for i in miss if sp[i]], flush=True)
    for w, x, y in words:
        if sp[a][0] - 2 <= x <= (sp[b][1] if b < len(texts) and sp[b] else x + 1):
            print(f"  {x:7.2f}-{y:7.2f} {w}", flush=True)
    # 24 Dec: Whisper ne pichli line ka hissa garbled awaz tak khench diya tha (15 s / 73 harf). Asal khatma =
    # line ke aakhri alfaaz jahan sunai diye.
    import difflib
    tw = [one_take.norm(x) for x in texts[a].split() if one_take.norm(x)]
    a_end, best = sp[a][1], None
    inside = [(k, w, x, y) for k, (w, x, y) in enumerate(words) if sp[a][0] - 0.1 <= x <= sp[a][1]]
    for k, w, x, y in inside:
        n = one_take.norm(w)
        if n and max(difflib.SequenceMatcher(None, n, t).ratio() for t in tw[-3:]) >= 0.75:
            best = min(y, x + 0.7)   # Whisper aakhri lafz ko khamoshi/garbled hisse tak khench deta hai (118.7-127 s)
    if best:
        a_end = best
    letters = len(one_take.norm(texts[a]))
    pace = [(s[1] - s[0]) / max(1, len(one_take.norm(t))) for s, t in zip(sp, texts) if s]
    med = sorted(pace)[len(pace) // 2]
    r = (a_end - sp[a][0]) / letters / med
    print(f"line {a + 1} asal khatma {a_end:.2f} (pehle {sp[a][1]:.2f}), pace {r:.2f}x", flush=True)
    if not 0.6 <= r <= 1.6:
        raise SystemExit("pichli line ka khatma theek nahi mila: jorna mehfooz nahi")
    t_end = a_end + 0.25
    t_start = (sp[b][0] - 0.25) if b < len(texts) else None
    between = [w for w, x, y in words if t_end - 0.25 < x and (t_start is None or y < t_start + 0.25)]
    print("beech mein suna gaya:", " ".join(between) or "-", flush=True)

    new_text = "\n\n".join(texts[i] for i in miss)
    style = gemini_tts.STYLE.split(" Read the closing")[0].strip() + " Calm, serious, slow."
    got = None
    for model in one_take.MODELS:
        for attempt in range(3):
            try:
                pcm = one_take.request(model, new_text, style)
            except Exception as e:  # noqa: BLE001
                print("tts", model, attempt + 1, str(e)[:150], flush=True); time.sleep(25); continue
            open("/tmp/new.pcm", "wb").write(pcm)
            run("ffmpeg", "-y", "-v", "error", "-f", "s16le", "-ar", str(SR), "-ac", "1", "-i", "/tmp/new.pcm",
                "-af", "silenceremove=start_periods=1:start_threshold=-40dB,areverse,"
                       "silenceremove=start_periods=1:start_threshold=-40dB,areverse", "/tmp/new.wav")
            chk = line_spans(one_take.hear("/tmp/new.wav"), [texts[i] for i in miss])
            print(model, "nayi line check:", chk, flush=True)
            if all(c is not None and c[2] >= 0.8 for c in chk):
                got = model; break
        if got:
            break
    if not got:
        raise SystemExit("nayi line sahi nahi bani (had khatam ya Whisper ne poori nahi suni)")
    gain = loud("/tmp/part.wav") - loud("/tmp/new.wav")
    run("ffmpeg", "-y", "-v", "error", "-i", "/tmp/new.wav", "-af", f"volume={gain:.2f}dB", "/tmp/new_l.wav")
    pieces = [("/tmp/part.wav", 0, t_end), ("sil", 0.9, None), ("/tmp/new_l.wav", 0, None), ("sil", 0.9, None)]
    if t_start is not None:
        pieces.append(("/tmp/part.wav", t_start, None))
    ins, filt = [], []
    for k, (f, s, e) in enumerate(pieces):
        if f == "sil":
            ins += ["-f", "lavfi", "-t", str(s), "-i", f"anullsrc=r={SR}:cl=mono"]
        else:
            ins += ["-ss", str(s)] + (["-t", str(e - s)] if e else []) + ["-i", f]
        filt.append(f"[{k}:a]aformat=sample_rates={SR}:channel_layouts=mono[p{k}]")
    filt = ";".join(filt) + ";" + "".join(f"[p{k}]" for k in range(len(pieces))) + f"concat=n={len(pieces)}:v=0:a=1[o]"
    run("ffmpeg", "-y", "-v", "error", *ins, "-filter_complex", filt, "-map", "[o]", "/tmp/patched.wav")
    if not os.path.exists(orig):
        os.replace(cache, orig)
    run("ffmpeg", "-y", "-v", "error", "-i", "/tmp/patched.wav", cache)
    print(f"PATCHED {os.path.basename(cache)}: {', '.join(str(i + 1) for i in miss)} nayi ({got}), gain {gain:+.1f} dB", flush=True)
    # poora hissa dobara suno: ab har line honi chahiye
    bad = [i + 1 for i, s in enumerate(line_spans(one_take.hear(cache), texts)) if s is None]
    if bad:
        raise SystemExit(f"jorne ke baad bhi lines nahi suni gayin: {bad}")
    print("PART OK: har line suni gayi", flush=True)


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]), sys.argv[3])
