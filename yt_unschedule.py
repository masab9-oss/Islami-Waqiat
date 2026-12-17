"""Take a scheduled (private + publishAt) Short off its slot: stays private, publishAt cleared, slot freed.
python yt_unschedule.py CHANNEL VIDEO_ID [VIDEO_ID ...]"""
import json, sys
import yt_upload
from yt_upload import proxy

ch, ids = sys.argv[1], sys.argv[2:]
yt_upload.CUR[0] = ch
SLOTS = {"space": "spacefacts/slots.json", "animal": "animalfacts/slots.json", "hairat": "hairatfacts/slots.json"}[ch]
for vid in ids:
    # YouTube keeps publishAt on a private->private PUT; going via unlisted clears it, then back to private
    for pv in ("unlisted", "private"):
        body = {"id": vid, "status": {"privacyStatus": pv, "selfDeclaredMadeForKids": False}}
        r = proxy("PUT", "/youtube/v3/videos?part=status", body=body)
    st = (r.get("data") or {}).get("status") or {}
    print(vid, r.get("status"), st.get("privacyStatus"), st.get("publishAt"))
    if st.get("publishAt"):
        sys.exit("::error::still scheduled: " + vid)
d = json.load(open(SLOTS))
d = {k: v for k, v in d.items() if v not in ids}
json.dump(d, open(SLOTS, "w"), indent=0)
print("slots now:", d)
