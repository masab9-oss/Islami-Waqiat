"""Read status + title of videos from YouTube (own token). python yt_look.py CHANNEL ID [ID ...]"""
import sys
import yt_upload
from yt_upload import proxy
yt_upload.CUR[0] = sys.argv[1]
for vid in sys.argv[2:]:
    it = proxy("GET", "/youtube/v3/videos", params=[("part", "status,snippet", "query"), ("id", vid, "query")])["data"].get("items") or []
    if not it:
        print("LOOK", vid, "NOT FOUND on this channel"); continue
    v = it[0]
    print("LOOK", vid, v["snippet"]["channelTitle"], "|", v["status"]["privacyStatus"], v["status"].get("publishAt"), "|", v["snippet"]["title"][:70])
