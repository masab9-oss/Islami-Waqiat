import json, os, urllib.request, urllib.parse, datetime
T=os.environ["TELEGRAM_TOKEN"].strip(); C=str(os.environ["TELEGRAM_CHAT_ID"]).strip()
api=lambda m,**q: json.load(urllib.request.urlopen(f"https://api.telegram.org/bot{T}/{m}?"+urllib.parse.urlencode(q),timeout=60))
D="library/clips"; os.makedirs(D,exist_ok=True)
have={f.rsplit("_",1)[-1].split(".")[0] for f in os.listdir(D)}
try:
    ups=api("getUpdates",limit=100,timeout=0).get("result",[])
except Exception as e:
    print("getUpdates failed:",e); ups=[]
print("updates:",len(ups))
saved=[];big=[]
for u in ups:
    m=u.get("message") or u.get("edited_message") or {}
    if str(m.get("chat",{}).get("id"))!=C: continue
    items=[]
    if m.get("video"): items.append((m["video"],"mp4"))
    d=m.get("document")
    if d and str(d.get("mime_type","")).startswith(("video","image")):
        items.append((d,"mp4" if d["mime_type"].startswith("video") else "jpg"))
    if m.get("photo"): items.append((m["photo"][-1],"jpg"))
    for f,ext in items:
        uid=f["file_unique_id"]
        if uid in have: continue
        if f.get("file_size",0)>20*1024*1024: big.append(uid); continue
        p=api("getFile",file_id=f["file_id"])["result"]["file_path"]
        day=datetime.datetime.utcfromtimestamp(m["date"]).strftime("%Y%m%d")
        out=f"{D}/{day}_{uid}.{ext}"
        urllib.request.urlretrieve(f"https://api.telegram.org/file/bot{T}/{p}",out)
        have.add(uid); saved.append(out); print("saved",out,m.get("caption") or "")
        if m.get("caption"):
            json.dump({"caption":m["caption"]},open(out+".json","w"),ensure_ascii=False)
open("library/new.txt","w").write("\n".join(saved))
total=len([f for f in os.listdir(D) if not f.endswith(".json")])
txt=f"🎞 Clip library: {len(saved)} naye save hue, kul {total}."+(f" {len(big)} file 20MB se bari thi." if big else "")
if not ups: txt="🎞 Bot ko koi naya message nahi mila."
urllib.request.urlopen(f"https://api.telegram.org/bot{T}/sendMessage",data=urllib.parse.urlencode({"chat_id":C,"text":txt}).encode())
print(txt)
