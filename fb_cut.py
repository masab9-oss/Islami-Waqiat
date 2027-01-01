"""30-40 s Facebook cuts from saved voice + pictures (no AI calls, no voice limit). fb_cut.py usdin_new|adalat|zara NAME (usdin = old cuts out of long parts: Masab 1 Jan: story made no sense, don't use)
CUTS: which lines of the story stay, and the big question for the first 2.4 s (answer must come at the end). Out: /tmp/fb/out/NAME.mp4
Needs checkouts of main, claude/ammi-kahani-sample (US) and sabaq-namuna (SB). Look at stills, then push the file to branch fb-shorts,
add it to fb_shorts.json ("old": [] when nothing is scheduled yet) and run fb_shorts.yml: check, then post."""
import json, os, shutil, subprocess, sys, glob
from PIL import Image, ImageDraw, ImageFont
IW, US, SB = os.environ.get("IW", "/home/user/islami-waqiat"), "/home/user/usdin", os.environ.get("SB", "/home/user/sabaq")
NAST = IW + "/long/assets/fonts/NotoNastaliqUrdu-Bold.ttf"
DEJ = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
CUTS = {
 "usdin": {
  "chuha3": ([1, 2, 4, 5], ["ابو نے چور کو", "گھر کی چابی کیوں دی؟"]),
  "waiter1": ([0, 3, 5, 7, 9, 10], ["دلہن نے نکاح روک کر", "ویٹر کو کیوں بلایا؟"]),
  "waiter2": ([0, 1, 6, 7, 8, 10], ["ابو نے اپنے ہی بیٹے کو", "پہچاننے سے انکار کیوں کیا؟"]),
  "waiter3": ([1, 5, 6, 8, 12], ["یہ نکاح ہوگا", "یا نہیں؟"]),
  "qaid1": ([0, 2, 3, 7, 8, 9], ["بچی اپنے دادا کو", "جیل کیوں بھیجنا چاہتی ہے؟"]),
  "qaid2": ([0, 3, 4, 5, 7], ["دادا نے اپنی ہی پوتی کو", "کیوں نہیں پہچانا؟"]),
  "qaid3": ([0, 2, 3, 4, 7], ["استاد کو عمر قید", "کیوں ہوئی؟"]),
  "nani1": ([0, 1, 2, 3, 5], ["نانی نے اپنی ہی گمشدگی", "کا اشتہار کیوں دیا؟"]),
  "nani2": ([0, 2, 4, 5, 7], ["نانی نے اپنے ہی بھائی پر", "دروازہ کیوں بند کیا؟"]),
  "nani3": ([2, 4, 5, 7], ["قلی ساٹھ سال ایک ہی", "بینچ پر کیوں رکا رہا؟"]),
 },
 "adalat": {
  "gadha": ([0, 2, 3, 4, 8, 9], ["کیا گدھا واقعی", "ضدی ہوتا ہے؟"]),
  "kutta": ([0, 2, 4, 6, 8, 9], ["آدھا صوفہ", "کس نے کھایا؟"]),
  "machhli": ([0, 2, 3, 4, 8, 9], ["کیا مچھلی واقعی", "سب بھول جاتی ہے؟"], 0.1),
  "chooha": ([0, 2, 3, 4, 8, 9], ["کیا چوہے کو پنیر", "واقعی پسند ہے؟"], 0.17),
  "bakri": ([0, 2, 3, 4, 8, 9], ["کیا بکری واقعی", "سب کچھ کھا جاتی ہے؟"], 0.2),
  "oont": ([0, 2, 3, 4, 6, 8, 9], ["اونٹ کے کوہان میں", "کیا ہوتا ہے؟"], 0.28),
  "saanp": ([0, 2, 3, 4, 6, 8, 9], ["کیا سانپ واقعی", "بین پر ناچتا ہے؟"], 0.15),
  "ullu": ([0, 2, 3, 4, 8, 9], ["الو پوری گردن", "کیوں گھماتا ہے؟"], 0.15),
 },
 "zara": {
  "lakdi": ([2, 3, 4, 6, 7, 8, 9, 10, 11, 12, 13, 20], ["Bina kashti ke", "qarz kaise", "wapas kiya?"], "Qarz kaise wapas kiya?"),
  "badal": ([0, 1, 2, 3, 7, 8, 9, 10, 11, 12, 13, 18], ["Badal mein", "is ka naam", "kyun aaya?"], None),
  "muflis": ([0, 3, 4, 5, 6, 7, 8, 9, 10, 11], ["Sab se", "ghareeb", "kaun hai?"], None),
  "taqat": ([0, 1, 2, 12, 13, 14, 15, 23, 3, 4, 5, 11], ["Sab se", "taqatwar", "kaun hai?"], None),
  "mazdoor": ([0, 1, 2, 3, 4, 6, 7, 8, 9, 10, 11, 18], ["Itne jaanwar", "kahan se", "aaye?"], None),
  # from 3 Jan: written short (stories_3.py), every line stays
  "billi": (range(12), ["Ek billi par itni", "badi saza kyun?"], None, 1265),
  "khajoor": (range(12), ["Teesri khajoor", "kis ne khayi?"], None, 1265),
  "chor": (range(12), ["Sadqa chor ko mil", "gaya. Zaya hua?"], None, 1265),
  "oont": (range(12), ["Oont kyun", "ro raha tha?"], None, 1265),
  "tehni": (range(12), ["Us ne raaste mein", "aisa kya kiya?"], None, 1265),
  "chidiya": (range(12), ["Chidiya kyun", "bechain thi?"], None, 1265),
  "gale": (range(12), ["Das bachche. Ek ko", "bhi nahin chooma?"], None, 560),
 }}

def dur(p): return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]))

def card(rows, out, urdu):
    """Big yellow question on a dark red card, full width."""
    size = 132 if urdu else 118
    while True:
        f = ImageFont.truetype(NAST if urdu else DEJ, size, layout_engine=ImageFont.Layout.RAQM)
        kw = {"direction": "rtl"} if urdu else {}
        d = ImageDraw.Draw(Image.new("RGB", (1, 1)))
        bb = [d.textbbox((0, 0), r, font=f, stroke_width=5, **kw) for r in rows]
        if max(b[2] - b[0] for b in bb) <= 920: break
        size -= 4
    gap = 14 if urdu else 34
    h = sum(b[3] - b[1] for b in bb) + gap * (len(rows) - 1) + 90
    im = Image.new("RGBA", (1040, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([4, 4, 1035, h - 5], 44, fill=(110, 14, 14, 242), outline=(255, 221, 64, 255), width=9)
    y = 45
    for r, b in zip(rows, bb):
        d.text(((1040 - (b[2] - b[0])) / 2 - b[0], y - b[1]), r, font=f, fill=(255, 229, 80), stroke_width=5, stroke_fill=(20, 8, 4), **kw)
        y += b[3] - b[1] + gap
    im.save(out); return h

def finish(raw, rows, out, urdu, ycenter, nasheed=True):
    """nasheed=True: low nasheed behind the voice (Masab 30 Dec, serious story pages; not the funny Adalat)."""
    png = raw + ".png"; h = card(rows, png, urdu)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", raw, "-i", png, "-filter_complex",
        f"[0:v][1:v]overlay=(W-w)/2:{int(ycenter - h / 2)}:enable='lt(t,2.4)'[v]", "-map", "[v]", "-map", "0:a", "-c:v", "libx264", "-preset", "medium",
        "-crf", "20", "-maxrate", "8M", "-bufsize", "16M", "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart", out], check=True)
    if nasheed:
        import nasheed_bed
        os.replace(out, raw + ".voice.mp4"); nasheed_bed.add(raw + ".voice.mp4", out)
    print("DONE", out, round(dur(out), 1))

def usdin(n):
    keep, q = CUTS["usdin"][n]; K = US + "/kahani"; new = "fbs_" + n
    st = json.load(open(f"{K}/{n}.json")); t = json.load(open(f"{K}/voice/{n}/one_times.json"))["cuts"]
    v = min(glob.glob(f"{K}/voice/{n}/one_*.mp3"), key=lambda p: abs(dur(p) - t[-1]))
    print(n, os.path.basename(v), dur(v), t[-1])
    os.makedirs(f"{K}/pics/{new}", exist_ok=True); shots = []
    for i, k in enumerate(keep):
        sh = st["shots"][k]; shots.append(sh); ps = sh.get("prompts") or [sh["prompt"]]
        for j in range(len(ps)):
            suf = "" if len(ps) == 1 else f"_{j}"
            shutil.copy(f"{K}/pics/{n}/p{k:02d}{suf}.jpg", f"{K}/pics/{new}/p{i:02d}{suf}.jpg")
    json.dump({**{k: x for k, x in st.items() if k not in ("refs", "shots")}, "shots": shots, "short": True, "max_seconds": 38.2,
               "voice_cut": {"file": f"{n}/{os.path.basename(v)}", "keep": [[t[k], t[k + 1]] for k in keep]}}, open(f"{K}/{new}.json", "w"), ensure_ascii=False, indent=1)
    w = f"/tmp/fb/raw/{n}"; os.makedirs(w, exist_ok=True)
    r = subprocess.run([sys.executable, f"{K}/ai_story.py", f"{K}/{new}.json", f"{w}/v.mp4"], capture_output=True, text=True)
    print("\n".join(l for l in r.stdout.splitlines() if not l.startswith("SHEET")), r.stderr[-600:])
    finish(f"{w}/v.mp4", q, f"/tmp/fb/out/{n}.mp4", True, 420)

def usdin_new(n):
    """1 Jan 2027: Us Din shorts are their own small stories now (kahani/write_fbn.py on US), not cuts. kahani_ai.yml (story=kahani/fbn_NAME.json,
    send=no) makes and saves the voice; pull US, then this renders the video here with all lines, question card and nasheed."""
    K = US + "/kahani"; st = json.load(open(f"{K}/fbn_{n}.json")); new = "fbs_" + n
    t = json.load(open(f"{K}/voice/fbn_{n}/one_times.json"))["cuts"]; v, = glob.glob(f"{K}/voice/fbn_{n}/one_*.mp3")
    shutil.rmtree(f"{K}/pics/{new}", ignore_errors=True); shutil.copytree(f"{K}/pics/fbn_{n}", f"{K}/pics/{new}")
    json.dump({**st, "voice_cut": {"file": f"fbn_{n}/{os.path.basename(v)}", "keep": list(zip(t, t[1:]))}}, open(f"{K}/{new}.json", "w"), ensure_ascii=False)
    w = f"/tmp/fb/raw/{n}"; os.makedirs(w, exist_ok=True)
    if not os.environ.get("CARD_ONLY"):                    # CARD_ONLY=1: keep the rendered video, only put card + nasheed on it again
        r = subprocess.run([sys.executable, f"{K}/ai_story.py", f"{K}/{new}.json", f"{w}/v.mp4"], capture_output=True, text=True)
        print("\n".join(l for l in r.stdout.splitlines() if not l.startswith("SHEET")), r.stderr[-600:]); r.check_returncode()
    finish(f"{w}/v.mp4", st["card"], f"/tmp/fb/out/{n}.mp4", True, st.get("card_y", 420))

def adalat(n):
    keep, q, *down = CUTS["adalat"][n]; A = IW + "/kahani/adalat"; w = f"/tmp/fb/raw/{n}"
    shutil.rmtree(w, ignore_errors=True); shutil.copytree(f"{A}/{n}", w)
    st = json.load(open(f"{A}/{n}.json"))
    for i, k in enumerate(keep): shutil.copy(f"{A}/{n}/v{k:02d}.mp3", f"{w}/v{i:02d}.mp3")
    if down:                       # third value: opening picture this much lower, so the question card does not hide the face
        p = f"{w}/{st['lines'][keep[0]]['pics'][0]}.jpg"; im = Image.open(p).convert("RGB"); h = int(im.height * down[0])
        new = Image.new("RGB", im.size); new.paste(im.crop((0, 0, im.width, 12)).resize((im.width, h + 12), Image.BICUBIC), (0, 0))
        new.paste(im.crop((0, 6, im.width, im.height - h)), (0, h + 6)); new.save(p, quality=93)
    st.update(lines=[st["lines"][k] for k in keep], max_seconds=40, min_seconds=28); json.dump(st, open(w + ".json", "w"), ensure_ascii=False)
    subprocess.run([sys.executable, A + "/render.py", w + ".json", f"{w}/v.mp4"], check=True)
    finish(f"{w}/v.mp4", q, f"/tmp/fb/out/{n}.mp4", True, 330, nasheed=False)

def zara(n):
    keep, q, title, *y = CUTS["zara"][n]; S = SB + "/kahani/sabaq"; new = "fbs_" + n; d = f"{S}/{new}"
    shutil.rmtree(d, ignore_errors=True); os.makedirs(d + "/voice"); os.makedirs(d + "/pics")
    st = json.load(open(f"{S}/{n}/story.json")); w = json.load(open(f"{S}/{n}/voice/words.json"))
    for i, k in enumerate(keep):
        shutil.copy(f"{S}/{n}/voice/{k:02d}.wav", f"{d}/voice/{i:02d}.wav")
        for p in glob.glob(f"{S}/{n}/pics/p{k:02d}_*.jpg"): shutil.copy(p, f"{d}/pics/p{i:02d}_{p.rsplit('_', 1)[1]}")
    json.dump([w[k] for k in keep], open(d + "/voice/words.json", "w"))
    st["shots"] = [st["shots"][k] for k in keep]; st["title"] = title or st["title"]; json.dump(st, open(d + "/story.json", "w"), ensure_ascii=False)
    os.makedirs(f"/tmp/fb/raw/{n}", exist_ok=True)
    subprocess.run([sys.executable, S + "/render.py", f"/tmp/fb/raw/{n}/v.mp4"], check=True, env={**os.environ, "STORY": new})
    finish(f"/tmp/fb/raw/{n}/v.mp4", q, f"/tmp/fb/out/{n}.mp4", False, *(y or [890]))      # fourth value: centre of the card, so it does not hide the picture
globals()[sys.argv[1]](sys.argv[2])
