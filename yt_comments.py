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
d = proxy("GET", "/youtube/v3/commentThreads", params=[("part", "snippet,replies", "query"), ("allThreadsRelatedToChannelId", me, "query"),
                                                     ("maxResults", "100", "query"), ("order", "time", "query"), ("textFormat", "plainText", "query")])
items = (d.get("data") or {}).get("items")
if items is None:
    sys.exit("API: " + json.dumps(d.get("data"))[:500])
for t in items:
    top = t["snippet"]["topLevelComment"]["snippet"]
    reps = (t.get("replies") or {}).get("comments", [])
    if any(r["snippet"].get("authorChannelId", {}).get("value") == me for r in reps) or top.get("authorChannelId", {}).get("value") == me:
        continue
    print("C", t["snippet"]["topLevelComment"]["id"], "|", t["snippet"].get("videoId"), "|", top["authorDisplayName"] + ":", top["textDisplay"].replace("\n", " ")[:300])
