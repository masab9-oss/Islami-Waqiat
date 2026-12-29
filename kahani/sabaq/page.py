"""Settings of the sabaq Facebook page (never a video post). page.py check | set"""
import os, sys, time
sys.path.insert(0, os.getcwd())
import requests, dup_guard
G, PAGE = dup_guard.G, "1598469720011874"
D = os.path.dirname(os.path.abspath(__file__)) + "/page/"
ABOUT = "Ek sawal, ek purana waqia, aaj ki zindagi, aur ek chhota sa sabaq. Hamari apni cartoon kahaniyan."
DESC = ("Har video ek sawal se shuru hoti hai, phir ek sacha waqia, phir hamari aaj ki zindagi, aur aakhir mein ek chhota sa kaam jo aaj hi ho sake.\n\n"
        "Script aur cartoon tasveerein hamari apni hain. Jahan hadith aati hai, us ka hawala video par likha hota hai.")
acc = dup_guard._proxy("facebook", G + "me/accounts?fields=id,name,access_token&limit=100")
acc = acc if isinstance(acc, list) else (acc or {}).get("data", [])
tok = next(a["access_token"] for a in acc if a["id"] == PAGE)
def show(when):
    r = requests.get(G + PAGE, params={"access_token": tok, "fields": "name,about,description,category,website,is_published,followers_count,cover,picture.type(large){url,is_silhouette}"}, timeout=60).json()
    print("RESULT", when, {k: (v if k not in ("cover", "picture") else (v.get("id") or v.get("data", {}).get("is_silhouette"))) for k, v in r.items()}, flush=True)
def post(path, what, files=None, **d):
    r = requests.post(G + path, data={"access_token": tok, **d}, files=files, timeout=120).json()
    print("RESULT", what, "OK" if r.get("success") or r.get("id") else r.get("error", r), flush=True)
    return r
show("before")
if sys.argv[1] == "bio":
    u = requests.get(G + PAGE + "/picture", params={"access_token": tok, "width": 720, "redirect": "0"}, timeout=60).json()["data"]
    open(D + "old_picture.jpg", "wb").write(requests.get(u["url"], timeout=60).content)   # what the page had before we change it
    post(PAGE, "about", about=ABOUT)
    post(PAGE, "description", description=DESC)
    time.sleep(5); show("after")
if sys.argv[1] == "art":
    post(PAGE + "/picture", "profile picture", files={"source": open(D + "profile.jpg", "rb")}, no_feed_story="true")
    r = post(PAGE + "/photos", "cover upload", files={"source": open(D + "cover.jpg", "rb")}, published="false")
    if r.get("id"): post(PAGE, "cover", cover=r["id"], no_feed_story="true")
    time.sleep(10); show("after")
if sys.argv[1] == "pic":
    post(PAGE + "/picture", "profile picture", files={"source": open(D + "profile.jpg", "rb")}, no_feed_story="true")
    time.sleep(12)
    u = requests.get(G + PAGE + "/picture", params={"access_token": tok, "width": 480, "redirect": "0"}, timeout=60).json()["data"]
    open(D + "live_picture.jpg", "wb").write(requests.get(u["url"], timeout=60).content)   # read back what the page shows now
if sys.argv[1] == "post":     # schedules the approved video; only after Masab's yes. POST_AT = 2026-12-25T15:00:00Z
    import datetime as dt, json, subprocess, fb_gate, yt_upload as Y
    ST = os.environ["STORY"]; B = os.path.dirname(D[:-1]) + "/" + ST; log = B + "/posted.json"
    vid = B + "/video.mp4"; cap = open(B + "/fb_caption.txt", encoding="utf-8").read().strip()
    at = dt.datetime.fromisoformat(os.environ["POST_AT"].replace("Z", "+00:00"))
    bad = fb_gate.check(vid, cap)
    if at.timestamp() < time.time() + 20 * 60: bad.append("time is too soon")
    if os.path.exists(log): bad.append("already scheduled")
    dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", vid]))
    print("RESULT check", f"{dur:.1f}s", at.isoformat(), bad or "OK", flush=True)
    if bad: sys.exit(1)
    a = {"page_id": PAGE, "file_url": f"https://raw.githubusercontent.com/masab9-oss/Islami-Waqiat/{os.environ['GITHUB_SHA']}/kahani/sabaq/{ST}/video.mp4",
         "description": cap, "title": cap.split("\n")[0], "scheduled_publish_time": int(at.timestamp())}
    slug, a = "FACEBOOK_PUBLISH_PAGE_REEL", {**a, "video_state": "SCHEDULED", "is_ai_generated": True}   # 29 Dec (Masab): 30-40 s, AI label; use fb_shorts.yml on main (it also counts 1-2 a day)
    out = Y.tool("COMPOSIO_MULTI_EXECUTE_TOOL", {"tools": [{"tool_slug": slug, "arguments": a}], "sync_response_to_workbench": False, "thought": "Schedule the video on its page"})
    r = (((out.get("data") or {}).get("results") or [{}])[0]).get("response") or {}
    print("RESULT post", json.dumps(r)[:400], flush=True)
    d = r.get("data") or {}; i = d.get("id") or d.get("video_id") or (d.get("data") or {}).get("id")
    if not i: sys.exit(1)
    json.dump({"id": i, "at": os.environ["POST_AT"]}, open(log, "w")); time.sleep(20)
    print("RESULT now", requests.get(G + str(i), params={"access_token": tok, "fields": "published,scheduled_publish_time,status,length"}, timeout=60).json())
if sys.argv[1] == "look":     # reads the scheduled/published video back
    import json
    import glob
    for f in sorted(glob.glob(os.path.dirname(D[:-1]) + "/*/posted.json")):
        i = json.load(open(f))["id"]; print("RESULT video", f.split("/")[-2], requests.get(G + str(i), params={"access_token": tok, "fields": "published,scheduled_publish_time,status,length,permalink_url,views"}, timeout=60).json())
    for e in ("scheduled_posts?fields=id,scheduled_publish_time,message", "video_reels?fields=id,description,status,scheduled_publish_time"):   # everything the page holds, so a failed try is not posted twice
        for x in requests.get(G + PAGE + "/" + e, params={"access_token": tok, "limit": 25}, timeout=60).json().get("data", [])[:25]:
            print("RESULT", e.split("?")[0], x.get("id"), x.get("scheduled_publish_time"), (x.get("status") or {}).get("video_status"), ((x.get("status") or {}).get("publishing_phase") or {}).get("publish_status"), (x.get("message") or x.get("description") or "")[:40].replace("\n", " "))
if sys.argv[1] == "captions":     # puts fb_caption.txt on the reels that are still scheduled (text only), then lists comments on the live ones
    import glob, json
    F = "description,published,scheduled_publish_time"
    for f in sorted(glob.glob(os.path.dirname(D[:-1]) + "/*/posted.json")):
        i, n = json.load(open(f))["id"], f.split("/")[-2]
        get = lambda: requests.get(G + str(i), params={"access_token": tok, "fields": F}, timeout=60).json()
        old = get()
        if old.get("published") is not False:
            c = requests.get(G + str(i) + "/comments", params={"access_token": tok, "fields": "id,from,message,created_time,comments{from,message}", "limit": 50}, timeout=60).json()
            print("RESULT comments", n, json.dumps(c.get("data", c), ensure_ascii=False)[:1500], flush=True); continue
        text = open(os.path.dirname(f) + "/fb_caption.txt", encoding="utf-8").read().strip()
        if (old.get("description") or "").strip() != text:
            r = requests.post(G + str(i), data={"access_token": tok, "description": text}, timeout=60).json()
            if not r.get("success"): sys.exit(f"RESULT {n} {r.get('error') or r}")
            time.sleep(8)
        now = get(); ok = (now.get("description") or "").strip() == text and all(now.get(k) == old.get(k) for k in ("published", "scheduled_publish_time"))
        print("RESULT caption", n, now.get("scheduled_publish_time"), "OK" if ok else f"PROBLEM {old} -> {now}", flush=True)
        if not ok: sys.exit(1)
