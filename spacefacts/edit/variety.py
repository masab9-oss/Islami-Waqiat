"""Masab 20 Dec: no two Cosmic Shorts may be the same or near-same.
Before an edit is picked, it must pass:
 - title AND fact (desc) differ from every edit already used (edits2 + edits3), similarity < 0.6
   (caught 20 Dec: "Earth thinks it's big.." was a re-make of "Earth thought it was big..")
 - its main planet is not the main planet of the last 2 Shorts (different topic/planet each time)
spacefacts/edits_recent.json keeps the order of the latest picks for the planet rule."""
import difflib, json, os, re

SF = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REC = os.path.join(SF, "edits_recent.json")


def _norm(s):
    s = re.sub(r"#\w+", " ", (s or "").lower())
    return " ".join(re.findall(r"[a-z0-9°]+", s))


def main_of(e):
    for k in ("main", "bodies"):
        if e.get(k):
            return e[k][0] if k == "main" else "+".join(sorted(e[k]))
    return (e.get("chat") or [[""]])[-1][0]


def _used():
    out = []
    for f, u in (("edits2.json", "edits_used.json"), ("edits3.json", "edits3_used.json")):
        p, q = os.path.join(SF, f), os.path.join(SF, u)
        if os.path.exists(p) and os.path.exists(q):
            done = set(json.load(open(q)))
            out += [e for e in json.load(open(p)) if e["n"] in done]
    return out


def _sim(a, b):
    a, b = _norm(a), _norm(b)
    return difflib.SequenceMatcher(None, a, b).ratio() if a and b else 0.0


def problem(e, used=None, recent=None):
    used = _used() if used is None else used
    recent = (json.load(open(REC)) if os.path.exists(REC) else []) if recent is None else recent
    for u in used:
        if u is e or (u.get("n") == e.get("n") and u.get("title") == e.get("title")):
            continue
        if _sim(e.get("title"), u.get("title")) >= 0.6:
            return f"title too close to used #{u['n']}: {u['title'][:50]}"
        if _sim(e.get("desc"), u.get("desc")) >= 0.6:
            return f"fact too close to used #{u['n']}: {u.get('desc', '')[:50]}"
    if main_of(e) in recent[-2:]:
        return f"same planet as one of the last 2 Shorts ({main_of(e)})"
    return ""


def choose(left):
    """First candidate that passes every check. None if all fail (caller fails loudly, never repeats)."""
    used, recent = _used(), (json.load(open(REC)) if os.path.exists(REC) else [])
    for e in left:
        why = problem(e, used, recent)
        if not why:
            return e
        print(f"variety: skip #{e['n']} -> {why}")
    return None


def record(e):
    recent = json.load(open(REC)) if os.path.exists(REC) else []
    json.dump((recent + [main_of(e)])[-10:], open(REC, "w"))
