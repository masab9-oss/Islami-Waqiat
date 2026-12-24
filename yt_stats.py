"""Per-video numbers of one channel (own token, read-only): python yt_stats.py CHANNEL
Prints every upload: published time (UTC), views, likes, comments, length, title. Masab 24 Dec: "Wild ke views gir rahe hain"."""
import re, sys
import yt_upload
from yt_upload import proxy

yt_upload.CUR[0] = sys.argv[1]
ch = proxy("GET", "/youtube/v3/channels", params=[("part", "contentDetails,statistics,snippet", "query"), ("mine", "true", "query")])["data"]["items"][0]
print("CHANNEL", ch["snippet"]["title"], ch["statistics"])
up = ch["contentDetails"]["relatedPlaylists"]["uploads"]
ids, tok = [], None
while True:
    p = [("part", "contentDetails", "query"), ("playlistId", up, "query"), ("maxResults", "50", "query")] + ([("pageToken", tok, "query")] if tok else [])
    d = proxy("GET", "/youtube/v3/playlistItems", params=p)["data"]
    ids += [i["contentDetails"]["videoId"] for i in d.get("items", [])]
    tok = d.get("nextPageToken")
    if not tok:
        break
rows = []
for k in range(0, len(ids), 50):
    d = proxy("GET", "/youtube/v3/videos", params=[("part", "snippet,statistics,status,contentDetails", "query"), ("id", ",".join(ids[k:k + 50]), "query")])["data"]
    for v in d.get("items", []):
        st, s = v.get("statistics", {}), v["status"]
        m = re.match(r"PT(?:(\d+)M)?(?:(\d+)S)?", v["contentDetails"]["duration"])
        sec = int(m.group(1) or 0) * 60 + int(m.group(2) or 0) if m else 0
        when = s.get("publishAt") if s["privacyStatus"] != "public" else v["snippet"]["publishedAt"]
        rows.append((when or "", s["privacyStatus"], int(st.get("viewCount", 0)), int(st.get("likeCount", 0)),
                     int(st.get("commentCount", 0)), sec, v["id"], v["snippet"]["title"][:70]))
for r in sorted(rows):
    print("ROW", *r, sep=" | ")
