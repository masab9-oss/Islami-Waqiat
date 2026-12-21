"""Research big channels in a niche (own token, read-only). python yt_research.py CHANNEL "query1" "query2" ...
Prints top channels (by subs) found in the most-viewed Shorts for those queries, with their top Shorts."""
import json, re, sys
import yt_upload
from yt_upload import proxy
yt_upload.CUR[0] = sys.argv[1]


def get(ep, **q):
    return (proxy("GET", ep, params=[(k, str(v), "query") for k, v in q.items()]).get("data") or {})


vids = {}
QS = [q.strip() for q in " ".join(sys.argv[2:]).split(";") if q.strip()]
print("QUERIES", QS)
for q in QS:
    for order in ("viewCount", "relevance"):
        d = get("/youtube/v3/search", part="snippet", q=q, type="video", videoDuration="short", order=order,
                maxResults=50, publishedAfter="2026-03-01T00:00:00Z")
        for it in d.get("items", []):
            vids[it["id"]["videoId"]] = it["snippet"]["channelId"]
ids = list(vids)
info = {}
for i in range(0, len(ids), 50):
    for v in get("/youtube/v3/videos", part="snippet,statistics,contentDetails", id=",".join(ids[i:i + 50])).get("items", []):
        info[v["id"]] = v
chans = {}
for v in info.values():
    chans.setdefault(v["snippet"]["channelId"], []).append(v)
cid = list(chans)
cs = {}
for i in range(0, len(cid), 50):
    for c in get("/youtube/v3/channels", part="snippet,statistics", id=",".join(cid[i:i + 50])).get("items", []):
        cs[c["id"]] = c
KW = re.compile(r"space|planet|universe|galax|black hole|\bsun\b|moon|\bstars?\b|nasa|cosmic|cosmos|mars|jupiter|saturn|neptune|uranus|venus|mercury|earth|solar system|astronom|asteroid|nebula|supernova", re.I)
for k in list(chans):
    chans[k] = [v for v in chans[k] if KW.search(v["snippet"]["title"])]
    if not chans[k]:
        chans.pop(k)
rank = sorted([c for c in cs.values() if c["id"] in chans], key=lambda c: -sum(int(v["statistics"].get("viewCount", 0)) for v in chans[c["id"]]))
for c in rank[:30]:
    st = c["statistics"]
    print(f"\n### {c['snippet']['title']} | subs {int(st.get('subscriberCount',0)):,} | videos {st.get('videoCount')} | views {int(st.get('viewCount',0)):,}")
    for v in sorted(chans[c["id"]], key=lambda v: -int(v["statistics"].get("viewCount", 0)))[:6]:
        s = v["statistics"]
        dur = v["contentDetails"]["duration"]
        print(f"  {v['id']} {int(s.get('viewCount',0)):>11,} views | {int(s.get('likeCount',0) or 0):>8,} likes | {dur:>8} | {v['snippet']['title'][:95]}")
