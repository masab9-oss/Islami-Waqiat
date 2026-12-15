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
    if os.environ.get("RECHECK"):      # e.g. 20261214 -> check every saved picture of that day again
        import glob
        saved,big=sorted(x for x in glob.glob(f"{D}/{os.environ['RECHECK']}_*") if not x.endswith(".json")),0
    else:
        saved,big=json.load(open("/tmp/saved.json"))
import time as _t
START=_t.time()

# 15 Dec (Masab): Seerah pictures are made by automation now, so a picture Masab sends is for HAIRAT FACTS unless
# its caption says Seerah / EpN. (Guessing by AI put 8 of his Hairat pictures under Seerah rules -> wrong.)
ASK_H=("You review one picture/clip the owner made for 'Hairat Facts', an Urdu true-stories/facts YouTube channel for "
       "Pakistani families (any era: ships, trains, the 20th century, animals, nature). Faces, modern things and any era are "
       "FINE. Problems are only: revealing clothes or bare skin on women, nudity, blood/gore, text/watermark, distorted "
       "bodies or glitches. Answer in simple Roman Urdu (Latin letters only).")
ASK_S=("You review one clip for an Urdu Islamic history YouTube channel (6th-7th century Arabia, cinematic graphic-novel style). "
       "Problems: a clearly visible human face, modern things, wrong era, text/watermark, distorted hands/bodies, glitches. "
       "Answer in simple Roman Urdu (Latin letters only).")
ASK=ASK_H


def channel_of(path):
    import re as _r
    cap = ""
    if os.path.exists(path + ".json"):
        try: cap = json.load(open(path + ".json")).get("caption", "")
        except Exception: pass
    return "seerah" if _r.search(r"seerah|sirat|سیرت|سیرہ|\bep\s*\d", cap, _r.I) else "hairat"
GQ=os.environ.get("GROQ_KEY","").strip()
GROQ_MODELS=("qwen/qwen3.8-27b",)   # llama-4-scout is 404 on Groq now
CFA=os.environ.get("CF_ACCOUNT_ID","").strip(); CFT=os.environ.get("CF_TOKEN","").strip()
JSON_ASK=(" Reply ONLY JSON: {\"ok\": true/false, \"note\": \"Roman Urdu, max 12 words; the problem if not ok\"}."
          " ok=false only for a problem under THAT channel's rules.")

def _groq(b):
    for m in GROQ_MODELS:
        try:
            req=urllib.request.Request("https://api.groq.com/openai/v1/chat/completions", data=json.dumps({
                "model":m,"temperature":0,"max_tokens":200,"response_format":{"type":"json_object"},
                "messages":[{"role":"user","content":[{"type":"text","text":ASK+JSON_ASK},
                    {"type":"image_url","image_url":{"url":"data:image/jpeg;base64,"+base64.b64encode(b).decode()}}]}]}).encode(),
                headers={"Content-Type":"application/json","Authorization":"Bearer "+GQ,"User-Agent":"islami-bot"})
            return json.loads(json.load(urllib.request.urlopen(req, timeout=60))["choices"][0]["message"]["content"])
        except Exception as e:
            print("groq", m, str(e)[:120])
    return None

def _gemini(b):
    for m in ("gemini-flash-lite-latest","gemini-flash-latest"):
        try:
            req=urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent?key={G}",
                data=json.dumps({"contents":[{"parts":[{"text":ASK+JSON_ASK},{"inline_data":{"mime_type":"image/jpeg","data":base64.b64encode(b).decode()}}]}],
                                 "generationConfig":{"responseMimeType":"application/json"}}).encode(), headers={"Content-Type":"application/json"})
            r=json.load(urllib.request.urlopen(req, timeout=60))
            return json.loads("".join(p.get("text","") for p in r["candidates"][0]["content"]["parts"]))
        except Exception as e:
            print("gemini", m, str(e)[:120])
    return None

def _small(b):
    try:
        import io
        from PIL import Image
        im=Image.open(io.BytesIO(b)).convert("RGB"); im.thumbnail((640,640)); o=io.BytesIO(); im.save(o,"JPEG",quality=80); return o.getvalue()
    except Exception:
        return b

def _cf(b):
    """Cloudflare Workers AI (own free daily quota, same checker family as gen_pics adab check)."""
    import re as _re
    for m in ("@cf/meta/llama-4-scout-17b-16e-instruct","@cf/mistralai/mistral-small-3.1-24b-instruct"):
        try:
            req=urllib.request.Request(f"https://api.cloudflare.com/client/v4/accounts/{CFA}/ai/run/{m}", data=json.dumps({
                "messages":[{"role":"user","content":[{"type":"text","text":ASK+JSON_ASK+" Answer with JSON only."},
                    {"type":"image_url","image_url":{"url":"data:image/jpeg;base64,"+base64.b64encode(_small(b)).decode()}}]}],
                "max_tokens":200,"temperature":0}).encode(), headers={"Content-Type":"application/json","Authorization":"Bearer "+CFT})
            r=json.load(urllib.request.urlopen(req, timeout=90)).get("result",{}).get("response")
            if isinstance(r,dict): return r
            mm=_re.search(r"\{.*\}", str(r), _re.S)
            if mm: return json.loads(mm.group(0))
        except Exception as e:
            print("cf", m, str(e)[:120])
    return None

def review(path):
    global ASK
    ch = channel_of(path); ASK = ASK_S if ch == "seerah" else ASK_H
    """15 Dec: Gemini alone was always 429 on big batches -> 59/61 unchecked. Now Groq vision first, Gemini backup,
    a few quick rounds over the pictures still unchecked, and ONE short summary on Telegram."""
    if path.endswith(".mp4"):
        j="/tmp/f.jpg"; subprocess.run(["ffmpeg","-v","error","-y","-ss","1","-i",path,"-frames:v","1","-vf","scale=640:-2",j]); b=open(j,"rb").read()
    else:
        b=open(path,"rb").read()
    r = (_cf(b) if CFT else None) or (_groq(b) if GQ else None) or (_gemini(b) if G else None)
    if r is not None: r["ch"] = ch
    return r

import time
res={}
for rnd in range(4):
    for p in saved:
        if p in res or _t.time()-START > 900: continue
        r=review(p)
        if r is not None: res[p]=r
        time.sleep(1.5)
    if len(res)==len(saved) or _t.time()-START > 900: break
    time.sleep(40)
bad=[(i,res[p].get("note","")) for i,p in enumerate(saved,1) if p in res and res[p].get("ok") is False]
left=[i for i,p in enumerate(saved,1) if p not in res]
total=len([x for x in os.listdir(D) if not x.endswith(".json")])
nh=sum(1 for p in saved if p in res and res[p].get("ch")=="hairat")
msg=f"🎞 {len(saved)} tasveerein save hui (kul {total}). " + (f"{nh} Hairat Facts ki (family-safe check), {len(res)-nh} Seerah ki. " if nh else "") + f"Check: {len(res)-len(bad)} theek"
msg+=(f", {len(bad)} mein masla:\n"+"\n".join(f"#{i}: {n}" for i,n in bad)) if bad else "."
if left: msg+=f"\n{len(left)} check nahi ho sakin (AI limit): #"+", #".join(map(str,left))
if big: msg+=f"\n{big} file 20MB se bari thi, chhoti kar ke bhejein."
if saved: say(msg)
