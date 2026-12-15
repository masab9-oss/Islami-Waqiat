"""Hairat Facts: har qisam ke naye facts khud likhwata hai (AI), taake har umar ke log dekhein.
Jab facts.json mein 6 se kam bache hon, make.py isay chalata hai. Har naya fact doosri AI call se
check hota hai; shak wala fact phenk diya jata hai. Har fact ka "cat" (category) hota hai."""
import json
import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from hook import _ask  # noqa: E402  (Gemini, phir Groq)

CATS = {
    "zameen": "planet Earth (core, rotation, oceans, atmosphere, extreme places, age); trending search 'interesting facts about earth'",
    "insani jism": "human body (heart, brain, eyes, sleep, bones, skin)",
    "nafsiyat": "psychology and human behaviour (habits, memory, dreams, emotions)",
    "khala": "space (planets, stars, moon, sun, astronauts)",
    "science": "science and inventions (physics, chemistry, electricity, light)",
    "tareekh": "world history (ancient civilizations, famous inventions, old empires; no religion, no politics)",
    "dunya": "countries, cities, records and geography of the world",
    "rozmarra": "everyday life objects and food (phones, money, coffee, chocolate, salt, mirrors)",
    "janwar": "animals, birds and sea life",
    "qudrat": "nature and weather (volcanoes, oceans, lightning, trees, deserts)",
    "technology": "technology, internet, cars, planes, trains",
}

PROMPT = """You write facts for an Urdu YouTube Shorts channel "Hairat Facts" (Pakistani audience of ALL ages: kids, students, adults, elders).
Write {k} surprising but 100% TRUE, well-established facts, one from EACH of these categories, in this order:
{cats}
Every fact must genuinely SURPRISE adults (Masab: "hairan karein, bachon wale na hon, jo zyada tar logon ko pata ho
woh nahi"): no school-book basics, no famous trivia like "body is 60% water", "bats see with sound".
Rules: only facts found in encyclopedias/NASA/scientific consensus; no myths, no "studies suggest", no medical advice, no religion, no politics;
round numbers carefully (use "taqreeban"); must be easy to show with free stock video clips.
Do NOT repeat any of these subjects: {old}
Return ONLY a JSON array, each item:
{{"cat": "<category key exactly as given>", "subject": "<short Roman Urdu title, max 60 chars>",
 "keywords": ["<5 English stock-video search terms that literally show the subject>"],
 "script": "<Urdu script (Urdu script letters), 80-110 words, simple spoken Urdu, first sentence starts with 'کیا آپ جانتے ہیں' and states the fact, then 3-4 sentences explaining why/how, last sentence exactly: ایسے ہی حیرت انگیز حقائق کے لیے حیرت فیکٹس کو سبسکرائب کریں۔>"}}]"""

CHECK = """Strict fact checker. Is EVERY claim and number in this text true and well established (encyclopedia level)?
Text: {s}
Answer with one word: YES or NO."""


def _json(txt):
    # 15 Dec: Gemini 503 -> Groq ka jawab ```json ... ``` / Urdu mein khali newline ke saath aata tha -> parse fail
    txt = re.sub(r"```(?:json)?", "", txt or "")
    m = re.search(r"\[.*\]", txt, re.S)
    if not m:
        print("facts: AI jawab mein list nahi:", txt[:200].replace("\n", " "))
        return []
    s = m.group(0)
    for t in (s, re.sub(r",\s*([\]}])", r"\1", s)):
        try:
            return json.loads(t, strict=False)
        except Exception as e:  # noqa: BLE001
            err = e
    print("facts: JSON parse fail:", err, s[:200].replace("\n", " "))
    return []


def add(path, k=6, hint="", tag=None, check=None, only=None):
    """hint: trend notes (trends/scout.py); tag: hafte ka nishan, aise facts pehle chalte hain; check: extra fact checker."""
    facts = json.load(open(path, encoding="utf-8"))
    recent = [f.get("cat") for f in facts[-12:]]
    # 14 Dec Studio: insani jism aur extreme qudrat sab se zyada chale -> har batch mein yeh do zaroor
    order = ["insani jism", "qudrat"] + [c for c in sorted(CATS, key=lambda c: recent.count(c))
                                         if c not in ("insani jism", "qudrat")][:k - 2]
    if only:  # ek hi category ke k alag facts, e.g. zameen
        order = [only] * k
    cats = "\n".join(f"- {c}: {CATS[c]}" for c in order)
    old = "; ".join(f["subject"] for f in facts)
    got = []
    for _ in range(3):  # AI kabhi khali/toota jawab deta hai: dobara poocho
        got = _json(_ask(PROMPT.format(k=k, cats=cats, old=old) + hint))
        if got:
            break
    n = max(f["n"] for f in facts)
    added = 0
    for f in got:
        s = f.get("script", "")
        f["cat"] = str(f.get("cat", "")).split(":")[0].strip()
        if f.get("cat") not in CATS or not f.get("subject") or len(f.get("keywords", [])) < 3 \
                or not (300 < len(s) < 900) or "کیا آپ جانتے ہیں" not in s:
            print("skip (format)", f.get("subject"), f.get("cat"), len(s), len(f.get("keywords", [])), "کیا آپ جانتے ہیں" in s)
            continue
        if f["subject"].lower() in old.lower():
            continue
        if check:
            ok, ans = check(f"{f['subject']}. {s}\nVISUALS: " + "; ".join(map(str, f["keywords"]))), ""
        else:  # Groq/gpt-oss kabhi "**YES**" ya "Answer: YES" likhta hai
            ans = _ask(CHECK.format(s=s))
            ok = "YES" in re.sub(r"[^A-Z ]", " ", ans.upper()).split()[:4]
        if not ok:
            print("skip (fact check)", f["subject"], "|", ans.strip()[:60].replace("\n", " "))
            continue
        n += 1
        facts.append({"n": n, "cat": f["cat"], "subject": f["subject"][:60],
                      "keywords": f["keywords"][:5], "script": s.strip(), **({"trend": tag} if tag else {})})
        added += 1
        print("new fact", n, f["cat"], f["subject"])
    if added:
        json.dump(facts, open(path, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    return added


if __name__ == "__main__":
    a = sys.argv[1:]   # python new_facts.py [category] [k]
    print("added", add(os.path.join(os.path.dirname(os.path.abspath(__file__)), "facts.json"),
                       int(a[1]) if len(a) > 1 else 6, only=a[0] if a else None, tag=a[0] if a else None))
