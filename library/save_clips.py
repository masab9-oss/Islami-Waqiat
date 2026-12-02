"""Clip library: save the clips/photos the owner sent to the Telegram bot, then check each one
with Gemini (3 frames) and send a short review back on Telegram."""
import base64, json, os, re, subprocess, time, urllib.error, urllib.request, urllib.parse, datetime
T=os.environ["TELEGRAM_TOKEN"].strip(); C=str(os.environ["TELEGRAM_CHAT_ID"]).strip(); G=os.environ.get("GEMINI_KEY","").strip()
def api(m, **q):
    return json.load(urllib.request.urlopen(f"https://api.telegram.org/bot{T}/{m}", data=urllib.parse.urlencode(q).encode(), timeout=60))
def say(t):
    # Telegram caps a message at 4096 chars: send long reports in several messages instead of cutting them.
    chunk=""
    for block in t.split("\n\n"):
        if chunk and len(chunk)+len(block)+2 > 3900:
            api("sendMessage", chat_id=C, text=chunk); chunk=""
        chunk=(chunk+"\n\n"+block) if chunk else block[:3900]
    if chunk: api("sendMessage", chat_id=C, text=chunk)
D="library/clips"; os.makedirs(D, exist_ok=True)
files=json.loads(os.environ.get("FILES") or "[]")
day=datetime.datetime.utcnow().strftime("%Y%m%d")
PENDING="library/review_pending.json"   # clips whose review failed last time: retried on the next run
pending=[p for p in (json.load(open(PENDING)) if os.path.exists(PENDING) else []) if os.path.exists(p)]
saved=[]; big=0; fails=[]
for f in files:
    out=f"{D}/{day}_{f['u']}.{f['ext']}"
    if os.path.exists(out): continue
    if f.get("size",0) > 20*1024*1024: big+=1; continue
    try:
        p=api("getFile", file_id=f["id"])["result"]["file_path"]
        urllib.request.urlretrieve(f"https://api.telegram.org/file/bot{T}/{p}", out)
        if f.get("cap"): json.dump({"caption": f["cap"]}, open(out+".json","w"), ensure_ascii=False)
        saved.append(out)
    except Exception as e:
        print("fail", f["u"], e); fails.append(f["u"])

ASK=("You review one clip for an Urdu Islamic history YouTube channel (6th-7th century Arabia, cinematic graphic-novel style). "
     "Look at the frames. Answer in simple Roman Urdu (Latin letters only), max 2 short lines: what it shows, and any problem: "
     "a clearly visible human face (not allowed), modern things (not allowed), wrong era, distorted hands/bodies, glitches, text/watermark. "
     "Start with a score like 7/10.")
def mime(b):
    if b[:8]==b"\x89PNG\r\n\x1a\n": return "image/png"
    if b[:4]==b"RIFF" and b[8:12]==b"WEBP": return "image/webp"
    return "image/jpeg"

def gemini(m, parts):
    req=urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent?key={G}",
        data=json.dumps({"contents":[{"parts":parts}]}).encode(), headers={"Content-Type":"application/json"})
    r=json.load(urllib.request.urlopen(req, timeout=90))
    return "".join(p.get("text","") for p in r["candidates"][0]["content"]["parts"]).strip()

MODELS=("gemini-flash-latest","gemini-flash-lite-latest"); DAY_OUT=set()
GAP=7          # seconds between Gemini calls: free tier allows ~10 requests/minute
last=[0.0]
def review(path):
    """Returns the review text, or None if Gemini could not be reached after all retries."""
    if not G: return None
    frames=[]
    if path.endswith(".mp4"):
        for t in ("0.5","3","6"):
            j=f"/tmp/f{t}.jpg"
            subprocess.run(["ffmpeg","-v","error","-y","-ss",t,"-i",path,"-frames:v","1","-vf","scale=640:-2",j])
            if os.path.exists(j): frames.append(open(j,"rb").read()); os.remove(j)
    else:
        frames=[open(path,"rb").read()]
    parts=[{"text":ASK}]+[{"inline_data":{"mime_type":mime(b),"data":base64.b64encode(b).decode()}} for b in frames]
    for attempt in range(6):
        delay=0
        for m in MODELS:
            if m in DAY_OUT: continue
            wait=GAP-(time.time()-last[0])
            if wait>0: time.sleep(wait)
            last[0]=time.time()
            try:
                txt=gemini(m, parts)
                if txt: return txt
            except urllib.error.HTTPError as e:
                body=e.read().decode("utf-8","ignore")
                print("gemini", m, e.code, body[:200])
                if e.code==429 and "PerDay" in body: DAY_OUT.add(m)   # daily quota gone for this model
                d=re.search(r'"retryDelay":\s*"(\d+)', body)
                if d: delay=max(delay, int(d.group(1)))
            except Exception as e:
                print("gemini", m, e)
        if len(DAY_OUT)==len(MODELS): return None   # no quota left today: retry on the next run
        # both models failed: back off (Gemini usually says how long), then try again
        time.sleep(min(90, max(delay, 15*(attempt+1))))
    return None

todo=pending+[p for p in saved if p not in pending]
lines=[]; failed=[]; ok=0
for i,p in enumerate(todo,1):
    cap=""
    try: cap=json.load(open(p+".json"))["caption"][:40]
    except Exception: pass
    r=review(p)
    if r: ok+=1
    else: failed.append(p); r="(check nahi ho saka, agli dafa dobara try hoga)"
    lines.append(f"{i}. {cap or os.path.basename(p)}\n{r}")
if failed or os.path.exists(PENDING):
    json.dump(failed, open(PENDING,"w"), indent=0)
total=len([x for x in os.listdir(D) if not x.endswith(".json")])
head=(f"🎞 Clip library: {len(saved)} naye save hue, kul {total}."
      + (f" {len(pending)} purane bhi dobara check kiye." if pending else "")
      + (f"\n✅ {ok}/{len(todo)} reviewed." if todo else "")
      + (f" ⚠️ {len(failed)} reh gaye (Gemini limit), agli run mein khud check honge." if failed else "")
      + (f"\n{len(fails)} file download nahi hui." if fails else "")
      + (f"\n{big} file 20MB se bari thi, unhein chhota kar ke bhejein." if big else ""))
say(head + ("\n\n" + "\n\n".join(lines) if lines else ""))
