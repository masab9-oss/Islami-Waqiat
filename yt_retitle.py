"""Sirf title badlo, apne token se (seedha YouTube API, Composio nahi). Poora snippet wapas bheja jata hai:
description, tags, category aur Urdu language (ur/ur) waisi hi rehti hain; baad mein dobara check hota hai.
python yt_retitle.py VIDEO_ID "naya title"
"""
import sys
import yt_upload
from yt_upload import proxy, direct

vid, title = sys.argv[1], sys.argv[2].strip()[:100]
chan = sys.argv[3] if len(sys.argv) > 3 and sys.argv[3] else "islami"
yt_upload.CUR[0] = chan
LANG = "ur" if chan in ("islami", "hairat") else "en"
if not direct():
    raise SystemExit("apna token nahi chal raha: Composio se title nahi badlunga (language reset ka khatra)")
v = proxy("GET", "/youtube/v3/videos", params=[("part", "snippet", "query"), ("id", vid, "query")])["data"]["items"][0]
sn = v["snippet"]
body = {"id": vid, "snippet": {"title": title, "description": sn.get("description", ""), "tags": sn.get("tags", []),
                               "categoryId": sn["categoryId"], "defaultLanguage": LANG, "defaultAudioLanguage": LANG}}
r = proxy("PUT", "/youtube/v3/videos", params=[("part", "snippet", "query")], body=body)
if r.get("status") != 200:
    raise SystemExit(f"title update fail: {r.get('status')} {str(r.get('data'))[:300]}")
s2 = proxy("GET", "/youtube/v3/videos", params=[("part", "snippet", "query"), ("id", vid, "query")])["data"]["items"][0]["snippet"]
print("NOW:", s2["title"], "| lang", s2.get("defaultLanguage"), s2.get("defaultAudioLanguage"),
      "| desc same", s2.get("description") == sn.get("description"))
if (s2.get("defaultLanguage"), s2.get("defaultAudioLanguage")) != (LANG, LANG):
    raise SystemExit(f"LANGUAGE {LANG} nahi rahi!")
