"""Packaging for auto Shorts: better first line (hook), title, description and tags.

Uses hookscore.py + hooks.json (21 hook formulas) and title.py (title/thumbnail linter) from
github.com/Jakeschincariol/youtube-agent-skill (MIT, Copyright (c) 2026 Jake Schincariol,
see LICENSE-youtube-agent-skill). No paid API: an optional free LLM (passed in as `llm`) writes
candidates, the scorers pick. Every AI line is checked: no new numbers, keeps the animal name,
and if anything fails the original text is kept (fail-safe, never blocks a video).

English only (hookscore/title rules are English heuristics). Urdu channels use tags_urdu().
"""
import json, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hookscore  # noqa: E402
import title as title_lint  # noqa: E402

FORMULA_IDS = ["the-statistic", "the-question", "the-impossible", "the-warning", "the-superlative",
               "the-direct-address", "the-mistake", "contrarian-flip"]
NUMWORDS = {"one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven",
            "twelve", "twenty", "thirty", "forty", "fifty", "hundred", "hundreds", "thousand",
            "thousands", "million", "millions", "billion", "half", "double", "triple", "dozen"}
BANNED = {"amazing", "incredible", "insane", "crazy", "mind", "blowing", "unbelievable", "subscribe"}


def _nums(t):
    w = re.findall(r"[a-z0-9]+", t.lower())
    return {x for x in w if x.isdigit() or x in NUMWORDS}


def _safe(cand, script, animal, need_animal):
    """No number the script does not have, no hype words, sane length."""
    c = cand.strip().strip('"').strip()
    if not c or len(c) > 160 or "\n" in c:
        return False
    if not _nums(c) <= _nums(script):
        return False
    if set(re.findall(r"[a-z]+", c.lower())) & BANNED:
        return False
    if need_animal and animal.split()[-1].lower()[:5] not in c.lower():
        return False
    return True


def _json_list(t):
    try:
        return [str(x).strip() for x in json.loads(t[t.index("["):t.rindex("]") + 1]) if str(x).strip()]
    except Exception:  # noqa: BLE001
        return []


def _formulas():
    by = {f["id"]: f for f in hookscore.FORMULAS}
    return [by[i] for i in FORMULA_IDS if i in by]


def first_sentence(script):
    p = re.split(r"(?<=[.!?])\s+", script.strip(), maxsplit=1)
    return p[0], (p[1] if len(p) > 1 else "")


def better_hook(script, animal, llm):
    """Rewrite only the first spoken sentence if a formula-based line scores clearly higher."""
    first, rest = first_sentence(script)
    nxt = first_sentence(rest)[0] if rest else ""
    shapes = "\n".join(f"- {f['name']}: {f['shape']}" for f in _formulas())
    prompt = (
        "You write the FIRST spoken line of a funny YouTube Short about an animal fact. It must stop the scroll "
        "in 2 seconds. Write 6 options, each using a different formula:\n" + shapes + "\n\n"
        "Rules: 8 to 20 words. Use ONLY facts in the script below: no new number, name, place or claim. "
        "Do not give the whole answer away. It must flow straight into the next sentence: \"" + nxt + "\". "
        "Plain words, no hype words (amazing, insane, crazy), no emojis.\n"
        "Reply as a JSON list of strings only.\n\nScript: " + script)
    stop = {"this", "that", "these", "they", "them", "with", "from", "have", "your", "animal", "about", "just"}
    key = {w[:4] for w in re.findall(r"[a-z]+", first.lower()) if len(w) >= 4 and w not in stop}
    need = min(2, len(key))           # keep the promise of the title: share its key words

    def keeps(c):
        return len(key & {w[:4] for w in re.findall(r"[a-z]+", c.lower())}) >= need

    cands = [c for c in _json_list(llm(prompt) if llm else "") if _safe(c, script, animal, False) and keeps(c)]
    base = hookscore.score(first)[1]
    best, bs = first, base
    for c in cands:
        if not c.endswith((".", "!", "?")):
            c += "."
        s = hookscore.score(c)[1]
        if s > bs:
            best, bs = c, s
    print(f"hook: {base} '{first}'  ->  {bs} '{best}'")
    if best == first or bs < base + 5:
        return script
    return (best + " " + rest).strip()


def _tscore(t, thumb, animal):
    r = title_lint.check(t, thumb)
    s = r["score"]
    if animal.split()[-1].lower()[:5] not in t.lower():
        s -= 30                       # search needs the animal's name in the title
    return s


def better_title(title, script, animal, thumb, llm):
    """Pick the best title (<= 55 chars, names the animal) by title.py's linter."""
    prompt = (
        "Write 5 YouTube Shorts titles for this funny animal fact. Each under 50 characters, must contain the "
        f"word '{animal}', front-load the animal, use words a person would type into search, at most ONE all-caps "
        "word, a number only if the script has it, no hype words (amazing, insane, crazy), no emojis, no hashtags. "
        f"Do not repeat the on-screen text \"{thumb}\".\nReply as a JSON list of strings only.\n\n"
        f"Current title: {title}\nScript: {script}")
    cands = [c for c in _json_list(llm(prompt) if llm else "") if len(c) <= 55 and _safe(c, script, animal, True)]
    base = _tscore(title, thumb, animal)
    best, bs = title, base
    for c in cands:
        s = _tscore(c, thumb, animal)
        if s > bs:
            best, bs = c, s
    print(f"title: {base} '{title}'  ->  {bs} '{best}'")
    return best


def seo(title, script, animal, channel, llm):
    """Description (first 2 lines = search snippet) + <= 15 focused tags (yt-seo rules)."""
    a = animal.lower()
    plural = a if a.endswith("s") else (a[:-1] + "ies" if a.endswith("y") else a + "s")
    prompt = (
        "For this YouTube Short write the 3 search queries a real person would type to find it (lowercase, 2-6 "
        f"words, each contains '{a}' or '{plural}'), and 2 short description lines (under 100 characters each) "
        "that say what the viewer learns, using those query words. Only facts from the script. "
        'Reply as JSON only: {"queries": [...], "lines": [...]}\n\n'
        f"Title: {title}\nScript: {script}")
    queries, lines = [], []
    try:
        t = llm(prompt) if llm else ""
        d = json.loads(t[t.index("{"):t.rindex("}") + 1])
        queries = [q.lower().strip() for q in d.get("queries", []) if isinstance(q, str)
                   and (a.split()[-1] in q.lower()) and 2 <= len(q.split()) <= 6 and _safe(q, script, a, False)][:3]
        lines = [x.strip() for x in d.get("lines", []) if isinstance(x, str)
                 and len(x) <= 110 and _safe(x, script, a, False)][:2]
    except Exception:  # noqa: BLE001
        pass
    if len(lines) < 2:
        lines = [title.rstrip("!?.") + "?" if not title.endswith("?") else title,
                 f"Weird but true {a} facts you probably didn't know."]
    hs = "#" + re.sub(r"[^A-Za-z]", "", a.title())
    desc = (f"{lines[0]}\n{lines[1]}\n\n{script}\n\n{channel}: funny, weird and 100% true animal facts every day. "
            f"Subscribe!\n\nClips: Pexels / Pixabay (free license).\n\n{hs} #AnimalFacts #Shorts")
    tags, seen = [], set()
    for t in [a, plural, f"{a} facts"] + queries + ["animal facts", "weird animal facts", "funny animal facts",
              "did you know", channel.lower(), "wildlife", "nature", "shorts"]:
        if t and t not in seen and sum(len(x) for x in tags) + len(t) < 450:
            seen.add(t)
            tags.append(t)
    return desc, tags[:15]


def pack_english(fact, script, channel, llm):
    """Returns (script, title_core, description, tags). Never raises."""
    a = fact["animal"]
    try:
        script = better_hook(script, a, llm)
    except Exception as e:  # noqa: BLE001
        print("hook step skipped:", e)
    t = fact["title"]
    try:
        t = better_title(t, script, a, fact.get("hook", ""), llm)
    except Exception as e:  # noqa: BLE001
        print("title step skipped:", e)
    try:
        desc, tags = seo(t, script, a, channel, llm)
    except Exception as e:  # noqa: BLE001
        print("seo step skipped:", e)
        desc, tags = script, [a, f"{a} facts", "animal facts", "shorts"]
    return script, t, desc, tags


def tags_urdu(subject, keywords, base):
    """Urdu channel tags: base tags + Roman-Urdu subject + the English search words of the fact (<= 15)."""
    out, seen = [], set()
    eng = [k.lower() for k in keywords if 1 <= len(k.split()) <= 3]
    subj = subject.lower().strip()
    for t in [subj] + [e + " facts" for e in eng[:1]] + eng[:4] + [b.lower() for b in base]:
        t = re.sub(r"\s+", " ", t).strip()
        if t and t not in seen and len(t) <= 60:
            seen.add(t)
            out.append(t)
    return out[:15]
