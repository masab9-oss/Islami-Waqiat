"""Islami Waqiat Short upload ke baad reach wale kaam (title/language ko haath nahi lagta):
- Seerah Short (meta.long_video): neeche comment, poori qist ka link.
- Qissa Short: "Anbiya ke Qissay" playlist mein (na ho to bana deta hai, id long/stories_playlist.json mein).
python yt_after.py VIDEO_ID out/meta.json      |  python yt_after.py --backfill (purane qissay playlist mein, 10 per run)
Kabhi fail ho to upload ko nahi rokta (exit 0).
"""
import json, os, sys
from yt_upload import proxy, CHANNELS

PL_FILE = "long/stories_playlist.json"


def data(r):
    return r.get("data", r) if isinstance(r, dict) else r


def playlist():
    st = json.load(open(PL_FILE)) if os.path.exists(PL_FILE) else {}
    if not st.get("id"):
        r = data(proxy("POST", "/youtube/v3/playlists", params=[("part", "snippet,status", "query")], body={
            "snippet": {"title": "Anbiya ke Qissay | انبیاء کے قصے | Quran ke Waqiat",
                        "description": "Quran aur Hadith ke sachay waqiat, aasan Urdu mein. "
                                       "قرآن و حدیث کے سچے واقعات، آسان اردو میں۔ #QasasUlAnbiya #IslamicStory",
                        "defaultLanguage": "ur"},
            "status": {"privacyStatus": "public"}}))
        if not (r or {}).get("id"):
            raise RuntimeError(f"playlist nahi bani: {str(r)[:300]}")
        st = {"id": r["id"], "added": []}
        json.dump(st, open(PL_FILE, "w"), indent=1)
        print("playlist bani:", r["id"])
    return st


def add(st, vid):
    if vid in st["added"]:
        return
    r = data(proxy("POST", "/youtube/v3/playlistItems", params=[("part", "snippet", "query")],
                   body={"snippet": {"playlistId": st["id"], "resourceId": {"kind": "youtube#video", "videoId": vid}}}))
    if not (r or {}).get("id"):
        raise RuntimeError(f"{vid} playlist mein nahi gaya: {str(r)[:300]}")
    st["added"].append(vid)
    json.dump(st, open(PL_FILE, "w"), indent=1)
    print(vid, "-> Anbiya ke Qissay playlist")


def comment(vid, long_id, ep):
    text = f"▶ Poori qist yahan dekhein (Seerat un Nabi ﷺ qist {int(ep)}): https://youtu.be/{long_id}"
    r = data(proxy("POST", "/youtube/v3/commentThreads", params=[("part", "snippet", "query")],
                   body={"snippet": {"channelId": CHANNELS["islami"], "videoId": vid,
                                     "topLevelComment": {"snippet": {"textOriginal": text}}}}))
    print(vid, "comment:", "ok" if (r or {}).get("id") else str(r)[:200])


def backfill():
    # Purane qissa Shorts: uploads playlist se, jin ke title mein "Seerat" nahi
    st = playlist()
    up = "UU" + CHANNELS["islami"][2:]
    r = data(proxy("GET", "/youtube/v3/playlistItems", params=[
        ("part", "contentDetails", "query"), ("playlistId", up, "query"), ("maxResults", "50", "query")]))
    ids = [i["contentDetails"]["videoId"] for i in (r or {}).get("items", [])]
    v = data(proxy("GET", "/youtube/v3/videos", params=[("part", "contentDetails,snippet", "query"),
                                                        ("id", ",".join(ids), "query")]))
    n = 0
    for it in reversed((v or {}).get("items", [])):  # purane pehle
        t, dur = it["snippet"]["title"], it["contentDetails"]["duration"]
        short = "M" not in dur.replace("PT", "") or dur in ("PT1M", "PT1M0S")
        if short and "#shorts" in t.lower() and "seerat" not in t.lower() and it["id"] not in st["added"]:
            add(st, it["id"])
            n += 1
            if n >= 10:
                break
    print("backfill:", n)


def main():
    try:
        if sys.argv[1:] == ["--backfill"]:
            return backfill()
        vid, meta = sys.argv[1], json.load(open(sys.argv[2], encoding="utf-8"))
        if meta.get("long_video"):
            comment(vid, meta["long_video"], meta.get("episode", "0"))
        else:
            add(playlist(), vid)
    except (Exception, SystemExit) as e:  # upload ho chuka; ye extra kaam fail ho to bhi theek
        print("::warning::yt_after:", str(e)[:300])


if __name__ == "__main__":
    main()
