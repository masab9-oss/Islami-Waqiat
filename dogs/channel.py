"""Funny dogs channel (own login YT_REFRESH_PAWS).
    check | brand | upload NAME UTC-TIME | verify NAME | label NAME | tags NAME | move NAME UTC-TIME | hold NAME (unschedule, keep private)
dogs/id.txt holds the channel id once Masab confirmed it; nothing is changed without it."""
import json, os, sys, time
import requests
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(D))
import yt_upload as Y  # noqa: E402


def call(m, ep, body=None, **q):
    r = Y.proxy(m, ep, body=body, params=[(k, v, "query") for k, v in q.items()])
    if r["status"] >= 300:
        raise SystemExit(f"{m} {ep} {r['status']} {str(r['data'])[:400]}")
    return r


def own(change=False):
    Y.CUR[0] = "paws"
    if not Y.direct("paws"):
        raise SystemExit("YT_REFRESH_PAWS missing or not working")
    c = call("GET", "/youtube/v3/channels", part="snippet,brandingSettings,status,statistics", mine="true")["data"]["items"][0]
    print("KIDS", c["status"].get("selfDeclaredMadeForKids"), c["status"].get("madeForKids")); print("CHANNEL", c["id"], "|", c["snippet"]["title"], "|", c["snippet"].get("customUrl"), "| videos", c["statistics"].get("videoCount"))
    if change:
        p = D + "/id.txt"
        if not os.path.exists(p) or open(p).read().strip() != c["id"]:
            raise SystemExit("channel id not confirmed in dogs/id.txt: nothing changed")
    return c


def done():
    p = D + "/uploaded.json"
    return json.load(open(p)) if os.path.exists(p) else {}


def verify(vid):
    v = call("GET", "/youtube/v3/videos", part="snippet,status,contentDetails", id=vid)["data"]["items"][0]; s, t = v["snippet"], v["status"]
    print("RAW", json.dumps(t), s.get("tags"), "HASHTAGS" , "#funnydogs" in s["description"])
    print("VERIFY", s["channelTitle"], "|", s["title"], "|", s.get("defaultLanguage"), s.get("defaultAudioLanguage"), "|", t["privacyStatus"], t.get("publishAt"),
          t.get("uploadStatus"), "| kids", t.get("madeForKids"), "| AI label", t.get("containsSyntheticMedia"), "| tags", len(s.get("tags", [])), v["contentDetails"]["duration"])


cmd, a = (sys.argv + ["check"])[1], sys.argv[2:]
if cmd == "brand":
    c = own(True)
    r = requests.post("https://www.googleapis.com/upload/youtube/v3/channelBanners/insert", params={"uploadType": "media"}, timeout=120,
                      headers={"Authorization": "Bearer " + Y.google_token("paws"), "Content-Type": "image/jpeg"}, data=open(D + "/banner.jpg", "rb").read())
    print("banner", r.status_code, "" if r.ok else r.text[:300]); r.raise_for_status()
    bs = c["brandingSettings"]; bs.setdefault("channel", {}).update(json.load(open(D + "/channel.json"))); bs["channel"].pop("title", None)
    bs.setdefault("image", {})["bannerExternalUrl"] = r.json()["url"]
    call("PUT", "/youtube/v3/channels", part="brandingSettings", body={"id": c["id"], "brandingSettings": bs})
    call("PUT", "/youtube/v3/channels", part="status", body={"id": c["id"], "status": {"selfDeclaredMadeForKids": False}})
    c = own(); n = c["brandingSettings"]
    print("NOW", n["channel"].get("defaultLanguage"), "|", n["channel"].get("keywords"), "| banner", bool(n.get("image", {}).get("bannerExternalUrl")),
          "| kids", c["status"].get("selfDeclaredMadeForKids"), "|", n["channel"].get("description", "")[:60])
elif cmd == "upload":
    name, at = a; own(True); u = done()
    if name in u:
        raise SystemExit(name + " is already uploaded")
    m, f = json.load(open(f"{D}/{name}.json", encoding="utf-8")), f"{D}/{name}.mp4"
    r = Y.proxy("POST", "/upload/youtube/v3/videos", body={
        "snippet": {"title": m["title"], "description": m["description"], "tags": m["tags"], "categoryId": "15", "defaultLanguage": "en", "defaultAudioLanguage": "en"},
        "status": {"privacyStatus": "private", "publishAt": at, "selfDeclaredMadeForKids": False, "containsSyntheticMedia": True}},
        params=[("uploadType", "resumable", "query"), ("part", "snippet,status", "query"), ("X-Upload-Content-Type", "video/mp4", "header"),
                ("X-Upload-Content-Length", str(os.path.getsize(f)), "header")])
    h = {k.lower(): v for k, v in r["headers"].items()}
    if "location" not in h:
        raise SystemExit(f"upload not started: {r['status']} {str(r['data'])[:400]}")
    vid = Y.put_file(h["location"], f)["id"]; u[name] = {"id": vid, "at": at}
    json.dump(u, open(D + "/uploaded.json", "w"), indent=1); print("UPLOADED", name, vid, at); verify(vid)
elif cmd == "label":                                      # says again that the video is AI-made; time and privacy stay as they are
    own(True); i = done()[a[0]]["id"]; t = call("GET", "/youtube/v3/videos", part="status", id=i)["data"]["items"][0]["status"]
    b = {k: t[k] for k in ("license", "embeddable", "publicStatsViewable", "privacyStatus", "publishAt") if k in t}
    r = call("PUT", "/youtube/v3/videos", part="status", body={"id": i, "status": dict(b, selfDeclaredMadeForKids=False, containsSyntheticMedia=True)})
    print("RAW answer", json.dumps(r["data"].get("status"))); verify(i)
elif cmd == "move":                                       # gives a scheduled video another publish time
    own(True); u = done(); i = u[a[0]]["id"]; t = call("GET", "/youtube/v3/videos", part="status", id=i)["data"]["items"][0]["status"]
    if t["privacyStatus"] != "private":
        raise SystemExit("already public: not touched")
    b = {k: t[k] for k in ("license", "embeddable", "publicStatsViewable") if k in t}
    r = call("PUT", "/youtube/v3/videos", part="status", body={"id": i, "status": dict(b, privacyStatus="private", publishAt=a[1], selfDeclaredMadeForKids=False, containsSyntheticMedia=True)})
    u[a[0]]["at"] = a[1]; json.dump(u, open(D + "/uploaded.json", "w"), indent=1); print("MOVED", a[0], i, json.dumps(r["data"].get("status")))
elif cmd == "hold":                                       # takes the date off and keeps the video private; nothing is deleted
    own(True); u = done(); i = u[a[0]]["id"]; t = call("GET", "/youtube/v3/videos", part="status", id=i)["data"]["items"][0]["status"]
    if t["privacyStatus"] != "private":
        raise SystemExit("already public: not touched")
    b = {k: t[k] for k in ("license", "embeddable", "publicStatsViewable") if k in t}
    call("PUT", "/youtube/v3/videos", part="status", body={"id": i, "status": dict(b, privacyStatus="private", selfDeclaredMadeForKids=False, containsSyntheticMedia=True)})
    for _ in range(6):                                      # YouTube can show the old date for some seconds
        time.sleep(10); n = call("GET", "/youtube/v3/videos", part="status", id=i)["data"]["items"][0]["status"]
        if not n.get("publishAt"):
            break
    if n.get("publishAt") or n["privacyStatus"] != "private":
        raise SystemExit("still scheduled: " + json.dumps(n))
    u[f"{a[0]}_held_{i}"] = u.pop(a[0]); json.dump(u, open(D + "/uploaded.json", "w"), indent=1); print("HELD", i, json.dumps(n))
elif cmd == "tags":                                       # writes title, description and tags from dogs/NAME.json again
    own(True); m = json.load(open(f"{D}/{a[0]}.json", encoding="utf-8")); i = done()[a[0]]["id"]
    r = call("PUT", "/youtube/v3/videos", part="snippet", body={"id": i, "snippet": {"title": m["title"], "description": m["description"], "tags": m["tags"],
        "categoryId": "15", "defaultLanguage": "en", "defaultAudioLanguage": "en"}})
    print("TAGS answer", r["data"]["snippet"].get("tags")); time.sleep(20); verify(i)
elif cmd == "verify":
    own(); verify(done()[a[0]]["id"])
else:
    own()
