"""27 Dec (Masab): jo videos ab jayengi (scheduled, abhi public nahi) un par bhi keywords: yt_upload.seo_fix.
python yt_seo_apply.py CHANNEL... [--dry]. Title, waqt, zaban (ur/ur), category wahi rehte hain; sirf description + tags. Baad mein read-back."""
import json, re, sys
import requests
import yt_upload as Y

YT = "https://www.googleapis.com/youtube/v3/"
dry = "--dry" in sys.argv
URDU = {"islami", "hairat", "adalat", "usdin", "kahani"}
hc = lambda t, d: len(set(re.findall(r"#\w+", t + " " + d)))
for ch in [a for a in sys.argv[1:] if not a.startswith("--")]:
    try:
        h = {"Authorization": "Bearer " + Y.google_token(ch)}
        c = requests.get(YT + "channels", params={"part": "contentDetails", "mine": "true"}, headers=h, timeout=60).json()["items"][0]
    except Exception as e:
        print(f"\n#### {ch}: NO ACCESS {e}"); continue
    up = c["contentDetails"]["relatedPlaylists"]["uploads"]
    ids, tok = [], None
    while True:
        p = {"part": "contentDetails", "playlistId": up, "maxResults": 50, **({"pageToken": tok} if tok else {})}
        d = requests.get(YT + "playlistItems", params=p, headers=h, timeout=60).json()
        ids += [i["contentDetails"]["videoId"] for i in d.get("items", [])]
        tok = d.get("nextPageToken")
        if not tok:
            break
    vids = requests.get(YT + "videos", params={"part": "snippet,status", "id": ",".join(ids[:50])}, headers=h, timeout=60).json().get("items", [])
    print(f"\n#### {ch}: {len(vids)} videos")
    for v in vids:
        st, sn = v["status"], v["snippet"]
        if not (st["privacyStatus"] == "private" and st.get("publishAt")):
            continue
        t, d, g = Y.seo_fix(sn["title"], sn.get("description", ""), sn.get("tags", []))
        tot, keep = 0, []
        for x in g:
            tot += len(x) + 3
            if tot > 480:
                break
            keep.append(x)
        if t == sn["title"] and d == sn.get("description", "") and keep == sn.get("tags", []):
            print("SAME", v["id"], st["publishAt"], "hashtags", hc(t, d), "tags", len(keep), sn["title"][:50]); continue
        print("CHANGE", v["id"], st["publishAt"], "| title", t == sn["title"], "| OLD", json.dumps(sn.get("description", "")[:160], ensure_ascii=False))
        print("   NEW", json.dumps(d[:200], ensure_ascii=False), "| tags", len(keep), "| hashtags", hc(t, d), "| lang", sn.get("defaultLanguage"), sn.get("defaultAudioLanguage"))
        if dry:
            continue
        body = {"id": v["id"], "snippet": {"title": t, "description": d, "tags": keep, "categoryId": sn["categoryId"]}}
        for k in ("defaultLanguage", "defaultAudioLanguage"):   # keep the language; Urdu channels default to ur
            if sn.get(k) or ch in URDU:
                body["snippet"][k] = sn.get(k) or "ur"
        r = requests.put(YT + "videos", params={"part": "snippet"}, headers=h, json=body, timeout=60)
        if r.status_code != 200:
            print("   FAIL", r.status_code, r.text[:300]); continue
        b = requests.get(YT + "videos", params={"part": "snippet,status", "id": v["id"]}, headers=h, timeout=60).json()["items"][0]
        bs = b["snippet"]
        ok = (bs["description"] == d and bs["title"] == sn["title"] and bs.get("defaultLanguage") == sn.get("defaultLanguage", bs.get("defaultLanguage"))
              and bs.get("defaultAudioLanguage") == sn.get("defaultAudioLanguage", bs.get("defaultAudioLanguage")) and b["status"].get("publishAt") == st["publishAt"])
        print("   READBACK", "OK" if ok else "MISMATCH", bs.get("defaultLanguage"), bs.get("defaultAudioLanguage"), b["status"].get("publishAt"), len(bs.get("tags", [])))
