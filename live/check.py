"""Live status, read-only: is live enabled on each channel, is it verified, and how many minutes of public video it has.
python live/check.py"""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import yt_upload as y


def get(path, **q):
    return y.proxy("GET", "/youtube/v3/" + path, params=[(k, str(v), "query") for k, v in q.items()])


def secs(d):
    m = re.fullmatch(r"P(?:(\d+)D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", d or "")
    return sum(int(x or 0) * k for x, k in zip(m.groups(), (86400, 3600, 60, 1))) if m else 0


for ch in [k[11:].lower() for k in sorted(os.environ) if k.startswith("YT_REFRESH_") and os.environ[k].strip()]:
    y.CUR[0] = ch
    if not y.direct(ch):
        print(ch, "apna token nahi"); continue
    c = get("channels", part="snippet,status,statistics,contentDetails", mine="true")["data"]["items"][0]
    out = {"ch": ch, "id_ok": c["id"] == y.CHANNELS.get(ch), "id": c["id"], "title": c["snippet"]["title"],
           "longUploads": c["status"].get("longUploadsStatus"), "subs": c["statistics"].get("subscriberCount")}
    r = get("liveBroadcasts", part="id,snippet,status", mine="true", maxResults=5)
    err = (r["data"].get("error") or {}).get("errors") if isinstance(r["data"], dict) else r["data"]
    out["live"] = {"http": r["status"], "reason": [e.get("reason") for e in err] if err else None,
                   "broadcasts": len(r["data"].get("items", [])),
                   "latest": [(b["id"], b["status"].get("lifeCycleStatus"), b["status"].get("privacyStatus")) for b in r["data"].get("items", [])[:2]]}
    ids, tok = [], ""
    while True:
        q = {"part": "contentDetails", "playlistId": c["contentDetails"]["relatedPlaylists"]["uploads"], "maxResults": 50}
        if tok:
            q["pageToken"] = tok
        p = get("playlistItems", **q)["data"]
        ids += [i["contentDetails"]["videoId"] for i in p.get("items", [])]
        tok = p.get("nextPageToken")
        if not tok:
            break
    pub, rows = 0, []
    for i in range(0, len(ids), 50):
        for v in get("videos", part="snippet,status,contentDetails,statistics", id=",".join(ids[i:i + 50]))["data"]["items"]:
            s = secs(v["contentDetails"].get("duration"))
            if v["status"]["privacyStatus"] == "public":
                pub += s
                if s > 180 or ch != "islami":
                    ch in ("adalat", "usdin", "kahani") and rows.append((v["id"], s, v["statistics"].get("viewCount"), v["snippet"]["title"][:50]))
    out["public_total_min"] = round(pub / 60, 1)
    print(json.dumps(out, ensure_ascii=False))
    for r in rows:
        print("   ", *r)
