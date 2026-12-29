"""Move scheduled Shorts to given slots and read them back from YouTube.
python yt_reslot.py CHANNEL ID=2026-12-18T01:30:00Z [ID=... ...]"""
import json, sys
import yt_upload
from yt_upload import proxy

ch, pairs = sys.argv[1], [a.split("=", 1) for a in sys.argv[2:]]
yt_upload.CUR[0] = ch
SLOTS = {"space": "spacefacts/slots.json", "animal": "animalfacts/slots.json", "hairat": "hairatfacts/slots.json", "islami": "shorts_slots.json"}[ch]
d = json.load(open(SLOTS))
ids = {v for v, _ in pairs}
d = {k: v for k, v in d.items() if v not in ids}
for vid, at in pairs:
    body = {"id": vid, "status": {"privacyStatus": "private", "publishAt": at, "selfDeclaredMadeForKids": False}}
    r = proxy("PUT", "/youtube/v3/videos?part=status", body=body)
    print("PUT", vid, r.get("status"), str(r.get("data"))[:300])
    if at in d and d[at] != vid:
        sys.exit(f"::error::slot {at} already has {d[at]}")
    d[at] = vid
for vid, at in pairs:   # read back, the real truth
    v = proxy("GET", "/youtube/v3/videos", params=[("part", "status,snippet", "query"), ("id", vid, "query")])["data"]["items"][0]
    print("VERIFIED", vid, v["status"]["privacyStatus"], v["status"].get("publishAt"), v["snippet"]["title"][:50])
    if (v["status"].get("publishAt") or "")[:16] != at[:16]:
        sys.exit("::error::not scheduled: " + vid)
json.dump(dict(sorted(d.items())), open(SLOTS, "w"), indent=0)
print("slots:", json.load(open(SLOTS)))
