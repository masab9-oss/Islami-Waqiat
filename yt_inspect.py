"""Videos ki halat dekho (apne token se): python yt_inspect.py ID [ID ...]"""
import json, sys
from yt_upload import proxy

r = proxy("GET", "/youtube/v3/videos", params=[("part", "snippet,status,statistics,contentDetails", "query"),
                                                ("id", ",".join(sys.argv[1:]), "query")])
for v in (r.get("data") or {}).get("items", []):
    sn, st = v["snippet"], v["status"]
    print(json.dumps({"id": v["id"], "title": sn["title"], "published": sn.get("publishedAt"),
                      "lang": [sn.get("defaultLanguage"), sn.get("defaultAudioLanguage")], "cat": sn.get("categoryId"),
                      "thumb_maxres": "maxres" in sn.get("thumbnails", {}), "status": st, "stats": v.get("statistics"),
                      "dur": v["contentDetails"].get("duration"), "restr": v["contentDetails"].get("regionRestriction"),
                      "rating": v["contentDetails"].get("contentRating")}, ensure_ascii=False))
