"""25 Dec (Masab: naye channels par views kyun nahi): READ-ONLY jaanch. Kuch badalta nahi.
YouTube: channel status, har video ki settings + views + Analytics (traffic source), signed-out (RSS/oEmbed/search).
Facebook: naye pages + Islamic Waqiat ke videos/reels ki status aur insights."""
import json, sys, time, datetime as dt
import requests
import yt_upload as Y

YT = "https://www.googleapis.com/youtube/v3/"
YA = "https://youtubeanalytics.googleapis.com/v2/reports"


def g(ch, url, **p):
    r = requests.get(url, params=p, headers={"Authorization": "Bearer " + Y.google_token(ch)}, timeout=60)
    try:
        return r.status_code, r.json()
    except ValueError:
        return r.status_code, r.text[:300]


def yt(ch, full):
    print(f"\n######## YT {ch}")
    try:
        Y.google_token(ch)
    except BaseException as e:  # noqa: BLE001
        print("TOKEN FAIL", e); return
    s, d = g(ch, YT + "channels", part="snippet,status,statistics,contentDetails,brandingSettings", mine="true")
    c = d["items"][0]
    cid = c["id"]
    print("CHANNEL", cid, c["snippet"]["title"], "created", c["snippet"]["publishedAt"], "stats", c["statistics"])
    print("STATUS", json.dumps(c["status"]), "country", c["snippet"].get("country"),
          "lang", c["brandingSettings"].get("channel", {}).get("defaultLanguage"))
    up = c["contentDetails"]["relatedPlaylists"]["uploads"]
    ids, tok = [], None
    while True:
        p = dict(part="contentDetails", playlistId=up, maxResults=50, **({"pageToken": tok} if tok else {}))
        _, d = g(ch, YT + "playlistItems", **p)
        ids += [i["contentDetails"]["videoId"] for i in d.get("items", [])]
        tok = d.get("nextPageToken")
        if not tok:
            break
    vids = []
    for k in range(0, len(ids), 50):
        _, d = g(ch, YT + "videos", part="snippet,statistics,status,contentDetails", id=",".join(ids[k:k + 50]))
        vids += d.get("items", [])
    vids.sort(key=lambda v: v["snippet"]["publishedAt"])
    rss = requests.get("https://www.youtube.com/feeds/videos.xml", params={"channel_id": cid}, timeout=30).text
    now = dt.datetime.now(dt.timezone.utc)
    pub = [v for v in vids if v["status"]["privacyStatus"] == "public"]
    print("VIDEOS total", len(vids), "public", len(pub))
    show = vids if not full else vids[:8]   # purane channel: sirf pehli 8 videos
    for v in show:
        st, sn, cd = v["status"], v["snippet"], v["contentDetails"]
        oe = requests.get("https://www.youtube.com/oembed", params={"url": "https://www.youtube.com/watch?v=" + v["id"], "format": "json"}, timeout=30).status_code
        sh = requests.head("https://www.youtube.com/shorts/" + v["id"], allow_redirects=False, timeout=30).status_code
        print("VID", v["id"], sn["publishedAt"], st["privacyStatus"], st.get("publishAt", ""), "views", v["statistics"].get("viewCount"),
              "likes", v["statistics"].get("likeCount"), "dur", cd["duration"], "| kids", st.get("madeForKids"), "selfKids", st.get("selfDeclaredMadeForKids"),
              "upl", st.get("uploadStatus"), st.get("rejectionReason", ""), st.get("failureReason", ""), "lic", st.get("license"), "embed", st.get("embeddable"),
              "| rating", json.dumps(cd.get("contentRating", {})), "region", json.dumps(cd.get("regionRestriction", {})), "| rss", v["id"] in rss,
              "oembed", oe, "shortsURL", sh, "| lang", sn.get("defaultLanguage"), sn.get("defaultAudioLanguage"), "cat", sn.get("categoryId"), "|", sn["title"][:60])
    # Analytics: din-ba-din views (channel ki pehli 10 din) + naye channel mein traffic source
    start = c["snippet"]["publishedAt"][:10]
    s, d = g(ch, YA, ids="channel==MINE", startDate=start, endDate=now.strftime("%Y-%m-%d"), metrics="views,estimatedMinutesWatched", dimensions="day", sort="day")
    print("ANALYTICS day", s, json.dumps(d)[:900] if s != 200 else [r for r in d.get("rows", [])][:12])
    if not full:
        s, d = g(ch, YA, ids="channel==MINE", startDate=start, endDate=now.strftime("%Y-%m-%d"), metrics="views", dimensions="insightTrafficSourceType")
        print("ANALYTICS source", s, d.get("rows") if s == 200 else json.dumps(d)[:300])
        for v in pub[:6]:
            s, d = g(ch, YA, ids="channel==MINE", startDate=start, endDate=now.strftime("%Y-%m-%d"), metrics="views,averageViewPercentage", filters="video==" + v["id"])
            print("ANALYTICS vid", v["id"], s, d.get("rows") if s == 200 else json.dumps(d)[:200])
        if pub:   # signed-out search: kya title se video milti hai
            s, d = g(ch, YT + "search", part="snippet", q=pub[0]["snippet"]["title"][:60], type="video", maxResults=25)
            found = [i["id"]["videoId"] for i in d.get("items", [])] if s == 200 else []
            print("SEARCH title", pub[0]["id"], "found" if pub[0]["id"] in found else "NOT in top 25", s)
        s, d = g(ch, YT + "search", part="snippet", channelId=cid, type="video", maxResults=25, order="date")
        print("SEARCH channel", s, len(d.get("items", [])) if s == 200 else json.dumps(d)[:200], "of", len(pub), "public")


PAGES = {"Sher Ki Adalat": "1491929814007980", "Us Din Kya Hua Tha": "1589723437550167", "Zara Socho": "1598469720011874", "Islamic Waqiat": "1560061957181011"}
G = "https://graph.facebook.com/v19.0/"


def fb():
    import dup_guard
    acc = dup_guard._proxy("facebook", G + "me/accounts?fields=id,name,access_token&limit=100")
    acc = acc if isinstance(acc, list) else (acc or {}).get("data", [])
    tk = {a["id"]: a["access_token"] for a in acc}
    for name, pid in PAGES.items():
        print(f"\n######## FB {name} {pid}")
        t = tk.get(pid)
        if not t:
            print("NO TOKEN"); continue
        r = requests.get(G + pid, params={"access_token": t, "fields": "name,is_published,followers_count,fan_count,verification_status,category,link,has_transitioned_to_new_page_experience,is_permanently_closed,restrictions"}, timeout=60).json()
        if "error" in r:
            r = requests.get(G + pid, params={"access_token": t, "fields": "name,is_published,followers_count,fan_count,verification_status,category,link"}, timeout=60).json()
        print("PAGE", json.dumps(r, ensure_ascii=False))
        for edge in ("video_reels", "videos"):
            r = requests.get(G + pid + "/" + edge, params={"access_token": t, "limit": 12, "fields": "id,created_time,updated_time,published,status,length,permalink_url,description"}, timeout=60).json()
            print(edge.upper(), "n", len(r.get("data", [])), r.get("error", ""))
            for x in r.get("data", [])[:12]:
                ins = requests.get(G + x["id"] + "/video_insights", params={"access_token": t}, timeout=60).json()
                m = {i["name"]: i["values"][0]["value"] for i in ins.get("data", []) if i.get("values")}
                keep = {k: v for k, v in m.items() if any(w in k for w in ("plays", "impressions", "views", "reach", "replay")) and not isinstance(v, dict)}
                print("  ", x["id"], x.get("created_time"), "pub", x.get("published"), json.dumps(x.get("status", {})), "len", x.get("length"),
                      "|", json.dumps(keep)[:300], ins.get("error", {}).get("message", "") if "error" in ins else "", "|", (x.get("description") or "")[:40].replace("\n", " "))
        r = requests.get(G + pid + "/insights", params={"access_token": t, "metric": "page_impressions_unique,page_video_views,page_post_engagements", "period": "day"}, timeout=60).json()
        print("PAGE INSIGHTS", json.dumps([(i["name"], [v["value"] for v in i["values"]]) for i in r.get("data", [])])[:500], r.get("error", {}).get("message", ""))


if __name__ == "__main__":
    for ch in ("adalat", "usdin", "kahani"):
        yt(ch, False)
    for ch in ("islami", "hairat", "animal", "space"):
        yt(ch, True)
    try:
        fb()
    except Exception as e:  # noqa: BLE001
        print("FB fail", e)
