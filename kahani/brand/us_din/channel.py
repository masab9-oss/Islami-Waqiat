"""Us Din Kya Hua Tha channel (own token YT_REFRESH_USDIN): sets banner, description and keywords, then reads them back.
    channel.py check                       only reads the channel
    channel.py meta NAME                   writes /tmp/meta_NAME.json for yt_upload.py
    channel.py record NAME VIDEO_ID AT     remembers the upload
    channel.py verify VIDEO_ID             prints language, privacy and publish time"""
import json, os, sys
import requests
D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(D))))
import yt_upload as Y  # noqa: E402
J = lambda n: json.load(open(os.path.join(D, n), encoding="utf-8"))


def call(m, ep, body=None, **q):
    r = Y.proxy(m, ep, body=body, params=[(k, v, "query") for k, v in q.items()])
    if r["status"] >= 300:
        raise SystemExit(f"{m} {ep} {r['status']} {str(r['data'])[:400]}")
    return r["data"]


def own():
    Y.CUR[0] = "usdin"
    if not Y.direct("usdin"):
        raise SystemExit("YT_REFRESH_USDIN missing or not working")
    c = call("GET", "/youtube/v3/channels", part="snippet,brandingSettings", mine="true")["items"][0]
    if c["id"] != Y.CHANNELS["usdin"]:                     # never touch another channel
        raise SystemExit(f"wrong channel: {c['id']} {c['snippet']['title']}")
    return c


cmd, args = (sys.argv + ["brand"])[1], sys.argv[2:]
if cmd == "meta":
    m = J("yt_meta.json")
    c, v = m["_common"], m[args[0]]
    json.dump({"yt_title": v["title"], "yt_description": c["desc_start"] + v["desc"] + c["desc_end"], "yt_tags": v["tags"] + c["tags"]},
              open(f"/tmp/meta_{args[0]}.json", "w", encoding="utf-8"), ensure_ascii=False)
    sys.exit()
if cmd == "record":
    up = J("uploaded.json") if os.path.exists(os.path.join(D, "uploaded.json")) else {}
    up[args[0]] = {"id": args[1], "at": args[2]}
    json.dump(up, open(os.path.join(D, "uploaded.json"), "w"), indent=1)
    sys.exit()
if cmd == "verify":
    own()
    v = call("GET", "/youtube/v3/videos", part="snippet,status,contentDetails", id=args[0])["items"][0]
    s, t = v["snippet"], v["status"]
    print("VERIFY", s["channelTitle"], "|", s["title"], "| lang", s.get("defaultLanguage"), s.get("defaultAudioLanguage"), "|", t["privacyStatus"],
          t.get("publishAt"), "|", t.get("uploadStatus"), v["contentDetails"].get("duration"), "| kids", t.get("madeForKids"))
    if (s.get("defaultLanguage"), s.get("defaultAudioLanguage")) != ("ur", "ur"):
        raise SystemExit("language is not Urdu")
    sys.exit()
if cmd == "brand":
    c = own()
    r = requests.post("https://www.googleapis.com/upload/youtube/v3/channelBanners/insert", params={"uploadType": "media"}, timeout=120,
                      headers={"Authorization": "Bearer " + Y.google_token("usdin"), "Content-Type": "image/jpeg"},
                      data=open(os.path.join(D, "banner.jpg"), "rb").read())
    print("banner", r.status_code, "" if r.ok else r.text[:300])
    r.raise_for_status()
    bs = c["brandingSettings"]
    bs.setdefault("channel", {}).update(J("channel_meta.json"))
    bs["channel"].pop("title", None)
    bs.setdefault("image", {})["bannerExternalUrl"] = r.json()["url"]
    call("PUT", "/youtube/v3/channels", part="brandingSettings", body={"id": c["id"], "brandingSettings": bs})
    print("channel description, keywords and banner set for", c["snippet"]["title"], c["snippet"].get("customUrl"))
n = own()["brandingSettings"]
print("NOW:", n["channel"].get("country"), n["channel"].get("defaultLanguage"), "| banner", bool(n.get("image", {}).get("bannerExternalUrl")),
      "|", n["channel"].get("description", "")[:80].replace("\n", " "))
