#!/usr/bin/env python3
"""Anbiya qissa Short ka ALAG Facebook reel (23 Dec, Masab OK). YouTube Short bilkul wahi rehta hai.

FB par 45-55 s reels behtar chalti hain (54-73 s Anbiya reels kamzor). Is liye:
 - sab se dramatic lamha (teaser) pehle second se, phir qissa shuru se
 - aakhri "like/subscribe" wala jumla nahi, zarurat ho to 1-2 ghair zaroori jumle nikaal kar <= 55 s
 - upar bara peela sawal (hook), beech mein subtitles
 - KOI NAYI AWAZ NAHI: make.py ki wahi awaz (voice.mp3) jumlon ki khamoshi par kaati jati hai
Jumle AI (sirf text) chunta hai; doosra AI check karta hai ke chhota qissa sahi aur samajh mein aane wala hai.
Koi bhi shart poori na ho -> exit 1, aur make.yml purani (poori) video hi FB par bhejta hai.

python fb_anbiya.py <src_dir> <out.mp4>   (src_dir = make.py ka /tmp/fb_src: bg.mp4, voice.mp3, info.json)
"""
import json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "trends"))
import make  # noqa: E402  (chunks, ts, W, H, URDU_FONT)

MAX_LEN, MIN_LEN, TEASER_MAX = 39.5, 28.0, 7.0   # 29 Dec (Masab): 30-40 s


def dur(p):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                          "-of", "csv=p=0", p]).decode().strip())


def sentences(script):
    return [p.strip() for p in re.split(r"(?<=[۔؟!])\s+", script) if p.strip()]


def silences(voice):
    r = subprocess.run(["ffmpeg", "-v", "info", "-i", voice, "-af", "silencedetect=n=-35dB:d=0.22", "-f", "null", "-"],
                       capture_output=True, text=True)
    st = [float(x) for x in re.findall(r"silence_start: ([0-9.]+)", r.stderr)]
    en = [float(x) for x in re.findall(r"silence_end: ([0-9.]+)", r.stderr)]
    return [((a + b) / 2, b - a) for a, b in zip(st, en)]


def units(script, voice):
    """Jumle + un ka asal waqt awaz mein. Har rumuz-e-auqaf (، ۔ ؟ : !) par TTS aksar rukta hai: in seemaon ko
    awaz ki khamoshiyon se tarteeb-war milaya jata hai (DP, harfon ki lambai se andaza). Jis jumle ka aakhir kisi
    khamoshi se na mile, woh agle jumle se jud jata hai (beech lafz mein kabhi nahi kaatna)."""
    total = dur(voice)
    sil = [s for s in silences(voice) if 0.3 < s[0] < total - 0.3]
    parts = re.split(r"(?<=[،,۔؟!:])\s+", script.strip())
    wts, cum, kinds = [], [], []
    for p_ in parts:
        wts.append(len(p_.replace(" ", "")))
        cum.append(sum(wts))
        kinds.append("end" if p_[-1:] in "۔؟!" else "mid")
    K, J = len(parts) - 1, len(sil)            # aakhri hissa = awaz ka khatma
    rate = total / cum[-1]
    INF = float("inf")
    # dp[k][j]: seema k khamoshi j par; -1 = shuru (0 s)
    dp = {(-1, -1): (0.0, None)}
    pt = lambda j: 0.0 if j < 0 else sil[j][0]  # noqa: E731
    pw = lambda k: 0.0 if k < 0 else cum[k]  # noqa: E731
    skip_b = lambda k0, k1: sum(2.5 if kinds[i] == "end" else 0.5 for i in range(k0 + 1, k1))  # noqa: E731
    skip_s = lambda j0, j1: sum(0.3 + (1.2 if sil[i][1] > 0.6 else 0) for i in range(j0 + 1, j1))  # noqa: E731
    for k in range(K):
        for j in range(J):
            best = (INF, None)
            for (k0, j0), (c0, _) in list(dp.items()):
                if k0 >= k or j0 >= j:
                    continue
                exp = rate * (pw(k) - pw(k0))
                c = c0 + abs((pt(j) - pt(j0)) - exp) / max(exp, 1.0) * 3 + skip_b(k0, k) + skip_s(j0, j)
                if c < best[0]:
                    best = (c, (k0, j0))
            dp[(k, j)] = best
    end = (INF, None)
    for (k0, j0), (c0, _) in dp.items():
        exp = rate * (cum[-1] - pw(k0))
        c = c0 + abs((total - pt(j0)) - exp) / max(exp, 1.0) * 3 + skip_b(k0, K) + skip_s(j0, J)
        if c < end[0]:
            end = (c, (k0, j0))
    at, node = {}, end[1]
    while node and node != (-1, -1):
        at[node[0]] = sil[node[1]][0]
        node = dp[node][1]
    out, t0, txt = [], 0.0, []
    for k, p_ in enumerate(parts):
        txt.append(p_)
        if k == K:
            out.append({"text": " ".join(txt), "s": t0, "e": total})
        elif kinds[k] == "end" and k in at:
            out.append({"text": " ".join(txt), "s": t0, "e": at[k]})
            t0, txt = at[k], []
    for u in out:
        u["d"] = round(u["e"] - u["s"], 2)
    return out


PICK = """You edit a short Urdu Islamic story video for a Facebook Reel. The voice is already recorded; you can only
reuse whole sentences (units). Numbered units with seconds:
{units}

Units marked CTA are always removed. Choose:
1. "teaser": ONE unit index that is the most dramatic / emotional / surprising moment (a tense moment, NOT the outcome: it must not give away how the story ends or the answer to the title question), shown FIRST
   as a cold open, then the story plays from the beginning. It must be at most {tmax:.0f} s and make sense on its own.
2. "drop": story units to leave out so that teaser + remaining story is {mn:.0f}-{mx:.0f} s. Drop as little as possible
   (none if it already fits). Never drop the first story unit, the climax, the ending/lesson, names, who did what,
   any Quran/Hadith words, or anything later sentences depend on. Only drop repetition or side detail.
Answer only JSON: {{"teaser": <int>, "drop": [<int>...]}}"""

CHECK = """Original Urdu Islamic story:
{orig}

Shortened version for a reel (first line is a cold-open preview of a later moment, then the story from the start):
{short}

Is the shortened version still accurate (nothing changed in meaning, no wrong attribution, no missing step that
makes it confusing or misleading) and easy to follow? Answer only JSON: {{"ok": true/false, "problem": "<max 15 words>"}}"""


def ask(prompt):
    """24 Dec: pehla asli run 18 min LLM ke intezar mein phans kar job timeout se mar gaya. Ab sirf tez raaste,
    har ek par chhota waqt; Gemini sirf ek key, ek koshish (us ke 429 par 20 s neend wala raasta nahi)."""
    import scout
    import time as _t
    def gem(p):
        k = os.environ.get("GEMINI_KEY", "").strip()
        if not k:
            return ""
        try:
            r = scout._post(f"https://generativelanguage.googleapis.com/v1beta/models/gemini-flash-latest:generateContent?key={k}",
                            {"contents": [{"parts": [{"text": p}]}]}, {}, timeout=40)
            return r["candidates"][0]["content"]["parts"][0]["text"]
        except Exception as e:  # noqa: BLE001
            print("gemini", str(e)[:80]); return ""
    for name, fn in (("groq", scout._groq), ("cf", scout._cf), ("gemini", gem)):
        t0 = _t.time()
        j = scout._json(fn(prompt), "{")
        print(f"  {name}: {'JSON' if isinstance(j, dict) else 'nahi'} ({_t.time() - t0:.0f}s)", flush=True)
        if isinstance(j, dict):
            return j
    return None


def plan(us, cta_i):
    story = [i for i in range(len(us)) if i not in cta_i]
    lines = "\n".join(f"{i}. ({us[i]['d']:.1f}s){' CTA' if i in cta_i else ''} {us[i]['text']}" for i in range(len(us)))
    orig = " ".join(us[i]["text"] for i in story)
    for _ in range(2):
        j = ask(PICK.format(units=lines, tmax=TEASER_MAX, mn=30, mx=MAX_LEN))
        print("AI pick:", j)
        try:
            t, drop = int(j["teaser"]), {int(x) for x in j.get("drop", [])}
        except Exception:  # noqa: BLE001
            continue
        keep = [i for i in story if i not in drop]
        if t not in story or us[t]["d"] > TEASER_MAX or t == story[0] or not keep or keep[0] != story[0] \
                or keep[-1] != story[-1] or t not in keep:
            print("pick rules ke khilaf, dobara")
            continue
        tot = us[t]["d"] + sum(us[i]["d"] for i in keep)
        if not MIN_LEN <= tot <= MAX_LEN:
            print(f"lambai {tot:.1f}s, dobara")
            continue
        short = us[t]["text"] + "\n" + " ".join(us[i]["text"] for i in keep)
        c = ask(CHECK.format(orig=orig, short=short))
        print("AI check:", c)
        if isinstance(c, dict) and c.get("ok") is True:
            return t, keep, tot
    return None


def render(src, us, t, keep, hook, per, out):
    pieces = [t] + keep
    vf, af, ass_rows, cur = [], [], [], 0.0
    bounds = [per * n for n in range(1, 40)]
    for k, i in enumerate(pieces):
        s, e = us[i]["s"], us[i]["e"]
        vs = s
        if k == 0:   # pehla frame kabhi tasveer badalne wale andhere fade par na ho (fb_gate)
            for b in bounds:   # shuru ke 1.3 s mein koi fade na aaye
                if vs - 0.45 < b < vs + 1.3:
                    vs = b + 0.5
        d = e - s
        vf.append(f"[0:v]trim=start={vs:.3f}:duration={d:.3f},setpts=PTS-STARTPTS[v{k}]")
        af.append(f"[1:a]atrim=start={s:.3f}:end={e:.3f},asetpts=PTS-STARTPTS,"
                  f"afade=t=in:d=0.04,afade=t=out:st={max(d - 0.08, 0):.3f}:d=0.08[a{k}]")
        cl = make.chunks(us[i]["text"])
        wts = [len(c.replace(" ", "")) + 6 for c in cl]
        sc = d / sum(wts)
        tt = cur
        for c, w_ in zip(cl, wts):
            ass_rows.append(f"Dialogue: 1,{make.ts(tt)},{make.ts(tt + w_ * sc)},Sub,,0,0,0,,{{\\fad(120,80)}}{c}")
            tt += w_ * sc
        cur += d
    ass = os.path.join(src, "fb.ass")
    hk = hook.replace("{", "").replace("}", "")
    open(ass, "w", encoding="utf-8").write(f"""[Script Info]
ScriptType: v4.00+
PlayResX: {make.W}
PlayResY: {make.H}
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Sub,{make.URDU_FONT},78,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,1,0,0,0,100,100,0,0,1,5,2,5,70,70,0,1
Style: Q,{make.URDU_FONT},86,&H0000FFFF,&H0000FFFF,&H00000000,&HC8000000,1,0,0,0,100,100,0,0,1,7,3,8,60,60,230,1
Style: End,{make.URDU_FONT},70,&H0000FFFF,&H0000FFFF,&H00000000,&HC8000000,1,0,0,0,100,100,0,0,1,5,2,2,60,60,260,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
Dialogue: 2,{make.ts(0)},{make.ts(2.4)},Q,,0,0,0,,{{\\fscx135\\fscy135}}{hk}
Dialogue: 2,{make.ts(2.4)},{make.ts(cur)},Q,,0,0,0,,{hk}
""" + "\n".join(ass_rows) + "\n")
    n = len(pieces)
    from logo import make_logo
    logo = make_logo("islami", os.path.join(src, "logo.png"))
    filt = ";".join(vf + af) + ";" + "".join(f"[v{k}][a{k}]" for k in range(n)) + \
        f"concat=n={n}:v=1:a=1[cv][ca];[cv]ass={ass}[sv];[2:v]format=rgba[lg];[sv][lg]overlay=40:60,eq=brightness='0.16*max(0\\,1-t/1.5)':eval=frame[v]"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", os.path.join(src, "bg.mp4"), "-i", os.path.join(src, "voice.mp3"),
                    "-i", logo,
                    "-filter_complex", filt, "-map", "[v]", "-map", "[ca]", "-c:v", "libx264", "-preset", "veryfast",
                    "-crf", "21", "-pix_fmt", "yuv420p", "-r", "30", "-c:a", "aac", "-b:a", "160k", "-ar", "44100",
                    "-ac", "2", "-movflags", "+faststart", out], check=True)
    return cur


def main(src, out):
    info = json.load(open(os.path.join(src, "info.json"), encoding="utf-8"))
    us = units(info["script"], os.path.join(src, "voice.mp3"))
    for i, u in enumerate(us):
        print(f"{i}: {u['s']:.2f}-{u['e']:.2f} ({u['d']}s) {u['text'][:60]}")
    cta_i = {len(us) - 1} if us and us[-1]["text"].strip() == info["cta"].strip() else set()
    if not cta_i or len(us) < 4:
        print("CTA alag jumla nahi mila (awaz/jumle match nahi): purani video hi"); return 1
    p = plan(us, cta_i)
    if not p:
        print("AI se sahi chhota qissa nahi bana: purani video hi"); return 1
    t, keep, tot = p
    hook = (info.get("hook") or "").strip() or info["title"]
    got = render(src, us, t, keep, hook, info.get("per", 4.0), out)
    real = dur(out)
    print(f"FB reel: {real:.1f}s (andaza {tot:.1f}), teaser {t}, rakhe {keep}")
    if not MIN_LEN - 1 <= real <= MAX_LEN + 1:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2]))
