"""List unanswered comments on a channel, or reply to them (own token).
python yt_comments.py CHANNEL               -> prints  C <commentId> | <video title-ish id> | <author>: <text>
python yt_comments.py CHANNEL replies.json  -> {"commentId": "reply text", ...} posts each reply, prints OK/FAIL
Never deletes or hides anything."""
import json, sys
import yt_upload
from yt_upload import proxy
CH = {"space": "UCMyPZ_yEPXSec2jYXZwiokA", "animal": "UC0fvTtwj2KAQI5dQEuZODMw"}
yt_upload.CUR[0] = sys.argv[1]
if len(sys.argv) > 2 and sys.argv[2]:
    for cid, text in json.load(open(sys.argv[2])).items():
        r = proxy("POST", "/youtube/v3/comments?part=snippet", body={"snippet": {"parentId": cid, "textOriginal": text}})
        print("OK" if r.get("status") == 200 else "FAIL", cid, r.get("status"), "" if r.get("status") == 200 else json.dumps(r.get("data"))[:300])
    sys.exit(0)
me = CH.get(sys.argv[1]) or proxy("GET", "/youtube/v3/channels", params=[("part", "id", "query"), ("mine", "true", "query")])["data"]["items"][0]["id"]
def pages(params):
    tok = None
    while True:
        ps = params + ([("pageToken", tok, "query")] if tok else [])
        d = proxy("GET", "/youtube/v3/commentThreads", params=ps)
        data = d.get("data") or {}
        if "items" not in data:
            print("API", json.dumps(data)[:300]); return
        yield from data["items"]
        tok = data.get("nextPageToken")
        if not tok:
            return


base = [("part", "snippet,replies", "query"), ("maxResults", "100", "query"), ("textFormat", "plainText", "query")]
threads = {}
for mod in ("published", "heldForReview", "likelySpam"):
    for t in pages(base + [("allThreadsRelatedToChannelId", me, "query"), ("moderationStatus", mod, "query")]):
        threads[t["id"]] = (t, mod)
# every upload, one by one (old videos too)
up = proxy("GET", "/youtube/v3/channels", params=[("part", "contentDetails", "query"), ("id", me, "query")])["data"]["items"][0]["contentDetails"]["relatedPlaylists"]["uploads"]
vids, tok = [], None
while True:
    ps = [("part", "contentDetails", "query"), ("playlistId", up, "query"), ("maxResults", "50", "query")] + ([("pageToken", tok, "query")] if tok else [])
    d = proxy("GET", "/youtube/v3/playlistItems", params=ps)["data"]
    vids += [x["contentDetails"]["videoId"] for x in d.get("items", [])]
    tok = d.get("nextPageToken")
    if not tok:
        break
for v in vids:
    for t in pages(base + [("videoId", v, "query")]):
        threads.setdefault(t["id"], (t, "published"))
print("VIDEOS", len(vids), "THREADS", len(threads))
need = 0
for tid, (t, mod) in threads.items():
    top = t["snippet"]["topLevelComment"]["snippet"]
    if top.get("authorChannelId", {}).get("value") == me:
        continue
    n = t["snippet"].get("totalReplyCount", 0)
    reps = (t.get("replies") or {}).get("comments", [])
    if n > len(reps):   # fetch all replies
        r = proxy("GET", "/youtube/v3/comments", params=[("part", "snippet", "query"), ("parentId", tid, "query"), ("maxResults", "100", "query"), ("textFormat", "plainText", "query")])
        reps = (r.get("data") or {}).get("items", reps)
    reps = sorted(reps, key=lambda r: r["snippet"]["publishedAt"])
    mine = [r for r in reps if r["snippet"].get("authorChannelId", {}).get("value") == me]
    if not mine:
        need += 1
        print("C", tid, "|", t["snippet"].get("videoId"), "|", mod, "|", top["authorDisplayName"] + ":", top["textDisplay"].replace("\n", " ")[:300])
        continue
    last_mine = mine[-1]["snippet"]["publishedAt"]
    for r in reps:   # someone answered after our reply
        if r["snippet"]["publishedAt"] > last_mine and r["snippet"].get("authorChannelId", {}).get("value") != me:
            need += 1
            print("R", tid, "|", t["snippet"].get("videoId"), "|", r["snippet"]["authorDisplayName"] + ":", r["snippet"]["textDisplay"].replace("\n", " ")[:300])
print("NEED", need)
