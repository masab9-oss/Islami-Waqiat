#!/usr/bin/env python3
"""Trend scout: hafte mein ek baar dekhta hai ke YouTube par kaun se funny / fun-fact Shorts chal rahe hain
(English: Wild Fact Zoo + Cosmic Fact Zone, Urdu/Hindi: Hairat Facts), AI se unke TOPICS, ANGLES aur HOOK/HUMOR
STYLE nikalwata hai, aur un se apne ORIGINAL naye facts likhwa kar facts.json mein daalta hai ("trend": true),
jo pick() sab se pehle uthata hai.

Rules (YouTube reused-content se bachne ke liye): doosre channel ka script, joke ya title kabhi copy nahi;
sirf topic/andaz. Har fact do AI checkers se pass ho (Gemini + Groq), shak = phenk do.
Quota: search.list = 100 units, is liye sirf 6 searches / run (~610 units), 2 run / hafta, apne OAuth token par.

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
import time  # noqa: E402

UA = {"User-Agent": "TrendScout/1.0"}

# har channel: kya dhoondna hai (kam searches = kam quota)
CHANNELS = {
    "animal": {"dir": "animalfacts", "n_new": 4, "searches": [
        {"q": "funny animal facts", "regionCode": "US", "relevanceLanguage": "en"},
        {"q": "weird animal facts", "regionCode": "GB", "relevanceLanguage": "en"},
        {"q": "animal facts you didn't know", "regionCode": "AU", "relevanceLanguage": "en"}]},
    "space": {"dir": "spacefacts", "n_new": 3, "searches": [
        {"q": "space facts #shorts", "regionCode": "US", "relevanceLanguage": "en"},
        {"q": "mind blowing space facts", "regionCode": "GB", "relevanceLanguage": "en"}]},
    "hairat": {"dir": "hairatfacts", "n_new": 4, "searches": [
        {"q": "حیرت انگیز حقائق", "regionCode": "PK", "relevanceLanguage": "ur"},
        {"q": "amazing facts urdu", "regionCode": "PK"},
        {"q": "रोचक तथ्य", "regionCode": "IN", "relevanceLanguage": "hi"}]},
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


def trending(tok, searches, keep_lang, days=14, keep=25):
    """Pichle 2 hafte ke sab se zyada dekhe gaye Shorts (title + views)."""
    since = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=days)).strftime("%Y-%m-%dT%H:%M:%SZ")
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
                         "cid": v["snippet"].get("channelId", ""),
                         "views": int(v.get("statistics", {}).get("viewCount", 0)),
                         "desc": v["snippet"].get("description", "")[:200]})
    vids = [v for v in vids if keep_lang(v["title"])]
    # 30 Dec (Masab: views 1,000-1,200 par ruk jaate hain): raw views pick topics that work only for giant
    # channels. Rank by "outlier" score instead = views / the channel's subscribers, so a topic that blew up
    # on a SMALL channel (what YouTube pushes to new viewers, not to fans) comes first.
    cids = list(dict.fromkeys(v["cid"] for v in vids if v["cid"]))
    subs = {}
    for k in range(0, len(cids), 50):
        try:
            r = yt(tok, "channels", part="statistics", id=",".join(cids[k:k + 50]))
            subs.update({c["id"]: int(c.get("statistics", {}).get("subscriberCount", 0) or 0) for c in r.get("items", [])})
        except Exception as e:  # noqa: BLE001
            print("channel stats failed", e)
    for v in vids:
        v["subs"] = subs.get(v["cid"], 0)
        v["ratio"] = round(v["views"] / max(v["subs"], 1000), 1)
    vids.sort(key=lambda v: (-(v["views"] >= 100000 and v["ratio"] >= 3), -v["ratio"], -v["views"]))
    return vids[:keep]


def english(t):
    """Title English mein? (Tamil/Telugu/Turkish wagaira nikaal do)"""
    t = re.sub(r"#\S+|[^\w\s]", " ", t)
    letters = [c for c in t if c.isalpha()]
    return len(letters) > 8 and sum(c.isascii() for c in letters) / len(letters) > 0.95 \
        and not re.search(r"\b(tamil|telugu|hindi|bangla|kannada|malayalam|gerçek|hayvan)\b", t, re.I)


def desi(t):
    """Urdu / Hindi / Roman Urdu title (Bangla, Tamil wagaira nahi)."""
    if re.search(r"[\u0980-\u0dff]|\b(tamil|telugu|bangla|kannada|malayalam|movie|film)\b", t, re.I):
        return False
    return bool(re.search(r"[\u0600-\u06ff\u0900-\u097f]|\b(hai|kya|hota|kyun|log|duniya|aap|nahi|urdu|hindi)\b", t, re.I))


# ---------------------------------------------------------------- AI
def _json(txt, kind="["):
    if not isinstance(txt, str):
        txt = json.dumps(txt, ensure_ascii=False)
    m = re.search(r"\[.*\]" if kind == "[" else r"\{.*\}", txt or "", re.S)
    try:
        return json.loads(m.group(0)) if m else None
    except Exception:  # noqa: BLE001
        return None


def _post(url, body, headers, timeout=45):
    req = urllib.request.Request(url, data=json.dumps(body).encode(), headers={"Content-Type": "application/json", **UA, **headers})
    return json.load(urllib.request.urlopen(req, timeout=timeout))


def _gemini(prompt):
    keys = [os.environ.get(k, "").strip() for k in ("GEMINI_KEY", "GEMINI_KEY_2", "GEMINI_KEY_3")]
    for attempt in range(2):
        for k in filter(None, keys):
            for m in ("gemini-flash-latest", "gemini-flash-lite-latest"):
                try:
                    r = _post(f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent?key={k}",
                              {"contents": [{"parts": [{"text": prompt}]}]}, {})
                    return r["candidates"][0]["content"]["parts"][0]["text"]
                except Exception as e:  # noqa: BLE001
                    print("gemini", m, str(e)[:80])
        time.sleep(20)
    return ""


def _groq(prompt):
    g = os.environ.get("GROQ_KEY", "").strip()
    for m in ("openai/gpt-oss-120b", "openai/gpt-oss-20b") if g else ():
        try:
            body = {"model": m, "messages": [{"role": "user", "content": prompt}], "max_completion_tokens": 8000}
            if m.startswith("openai/gpt-oss"):
                body["reasoning_effort"] = "low"   # warna saare tokens soch mein, jawab khali
            r = _post("https://api.groq.com/openai/v1/chat/completions", body, {"Authorization": "Bearer " + g}, timeout=90)
            out = re.sub(r"<think>.*?</think>", "", r["choices"][0]["message"].get("content") or "", flags=re.S).strip()
            if out:
                return out
            print("groq", m, "khali jawab", r["choices"][0].get("finish_reason"))
        except Exception as e:  # noqa: BLE001
            print("groq", m, str(e)[:80])
    return ""


def _cf(prompt):
    t, a = os.environ.get("CF_TOKEN", "").strip(), os.environ.get("CF_ACCOUNT_ID", "").strip()
    if not (t and a):
        return ""
    try:
        r = _post(f"https://api.cloudflare.com/client/v4/accounts/{a}/ai/run/@cf/meta/llama-3.3-70b-instruct-fp8-fast",
                  {"messages": [{"role": "user", "content": prompt}], "max_tokens": 4000}, {"Authorization": "Bearer " + t})
        out = r["result"]["response"]
        return out if isinstance(out, str) else json.dumps(out, ensure_ascii=False)   # CF kabhi JSON khud parse kar deta hai
    except Exception as e:  # noqa: BLE001
        print("cf", str(e)[:80])
        return ""


def _ask(prompt):
    """Likhne ke liye: Groq (tez) -> Gemini (sab keys) -> Cloudflare; sab muft. Checkers alag (Gemini + Groq/CF)."""
    return _groq(prompt) or _gemini(prompt) or _cf(prompt)


def _ask_json(prompt):
    """Jis AI ka jawab sahi JSON list ho wohi lo (ek ka khali/toota jawab baqi ko na roke)."""
    for name, fn in (("groq", _groq), ("cf", _cf), ("gemini", _gemini)):
        out = fn(prompt)
        j = _json(out)
        if j:
            return j
        print(f"   {name}: JSON nahi mila ({len(out or '')} chars) {str(out)[:120]!r}")
    return None


CHECK = ("Strict fact checker. Is EVERY claim and number in this text true and well established "
         "(encyclopedia / NASA / scientific consensus level)? Answer NO if any claim is disputed among scientists, a popular "
         "myth, an exaggeration, or only 'some studies suggest'. Jokes and opinions are fine, but any factual claim "
         "inside a joke must also be true. Obvious jokes, puns and playful comparisons are NOT claims. Text: {s}\n"
         "Answer YES or NO as the first word; if NO, then name the wrong claim in max 15 words.")


LAST_FC = [""]   # aakhri fact check ki galti (script repair ke liye)


def true_fact(text):
    """Do alag AI checkers (Gemini aur Groq/Cloudflare); dono YES dein tabhi fact rakho. Fail-closed."""
    v1 = (_gemini(CHECK.format(s=text)) or _cf(CHECK.format(s=text))).strip().upper()   # Gemini 429 = Cloudflare
    v2 = (_groq(CHECK.format(s=text)) or _cf(CHECK.format(s=text))).strip().upper()
    print("   fact check:", v1[:90].replace("\n", " ") or "-", "/", v2[:90].replace("\n", " ") or "-")
    LAST_FC[0] = f"{v1[:150]} | {v2[:150]}"
    ok = lambda v: re.sub(r"^[^A-Z]*", "", v).startswith("YES")  # noqa: E731  (**YES** bhi chale)
    return ok(v1) and ok(v2)


# ---------------------------------------------------------------- sakht qawaid (fail-closed)
ADDED = {}  # is run mein jo facts jure (save step naye main par dobara jorta hai)
SEEN = []   # is run ke trending titles: hamara text in se milta ho to phenk do (copy nahi)

BAD_ALL = r"\b(sex|sexy|nude|naked|bikini|lingerie|kiss|dating|boyfriend|girlfriend|drunk|alcohol|beer|wine|drug|gore|bloody|suicide|gun|bomb|terror|you(?:'re| are) dead|killing us|end of the world|doomsday|apocalypse|secretly|scientists (?:are )?(?:baffled|shocked)|nobody knows)\b"
BAD_HAIRAT = BAD_ALL[:-3] + r"|woman|women|girl|girls|lady|model|fashion|swimsuit|swim|beach|pool|dance|dancing|party|couple|wedding|gym|yoga|fitness|bath|shower|massage|religion|religious|god|temple|church|mosque|quran|bible|islam|hindu|christian|jew|sect|shia|sunni|politic|election|army|war|india|israel|pakistan army|masjid|mandir|nabi|paighambar|mazhab|siyasat|fauj|jang|aurat|larki|shadi|عورت|عورتیں|لڑکی|لڑکیاں|ناچ|شراب|مذہب|مذہبی|سیاست|سیاسی|مسجد|مندر|قرآن|نبی|پیغمبر|فوج|جنگ|فرقہ)\b"

SAFE = """You are a strict content-safety reviewer for a {who}.
Reply SAFE only if ALL are true, otherwise reply UNSAFE:
- family friendly for kids and elders; no sexual or romantic content, no nudity, nothing that needs people in revealing clothes on screen
- no violence/gore, no scaring with fake danger or doom, no clickbait claims that aren't literally true
{extra}- no insult to any group, country, religion or person; no medical/financial advice
Text: {t}
Reply with one word: SAFE or UNSAFE."""
HAIRAT_EXTRA = ("- NOTHING about religion, prophets, holy books, temples/mosques, sects, politics, wars, armies or "
                "India-Pakistan; nothing a conservative Pakistani family would find offensive or immodest\n")


def copied(text):
    """Kisi trending title se 5 lafz ka tukra ya bahut milta julta title = copy."""
    import difflib
    words = lambda t: re.findall(r"\w+", t.lower())  # noqa: E731
    w = words(text)
    grams = {" ".join(w[i:i + 5]) for i in range(len(w) - 4)}
    for t in SEEN:
        tw = words(t)
        if grams & {" ".join(tw[i:i + 5]) for i in range(len(tw) - 4)}:
            return t
        if len(tw) > 3 and any(difflib.SequenceMatcher(None, " ".join(tw), " ".join(w[i:i + len(tw)])).ratio() > 0.8
                               for i in range(0, max(1, len(w) - len(tw) + 1), 3)):
            return t
    return None


NOVEL = """You judge facts for a viral facts channel whose viewers are ADULTS who already watch lots of fact videos.
Fact: {t}
Would most such adults ALREADY know the main point (school-textbook basics, kids' facts, very common trivia like
"the body is mostly water", "the Sun is a star", "cheetahs are fast", "Venus is the hottest planet", "giraffes have long necks")?
Reply KNOWN if it is common/basic, or SURPRISING only if most adults would genuinely say "wow, I didn't know that".
One word: KNOWN or SURPRISING."""


def novel(text, need_both=True):
    """Bachon wali / sab ko pata baat = phenk do. need_both=False: sirf pakka KNOWN ho to phenko (purani queue)."""
    q = NOVEL.format(t=text[:1500])
    v1, v2 = (_gemini(q) or _cf(q)).strip().upper(), (_groq(q) or _cf(q)).strip().upper()   # Gemini 429 = Cloudflare
    print("   surprise:", v1[:10] or "-", "/", v2[:10] or "-")
    if need_both:
        votes = [v1.startswith("SURPRISING"), v2.startswith("SURPRISING")]
        if votes[0] != votes[1]:   # ikhtilaf: teesra AI faisla kare (2 mein se 2 ya 3 mein se 2)
            v3 = _cf(q).strip().upper()
            print("   surprise tie-break:", v3[:10] or "-")
            votes.append(v3.startswith("SURPRISING"))
        return sum(votes) >= 2
    return not (v1.startswith("KNOWN") and v2.startswith("KNOWN"))   # purani queue: dono kahein "pata hai" tabhi hatao


def same_title(title):
    import difflib
    for t in SEEN:
        clean = re.sub(r"#\S+|[^\w\s]", " ", t).lower().split()
        if difflib.SequenceMatcher(None, " ".join(clean), " ".join(re.findall(r"\w+", title.lower()))).ratio() > 0.85:
            return t
    return None


def top_topics(ch, k=8):
    """Sab se zyada dekhe gaye trending videos ke topic (title), mana alfaaz wale nikaal kar."""
    bad = BAD_HAIRAT if ch == "hairat" else BAD_ALL
    rel = r"राम|भगवान|मंदिर|देव|पूजा|मोदी|इस्लाम|قرآن|اسلام|Bhagwan|islamic|ramayan"
    out = []
    for t in SEEN:
        t2 = re.sub(r"#\S+", "", t).strip(" |-")
        if not re.search(bad, t2, re.I) and not re.search(rel, t2, re.I):
            out.append(t2[:110])
    return out[:k]


def strict(text, ch, exact=False):
    """Sab qawaid: blocklist -> copy check -> 2 safety checkers -> 2 fact checkers. Koi bhi NO = fact phenk do."""
    bad = re.search(BAD_HAIRAT if ch == "hairat" else BAD_ALL, text, re.I)
    if bad:
        print("   blocked word:", bad.group(0))
        return False
    c = same_title(text.split(". ")[0]) if exact else copied(text)   # exact: topic wahi, alfaaz apne
    if c:
        print("   too close to a trending video:", c[:60])
        return False
    q = SAFE.format(who=("Urdu facts channel for conservative Pakistani families of all ages" if ch == "hairat"
                         else "English facts channel for all ages"),
                    extra=HAIRAT_EXTRA if ch == "hairat" else "", t=text)
    v1, v2 = (_gemini(q) or _cf(q)).strip().upper(), (_groq(q) or _cf(q)).strip().upper()   # Gemini 429 = Cloudflare
    print("   safety:", v1[:8] or "-", "/", v2[:8] or "-")
    votes = [v1.startswith("SAFE"), v2.startswith("SAFE")]
    if votes[0] != votes[1] and ch != "hairat":   # ikhtilaf: teesra AI (3 mein se 2); Hairat: dono SAFE lazmi
        v3 = _cf(q).strip().upper()
        print("   safety tie-break:", v3[:8] or "-")
        votes.append(v3.startswith("SAFE"))
    if sum(votes) < 2:
        return False
    if not exact and not novel(text.split("\nVISUALS:")[0]):   # trend topic ki demand views se sabit hai
        return False
    return true_fact(text.split("\nVISUALS:")[0])


ANALYZE = """You are a YouTube Shorts strategist for the channel "{name}" ({about}).
These are the most viewed Shorts of the last 2 weeks in this niche (views, title):
{lst}

Find WHY they work. Reply ONLY with JSON:
{{"topics": ["<8-12 subjects/themes people are watching now, generic, e.g. 'octopus intelligence'>"],
 "angles": ["<5-8 angles that work, e.g. 'animal compared to a human job', 'gross but true'>"],
 "hook_styles": ["<5-8 opening-line patterns described in your own words, no copied titles>"],
 "humor": ["<4-6 kinds of jokes/punchlines that land in this niche, described generically>"],
 "search_phrases": ["<8-12 short phrases people type into YouTube search for this niche now, lowercase, e.g. 'interesting facts about earth'>"]}}
Never copy a title or joke; describe patterns only. Leave out any religious, political, sectarian, sexual,
violent or fake-scary theme completely."""


# ---------------------------------------------------------------- naye facts (har channel ka apna format)
EN_FORMAT = """Write {k} NEW short-video scripts for the English YouTube Shorts channel "{name}" ({about}), US/Europe audience.
Make videos on EXACTLY the topics that are trending right now. These are the most viewed Shorts in our niche
this week (most viewed first):
{tops}
For EACH of these, if it is a real fact topic that fits our channel, write one script on the SAME topic / SAME
question (e.g. "How fast does Jupiter spin?" -> a video answering how fast Jupiter spins). Skip ones that are just
clips/compilations, not a fact. Use your OWN title (worded differently from theirs) and your own words: never reuse their title wording, lines or jokes.
Style notes from the trend analysis: {notes}
Rules: only facts that are 100% true and well established (encyclopedia, NASA, scientific consensus); no myths, no
"studies suggest", no exaggerated numbers (round carefully, say "about"); numbers written as words.
Inside each topic, give the most surprising true details (not kids' basics).
Drama and jokes only in the TONE, never in the facts: every factual sentence must be literally true as written
(no "secretly", no "killing us", no "you are dead", no fake danger). Prefer one solid fact explained well over many.
{visual}
Do NOT repeat these subjects: {old}
Return ONLY a JSON array, each item:
{{"topic": "<the trending title this answers, copied exactly from the list>",
 "animal": "<{subj_word}, 1-3 words, exactly what must be on screen>",
 "title": "<max 55 chars: a How / Why / What-happens-if QUESTION the video answers (viral fact Shorts use this most), no spoiler>",
 "hook": "<4-8 word scroll-stopping opener that poses the same question or its most shocking part>",
 "keywords": ["<4 English stock-video search terms, each containing the {subj_word}>"],
 "tags": ["<3-5 of this week's search_phrases that truly fit this fact, plus 1-2 specific phrases like '<subject> facts'>"],
 "script": "<60-90 words, spoken, punchy short sentences: line 1 = the question + the surprising claim (no intro, no 'did you know'), then why/how with 2-3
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
        return json.load(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30)).get("totalHits", 0) >= 40   # Wild needs 8 checked clips (20 Dec): rare animals fail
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


def new_english(ch, notes, path, week, tops):
    facts = json.load(open(path, encoding="utf-8"))
    old = "; ".join(f"{f['animal']}: {f['title']}" for f in facts)
    s = EN_SUBJ[ch]
    got = []
    for _ in range(2):
        got += _ask_json(EN_FORMAT.format(k=len(tops), tops="\n".join(f"{i+1}. {t}" for i, t in enumerate(tops)), notes=notes, old=old, **s)) or []
        if len(got) >= len(tops):
            break
    print(len(got), "candidates")
    n, added = max(f["n"] for f in facts), 0
    for f in got:
        if added >= CHANNELS[ch]["n_new"] + 2:
            break
        sc, an = (f.get("script") or "").strip(), (f.get("animal") or "").strip()
        if not an or not f.get("title") or len(f.get("keywords", [])) < 3 or not 230 < len(sc) < 900:
            print("skip (format)", f.get("title"))
            continue
        if any(an.lower() == x["animal"].lower() and f["title"].lower()[:25] == x["title"].lower()[:25] for x in facts) \
                or f["title"].lower() in old.lower():
            continue
        if ch == "animal" and not pixabay_ok(an):
            print("skip (few clips)", an)
            continue
        if same_title(f["title"]):   # topic wahi, lekin title apne alfaaz mein
            nt = _ask("Rewrite this YouTube Shorts title with the SAME question/meaning but clearly different words, "
                      "max 55 chars, reply with the title only: " + f["title"]).strip().strip('"').split("\n")[0]
            if nt and not same_title(nt):
                print("   retitled:", f["title"], "->", nt)
                f["title"] = nt
        import difflib
        exact = bool(f.get("topic")) and max((difflib.SequenceMatcher(None, f["topic"].lower(), t.lower()).ratio() for t in tops), default=0) > 0.6
        txt = lambda sc: f"{f['title']}. {f.get('hook', '')}. {sc}\nVISUALS: {an}; " + "; ".join(map(str, f["keywords"]))  # noqa: E731
        LAST_FC[0] = ""
        if not strict(txt(sc), ch, exact):
            # ek mauqa: sirf pakki, mashhoor baatein rakh kar script dobara likhwao, phir wahi sakht check
            sc2 = _ask("Rewrite this YouTube Shorts script so that EVERY factual claim and number is well established "
                       "(encyclopedia level). Remove or soften anything exaggerated, disputed or uncertain; keep the same "
                       "topic, the question opener and the light humor. Fact checkers said: " + LAST_FC[0] + ". Fix exactly those points "
                       "(use the correct numbers or drop the claim). Keep it 50-90 words, under 550 characters. "
                       "Reply with the script only.\n\n" + sc).strip().strip('"')
            if 230 < len(sc2) < 900 and strict(txt(sc2), ch, exact):
                print("   repaired script passed")
                sc = sc2
            else:
                print(f"   repair failed ({len(sc2)} chars)")
                print("skip (rules)", f["title"])
                continue
        n += 1
        facts.append({"n": n, "animal": an, "title": f["title"][:60], "hook": (f.get("hook") or f["title"])[:60],
                      "keywords": f["keywords"][:4], "script": sc, "trend": week,
                      **({"exact": True, "trend_topic": f["topic"][:110]} if exact else {}),
                      "tags": [str(t).lower()[:60] for t in f.get("tags", []) if isinstance(t, str)
                               and not re.search(BAD_ALL, t, re.I)][:6]})
        added += 1
        print("NEW", ch, n, an, "|", f["title"])
    if added:
        _append(path, facts[-added:])
    return added


def new_hairat(notes, path, week, tops):
    sys.path.insert(0, os.path.join(ROOT, "hairatfacts"))
    import new_facts  # noqa: E402  (Hairat ka apna format + checks)
    new_facts._ask = _ask
    hint = ("\nMOST IMPORTANT: make facts on EXACTLY these trending topics (most viewed Urdu/Hindi fact Shorts now), "
            "same topic / same question, your own words, skipping any that is religious, political or not a fact:\n"
            + "\n".join("- " + t for t in tops) +
            "\nThis week these themes trend on Urdu/Hindi fact Shorts (patterns only, write your OWN original "
            "facts and words, never copy anyone's lines):\n" + notes +
            "\nPick subjects that ride these trends where they fit the categories; a light, clean, desi-funny "
            "remark is welcome. Only facts that genuinely surprise ADULTS (no school-book or kids' basics, nothing most "
            "people already know). Viral Urdu/Hindi fact Shorts use a How/Why question as subject "
            "(e.g. 'X kaise hota hai?', 'Y kyun hota hai?'), answered in the video. IGNORE any religious, political, sectarian, romantic or scary theme in these notes. "
            "Keywords must show only objects, nature, animals, food, machines or space: never women, beaches, "
            "parties or people in revealing clothes.")
    before = {f["n"] for f in json.load(open(path, encoding="utf-8"))}
    added = new_facts.add(path, k=CHANNELS["hairat"]["n_new"] * 3, hint=hint, tag=week, check=lambda t: strict(t, "hairat", exact=True))
    if added:   # bilkul trending topic wale: pick() inhen sab se pehle uthaye
        facts = json.load(open(path, encoding="utf-8"))
        for f in facts:
            if f["n"] not in before:
                f["exact"] = True
        json.dump(facts, open(path, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    return added


def notes_text(a):
    return "\n".join(f"- {k}: " + "; ".join(map(str, a.get(k, [])[:10])) for k in ("topics", "angles", "hook_styles", "humor", "search_phrases"))


STUDY = [  # viral fact videos ka study (Masab 14 Dec): kya cheez viral karti hai
    ("EN facts", {"q": "facts", "regionCode": "US", "relevanceLanguage": "en"}),
    ("EN earth/space", {"q": "interesting facts about earth", "regionCode": "US", "relevanceLanguage": "en"}),
    ("UR GK quiz", {"q": "gk quiz urdu", "regionCode": "PK"}),
    ("UR maloomat", {"q": "معلومات حیرت انگیز", "regionCode": "PK"}),
]


def _secs(d):
    m = re.match(r"PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", d or "")
    return sum(int(x or 0) * k for x, k in zip(m.groups(), (3600, 60, 1))) if m else 0


def study(tok):
    since = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=30)).strftime("%Y-%m-%dT%H:%M:%SZ")
    out = {}
    for name, q in STUDY:
        r = yt(tok, "search", part="snippet", type="video", videoDuration="short", order="viewCount",
               publishedAfter=since, maxResults=50, **q)
        ids = [i["id"]["videoId"] for i in r.get("items", [])]
        v = yt(tok, "videos", part="snippet,statistics,contentDetails", id=",".join(ids)).get("items", [])
        rows = sorted(({"t": x["snippet"]["title"], "views": int(x["statistics"].get("viewCount", 0)),
                        "likes": int(x["statistics"].get("likeCount", 0)), "comments": int(x["statistics"].get("commentCount", 0)),
                        "sec": _secs(x["contentDetails"]["duration"]), "ch": x["snippet"]["channelTitle"]} for x in v),
                      key=lambda z: -z["views"])
        top = rows[:20]
        if not top:
            continue
        def pct(f):
            return round(100 * sum(1 for z in top if f(z)) / len(top))
        secs = sorted(z["sec"] for z in top)
        st = {"median_sec": secs[len(secs) // 2], "under_20s_%": pct(lambda z: z["sec"] < 20),
              "20_40s_%": pct(lambda z: 20 <= z["sec"] < 40), "over_40s_%": pct(lambda z: z["sec"] >= 40),
              "number_in_title_%": pct(lambda z: re.search(r"\d", z["t"])),
              "question_%": pct(lambda z: "?" in z["t"] or "؟" in z["t"]),
              "quiz_%": pct(lambda z: re.search(r"quiz|guess|answer|sawal|jawab|سوال|جواب|کون|کس", z["t"], re.I)),
              "emoji_%": pct(lambda z: re.search(r"[\U0001F300-\U0001FAFF]", z["t"])),
              "comments_per_1k_views": round(1000 * sum(z["comments"] for z in top) / max(1, sum(z["views"] for z in top)), 2)}
        out[name] = {"stats": st, "top": top}
        print(f"\n=== {name}: {json.dumps(st)}")
        for z in top[:12]:
            print(f"  {z['views']:>10,}  {z['sec']:>3}s  {z['t'][:85]}")
    json.dump(out, open(os.path.join(HERE, "study.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def main():
    if sys.argv[1:] == ["--study"]:
        return study(token())
    which = sys.argv[1:] or list(CHANNELS)
    _t = []
    tok = lambda: _t[0] if _t else (_t.append(token()) or _t[0])  # noqa: E731  token sirf search ke waqt
    week = dt.date.today().isocalendar()
    week = f"{week[0]}-W{week[1]:02d}"
    report = []
    force = os.environ.get("FRESH") == "1"
    for ch in which:
        cfg = CHANNELS[ch]
        path = os.path.join(ROOT, cfg["dir"], "facts.json")
        # roz chalta hai: trend wale facts kam hon tabhi naye likho (har video trend wali rahe, dher na lage)
        used = set(json.load(open(os.path.join(ROOT, cfg["dir"], "used.json"))))
        waiting = [f for f in json.load(open(path, encoding="utf-8")) if f.get("exact") and f["n"] not in used]   # Masab: har Short bilkul trending topic par
        if len(waiting) >= cfg["n_new"] + 1 and not (force or os.environ.get("GEN") == "1"):
            print(f"{ch}: {len(waiting)} exact-trend facts already waiting, skip")
            continue
        # YouTube search (100 units) sirf har 3 din; beech ke din pichla analysis
        cache = os.path.join(HERE, ch + ".json")
        old = json.load(open(cache, encoding="utf-8")) if os.path.exists(cache) else {}
        fresh_needed = force or not old.get("analysis") or \
            (dt.date.today() - dt.date.fromisoformat(old.get("date", "2000-01-01"))).days >= 2
        if fresh_needed:
            vids = trending(tok(), cfg["searches"], desi if ch == "hairat" else english)
            print(f"\n== {ch}: {len(vids)} trending Shorts")
            for v in vids[:10]:
                print(f"  {v['views']:>10,}  {v['title'][:90]}")
            if not vids:
                continue
            about = EN_SUBJ.get(ch, {}).get("about", "Urdu general amazing-facts channel for Pakistani audience of all ages")
            name = EN_SUBJ.get(ch, {}).get("name", "Hairat Facts")
            lst = "\n".join(f"{v['views']:,} | {v['title']}" for v in vids)
            a = _json(_ask(ANALYZE.format(name=name, about=about, lst=lst)), "{") or {}
            if not a:
                continue
            old = {"date": dt.date.today().isoformat(), "week": week, "analysis": a, "top": vids[:25]}
            json.dump(old, open(cache, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        else:
            print(f"\n== {ch}: using trends from {old['date']}")
        SEEN[:] = [v["title"] for v in old.get("top", [])]
        notes = notes_text(old["analysis"])
        print(notes)
        before = {f["n"] for f in json.load(open(path, encoding="utf-8"))}
        tops = top_topics(ch)
        print("exact topics:", tops)
        added = new_hairat(notes, path, week, tops) if ch == "hairat" else new_english(ch, notes, path, week, tops)
        ADDED[cfg["dir"]] = [f for f in json.load(open(path, encoding="utf-8")) if f["n"] not in before]
        report.append(f"{ch}: {added} naye trend facts")
    print("\n" + "\n".join(report))
    json.dump(ADDED, open(os.path.join(HERE, "added.json"), "w", encoding="utf-8"), ensure_ascii=False)
    with open(os.path.join(HERE, "last_report.txt"), "w") as fh:
        fh.write(week + "\n" + "\n".join(report) + "\n")


def prune():
    """Queue mein pari bachon wali / aam facts hata do (used.json ke shuru mein daal kar; fact file waisi hi rahe)."""
    for ch, cfg in CHANNELS.items():
        d = cfg["dir"]
        used = json.load(open(os.path.join(ROOT, d, "used.json")))
        left = [f for f in json.load(open(os.path.join(ROOT, d, "facts.json"), encoding="utf-8")) if f["n"] not in used]
        drop = []
        for f in left:
            t = (f.get("title") or f.get("subject") or "") + ". " + f.get("script", "")
            if not novel(t, need_both=False):
                drop.append(f["n"])
                print("DROP", d, f["n"], f.get("title") or f.get("subject"))
        ADDED.setdefault("_pruned", {})[d] = drop
        print(d, "left", len(left), "dropped", len(drop))
    json.dump(ADDED, open(os.path.join(HERE, "added.json"), "w", encoding="utf-8"), ensure_ascii=False)


def reapply():
    """Save step: main badal gaya ho to apne naye facts taaza main ke aakhir mein (naye number ke saath) jorho."""
    added = json.load(open(os.path.join(HERE, "added.json"), encoding="utf-8"))
    for d, drop in added.pop("_pruned", {}).items():
        p = os.path.join(ROOT, d, "used.json")
        used = json.load(open(p))
        json.dump([n for n in drop if n not in used] + used, open(p, "w"))   # shuru mein: category rotation na bigre
        print(d, "pruned", len(drop))
    for d, new in added.items():
        path = os.path.join(ROOT, d, "facts.json")
        cur = json.load(open(path, encoding="utf-8"))
        have = {(f.get("subject") or f.get("title")) for f in cur}
        new = [f for f in new if (f.get("subject") or f.get("title")) not in have]
        n = max(f["n"] for f in cur)
        for f in new:
            n += 1
            f["n"] = n
        if new:
            _append(path, new)
        print(d, len(new))


if __name__ == "__main__":
    if sys.argv[1:] == ["--reapply"]:
        reapply()
    elif sys.argv[1:] == ["--prune"]:
        prune()
    else:
        main()
