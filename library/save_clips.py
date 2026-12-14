"""Clip library: save the clips/photos the owner sent to the Telegram bot, then check each one
with Gemini (3 frames) and send a short review back on Telegram."""
import base64, json, os, subprocess, urllib.request, urllib.parse, datetime
T=os.environ["TELEGRAM_TOKEN"].strip(); C=str(os.environ["TELEGRAM_CHAT_ID"]).strip(); G=os.environ.get("GEMINI_KEY","").strip()
def api(m, **q):
    return json.load(urllib.request.urlopen(f"https://api.telegram.org/bot{T}/{m}", data=urllib.parse.urlencode(q).encode(), timeout=60))
def say(t): api("sendMessage", chat_id=C, text=t[:4000])
D="library/clips"; os.makedirs(D, exist_ok=True)
files=json.loads(os.environ.get("FILES") or "[]")
day=datetime.datetime.utcnow().strftime("%Y%m%d")
saved=[]; big=0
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
        print("fail", f["u"], e)

# 14 Dec: the slow Gemini review made the job hit its timeout BEFORE the commit, so whole batches were lost.
# Now: STAGE=save only downloads (then the workflow commits), STAGE=review only reviews (time-boxed).
STAGE=os.environ.get("STAGE","")
if STAGE=="save":
    json.dump([saved,big],open("/tmp/saved.json","w")); print("saved",len(saved)); raise SystemExit(0)
if STAGE=="review":
    saved,big=json.load(open("/tmp/saved.json"))
import time as _t
START=_t.time()

ASK=("You review one clip for an Urdu Islamic history YouTube channel (6th-7th century Arabia, cinematic graphic-novel style). "
     "Look at the frames. Answer in simple Roman Urdu (Latin letters only), max 2 short lines: what it shows, and any problem: "
     "a clearly visible human face (not allowed), modern things (not allowed), wrong era, distorted hands/bodies, glitches, text/watermark. "
     "Start with a score like 7/10.")
def review(path):
    if not G: return "(Gemini key nahi)"
    if _t.time()-START > 480: return "(waqt khatam, check nahi kiya; tasveer save hai)"
    frames=[]
    if path.endswith(".mp4"):
        for t in ("0.5","3","6"):
            j=f"/tmp/f{t}.jpg"
            subprocess.run(["ffmpeg","-v","error","-y","-ss",t,"-i",path,"-frames:v","1","-vf","scale=640:-2",j])
            if os.path.exists(j): frames.append(open(j,"rb").read()); os.remove(j)
    else:
        frames=[open(path,"rb").read()]
    parts=[{"text":ASK}]+[{"inline_data":{"mime_type":"image/jpeg","data":base64.b64encode(b).decode()}} for b in frames]
    import time
    # 13 Dec: 35 pictures at once hit Gemini's per-minute limit (429) -> "check nahi ho saka". Wait and retry.
    for m in ("gemini-flash-latest","gemini-flash-lite-latest")*4:
        time.sleep(7)
        try:
            req=urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent?key={G}",
                data=json.dumps({"contents":[{"parts":parts}]}).encode(), headers={"Content-Type":"application/json"})
            r=json.load(urllib.request.urlopen(req, timeout=90))
            return "".join(p.get("text","") for p in r["candidates"][0]["content"]["parts"]).strip()
        except Exception as e:
            print("gemini", m, e)
            if "429" in str(e): time.sleep(25)
    return "(check nahi ho saka)"

lines=[]
for i,p in enumerate(saved,1):
    cap=""
    try: cap=json.load(open(p+".json"))["caption"][:40]
    except Exception: pass
    lines.append(f"{i}. {cap}\n{review(p)}")
total=len([x for x in os.listdir(D) if not x.endswith(".json")])
head=f"🎞 Clip library: {len(saved)} naye save hue, kul {total}."+(f" {big} file 20MB se bari thi, unhein chhota kar ke bhejein." if big else "")
say(head + ("\n\n" + "\n\n".join(lines) if lines else ""))
