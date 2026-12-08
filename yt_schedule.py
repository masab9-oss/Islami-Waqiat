"""Pehle se upload (private, bina waqt) video ko publish waqt do. Sirf status badalta hai: title/language waisi hi rehti hai.
python yt_schedule.py VIDEO_ID 2026-12-09T15:30:00Z"""
import json, sys
from yt_upload import proxy

vid, at = sys.argv[1], sys.argv[2]
body = {"id": vid, "status": {"privacyStatus": "private", "publishAt": at, "selfDeclaredMadeForKids": False,
                              "embeddable": True, "publicStatsViewable": True, "license": "youtube"}}
r = proxy("PUT", "/youtube/v3/videos?part=status", body=body)
st = (r.get("data") or {}).get("status") or {}
if st.get("publishAt", "")[:16] != at[:16]:
    sys.exit("::error::schedule nahi hua: " + json.dumps(r)[:500])
print("scheduled", vid, at)
