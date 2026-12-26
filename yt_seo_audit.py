"""26 Dec (Masab: har video mein keywords): READ-ONLY. Har channel ki aakhri videos: tags, hashtags, title ka asal jumla description ke shuru mein hai ya nahi."""
import os, re, sys
import requests
import yt_upload as Y

YT = "https://www.googleapis.com/youtube/v3/"
for ch in sys.argv[1:]:
    if not os.environ.get("YT_REFRESH_" + ch.upper(), "").strip():
        print("\n####", ch, "NO SECRET"); continue
    h = {"Authorization": "Bearer " + Y.google_token(ch)}
    c = requests.get(YT + "channels", params={"part": "contentDetails,snippet", "mine": "true"}, headers=h, timeout=60).json()["items"][0]
    up = c["contentDetails"]["relatedPlaylists"]["uploads"]
    ids = [i["contentDetails"]["videoId"] for i in requests.get(YT + "playlistItems", params={"part": "contentDetails", "playlistId": up, "maxResults": 6}, headers=h, timeout=60).json().get("items", [])]
    print("\n####", ch, c["snippet"]["title"])
    for v in requests.get(YT + "videos", params={"part": "snippet", "id": ",".join(ids)}, headers=h, timeout=60).json().get("items", []):
        s = v["snippet"]
        d = s.get("description", "")
        main = re.split(r"[|#]", s["title"])[0].strip()
        core = re.sub(r"[^\w\s\u0600-\u06FF\u0900-\u097F]", "", main).strip()[:25]
        print(f"{v['id']} tags={len(s.get('tags', []))} hashD={len(re.findall(r'#[^\s#]+', d))} hashT={len(re.findall(r'#[^\s#]+', s['title']))} "
              f"phraseInDesc150={core.lower() in d[:200].lower()} | {s['title'][:55]} | tags: {', '.join(s.get('tags', [])[:6])[:120]} | desc: {d[:90]!r}")
