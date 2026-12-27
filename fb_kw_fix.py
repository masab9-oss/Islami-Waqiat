"""27 Dec (Masab): keywords + 2-3 hashtags on everything still to go out.
Islamic Waqiat page: scheduled FB videos/reels + pending Instagram queue get the 27 Dec caption
(first line + YouTube links + keyword line + question + 3 Urdu hashtags). Times stay. Zara Socho: read only.
python fb_kw_fix.py [--apply]"""
import json, os, re, subprocess, sys, time
import requests
import dup_guard
G, IW, ZS = dup_guard.G, "1560061957181011", "1598469720011874"
APPLY = "--apply" in sys.argv
KW_SEERAH, KW_WAQIA = "Seerat un Nabi ﷺ Urdu | سیرت النبی | Islami waqiat", "Islami waqiat Urdu | اسلامی واقعات | Sahaba ke waqiat"
ASK = "کیا آپ نے یہ واقعہ پہلے سنا تھا؟ کمنٹ میں بتائیں 👇\nFollow karein, roz naya waqia 🌙"


def tags_of(c):
    return set(re.findall(r"#\w+", c or ""))


def good(c):
    return ("|" in "".join(l for l in (c or "").splitlines() if not l.startswith("#"))) and 2 <= len(tags_of(c)) <= 3


def fixed(title, c):
    ls = [l.strip() for l in (c or "").splitlines() if l.strip()]
    first = ls[0] if ls else title
    links = []
    for l in ls[1:]:
        if re.search(r"https?://\S*youtu", l) and l not in links:
            links.append(l)
    seerah = not (title or first).startswith("حضرت")   # Anbiya/Sahaba waqiat start with حضرت; the rest is Seerah
    tg = "#SeeratUnNabi #UrduIslamicStory #IslamicWaqiat" if seerah else "#IslamicWaqiat #UrduIslamicStory #HadithUrdu"
    links = links[:2]
    while True:
        out = "\n\n".join([first] + (["\n".join(links)] if links else []) + [KW_SEERAH if seerah else KW_WAQIA, ASK, tg])
        if len(out) <= 400 or not links:
            return out[:400]
        links = links[:-1]


acc = dup_guard._proxy("facebook", G + "me/accounts?fields=id,name,access_token")
acc = acc if isinstance(acc, list) else (acc or {}).get("data", [])
tok = {a["id"]: a["access_token"] for a in acc}
f = "id,title,description,published,scheduled_publish_time"
for page in (IW, ZS):
    print(f"\n#### page {page}")
    vids, seen = [], set()
    for edge in ("videos", "video_reels"):
        r = requests.get(G + page + "/" + edge, params={"access_token": tok[page], "limit": 100, "fields": f + ",status"}, timeout=60).json()
        if "error" in r:
            print(edge, "ERROR", r["error"].get("message"))
        d = r.get("data", [])
        print(edge, len(d), "items; states", sorted({str((x.get("status") or {}).get("publish_status")) + "/" + str(x.get("published")) for x in d}))
        vids += [x for x in d if x["id"] not in seen and not seen.add(x["id"])]
    if page == IW:   # scheduled reels/videos don't show in the page lists; ids come from the posting runs' logs
        for i in os.environ.get("FB_IDS", "").split():
            vids.append(requests.get(G + i, params={"access_token": tok[page], "fields": f + ",status"}, timeout=60).json())
    for v in vids:
        if "error" in v:
            print("ERROR", v["error"].get("message")); continue
        ps = (v.get("status") or {}).get("publish_status")
        if not (v.get("published") is False or ps == "scheduled"):
            continue
        c, at = v.get("description") or "", v.get("scheduled_publish_time")
        if good(c):
            print("OK  ", v["id"], at, len(tags_of(c)), "hashtags |", c.splitlines()[0][:50]); continue
        if page != IW or not APPLY:
            print("GAP ", v["id"], at, len(tags_of(c)), "hashtags |", c.splitlines()[0][:50] if c else "")
            if page == IW:
                print("     NEW", json.dumps(fixed(v.get("title", ""), c), ensure_ascii=False)[:300])
            continue
        new = fixed(v.get("title", ""), c)
        r = requests.post(G + v["id"], data={"access_token": tok[page], "description": new}, timeout=60).json()
        time.sleep(6)
        b = requests.get(G + v["id"], params={"access_token": tok[page], "fields": f}, timeout=60).json()
        ok = (b.get("description") or "").strip() == new and b.get("scheduled_publish_time") == at and b.get("published") is not True
        print("EDIT", v["id"], at, r, "READBACK", "OK" if ok else f"PROBLEM {b}")

print("\n#### Instagram queue")
p = "long/ig_queue.json"
q = json.load(open(p))
done = set(json.load(open("long/ig_done.json"))) if os.path.exists("long/ig_done.json") else set()
n = 0
for x in q:
    if x["at"] < time.time() or x["url"] in done or x.get("title", "") in done:
        continue
    if good(x.get("caption")):
        print("OK  ", time.strftime("%d %b %H:%M", time.gmtime(x["at"])), x.get("title", "")[:45]); continue
    new = fixed(x.get("title", ""), x.get("caption"))
    print("FIX " if APPLY else "GAP ", time.strftime("%d %b %H:%M", time.gmtime(x["at"])), x.get("title", "")[:45], len(new))
    if APPLY:
        x["caption"], n = new, n + 1
if APPLY and n:
    json.dump(q, open(p, "w"), ensure_ascii=False, indent=1)
    for c in (["git", "add", p], ["git", "-c", "user.name=bot", "-c", "user.email=bot@users.noreply.github.com", "commit", "-qm", "IG queue: keywords + 3 hashtags"],
              ["git", "pull", "-q", "--rebase"], ["git", "push", "-q"]):
        print(c[-1] if c[0] == "git" else "", subprocess.run(c, capture_output=True, text=True).returncode)
