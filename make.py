import json, os, random, time, asyncio, subprocess, urllib.request, urllib.parse
import edge_tts

KEY = os.environ["GEMINI_KEY"]
MODELS = ["gemini-3.8-flash", "gemini-flash-latest", "gemini-flash-lite-latest"]
VOICE = "ur-PK-AsadNeural"
OUT = "out"
os.makedirs(OUT, exist_ok=True)
UA = {"User-Agent": "IslamiWaqiatBot/1.0 (github actions)"}

TOPICS = [
    ("حضرت یوسف علیہ السلام کا قصہ", "Quran, Surah Yusuf (12)"),
    ("اصحابِ کہف", "Quran, Surah Al-Kahf 18:9-26"),
    ("حضرت موسیٰ اور حضرت خضر علیہما السلام", "Quran, Surah Al-Kahf 18:60-82"),
    ("حضرت یونس علیہ السلام مچھلی کے پیٹ میں", "Quran, As-Saffat 37:139-148, Al-Anbiya 21:87-88"),
    ("حضرت ابراہیم علیہ السلام اور آگ", "Quran, Al-Anbiya 21:51-70"),
    ("اصحابِ فیل", "Quran, Surah Al-Fil (105)"),
    ("حضرت سلیمان علیہ السلام اور چیونٹی", "Quran, An-Naml 27:17-19"),
    ("حضرت سلیمان علیہ السلام اور ملکہ سبا", "Quran, An-Naml 27:20-44"),
    ("قارون کا انجام", "Quran, Al-Qasas 28:76-82"),
    ("حضرت لقمان کی اپنے بیٹے کو نصیحت", "Quran, Luqman 31:12-19"),
    ("غار میں پھنسے تین آدمی", "Sahih al-Bukhari 2272"),
    ("پیاسے کتے کو پانی پلانے والا آدمی", "Sahih al-Bukhari 2363"),
    ("ہجرت اور غارِ ثور", "Quran, At-Tawbah 9:40"),
    ("باغ والوں کا قصہ", "Quran, Al-Qalam 68:17-33"),
    ("دو باغوں والا آدمی", "Quran, Al-Kahf 18:32-44"),
]

def get(url, data=None, headers=None, timeout=60):
    req = urllib.request.Request(url, data=data, headers={**UA, **(headers or {})})
    return urllib.request.urlopen(req, timeout=timeout).read()

def pick_topic():
    used = json.load(open("used.json")) if os.path.exists("used.json") else []
    free = [i for i in range(len(TOPICS)) if i not in used] or list(range(len(TOPICS)))
    if len(free) == len(TOPICS):
        used = []
    i = random.choice(free)
    json.dump(used + [i], open("used.json", "w"))
    return TOPICS[i]

def gemini(topic, source):
    prompt = f"""Write a 45-60 second Urdu narration (120-150 words) of this Islamic story: {topic}.
Source: {source}. Use ONLY what this source says. Do not invent names, dialogue or details.
Use proper honorifics. End with one short lesson and say the source.
Return JSON with keys: title (Urdu, under 70 chars), script (Urdu), description (Urdu and English, include source),
tags (list of 8), image_queries (5 English search terms for scenery only: mosques, desert, sea, mountains, old cities, nature; never people)."""
    body = json.dumps({"contents": [{"parts": [{"text": prompt}]}],
                       "generationConfig": {"responseMimeType": "application/json"}}).encode()
    for attempt in range(4):
        for m in MODELS:
            try:
                url = f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent?key={KEY}"
                r = json.loads(get(url, body, {"Content-Type": "application/json"}, 90))
                return json.loads(r["candidates"][0]["content"]["parts"][0]["text"])
            except Exception as e:
                print("Gemini", m, "failed:", e)
        time.sleep(30 * (attempt + 1))
    raise SystemExit("Gemini not available, no video today")

async def tts(text):
    c = edge_tts.Communicate(text, VOICE, rate="-5%")
    sm = edge_tts.SubMaker()
    with open(f"{OUT}/voice.mp3", "wb") as f:
        async for ch in c.stream():
            if ch["type"] == "audio":
                f.write(ch["data"])
            elif ch["type"] in ("WordBoundary", "SentenceBoundary"):
                sm.feed(ch)
    open(f"{OUT}/subs.srt", "w", encoding="utf-8").write(sm.get_srt())

def images(queries):
    files = []
    for q in queries:
        url = "https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode({
            "action": "query", "format": "json", "generator": "search",
            "gsrsearch": q + " filetype:bitmap", "gsrnamespace": 6, "gsrlimit": 10,
            "prop": "imageinfo", "iiprop": "url", "iiurlwidth": 1080})
        try:
            pages = list(json.loads(get(url)).get("query", {}).get("pages", {}).values())
            random.shuffle(pages)
            for p in pages:
                u = p.get("imageinfo", [{}])[0].get("thumburl")
                if u:
                    fn = f"{OUT}/img{len(files)}.jpg"
                    open(fn, "wb").write(get(u))
                    files.append(fn)
                    break
        except Exception as e:
            print("image failed:", q, e)
    return files

def duration(f):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                          "-of", "csv=p=0", f]).decode().strip())

def make_video(imgs):
    dur = duration(f"{OUT}/voice.mp3") + 0.5
    if not imgs:
        subprocess.run(["ffmpeg", "-y", "-f", "lavfi", "-i", "color=c=0x101820:s=1080x1920",
                        "-frames:v", "1", f"{OUT}/img0.jpg"], check=True)
        imgs = [f"{OUT}/img0.jpg"]
    per = dur / len(imgs)
    cmd = ["ffmpeg", "-y"]
    for im in imgs:
        cmd += ["-loop", "1", "-t", f"{per:.2f}", "-i", im]
    parts = "".join(f"[{i}:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1,fps=30[v{i}];"
                    for i in range(len(imgs)))
    joined = "".join(f"[v{i}]" for i in range(len(imgs)))
    cmd += ["-filter_complex", parts + joined + f"concat=n={len(imgs)}:v=1:a=0[v]", "-map", "[v]",
            "-pix_fmt", "yuv420p", f"{OUT}/slides.mp4"]
    subprocess.run(cmd, check=True)
    style = "FontName=Noto Naskh Arabic,FontSize=16,Alignment=2,MarginV=70,Outline=2,BorderStyle=1"
    subprocess.run(["ffmpeg", "-y", "-i", f"{OUT}/slides.mp4", "-i", f"{OUT}/voice.mp3",
                    "-vf", f"subtitles={OUT}/subs.srt:force_style='{style}'",
                    "-c:v", "libx264", "-c:a", "aac", "-shortest", f"{OUT}/video.mp4"], check=True)

topic, source = pick_topic()
print("Topic:", topic)
data = gemini(topic, source)
json.dump(data, open(f"{OUT}/meta.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
asyncio.run(tts(data["script"]))
make_video(images(data.get("image_queries", ["mosque", "desert dunes"])))
print("Video ready:", data["title"])
