"""Advice only: how European does every take sound? Three separate parts of each take."""
import base64, glob, os, re, subprocess, time
from voice import api, D
for f in sorted(glob.glob(D + "/voice/*.mp3")):
    for ss in (20, 90, 160):
        q = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(ss), "-t", "25", "-i", f, "-b:a", "96k", "-f", "mp3", "-"], capture_output=True).stdout
        for m in ("gemini-flash-latest", "gemini-flash-lite-latest"):
            try:
                a = api(m, {"contents": [{"parts": [{"inlineData": {"mimeType": "audio/mp3", "data": base64.b64encode(q).decode()}},
                    {"text": "Listen to this Portuguese narration. Which accent: European (Portugal), Brazilian, or foreign? One line: accent, score 0-10 for native European, and any mispronounced words."}]}]})
                print(os.path.basename(f), ss, m, re.sub(r"\s+", " ", a["candidates"][0]["content"]["parts"][0]["text"])[:260], flush=True); break
            except Exception as e:  # noqa: BLE001
                print(m, str(e)[:80]); time.sleep(3)
