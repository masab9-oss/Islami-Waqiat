#!/usr/bin/env python3
"""Trend scout: hafte mein ek baar dekhta hai ke YouTube par kaun se funny / fun-fact Shorts chal rahe hain
(English: Wild Fact Zoo + Cosmic Fact Zone, Urdu/Hindi: Hairat Facts), AI se unke TOPICS, ANGLES aur HOOK/HUMOR
STYLE nikalwata hai, aur un se apne ORIGINAL naye facts likhwa kar facts.json mein daalta hai ("trend": true),
jo pick() sab se pehle uthata hai.

Rules (YouTube reused-content se bachne ke liye): doosre channel ka script, joke ya title kabhi copy nahi;
sirf topic/andaz. Har fact do AI checkers se pass ho (Gemini + Groq), shak = phenk do.
Quota: search.list = 100 units, is liye sirf 6 searches / hafta (~610 units), apne OAuth token par.

Run: python trends/scout.py [animal|space|hairat ...]   (khali = teeno)
Secrets: YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_HAIRAT (ya ANIMAL/SPACE), GEMINI_KEY, GROQ_KEY, PIXABAY_KEY
"""
import datetime as dt
import json
import os
import re
import sys
import urllib.parse
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
from hook import _ask  # noqa: E402  (Gemini, phir Groq)

UA = {"User-Agent": "TrendScout/1.0"}

# har channel: kya dhoondna hai (kam searches = kam quota)
CHANNELS = {
    "animal": {"dir": "animalfacts", "n_new": 4, "searches": [
        {"q": "funny animal facts", "regionCode": "US", "relevanceLanguage": "en"},
        {"q": "weird animal facts #shorts", "regionCode": "GB", "relevanceLanguage": "en"}]},
    "space": {"dir": "spacefacts", "n_new": 3, "searches": [
        {"q": "space facts #shorts", "regionCode": "US", "relevanceLanguage": "en"}]},
    "hairat": {"dir": "hairatfacts", "n_new": 4, "searches": [
        {"q": "حیرت انگیز حقائق", "regionCode": "PK", "relevanceLanguage": "ur"},
        {"q": "amazing facts in urdu hindi", "regionCode": "PK"},
        {"q": "रोचक तथ्य funny facts", "regionCode": "IN", "relevanceLanguage": "hi"}]},
}


# ---------------------------------------------------------------- YouTube (apna token)
def token():
    for ch in ("HAIRAT", "ANIMAL", "SPACE", "ISLAMI"):
        rt = os.environ.get("YT_REFRESH_" + ch, "").strip()
        if not rt:
            continue
        data = urllib.parse.urlencode({
            "client_id": os.environ["YT_CLIENT_ID"].strip(), "client_secret": os.environ["YT_CLIENT_SECRET"].strip(),
            "refresh_token": rt, "grant_type": "refresh_token"}).encode()
        try:
            return json.load(urllib.request.urlopen("https://oauth2.googleapis.com/token", data, timeout=30))["access_token"]
        except Exception as e:  # noqa: BLE001
            print("token", ch, e)
    sys.exit("koi YouTube token nahi mila")


def yt(tok, path, **params):
    url = "https://www.googleapis.com/youtube/v3/" + path + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"Authorization": "Bearer " + tok, **UA})
    return json.load(urllib.request.urlopen(req, timeout=30))


def trending(tok, searches, days=14, keep=25):
    """Pichle 2 hafte ke sab se zyada dekhe gaye Shorts (title + views)."""
    since = (dt.datetime.utcnow() - dt.timedelta(days=days)).strftime("%Y-%m-%dT%H:%M:%SZ")
    ids = []
    for s in searches:
        try:
            r = yt(tok, "search", part="snippet", type="video", videoDuration="short", order="viewCount",
                   publishedAfter=since, maxResults=50, **s)
            ids += [i["id"]["videoId"] for i in r.get("items", []) if i.get("id", {}).get("videoId")]
        except Exception as e:  # noqa: BLE001
            print("search failed", s["q"], e)
    ids = list(dict.fromkeys(ids))
    vids = []
    for k in range(0, len(ids), 50):
        r = yt(tok, "videos", part="snippet,statistics", id=",".join(ids[k:k + 50]))
        for v in r.get("items", []):
            vids.append({"title": v["snippet"]["title"], "channel": v["snippet"]["channelTitle"],
                         "views": int(v.get("statistics", {}).get("viewCount", 0)),
                         "desc": v["snippet"].get("description", "")[:200]})
    vids.sort(key=lambda v: -v["views"])
    return vids[:keep]


# ---------------------------------------------------------------- AI
def _json(txt, kind="["):
    m = re.search(r"\[.*\]" if kind == "[" else r"\{.*\}", txt or "", re.S)
    try:
        return json.loads(m.group(0)) if m else None
    except Exception:  # noqa: BLE001
        return None


def _groq(prompt):
    g = os.environ.get("GROQ_KEY", "").strip()
    if not g:
        return ""
    for m in ("openai/gpt-oss-120b", "llama-3.3-70b-versatile"):
        try:
            req = urllib.request.Request("https://api.groq.com/openai/v1/chat/completions",
                data=json.dumps({"model": m, "messages": [{"role": "user", "content": prompt}]}).encode(),
                headers={"Content-Type": "application/json", "Authorization": "Bearer " + g, **UA})
            return json.load(urllib.request.urlopen(req, timeout=60))["choices"][0]["message"]["content"]
        except Exception as e:  # noqa: BLE001
            print("groq", m, e)
    return ""


CHECK = ("Strict fact checker. Is EVERY claim and number in this text true and well established "
         "(encyclopedia / NASA / scientific consensus level)? Jokes and opinions are fine, but any factual claim "
         "inside a joke must also be true. Text: {s}\nAnswer with one word: YES or NO.")


def true_fact(text):
    """Do alag AI checkers; dono YES dein tabhi fact rakho (koi checker na mile to bhi NO)."""
    votes = [_ask(CHECK.format(s=text)), _groq(CHECK.format(s=text))]
    got = [v.strip().upper()[:3] for v in votes if v and v.strip()]
    return bool(got) and all(v.startswith("YES") for v in got) and len(got) >= (2 if os.environ.get("GROQ_KEY") else 1)


ANALYZE = """You are a YouTube Shorts strategist for the channel "{name}" ({about}).
These are the most viewed Shorts of the last 2 weeks in this niche (views, title):
{lst}

Find WHY they work. Reply ONLY with JSON:
{{"topics": ["<8-12 subjects/themes people are watching now, generic, e.g. 'octopus intelligence'>"],
 "angles": ["<5-8 angles that work, e.g. 'animal compared to a human job', 'gross but true'>"],
 "hook_styles": ["<5-8 opening-line patterns described in your own words, no copied titles>"],
 "humor": ["<4-6 kinds of jokes/punchlines that land in this niche, described generically>"]}}
Never copy a title or joke; describe patterns only."""


# ---------------------------------------------------------------- naye facts (har channel ka apna format)
EN_FORMAT = """Write {k} NEW short-video scripts for the English YouTube Shorts channel "{name}" ({about}), US/Europe audience.
Ride what is trending right now. This week's trend notes (patterns only):
{notes}
Use those topics, angles, hook styles and humor TYPES, but write 100% ORIGINAL text: never reuse a title, line
or joke from any other channel.
Rules: only facts that are 100% true and well established (encyclopedia, NASA, scientific consensus); no myths, no
"studies suggest", no exaggerated numbers (round carefully, say "about"); numbers written as words.
{visual}
Do NOT repeat these subjects: {old}
Return ONLY a JSON array, each item:
{{"animal": "<{subj_word}, 1-3 words, exactly what must be on screen>", "title": "<max 55 chars, curiosity, no spoiler>",
 "hook": "<4-8 word scroll-stopping opener>",
 "keywords": ["<4 English stock-video search terms, each containing the {subj_word}>"],
 "script": "<85-110 words, spoken, punchy short sentences: line 1 = the surprising claim, then why/how with 2-3
 details, light funny remarks, ends with a one-line funny punchline. No 'subscribe' line.>"}}"""

EN_SUBJ = {
    "animal": dict(name="Wild Fact Zoo", about="funny, weird, 100% true animal facts", subj_word="animal",
                   visual="Each fact must be about ONE common, well-known animal that has plenty of free stock video "
                          "(Pixabay): e.g. cat, dog, octopus, penguin, elephant, owl, goat, crow, shark, panda."),
    "space": dict(name="Cosmic Fact Zone", about="mind-blowing, 100% true space facts", subj_word="space object",
                  visual="Each fact must be about ONE well-known space object with lots of NASA imagery: a planet, "
                         "the Moon, the Sun, a famous moon, the ISS, a famous nebula/galaxy, black holes."),
}


def pixabay_ok(term):
    k = os.environ.get("PIXABAY_KEY", "").strip()
    if not k:
        return True
    try:
        url = "https://pixabay.com/api/videos/?" + urllib.parse.urlencode({"key": k, "q": term, "per_page": 20})
        return json.load(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30)).get("totalHits", 0) >= 8
    except Exception as e:  # noqa: BLE001
        print("pixabay", e)
        return True


def _append(path, new):
    """Sirf naye facts file ke aakhir mein jorho (baqi file waisi hi rahe, doosre kaam se takrao na ho)."""
    raw = open(path, encoding="utf-8").read().rstrip()
    assert raw.endswith("]")
    raw = raw[:-1].rstrip() + "".join(",\n" + json.dumps(f, ensure_ascii=False, separators=(",", ":")) for f in new) + "\n]\n"
    json.loads(raw)
    open(path, "w", encoding="utf-8").write(raw)


def new_english(ch, notes, path, week):
    facts = json.load(open(path, encoding="utf-8"))
    old = "; ".join(f"{f['animal']}: {f['title']}" for f in facts)
    s = EN_SUBJ[ch]
    got = _json(_ask(EN_FORMAT.format(k=CHANNELS[ch]["n_new"] + 2, notes=notes, old=old, **s))) or []
    n, added = max(f["n"] for f in facts), 0
    for f in got:
        if added >= CHANNELS[ch]["n_new"]:
            break
        sc, an = (f.get("script") or "").strip(), (f.get("animal") or "").strip()
        if not an or not f.get("title") or len(f.get("keywords", [])) < 3 or not 350 < len(sc) < 900:
            print("skip (format)", f.get("title"))
            continue
        if any(an.lower() == x["animal"].lower() and f["title"].lower()[:25] == x["title"].lower()[:25] for x in facts) \
                or f["title"].lower() in old.lower():
            continue
        if ch == "animal" and not pixabay_ok(an):
            print("skip (few clips)", an)
            continue
        if not true_fact(sc):
            print("skip (fact check)", f["title"])
            continue
        n += 1
        facts.append({"n": n, "animal": an, "title": f["title"][:60], "hook": (f.get("hook") or f["title"])[:60],
                      "keywords": f["keywords"][:4], "script": sc, "trend": week})
        added += 1
        print("NEW", ch, n, an, "|", f["title"])
    if added:
        _append(path, facts[-added:])
    return added


def new_hairat(notes, path, week):
    sys.path.insert(0, os.path.join(ROOT, "hairatfacts"))
    import new_facts  # noqa: E402  (Hairat ka apna format + checks)
    hint = ("\nThis week these themes trend on Urdu/Hindi fact Shorts (patterns only, write your OWN original "
            "facts and words, never copy anyone's lines):\n" + notes +
            "\nPick subjects that ride these trends where they fit the categories; a light, clean, desi-funny "
            "remark is welcome.")
    return new_facts.add(path, k=CHANNELS["hairat"]["n_new"], hint=hint, tag=week, check=true_fact)


def notes_text(a):
    return "\n".join(f"- {k}: " + "; ".join(map(str, a.get(k, [])[:10])) for k in ("topics", "angles", "hook_styles", "humor"))


def main():
    which = sys.argv[1:] or list(CHANNELS)
    tok = token()
    week = dt.date.today().isocalendar()
    week = f"{week[0]}-W{week[1]:02d}"
    report = []
    for ch in which:
        cfg = CHANNELS[ch]
        vids = trending(tok, cfg["searches"])
        print(f"\n== {ch}: {len(vids)} trending Shorts")
        for v in vids[:10]:
            print(f"  {v['views']:>10,}  {v['title'][:90]}")
        if not vids:
            continue
        about = EN_SUBJ.get(ch, {}).get("about", "Urdu general amazing-facts channel for Pakistani audience of all ages")
        name = EN_SUBJ.get(ch, {}).get("name", "Hairat Facts")
        lst = "\n".join(f"{v['views']:,} | {v['title']}" for v in vids)
        a = _json(_ask(ANALYZE.format(name=name, about=about, lst=lst)), "{") or {}
        notes = notes_text(a)
        print(notes)
        json.dump({"week": week, "analysis": a, "top": vids[:15]},
                  open(os.path.join(HERE, ch + ".json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        if not a:
            continue
        path = os.path.join(ROOT, cfg["dir"], "facts.json")
        added = new_hairat(notes, path, week) if ch == "hairat" else new_english(ch, notes, path, week)
        report.append(f"{ch}: {added} naye trend facts")
    print("\n" + "\n".join(report))
    with open(os.path.join(HERE, "last_report.txt"), "w") as fh:
        fh.write(week + "\n" + "\n".join(report) + "\n")


if __name__ == "__main__":
    main()
