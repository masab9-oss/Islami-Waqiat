"""YouTube comments (own token). Never deletes or hides anything.
python yt_comments.py CHANNEL               -> list every comment the channel has not answered yet (all uploads, held, spam,
                                               and replies people wrote after our reply)
python yt_comments.py CHANNEL replies.json  -> {"commentId": "reply text"} posts each reply
python yt_comments.py CHANNEL draft         -> writes a draft reply for every unanswered comment into comments_drafts.json
                                               (NOT posted). Masab 21 Dec: every comment gets a reply, but Claude checks
                                               each draft first and posts it with the replies.json mode."""
import json, os, re, sys, urllib.request
from collections import Counter
import social_comments
import yt_upload
from yt_upload import proxy
CH = {"space": "UCMyPZ_yEPXSec2jYXZwiokA", "animal": "UC0fvTtwj2KAQI5dQEuZODMw"}
STYLE = {
    "space": ("Cosmic Fact Zone", "English", "a fun space-facts Shorts channel. Playful, curious, 1-2 space emojis."),
    "animal": ("Wild Fact Zoo", "English", "a funny animal-facts Shorts channel. Playful, light humour, 1-2 animal emojis."),
    "islami": ("Islami Waqiat", "Urdu (Urdu script)", "a respectful Islamic history / Seerah channel. Warm, humble, short dua "
               "like JazakAllah. NEVER give a religious ruling or new religious claims; for religious questions say we will "
               "try to cover it in a coming episode, InshaAllah."),
    "hairat": ("Hairat Facts", "Urdu (Urdu script)", "a family-friendly amazing-facts channel for Pakistani families. Warm, respectful."),
    "kahani": ("Asal Kahani Yeh Thi", "Urdu (Urdu script)", "a family channel that retells famous childhood stories with a "
               "new twist, light humour and a lesson. Warm, playful, respectful."),
    "adalat": ("Sher Ki Adalat", "Urdu (Urdu script)", "a comedy channel where animals take each other and humans to the lion "
               "judge's court, built on true facts. Funny, playful, family-friendly."),
    "usdin": ("Us Din Kya Hua Tha", "Urdu (Urdu script)", "a channel of scripted suspense family stories told in parts. Warm, "
              "curious. Never reveal what happens in the next part."),
    "portugal": ("Portugal Adormecido", "European Portuguese (Portugal, not Brazilian)", "a calm documentary channel about forgotten "
                 "villages and true stories of Portugal. Warm, respectful, curious."),
    "veredicto": ("Veredicto Portugal", "European Portuguese (Portugal, not Brazilian)", "a documentary channel about real crime "
                  "cases already decided by a court. Sober, respectful to victims, no jokes. Never accuse anyone or add claims."),
}
STYLE["fb"] = STYLE["ig"] = ("Islamic Waqiat",) + STYLE["islami"][1:]
STYLE["fbadalat"], STYLE["fbusdin"] = STYLE["adalat"], STYLE["usdin"]
STYLE["fbsocho"] = ("Zara Socho", "Urdu (Urdu script)", "a page of short stories that end with a lesson, some from hadith. Warm, "
                    "humble. NEVER give a religious ruling or new religious claims.")
SOCIAL = {"fb": "Facebook page", "fbadalat": "Facebook page", "fbusdin": "Facebook page", "fbsocho": "Facebook page", "ig": "Instagram account"}   # Masab 23 Dec: Facebook + Instagram too
MODE = sys.argv[2] if len(sys.argv) > 2 else ""
yt_upload.CUR[0] = sys.argv[1]
if MODE and MODE != "draft":
    for cid, text in json.load(open(sys.argv[2])).items():
        if sys.argv[1] in SOCIAL:
            try:
                print("OK", cid, social_comments.post(sys.argv[1], cid, text).get("id"))
            except Exception as e:  # noqa: BLE001
                print("FAIL", cid, str(e)[:300])
            continue
        r = proxy("POST", "/youtube/v3/comments?part=snippet", body={"snippet": {"parentId": cid, "textOriginal": text}})
        print("OK" if r.get("status") == 200 else "FAIL", cid, r.get("status"), "" if r.get("status") == 200 else json.dumps(r.get("data"))[:300])
    sys.exit(0)
if sys.argv[1] in SOCIAL:
    items, titles = social_comments.fetch(sys.argv[1])
else:
    me = CH.get(sys.argv[1]) or proxy("GET", "/youtube/v3/channels", params=[("part", "id", "query"), ("mine", "true", "query")])["data"]["items"][0]["id"]
    def pages(params):
        tok = None
        while True:
            ps = params + ([("pageToken", tok, "query")] if tok else [])
            d = proxy("GET", "/youtube/v3/commentThreads", params=ps)
            data = d.get("data") or {}
            if "items" not in data:
                return   # 403 = comments off / private video
            yield from data["items"]
            tok = data.get("nextPageToken")
            if not tok:
                return


    base = [("part", "snippet,replies", "query"), ("maxResults", "100", "query"), ("textFormat", "plainText", "query")]
    threads = {}
    for mod in ("published", "heldForReview", "likelySpam"):
        for t in pages(base + [("allThreadsRelatedToChannelId", me, "query"), ("moderationStatus", mod, "query")]):
            threads[t["id"]] = (t, mod)
    # every upload, one by one (old videos too)
    up = proxy("GET", "/youtube/v3/channels", params=[("part", "contentDetails", "query"), ("id", me, "query")])["data"]["items"][0]["contentDetails"]["relatedPlaylists"]["uploads"]
    vids, tok = [], None
    while True:
        ps = [("part", "contentDetails", "query"), ("playlistId", up, "query"), ("maxResults", "50", "query")] + ([("pageToken", tok, "query")] if tok else [])
        d = proxy("GET", "/youtube/v3/playlistItems", params=ps)["data"]
        vids += [x["contentDetails"]["videoId"] for x in d.get("items", [])]
        tok = d.get("nextPageToken")
        if not tok:
            break
    for v in vids:
        for t in pages(base + [("videoId", v, "query")]):
            threads.setdefault(t["id"], (t, "published"))
    print("VIDEOS", len(vids), "THREADS", len(threads))
    need = 0
    items = []
    for tid, (t, mod) in threads.items():
        top = t["snippet"]["topLevelComment"]["snippet"]
        if top.get("authorChannelId", {}).get("value") == me:
            continue
        n = t["snippet"].get("totalReplyCount", 0)
        reps = (t.get("replies") or {}).get("comments", [])
        if n > len(reps):   # fetch all replies
            r = proxy("GET", "/youtube/v3/comments", params=[("part", "snippet", "query"), ("parentId", tid, "query"), ("maxResults", "100", "query"), ("textFormat", "plainText", "query")])
            reps = (r.get("data") or {}).get("items", reps)
        reps = sorted(reps, key=lambda r: r["snippet"]["publishedAt"])
        mine = [r for r in reps if r["snippet"].get("authorChannelId", {}).get("value") == me]
        if not mine:
            need += 1
            items.append({"kind": "C", "id": tid, "video": t["snippet"].get("videoId"), "author": top["authorDisplayName"], "text": top["textDisplay"]})
            print("C", tid, "|", t["snippet"].get("videoId"), "|", mod, "|", top["authorDisplayName"] + ":", top["textDisplay"].replace("\n", " ")[:300])
            continue
        last_mine = mine[-1]["snippet"]["publishedAt"]
        if len(reps) - len(mine) >= len(mine):   # more viewer replies than ours: show the whole thread to check none was skipped
            print("T", tid, "|", top["authorDisplayName"] + ":", top["textDisplay"].replace("\n", " ")[:150], "||",
                  " || ".join(("ME" if r in mine else r["snippet"]["authorDisplayName"]) + ": " + r["snippet"]["textDisplay"].replace("\n", " ")[:150] for r in reps))
        for r in reps:   # someone answered after our reply
            if r["snippet"]["publishedAt"] > last_mine and r["snippet"].get("authorChannelId", {}).get("value") != me:
                need += 1
                items.append({"kind": "R", "id": tid, "video": t["snippet"].get("videoId"), "author": r["snippet"]["authorDisplayName"], "text": r["snippet"]["textDisplay"]})
                print("R", tid, "|", t["snippet"].get("videoId"), "|", r["snippet"]["authorDisplayName"] + ":", r["snippet"]["textDisplay"].replace("\n", " ")[:300])
    print("NEED", need)
    titles = {}
    ids = list({c["video"] for c in items if c["video"]})
    for i in range(0, len(ids), 50):
        d = proxy("GET", "/youtube/v3/videos", params=[("part", "snippet", "query"), ("id", ",".join(ids[i:i + 50]), "query")])["data"]
        for v in d.get("items", []):
            titles[v["id"]] = v["snippet"]["title"] + " | " + v["snippet"].get("description", "")[:300]
dp = "comments_drafts.json"
allp = json.load(open(dp)) if os.path.exists(dp) else {}
if not items:
    if MODE == "draft" and allp.get(sys.argv[1]):   # all answered: old drafts must not be counted again
        allp[sys.argv[1]] = []
        json.dump(allp, open(dp, "w"), ensure_ascii=False, indent=1)
    sys.exit(0)
for v, t in titles.items():   # quiz options / facts, to check replies against
    print("V", v, "|", t.replace("\n", " ")[:400])
if MODE != "draft":
    sys.exit(0)


def llm(prompt):
    k = os.environ.get("GEMINI_KEY", "").strip()
    for m in ("gemini-flash-latest", "gemini-flash-lite-latest"):
        if not k:
            break
        try:
            r = json.load(urllib.request.urlopen(urllib.request.Request(
                f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent?key={k}",
                data=json.dumps({"contents": [{"parts": [{"text": prompt}]}]}).encode(),
                headers={"Content-Type": "application/json"}), timeout=60))
            return r["candidates"][0]["content"]["parts"][0]["text"]
        except Exception as e:  # noqa: BLE001
            print("llm", m, str(e)[:100])
    g = os.environ.get("GROQ_KEY", "").strip()
    if g:
        try:
            r = json.load(urllib.request.urlopen(urllib.request.Request(
                "https://api.groq.com/openai/v1/chat/completions",
                data=json.dumps({"model": "openai/gpt-oss-120b", "messages": [{"role": "user", "content": prompt}]}).encode(),
                headers={"Content-Type": "application/json", "Authorization": "Bearer " + g, "User-Agent": "yc/1.0"}), timeout=60))
            return r["choices"][0]["message"]["content"]
        except Exception as e:  # noqa: BLE001
            print("llm groq", str(e)[:100])
    return ""


name, lang, style = STYLE[sys.argv[1]]
old = {(c["kind"], c["id"], c["text"]): c["draft"] for c in allp.get(sys.argv[1], []) if c.get("draft")}   # keep drafts, so Telegram only pings for new comments
per_author = Counter(c["author"] for c in items if c["author"])   # Facebook hides viewers' names
seen = Counter()
for c in items:
    seen[c["author"]] += 1
    rep = per_author[c["author"]]
    c["title"] = titles.get(c["video"], "")[:120]
    if re.search(r"https?://|www\.", c["text"]):
        c["draft"] = ""; c["note"] = "link: maybe spam, Masab decides"; continue
    if (c["kind"], c["id"], c["text"]) in old:
        c["draft"] = old[(c["kind"], c["id"], c["text"])]; continue
    prompt = (f"You are the owner of the {SOCIAL.get(sys.argv[1], 'YouTube channel')} '{name}', {style}\n"
              f"Write ONE reply to this viewer comment, in {lang}. Max 2 short sentences, under 200 characters. "
              "Sound like a real, friendly human creator. Never say or hint that you are AI, a bot or an assistant. "
              "Only state facts you are completely sure of. If the comment is rude, reply kindly and briefly. "
              "No hashtags, no links, no quotes around the reply. "
              "If the comment is a quiz answer (a letter or number), compare it with the options and facts in the video text below; "
              "if you can't tell whether it is right, just thank them for playing and never call it wrong.\n"
              + (f"This viewer left {rep} comments: make this the warmest, most special reply (true fan / legend). " if rep >= 3 and seen[c["author"]] == 1 else "")
              + (f"This is comment {seen[c['author']]} of {rep} from the same viewer: say something different, e.g. one extra related fact. " if rep >= 2 and seen[c["author"]] > 1 else "")
              + f"\nVideo: {titles.get(c['video'], '')}\nComment by {c['author'] or 'a viewer'}: {c['text'][:500]}\nReply:")
    c["draft"] = re.sub(r"^(Reply|Answer)\s*:\s*", "", llm(prompt).strip().strip('"').strip(), flags=re.I)
    print("   ->", c["draft"])
allp[sys.argv[1]] = items
json.dump(allp, open(dp, "w"), ensure_ascii=False, indent=1)
print("DRAFTED", len(items))
