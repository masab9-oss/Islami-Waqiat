#!/usr/bin/env python3
"""Do websites ke liye articles likhta hai: facts (animals/space) aur stars (famous men, news + profiles).
Har article asli source text se banta hai; do alag AI har daawa source se milate hain, shak = article nahi banta.
Gemini keys yahan KABHI nahi (Seerah ki awaaz un par chalti hai): sirf Groq + Cloudflare.
Run: python3 sites/write.py facts|stars [kitne]"""
import datetime as dt, email.utils, html, json, os, re, sys, time, urllib.parse, urllib.request
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
UA = {"User-Agent": "FactSiteBot/1.0 (article research)"}
FEEDS = {"BBC": "https://feeds.bbci.co.uk/news/entertainment_and_arts/rss.xml",
         "BBC Sport": "https://feeds.bbci.co.uk/sport/rss.xml",
         "The Guardian": "https://www.theguardian.com/film/rss",
         "The Guardian (music)": "https://www.theguardian.com/music/rss",
         "The Guardian (sport)": "https://www.theguardian.com/uk/sport/rss",
         "Variety": "https://variety.com/feed/", "Deadline": "https://deadline.com/feed/",
         "The Hollywood Reporter": "https://www.hollywoodreporter.com/feed/",
         "Billboard": "https://www.billboard.com/feed/", "ESPN": "https://www.espn.com/espn/rss/news"}
# zinda logon par: ilzaam, bemari, rishte, maut wali khabrein bilkul nahi
BAD = re.compile(r"\b(alleg\w*|accus\w*|arrest\w*|lawsuit|sued?|suing|court|trial|charged|convict\w*|assault|abus\w*|rape|sexual|drugs?|"
                 r"overdose|rehab|divorc\w*|affair|dating|girlfriend|split|custody|pregnan\w*|dies|died|death|dead|cancer|illness|"
                 r"hospital\w*|rumou?r\w*|reportedly|scandal|feud|racis\w*|suicide|shooting|nude|sexy)\b", re.I)


def get(url, data=None, headers=None, timeout=60):
    return urllib.request.urlopen(urllib.request.Request(url, data=data, headers={**UA, **(headers or {})}), timeout=timeout).read()


def wiki(api="en.wikipedia.org", **p):
    p.update(format="json", formatversion="2")
    return json.loads(get(f"https://{api}/w/api.php?" + urllib.parse.urlencode(p)))


def groq(prompt, model, out=4000):
    body = {"model": model, "messages": [{"role": "user", "content": prompt}], "max_completion_tokens": out}
    if "gpt-oss" in model:
        body["reasoning_effort"] = "low"
    for n in range(3):
        try:
            r = json.loads(get("https://api.groq.com/openai/v1/chat/completions", json.dumps(body).encode(),
                               {"Content-Type": "application/json", "Authorization": "Bearer " + os.environ["GROQ_KEY"].strip()}, 120))
            return (r["choices"][0]["message"].get("content") or "").split("</think>")[-1].strip()
        except Exception as e:  # noqa: BLE001
            print("groq", model, str(e)[:90])
            time.sleep(62)      # muft had: tokens per minute
    return ""


def cf(prompt):
    try:
        r = json.loads(get(f"https://api.cloudflare.com/client/v4/accounts/{os.environ['CF_ACCOUNT_ID'].strip()}/ai/run/@cf/meta/llama-3.3-70b-instruct-fp8-fast",
                           json.dumps({"messages": [{"role": "user", "content": prompt}], "max_tokens": 500}).encode(),
                           {"Content-Type": "application/json", "Authorization": "Bearer " + os.environ["CF_TOKEN"].strip()}, 120))
        return str(r["result"]["response"]).strip()
    except Exception as e:  # noqa: BLE001
        print("cf", str(e)[:90])
        return ""


def source(page, limit=11000):
    p = wiki(action="query", prop="extracts|info", explaintext=1, inprop="url", redirects=1, titles=page)["query"]["pages"][0]
    t = re.split(r"\n== (?:See also|References|Notes|Filmography|Discography|Bibliography)", p.get("extract", ""))[0]
    t = re.sub(r"\n== (?:Personal life|Legal issues|Controvers\w+|Relationships)[^\n]*==\n.*?(?=\n== |\Z)", "", t, flags=re.S)
    if len(t) > limit:          # shuru + har hisse ka aghaz, taake poora mauzu aaye
        parts = re.split(r"\n(?===)", t)
        room = max(350, (limit - 2500) // max(1, len(parts) - 1))
        t = parts[0][:2500] + "\n" + "\n".join(x[:room].rsplit(". ", 1)[0] + "." for x in parts[1:])
    return t[:limit], p["fullurl"]


def picture(page):
    """Sirf azad licence (PD / CC0 / CC BY / CC BY-SA) wali Commons tasveer, naam aur licence ke saath."""
    try:
        p = wiki(action="query", prop="pageimages", piprop="name", redirects=1, titles=page)["query"]["pages"][0]
        q = wiki("commons.wikimedia.org", action="query", titles="File:" + p["pageimage"], prop="imageinfo",
                 iiprop="url|extmetadata", iiurlwidth=1280)["query"]["pages"][0]["imageinfo"][0]
        m = q["extmetadata"]
        lic = m.get("LicenseShortName", {}).get("value", "")
        if not re.match(r"(public domain|pd|cc0|cc by(-sa)? \d)", lic, re.I):
            return None
        who = html.unescape(re.sub(r"<[^>]+>", "", m.get("Artist", {}).get("value", "Unknown"))).strip()
        return {"url": q.get("thumburl") or q["url"], "by": re.sub(r"\s+", " ", who)[:120], "licence": lic,
                "licence_url": m.get("LicenseUrl", {}).get("value", ""), "page": q["descriptionurl"], "alt": page}
    except Exception as e:  # noqa: BLE001
        print("tasveer nahi:", page, str(e)[:80])
        return None


def news(people, done):
    """Woh khabar jo kam az kam DO alag idaron ne di ho (pichle 3 din)."""
    items, now = [], dt.datetime.now(dt.timezone.utc)
    for name, url in FEEDS.items():
        try:
            for i in ET.fromstring(get(url, timeout=30)).iter("item"):
                d = email.utils.parsedate_to_datetime(i.findtext("pubDate"))
                d = d if d.tzinfo else d.replace(tzinfo=dt.timezone.utc)
                if (now - d).days < 3:
                    items.append({"outlet": name, "title": html.unescape(i.findtext("title") or ""), "link": i.findtext("link"),
                                  "text": html.unescape(re.sub(r"<[^>]+>", " ", i.findtext("description") or ""))[:900], "date": d.strftime("%d %B %Y")})
        except Exception as e:  # noqa: BLE001
            print("feed", name, str(e)[:80])
    print("khabrein:", len(items))
    best = None
    for who in people:
        hit = [i for i in items if who.lower() in (i["title"] + " " + i["text"]).lower() and who.split()[-1].lower() in i["title"].lower()
               and not BAD.search(i["title"] + " " + i["text"]) and i["link"] not in done]
        if len({re.sub(r" \(.*| Sport", "", i["outlet"]) for i in hit}) >= 2:
            ans = groq("Do at least two of these headlines from different outlets report the SAME event? Reply with only the numbers of the "
                       "matching items (example: 1,3) or NO.\n" + "\n".join(f"{n+1}. {i['outlet']}: {i['title']}. {i['text'][:250]}" for n, i in enumerate(hit[:8])),
                       "openai/gpt-oss-20b", 1500)
            same = [hit[int(n) - 1] for n in re.findall(r"\d+", ans) if 0 < int(n) <= len(hit[:8])]
            if len({re.sub(r" \(.*| Sport", "", i["outlet"]) for i in same}) >= 2 and (not best or len(same) > len(best[1])):
                best = (who, same)
    return best


STYLE = """Write for a curious general reader in clear, natural, simple English. Lead with the direct answer in the first paragraph.
Short paragraphs. Vary sentence length. No filler ("in this article", "delve", "fascinating world", "in conclusion"), no hype, no invented quotes,
no first person experience. Use ONLY facts found in the SOURCE text below: every number, date, name and claim must be there. If the source does not
say it, leave it out. Explain what the facts mean and connect them; never copy sentences from the source, use your own structure and words.
Output exactly this format:
TITLE: (max 65 characters)
DESC: (one sentence, 120-150 characters)
LABELS: (3 short topic labels, comma separated)
BODY:
(markdown: paragraphs, '## ' headings, '- ' lists only where useful, no bold, no links, no title)"""


def check(body, src):
    ask = ("Compare the ARTICLE with the SOURCE. Find any number, date, name or factual claim in the ARTICLE that contradicts the SOURCE or is not "
           "supported by it. Simple arithmetic, plain-language explanation and rewording are fine. Reply with only OK if there are none, "
           f"otherwise list each wrong claim on its own line.\n\nSOURCE:\n{src}\n\nARTICLE:\n{body}")
    a = groq(ask, "openai/gpt-oss-20b", 2500)
    time.sleep(5)
    b = cf(ask)
    if not b:       # Cloudflare ki rozana had doosre channels kha lete hain: Groq ka alag model
        b = groq(ask, second(), 2500)
    good = [bool(re.match(r"\W*OK\b", x, re.I)) for x in (a, b)]
    print("  check:", [x[:200] for x in (a, b)])
    return all(good), "\n".join(x for x, g in zip((a, b), good) if x and not g)


def second():
    """Groq par likhne wale AI se alag company ka model (naam badalte rehte hain, is liye list se chuno)."""
    if not SECOND:
        ids = [m["id"] for m in json.loads(get("https://api.groq.com/openai/v1/models", headers={"Authorization": "Bearer " + os.environ["GROQ_KEY"].strip()}))["data"]]
        print("groq models:", ids)
        SECOND.append(next((i for k in ("qwen", "kimi", "llama-4", "llama-3.3", "gpt-oss-120b") for i in ids if k in i and "guard" not in i), "openai/gpt-oss-120b"))
    return SECOND[0]


SECOND = []


def copied(body, src, n=10):
    w = lambda t: re.findall(r"[a-z0-9]+", t.lower())  # noqa: E731
    s = w(src); grams = {tuple(s[i:i + n]) for i in range(len(s))}
    b = w(body)
    return [" ".join(b[i:i + n]) for i in range(len(b) - n) if tuple(b[i:i + n]) in grams]


def article(task, src, words):
    prompt = f"{task}\nLength: {words[0]} to {words[1]} words of body text; aim for the upper end, with 5 to 7 sections.\n{STYLE}\n\nSOURCE:\n{src}"
    out = groq(prompt, "openai/gpt-oss-120b")
    for turn in range(3):
        m = re.search(r"TITLE:\s*(.+?)\s*\nDESC:\s*(.+?)\s*\nLABELS:\s*(.+?)\s*\nBODY:\s*\n(.+)", out, re.S)
        if not m:
            print("  format ghalat:", out[:150]); return None
        body = m[4].strip()
        n, cp = len(body.split()), copied(body, src)
        ok, why = check(m[1] + "\n" + m[2] + "\n" + body, src)
        print(f"  {turn}: {n} lafz, copy {len(cp)}, sahi {ok}")
        if ok and n >= words[0] * .6 and len(cp) < 3:
            return {"title": m[1].strip('" '), "desc": m[2], "labels": [x.strip() for x in m[3].split(",")][:3], "body": body}
        if turn == 2:
            return None
        fix = [why and "Remove or correct these claims:\n" + why[:1500], cp and "Reword these phrases, they are copied: " + "; ".join(cp[:8]),
               n < words[0] * .8 and "Too short: add more detail from the source."]
        time.sleep(62)
        out = groq(prompt[:-len(src)] + src + "\n\nYOUR DRAFT:\n" + out + "\n\nFix the draft and output it again in full, same format.\n"
                   + "\n".join(x for x in fix if x), "openai/gpt-oss-120b", 3500)


def make(site):
    d = os.path.join(HERE, site)
    posts = [json.load(open(os.path.join(d, "posts", f))) for f in sorted(os.listdir(os.path.join(d, "posts"))) if f.endswith(".json")]
    done = {k for p in posts for k in p["used"]}
    skipf = os.path.join(d, "skip.json")
    skip = json.load(open(skipf)) if os.path.exists(skipf) else []
    if site == "facts":
        t = next((t for t in json.load(open(os.path.join(d, "topics.json"))) if t[0] not in done and t[0] not in skip), None)
        if not t:
            print("TOPICS KHATAM: topics.json mein naye daalo"); return False
        key, (src, url) = t[0], source(t[1])
        used, sources, pic = [key], [["Wikipedia: " + t[1], url]], picture(t[1])
        cat = ["Animals", "Space"][json.load(open(os.path.join(d, "topics.json"))).index(t) % 2]   # list bari bari hai
        a = article(f'Write an article that answers the question "{t[0]}". Keep that question (or nearly) as the title.', src, (800, 1000))
    else:
        people = json.load(open(os.path.join(d, "people.json")))
        n = news(people, done) if os.environ.get("NEWS") else None   # khabar purani ho jati hai: site live hone ke baad hi
        if n:
            who, items = n
            print("KHABAR:", who, [i["title"] for i in items])
            bg, url = source(who, 4500)
            src = "NEWS REPORTS:\n" + "\n".join(f"{i['outlet']} ({i['date']}): {i['title']}. {i['text']}" for i in items) + "\n\nBACKGROUND:\n" + bg
            key = items[0]["link"]
            used = [i["link"] for i in items]
            sources = [[f"{i['outlet']}: {i['title']}", i["link"]] for i in items] + [["Wikipedia: " + who, url]]
            pic = picture(who)
            a = article(f"Write a news article about {who}. Start with what happened, naming the outlets that reported it, then explain the "
                        "background and why it matters for his career. Work and sport only, nothing about private life.", src, (450, 650))
        else:
            who = next((w for w in people if "profile:" + w not in done and "profile:" + w not in skip), None)
            if not who:
                print("na khabar, na profile baqi"); return False
            key = "profile:" + who
            src, url = source(who)
            used, sources, pic = [key], [["Wikipedia: " + who, url]], picture(who)
            a = article(f"Write a career story of {who}: how he started, the turning points, the biggest successes and setbacks in his work, and what "
                        "stands out about his path. Work only: nothing about relationships, health, religion, legal matters or allegations.", src, (800, 1000))
    if site == "stars":
        i = people.index(who)
        cat = "Film" if i < 29 else "Sport" if i < 35 else "Music"      # people.json ki tarteeb
    if a and site == "stars" and BAD.search(a["title"] + " " + a["body"]):
        print("  mamnoo lafz:", BAD.search(a["title"] + " " + a["body"])[0]); a = None
    if not a:
        json.dump(skip + [key], open(skipf, "w"), indent=0, ensure_ascii=False)
        print("CHHOR DIYA:", key); return False
    a["labels"] = [cat] + [x for x in a["labels"] if x.lower() != cat.lower()][:2]   # pehla label = menu
    a.update(used=used, sources=sources, picture=pic, made=dt.date.today().isoformat())
    slug = re.sub(r"[^a-z0-9]+", "-", a["title"].lower()).strip("-")[:60]
    json.dump(a, open(os.path.join(d, "posts", f"{len(posts)+1:03d}-{slug}.json"), "w"), indent=1, ensure_ascii=False)
    print("BANA:", a["title"])
    return True


if __name__ == "__main__":
    want, got = int(sys.argv[2]) if len(sys.argv) > 2 else 1, 0
    for _ in range(want + 2):
        if got < want:
            got += bool(make(sys.argv[1]))
            time.sleep(62 if got < want else 0)
    print("total", got)
