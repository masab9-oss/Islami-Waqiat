"""Sher Ki Adalat channel (own token YT_REFRESH_ADALAT).
    python kahani/adalat/channel.py brand                      banner + description + keywords
    python kahani/adalat/channel.py settings                   texts, country, language; reads them back
    python kahani/adalat/channel.py meta NAME                  writes /tmp/meta_NAME.json for yt_upload.py
    python kahani/adalat/channel.py record NAME VIDEO_ID AT    remembers the upload
    python kahani/adalat/channel.py local NAME VIDEO_ID         Hindi and Roman title + description
    python kahani/adalat/channel.py verify VIDEO_ID            prints language, privacy and publish time
    python kahani/adalat/channel.py move NAME AT               new publish time for a scheduled video (language untouched)"""
import json, os, sys
import requests
D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(D)))
import yt_upload as Y  # noqa: E402
J = lambda n: json.load(open(os.path.join(D, n), encoding="utf-8"))
UP = os.path.join(D, "uploaded.json")


def call(m, ep, body=None, **q):
    r = Y.proxy(m, ep, body=body, params=[(k, v, "query") for k, v in q.items()])
    if r["status"] >= 300:
        raise SystemExit(f"{m} {ep} {r['status']} {str(r['data'])[:400]}")
    return r["data"]


def own():
    Y.CUR[0] = "adalat"
    if not Y.direct("adalat"):
        raise SystemExit("YT_REFRESH_ADALAT missing or not working")
    c = call("GET", "/youtube/v3/channels", part="snippet,brandingSettings", mine="true")["items"][0]
    if c["id"] != Y.CHANNELS["adalat"]:                     # never touch another channel
        raise SystemExit(f"wrong channel: {c['id']} {c['snippet']['title']}")
    return c


cmd = sys.argv[1]
if cmd == "settings":                                       # texts + country + language, then read back (banner stays)
    c = own()
    bs = c["brandingSettings"]
    bs.setdefault("channel", {}).update(J("brand/channel_meta.json"))
    bs["channel"].pop("title", None)
    call("PUT", "/youtube/v3/channels", part="brandingSettings", body={"id": c["id"], "brandingSettings": bs})
    b = own()["brandingSettings"]
    ch, want = b["channel"], J("brand/channel_meta.json")
    print("SETTINGS country", ch.get("country"), "| language", ch.get("defaultLanguage"), "| banner", bool(b.get("image", {}).get("bannerExternalUrl")),
          "| description ok", ch.get("description", "").strip() == want["description"].strip(), "| keywords", ch.get("keywords"))
    if (ch.get("country"), ch.get("defaultLanguage")) != ("PK", "ur"):
        raise SystemExit("country or language not set")
    call("PUT", "/youtube/v3/channels", part="localizations", body={"id": c["id"], "localizations": J("brand/channel_local.json")})
    print("channel languages:", sorted(call("GET", "/youtube/v3/channels", part="localizations", id=c["id"])["items"][0].get("localizations", {})))
elif cmd == "local":                                        # Hindi + Roman title/description; only this part is sent, language stays ur/ur
    own()
    m = J("yt_meta.json")
    loc = {k: {"title": m[sys.argv[2]][k][0], "description": m["_common"]["desc_start"] + m[sys.argv[2]][k][1] + m["_common"]["end_" + k]} for k in ("hi", "en")}
    assert all(len(x["title"]) <= 100 for x in loc.values())
    old = call("GET", "/youtube/v3/videos", part="localizations", id=sys.argv[3])["items"][0].get("localizations", {})
    call("PUT", "/youtube/v3/videos", part="localizations", body={"id": sys.argv[3], "localizations": {**old, **loc}})
    print("video languages:", sorted(call("GET", "/youtube/v3/videos", part="localizations", id=sys.argv[3])["items"][0].get("localizations", {})))
elif cmd == "brand":
    c = own()
    r = requests.post("https://www.googleapis.com/upload/youtube/v3/channelBanners/insert", params={"uploadType": "media"}, timeout=120,
                      headers={"Authorization": "Bearer " + Y.google_token("adalat"), "Content-Type": "image/jpeg"},
                      data=open(os.path.join(D, "brand", "banner.jpg"), "rb").read())
    print("banner", r.status_code, "" if r.ok else r.text[:300])
    r.raise_for_status()
    bs = c["brandingSettings"]
    bs.setdefault("channel", {}).update(J("brand/channel_meta.json"))
    bs["channel"].pop("title", None)
    bs.setdefault("image", {})["bannerExternalUrl"] = r.json()["url"]
    call("PUT", "/youtube/v3/channels", part="brandingSettings", body={"id": c["id"], "brandingSettings": bs})
    print("channel description, keywords and banner set for", c["snippet"]["title"], c["snippet"].get("customUrl"))
elif cmd == "meta":
    m = J("yt_meta.json")
    c, s = m["_common"], m[sys.argv[2]]
    json.dump({"yt_title": s["title"], "yt_description": c["desc_start"] + s["desc"] + c["desc_end"], "yt_tags": s["tags"] + c["tags"]},
              open(f"/tmp/meta_{sys.argv[2]}.json", "w", encoding="utf-8"), ensure_ascii=False)
elif cmd == "record":
    up = J("uploaded.json") if os.path.exists(UP) else {}
    up[sys.argv[2]] = {"id": sys.argv[3], "at": sys.argv[4]}
    json.dump(up, open(UP, "w"), indent=1)
elif cmd == "move":
    own()
    up = J("uploaded.json")
    vid, at = up[sys.argv[2]]["id"], sys.argv[3]
    st = call("GET", "/youtube/v3/videos", part="status", id=vid)["items"][0]["status"]
    if st["privacyStatus"] != "private" or not st.get("publishAt"):
        raise SystemExit("not a scheduled video, left alone")
    keep = {k: st[k] for k in ("embeddable", "license", "publicStatsViewable", "selfDeclaredMadeForKids", "containsSyntheticMedia") if k in st}
    st = call("PUT", "/youtube/v3/videos", part="status", body={"id": vid, "status": {**keep, "privacyStatus": "private", "publishAt": at}})["status"]
    if st.get("publishAt", "")[:16] != at[:16]:
        raise SystemExit(f"time not changed: {st}")
    up[sys.argv[2]]["at"] = at
    json.dump(up, open(UP, "w"), indent=1)
    print("MOVED", sys.argv[2], vid, at)
elif cmd == "verify":
    own()
    v = call("GET", "/youtube/v3/videos", part="snippet,status,contentDetails", id=sys.argv[2])["items"][0]
    s, t = v["snippet"], v["status"]
    print("VERIFY", s["channelTitle"], "|", s["title"], "| lang", s.get("defaultLanguage"), s.get("defaultAudioLanguage"), "|", t["privacyStatus"],
          t.get("publishAt"), "|", v["contentDetails"]["duration"], "| kids", t.get("madeForKids"), t.get("selfDeclaredMadeForKids"), "| category", s.get("categoryId"))
    if (s.get("defaultLanguage"), s.get("defaultAudioLanguage")) != ("ur", "ur"):
        raise SystemExit("language is not Urdu")
