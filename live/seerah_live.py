"""Seerah ki public qisten tarteeb se, ek hi baar, Islami Waqiat par live (GitHub Actions se, muft).

python live/seerah_live.py prep   LAST [TEST_MINUTES]        -> live_out/full.mp4 + chapters.json
python live/seerah_live.py run    START_UTC public|private   -> broadcast banao, waqt par chalao, khatam karo
python live/seerah_live.py finish                            -> safai: live khuli reh gai ho to band karo

Repo public hai, is liye stream key kabhi print nahi hoti (ffmpeg ki likhai se bhi hata di jati hai).
"""
import datetime as dt, json, os, subprocess, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
OUT = os.path.join(ROOT, "live_out")
FULL, CHAP, STATE = (os.path.join(OUT, n) for n in ("full.mp4", "chapters.json", "state.json"))
THUMB = os.path.join(OUT, "thumb.jpg")
INTRO, OUTRO = 15, 15   # thumbnail wali saakin tasveer: live judne/band hone mein kahani ka hissa na kate
ENC = ["-c:v", "libx264", "-preset", "veryfast", "-profile:v", "high", "-pix_fmt", "yuv420p", "-r", "30",
       "-g", "60", "-keyint_min", "60", "-sc_threshold", "0", "-b:v", "4500k", "-maxrate", "4500k", "-bufsize", "9000k",
       "-c:a", "aac", "-b:a", "128k", "-ar", "44100", "-ac", "2", "-video_track_timescale", "30000"]
FIT = "scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2,setsar=1,fps=30"
NAMES = {1: "Ashab-ul-Feel | اصحابِ فیل", 2: "Nabi ﷺ ka bachpan | نبی ﷺ کا بچپن", 3: "Bahira Rahib | بحیرا راہب",
         4: "Hazrat Khadija ka nikah | حضرت خدیجہ", 5: "Hajr-e-Aswad | حجرِ اسود", 6: "Ghar-e-Hira, pehli wahi | غارِ حرا",
         7: "Khufiya dawat | خفیہ دعوت", 8: "Koh-e-Safa | کوہِ صفا", 9: "Hazrat Bilal | حضرت بلال",
         10: "Hijrat-e-Habasha | ہجرتِ حبشہ", 11: "Hazrat Hamza aur Umar | حضرت حمزہ اور عمر",
         12: "Shib-e-Abi Talib | شعبِ ابی طالب", 13: "Safar-e-Taif | سفرِ طائف", 14: "Isra o Miraj | اسرا و معراج",
         15: "Musab bin Umair | مصعب بن عمیر", 16: "Umm Salamah, Bait-e-Aqaba | بیعتِ عقبہ",
         17: "Hijrat ki raat | ہجرت کی رات", 18: "Madinah mein aamad | مدینہ میں آمد",
         19: "Ansar ka bhai chara, pehli azan | پہلی اذان"}


def sh(cmd, **k):
    return subprocess.run(cmd, check=True, **k)


def dur(p):
    return float(sh(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p],
                    capture_output=True, text=True).stdout)


def still(secs, out):
    sh(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-framerate", "30", "-i", THUMB, "-f", "lavfi", "-i",
        "anullsrc=r=44100:cl=stereo", "-t", str(secs), "-vf", FIT] + ENC + [out])


def prep(last, test_min=0):
    from thumb_live import make
    os.makedirs(OUT, exist_ok=True)
    make(last, THUMB)
    y = json.load(open(os.path.join(ROOT, "long", "youtube.json")))
    go = os.environ.get("START") or dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    parts, chap, t = [os.path.join(OUT, "intro.mp4")], [], INTRO
    still(INTRO, parts[0])
    for n in range(1, last + 1):
        ep = f"{n:02d}"
        # sirf woh qist jo YouTube par public ho chuki
        assert ep in y["episodes"] and y["dates"].get(ep, "2026-12-01") + "T14:00:00Z" <= go, f"Ep{ep} abhi public nahi"
        src, out = os.path.join(OUT, f"src{ep}.mp4"), os.path.join(OUT, f"n{ep}.mp4")
        sh(["gh", "release", "download", "seerah", "-p", f"ep{ep}.mp4", "-O", src, "--clobber"])
        left = ["-t", str(min(150, test_min * 60 - (t - INTRO)))] if test_min else []
        sh(["ffmpeg", "-v", "error", "-y", "-i", src] + left + ["-map", "0:v:0", "-map", "0:a:0", "-vf", FIT,
            "-af", "loudnorm=I=-15:TP=-1.5:LRA=11,aresample=44100"] + ENC + [out])
        a, b = dur(src), dur(out)
        assert test_min or abs(a - b) < 1.0, f"Ep{ep} ki lambai badal gai: {a} -> {b}"
        os.remove(src)
        chap.append([n, round(t, 1)])
        parts.append(out)
        t += b
        print(f"Ep{ep} {b:.1f}s", flush=True)
        if test_min and t - INTRO >= test_min * 60 - 1:
            break
    end = os.path.join(OUT, "outro.mp4")
    still(OUTRO, end)
    parts.append(end)
    with open(os.path.join(OUT, "list.txt"), "w") as f:
        f.writelines(f"file '{p}'\n" for p in parts)
    sh(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", os.path.join(OUT, "list.txt"), "-c", "copy", FULL])
    for p in parts:
        os.remove(p)
    total = dur(FULL)
    assert abs(total - (t + OUTRO)) < 5, f"jorne mein farq: {total} vs {t + OUTRO}"
    json.dump({"last": last, "chapters": chap, "total": total}, open(CHAP, "w"))
    print(f"tayyar: {total / 60:.1f} minute, {os.path.getsize(FULL) / 1e9:.2f} GB")


def ts(s):
    return f"{int(s) // 3600}:{int(s) % 3600 // 60:02d}:{int(s) % 60:02d}"


def meta(c, test):
    n = c["last"]
    title = f"سیرت النبی ﷺ: ولادت سے مدینہ تک | Seerat un Nabi in Urdu | Qist 1-{n} Ek Saath"
    loop = int(os.environ.get("LOOPS") or 1) > 1
    if loop:
        title = f"LIVE سیرت النبی ﷺ: ولادت سے مدینہ تک | Seerat un Nabi in Urdu | Qist 1-{n}"
    if test:
        title = "Test (private) Seerah live"
    rows = [f"{ts(s if i else 0)} Qist {k}: {NAMES.get(k, '')}".rstrip(": ") for i, (k, s) in enumerate(c["chapters"])]
    desc = "\n".join([
        f"Seerat un Nabi ﷺ in Urdu: wiladat se Madinah tak, qist 1 se {n} tarteeb se ek saath.",
        "سیرت النبی ﷺ اردو میں: اصحابِ فیل، غارِ حرا، معراج اور ہجرتِ مدینہ، ترتیب کے ساتھ۔", "",
        "Yeh hamari pehle se tayyar ki hui qisten hain jo live mein ek saath chalai ja rahi hain"
        + (", aakhri qist ke baad phir pehli se." if loop else "."),
        "Aap kahan se dekh rahe hain? Chat mein zaroor likhein.", "", *rows, "",
        "▶ Har qist alag alag: https://www.youtube.com/playlist?list=PLU5OqG9bXwYs", "",
        "حوالہ جات: قرآن مجید؛ صحیح بخاری؛ صحیح مسلم؛ سیرت ابنِ ہشام (ابنِ اسحاق)؛ طبقات ابنِ سعد۔", "",
        'Background nasheed (qist 1-2): "Alhamdulillah (Vocal Only Nasheed)" by Jawad Syed, CC BY 3.0, via Wikimedia Commons.', "",
        "#SeeratUnNabi #IslamicStories #IslamiWaqiat"])
    tags = ["seerat un nabi", "seerat un nabi in urdu", "سیرت النبی", "seerat un nabi live", "seerah in urdu", "islamic stories in urdu",
            "nabi ka bachpan", "ghar e hira", "pehli wahi", "waqia miraj", "hijrat e madina", "hazrat bilal", "hazrat umar ka islam",
            "prophet muhammad story in urdu", "islami waqiat", "ہجرت مدینہ", "واقعہ معراج", "اسلامی واقعات"]
    assert len(title) <= 100 and len(desc.encode()) <= 5000, (len(title), len(desc.encode()))
    return title, desc, tags


def api(method, path, body=None, **q):
    from yt_upload import proxy
    r = proxy(method, "/youtube/v3/" + path, body=body, params=[(k, str(v), "query") for k, v in q.items()])
    if not 200 <= r["status"] < 300:
        e = r["data"].get("error", {}) if isinstance(r["data"], dict) else {}
        raise RuntimeError(f"{method} {path}: {r['status']} {[x.get('reason') for x in e.get('errors', [])]} {e.get('message', '')[:300]}")
    return r["data"]


def telegram(text):
    import requests
    if os.environ.get("TELEGRAM_TOKEN"):
        try:   # error mein token wala URL aata hai: print nahi karna
            requests.post(f"https://api.telegram.org/bot{os.environ['TELEGRAM_TOKEN']}/sendMessage", timeout=30,
                          data={"chat_id": os.environ["TELEGRAM_CHAT_ID"], "text": text})
        except requests.RequestException:
            print("telegram nahi gaya")


def life(bid):
    return api("GET", "liveBroadcasts", part="status", id=bid)["items"][0]["status"]["lifeCycleStatus"]


def set_meta(bid, title, desc, tags):
    """Urdu video + audio language, keywords, category Education. Nayi broadcast par YouTube kabhi kabhi
    pehle 403 ya purana jawab deta hai, is liye 2 minute tak dobara koshish."""
    body = {"id": bid, "snippet": {"title": title, "description": desc, "tags": tags, "categoryId": "27",
                                   "defaultLanguage": "ur", "defaultAudioLanguage": "ur"}}
    lang, sn = None, {}
    for i in range(12):
        try:
            if i % 4 == 0 or lang is None:
                api("PUT", "videos", part="snippet", body=body)
            time.sleep(10)
            sn = api("GET", "videos", part="snippet", id=bid)["items"][0]["snippet"]
            lang = (sn.get("defaultLanguage"), sn.get("defaultAudioLanguage"))
            if lang == ("ur", "ur") and sn.get("tags"):
                break
        except (RuntimeError, IndexError) as e:
            print("dobara:", str(e)[:200], flush=True)
            time.sleep(10)
    print("language", lang, "tags", len(sn.get("tags", [])), flush=True)
    assert lang == ("ur", "ur"), "language Urdu nahi lagi"


def create(start, privacy):
    from yt_upload import direct, CHANNELS
    if not direct("islami"):
        raise SystemExit("islami ka apna Google token nahi chala")
    me = api("GET", "channels", part="id", mine="true")["items"][0]["id"]
    assert me == CHANNELS["islami"], "ghalat channel"
    title, desc, tags = meta(json.load(open(CHAP)), privacy != "public")
    if privacy == "public":   # koi qist chhupi ya scheduled ho to live na lage
        eps = json.load(open(os.path.join(ROOT, "long", "youtube.json")))["episodes"]
        ids = [eps[f"{n:02d}"] for n, _ in json.load(open(CHAP))["chapters"]]
        while True:   # aaj ki qist 7 PM PKT par public hoti hai: us ka intezar, live se 15 minute pehle tak
            got = {v["id"]: v["status"]["privacyStatus"] for v in api("GET", "videos", part="status", id=",".join(ids))["items"]}
            bad = [i for i in ids if got.get(i) != "public"]
            if not bad or dt.datetime.now(dt.timezone.utc) > start - dt.timedelta(minutes=15):
                break
            print("intezar, abhi public nahi:", bad, flush=True)
            time.sleep(300)
        assert not bad, f"public nahi: {bad}"
    reuse = os.environ.get("REUSE", "").strip()   # pehle se bani broadcast (ek hi live do dafa na dikhe)
    if reuse:
        b = {"id": reuse}
    else:
        b = api("POST", "liveBroadcasts", part="snippet,status,contentDetails", body={
            "snippet": {"title": title, "description": desc, "scheduledStartTime": start.strftime("%Y-%m-%dT%H:%M:%SZ")},
            "status": {"privacyStatus": privacy, "selfDeclaredMadeForKids": False},
            "contentDetails": {"enableAutoStart": True, "enableAutoStop": False, "enableDvr": True, "recordFromStart": True,
                               "latencyPreference": "normal", "monitorStream": {"enableMonitorStream": False}}})
    bid = b["id"]
    json.dump({"id": bid}, open(STATE, "w"))
    print("broadcast", bid, flush=True)
    s = api("POST", "liveStreams", part="snippet,cdn,contentDetails", body={
        "snippet": {"title": "Seerah GitHub"}, "contentDetails": {"isReusable": False},
        "cdn": {"ingestionType": "rtmp", "resolution": "1080p", "frameRate": "30fps"}})
    api("POST", "liveBroadcasts/bind", part="id", id=bid, streamId=s["id"])
    # Urdu video + audio language, keywords, category Education
    set_meta(bid, title, desc, tags)
    from yt_thumbs import set_thumb
    set_thumb(bid, THUMB)
    i = s["cdn"]["ingestionInfo"]
    return bid, i.get("rtmpsIngestionAddress") or i["ingestionAddress"], i["streamName"]


def push(url, key, total, on_tick=lambda: None, loops=1):
    """full.mp4 (loops dafa, beech mein rasta tore bagair) asli raftar se bhejo; rasta toote to wahin se dobara (zyada se zyada 10 dafa)."""
    src = ["-i", FULL]
    if loops > 1:
        lst = os.path.join(OUT, "loop.txt")
        with open(lst, "w") as f:
            f.write(f"file '{FULL}'\n" * loops)
        src, total = ["-f", "concat", "-safe", "0", "-i", lst], total * loops
    pos, tries = 0.0, 0
    while pos < total - 3:
        t0 = time.time()
        p = subprocess.Popen(["ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "error", "-re", "-ss", f"{pos:.2f}", *src, "-c", "copy", "-f", "flv", "-flvflags", "no_duration_filesize", f"{url}/{key}"],
                             stderr=subprocess.PIPE, text=True)
        while True:
            try:
                err = p.communicate(timeout=10)[1]
                break
            except subprocess.TimeoutExpired:
                try:
                    on_tick()
                except Exception as e:  # noqa: BLE001  halat poochne mein ghalti se live nahi rukni chahiye
                    print("tick:", str(e).replace(key, "***")[:200], flush=True)
        ran = time.time() - t0
        if p.returncode == 0:
            return True
        pos += max(0, ran - 5)
        tries += 1
        print(f"rasta toota {pos:.0f}s par ({tries}):", (err or "").replace(key, "***")[-300:], flush=True)
        if tries > 10:
            return False
        time.sleep(3)
    return True


def run(start, privacy):
    def now():
        return dt.datetime.now(dt.timezone.utc)
    start = max(start, now() + dt.timedelta(minutes=1))
    total = json.load(open(CHAP))["total"]
    bid, url, key = create(start, privacy)
    link = f"https://youtu.be/{bid}"
    if privacy == "public":
        telegram(f"🔴 Seerah live lag gai: {link}\nShuru: {(start + dt.timedelta(hours=5)):%d %b %I:%M %p} Pakistan time")
    while now() < start:
        time.sleep(min(30, max(0.5, (start - now()).total_seconds())))
    st = {"live": False, "t0": time.time(), "last": 0}

    def tick():
        if st["live"] or time.time() - st["last"] < 20:
            return
        st["last"] = time.time()
        s = life(bid)
        print("halat:", s, flush=True)
        if s == "live":
            st["live"] = True
        elif s in ("ready", "testing") and time.time() - st["t0"] > 60:
            api("POST", "liveBroadcasts/transition", part="status", id=bid, broadcastStatus="live")

    ok = push(url, key, total, tick)
    time.sleep(20)
    finish()
    if not (ok and st["live"]):
        telegram(f"❌ Seerah live poori nahi chali: {link}")
        raise SystemExit("live poori nahi chali")
    if privacy == "public":
        telegram(f"✅ Seerah live khatam, recording channel par hai: {link}")


# ---- lambi live: do job baari baari ek hi broadcast par bhejte hain (GitHub ki ek job 6 ghante se lambi nahi) ----
def utc():
    return dt.datetime.now(dt.timezone.utc)


def ingest(bid):
    """Broadcast se juri stream ka rasta; key sirf memory mein rehti hai."""
    sid = api("GET", "liveBroadcasts", part="contentDetails", id=bid)["items"][0]["contentDetails"]["boundStreamId"]
    i = api("GET", "liveStreams", part="cdn", id=sid)["items"][0]["cdn"]["ingestionInfo"]
    return i.get("rtmpsIngestionAddress") or i["ingestionAddress"], i["streamName"]


def timer(start, loops):
    """Doosre hisse ki job pehle ke khatam hone se 15 minute pehle jage."""
    end = max(start, utc()) + dt.timedelta(seconds=json.load(open(CHAP))["total"] * loops - 900)
    print("jaagna:", end, flush=True)
    time.sleep(max(0, (end - utc()).total_seconds()))


def job_done(name):
    out = sh(["gh", "api", f"repos/{os.environ['GITHUB_REPOSITORY']}/actions/runs/{os.environ['GITHUB_RUN_ID']}/jobs",
              "--jq", f'.jobs[]|select(.name=="{name}")|(.status=="completed" or ([.steps[]|select(.name=="Push")|.status=="completed"]|any))'],
             capture_output=True, text=True).stdout.strip()
    return out == "true"


def part(k, loops, start, privacy):
    bid = json.load(open(STATE))["id"]
    url, key = ingest(bid)
    total = json.load(open(CHAP))["total"]
    link = f"https://youtu.be/{bid}"
    if k == 1:
        if privacy == "public":
            telegram(f"🔴 Seerah live lag gai: {link}\nShuru: {max(start, utc()) + dt.timedelta(hours=5):%d %b %I:%M %p} Pakistan time")
        while utc() < start:
            time.sleep(min(30, max(0.5, (start - utc()).total_seconds())))
    else:
        while True:
            try:
                if job_done("part1"):
                    break
            except subprocess.CalledProcessError:
                print("job ka haal nahi mila, dobara", flush=True)
            time.sleep(5)
        assert life(bid) != "complete", "live pehle hi band ho chuki"
    print("bhejna shuru:", utc(), flush=True)
    st = {"live": False, "t0": time.time(), "last": 0}

    def tick():
        if st["live"] or time.time() - st["last"] < 20:
            return
        st["last"] = time.time()
        s = life(bid)
        print("halat:", s, flush=True)
        if s == "live":
            st["live"] = True
        elif s in ("ready", "testing") and time.time() - st["t0"] > 60:
            api("POST", "liveBroadcasts/transition", part="status", id=bid, broadcastStatus="live")

    ok = push(url, key, total, tick, loops)
    print("bhejna khatam:", utc(), ok, flush=True)
    if not (ok and st["live"]):
        telegram(f"❌ Seerah live ka hissa {k} poora nahi chala: {link}")
        raise SystemExit("hissa poora nahi chala")


def finish():
    if not os.path.exists(STATE):
        return
    bid = json.load(open(STATE))["id"]
    s = life(bid)
    print("aakhir mein halat:", s)
    if s in ("live", "testing", "liveStarting"):
        api("POST", "liveBroadcasts/transition", part="status", id=bid, broadcastStatus="complete")
        time.sleep(5)
        print("ab:", life(bid))


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "prep":
        prep(int(a[1]), int(a[2]) if len(a) > 2 else 0)
    elif a[0] == "run":
        run(dt.datetime.fromisoformat(a[1].replace("Z", "+00:00")), a[2])
    elif a[0] == "create":
        create(max(dt.datetime.fromisoformat(a[1].replace("Z", "+00:00")), utc() + dt.timedelta(minutes=1)), a[2])
    elif a[0] == "timer":
        timer(dt.datetime.fromisoformat(a[1].replace("Z", "+00:00")), int(a[2]))
    elif a[0] == "part":
        part(int(a[1]), int(a[2]), dt.datetime.fromisoformat(a[3].replace("Z", "+00:00")), a[4])
    elif a[0] == "remeta":   # sirf bani hui broadcast ki language + keywords
        old = api("GET", "videos", part="snippet", id=a[1])["items"][0]["snippet"]
        set_meta(a[1], old["title"], old["description"], meta({"last": 1, "chapters": []}, False)[2])
    elif a[0] == "finish":
        finish()
