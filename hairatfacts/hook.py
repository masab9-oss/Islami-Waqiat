"""Viral-style opening hook for a Short (hook -> story/problem -> twist -> CTA).
Writes ONE short Urdu opening line from the script itself (no new facts), learning the style
from viral_titles.json (top Shorts titles on our topics). If no AI answers, the script is unchanged."""
import json, os, re, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))

def _examples(kind):
    try:
        return json.load(open(os.path.join(HERE, "viral_titles.json"), encoding="utf-8")).get(kind, [])[:25]
    except Exception:
        return []

def _formulas():
    """Hook shapes from ytskills/hooks.json (MIT, github.com/Jakeschincariol/youtube-agent-skill)."""
    try:
        hs = json.load(open(os.path.join(HERE, "..", "ytskills", "hooks.json"), encoding="utf-8"))["hooks"]
        pick = ("the-statistic", "the-question", "the-impossible", "the-warning", "the-superlative")
        return ("Pick the best of these hook formulas:\n"
                + "\n".join(f"- {h['name']}: {h['shape']}" for h in hs if h["id"] in pick) + "\n")
    except Exception:  # noqa: BLE001
        return ""


def _ask(prompt):
    k = os.environ.get("GEMINI_KEY", "").strip()
    if k:
        for m in ("gemini-flash-latest", "gemini-flash-lite-latest"):
            try:
                req = urllib.request.Request(
                    f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent?key={k}",
                    data=json.dumps({"contents": [{"parts": [{"text": prompt}]}]}).encode(),
                    headers={"Content-Type": "application/json"})
                r = json.load(urllib.request.urlopen(req, timeout=60))
                return r["candidates"][0]["content"]["parts"][0]["text"]
            except Exception as e:
                print("hook gemini", m, e)
    g = os.environ.get("GROQ_KEY", "").strip()
    if g:
        for m in ("openai/gpt-oss-120b", "llama-3.3-70b-versatile"):
            try:
                req = urllib.request.Request("https://api.groq.com/openai/v1/chat/completions",
                    data=json.dumps({"model": m, "messages": [{"role": "user", "content": prompt}]}).encode(),
                    headers={"Content-Type": "application/json", "Authorization": "Bearer " + g, "User-Agent": "hook/1.0"})
                return json.load(urllib.request.urlopen(req, timeout=60))["choices"][0]["message"]["content"]
            except Exception as e:
                print("hook groq", m, e)
    return ""

def add_hook(title, script, kind):
    ex = "\n".join("- " + t for t in _examples(kind))
    religious = kind == "islami"
    prompt = (
        "You write the first spoken line of a viral YouTube Short in Urdu (Urdu script only).\n"
        "Goal: stop the scroll in the first 2 seconds. Use a curiosity gap, a surprising question or a bold teaser.\n"
        + _formulas() +
        "Learn the energy from these viral titles (do NOT copy them):\n" + ex + "\n\n"
        "Rules: 6 to 14 words. Only use what is in the script below, add NO new fact, name, number or claim. "
        + ("This is an Islamic story: be respectful, no exaggeration, no clickbait lies, never put words in the mouth of the Prophet or Allah. " if religious else "")
        + "Do not give away the ending. End with ? or !\n"
        "Reply with the line only.\n\nTitle: " + title + "\nScript: " + script)
    line = _ask(prompt).strip().strip('"').split("\n")[0].strip()
    if not line or len(line.split()) > 18 or re.search(r"[A-Za-z]{3,}", line):
        print("hook: kept original opening")
        return script
    if not line.endswith(("؟", "!", "?")):
        line += "؟"
    print("HOOK:", line)
    return line + " " + script
