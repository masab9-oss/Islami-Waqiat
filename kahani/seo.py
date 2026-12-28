"""Asal Kahani Yeh Thi: help YouTube understand the channel (own token, YT_REFRESH_KAHANI).

python kahani/seo.py all        -> playlist (create once) + every uploaded video: title/desc/tags from
                                   yt_meta.json (languages kept ur/ur), add to playlist, channel keywords
python kahani/seo.py add NAME   -> only add that story's video to the playlist
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import yt_upload as Y
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import schedule as S

D = os.path.dirname(os.path.abspath(__file__))
PL = os.path.join(D, "brand", "playlist.txt")
Y.CUR[0] = "kahani"
assert Y.direct("kahani"), "YT_REFRESH_KAHANI missing"


def call(m, ep, body=None, **q):
    r = Y.proxy(m, ep, body=body, params=[(k, v, "query") for k, v in q.items()])
    print(m, ep, r["status"], "" if r["status"] < 300 else str(r["data"])[:300])
    return r


def playlist():
    if os.path.exists(PL):
        return open(PL).read().strip()
    r = call("POST", "/youtube/v3/playlists", part="snippet,status", body={
        "snippet": {"title": "اصل کہانیاں | Bachpan Ki Kahaniyan Naye Twist Ke Saath", "defaultLanguage": "ur",
                    "description": "بچپن کی مشہور کہانیاں، نئے موڑ، مزاح اور سبق کے ساتھ۔ Urdu / Hindi moral stories with a twist."},
        "status": {"privacyStatus": "public"}})
    pid = r["data"]["id"]
    open(PL, "w").write(pid)
    return pid


def in_playlist(pid):
    r = call("GET", "/youtube/v3/playlistItems", part="contentDetails", playlistId=pid, maxResults="50")
    return {i["contentDetails"]["videoId"] for i in (r["data"].get("items") or [])}


def add(name, pid=None, have=None):
    pid = pid or playlist()
    vid = S.uploaded()[name]["id"]
    if have is None:
        have = in_playlist(pid)
    if vid not in have:
        call("POST", "/youtube/v3/playlistItems", part="snippet",
             body={"snippet": {"playlistId": pid, "resourceId": {"kind": "youtube#video", "videoId": vid}}})


def fix_meta(name):
    vid = S.uploaded()[name]["id"]
    S.meta(name)
    m = json.load(open(f"/tmp/meta_{name}.json", encoding="utf-8"))
    title = (m["yt_title"][:92] + " #shorts")[:100]
    sn = {"title": title, "description": m["yt_description"][:4900], "tags": m["yt_tags"], "categoryId": "24",
          "defaultLanguage": "ur", "defaultAudioLanguage": "ur"}
    call("PUT", "/youtube/v3/videos", part="snippet", body={"id": vid, "snippet": sn})
    g = call("GET", "/youtube/v3/videos", part="snippet,status", id=vid)["data"]["items"][0]
    print(name, vid, "lang:", g["snippet"].get("defaultLanguage"), g["snippet"].get("defaultAudioLanguage"),
          "| publishAt:", g["status"].get("publishAt"), "|", g["snippet"]["title"])


def channel():
    meta = json.load(open(os.path.join(D, "brand", "channel_meta.json"), encoding="utf-8"))
    r = call("GET", "/youtube/v3/channels", part="brandingSettings", mine="true")
    b = r["data"]["items"][0]
    bs = b["brandingSettings"]
    bs.setdefault("channel", {}).update(keywords=meta["keywords"], country="PK", defaultLanguage="ur",
                                        description=meta["description"])
    call("PUT", "/youtube/v3/channels", part="brandingSettings", body={"id": b["id"], "brandingSettings": bs})


def check():
    items = dict(S.uploaded())
    tp = os.path.join(D, "tests", "uploaded.txt")
    if os.path.exists(tp):
        for l in open(tp):
            p = l.split()
            if len(p) >= 2:
                items["test_" + p[0]] = {"id": p[1]}
    for n, v in items.items():
        g = call("GET", "/youtube/v3/videos", part="snippet,status,statistics,contentDetails,processingDetails", id=v["id"])["data"].get("items") or []
        if not g:
            print(n, v["id"], "NOT FOUND"); continue
        g = g[0]; st, cd = g["status"], g["contentDetails"]
        print(n, v["id"], json.dumps({"privacy": st.get("privacyStatus"), "publishAt": st.get("publishAt"), "upload": st.get("uploadStatus"),
              "reject": st.get("rejectionReason"), "kids": st.get("madeForKids"), "selfKids": st.get("selfDeclaredMadeForKids"),
              "embed": st.get("embeddable"), "license": st.get("license"), "stats": g.get("statistics"), "dur": cd.get("duration"),
              "region": cd.get("regionRestriction"), "rating": cd.get("contentRating"), "lang": [g["snippet"].get("defaultLanguage"), g["snippet"].get("defaultAudioLanguage")],
              "proc": (g.get("processingDetails") or {}).get("processingStatus"), "published": g["snippet"].get("publishedAt")}))
        if n.startswith("test_"):
            print("TITLE", g["snippet"]["title"]); print("DESC", g["snippet"]["description"])
    r = call("GET", "/youtube/v3/channels", part="status,statistics,brandingSettings,snippet", mine="true")["data"]["items"][0]
    print("CHANNEL", json.dumps({"status": r.get("status"), "stats": r.get("statistics"), "country": r["brandingSettings"]["channel"].get("country"), "thumb": r["snippet"]["thumbnails"]["default"]["url"], "banner": bool(r["brandingSettings"].get("image"))}))


if __name__ == "__main__":
    if sys.argv[1] == "check":
        check()
    elif sys.argv[1] == "add":
        add(sys.argv[2])
    else:
        pid = playlist()
        have = in_playlist(pid)
        for n in S.uploaded():
            fix_meta(n)
            add(n, pid, have)
        channel()

