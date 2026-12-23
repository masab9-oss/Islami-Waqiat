"""Does the voice say F (English 'fail') or the Hindi 'ph'? Gemini listens; run by itself to test files:
python kahani/f_check.py "word1,word2" file.mp3 [...]"""
import base64
import json
import os
import sys
import urllib.request


def f_sound(mp3, words, asks=1):
    """{word: "f" or "ph"} ("ph" wins if the answers differ), or None if Gemini gave no answer."""
    key = os.environ.get("GEMINI_KEY", "").strip()
    data = base64.b64encode(open(mp3, "rb").read()).decode()
    q = ("You are a phonetics expert. Listen to this Urdu recording. For each of these words: " + ", ".join(words) +
         ". In each one, is the letter ف spoken as the labiodental fricative [f] (as in English 'fail', teeth on lip, soft continuous air) "
         "or as the aspirated stop [ph] (as in Hindi फल, lips closed then a puff)? Judge only what you hear, not the spelling. "
         'Reply JSON only: {"answers": [{"word": "...", "sound": "f" or "ph"}]}')
    seen = {}
    got = 0
    for model in ("gemini-flash-latest",) * 3:      # flash-lite hears every ph as f (tested 23 Dec), so it is no use here
        body = {"contents": [{"parts": [{"text": q}, {"inline_data": {"mime_type": "audio/mp3", "data": data}}]}],
                "generationConfig": {"responseMimeType": "application/json", "temperature": 0}}
        try:
            req = urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={key}",
                                         data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
            out = json.loads(urllib.request.urlopen(req, timeout=120).read())
            txt = "".join(x.get("text", "") for x in out["candidates"][0]["content"]["parts"])
            ans = json.loads(txt[txt.index("{"): txt.rindex("}") + 1])["answers"]
            print("   f check", model, ans, flush=True)
            for a in ans:
                if seen.get(a["word"]) != "ph":
                    seen[a["word"]] = a["sound"]
            got += 1
            if got == asks:
                break
        except Exception as e:  # noqa: BLE001
            print("   f check", model, "failed:", str(e)[:120], flush=True)
    return seen if got else None


if __name__ == "__main__":
    for f in sys.argv[2:]:
        print(f, f_sound(f, sys.argv[1].split(",")))
