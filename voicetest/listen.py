"""Whisper hears a take and compares it with the script. listen.py AUDIO SCRIPT.txt"""
import difflib, re, subprocess, sys
import numpy as np
from faster_whisper import WhisperModel
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", sys.argv[1], "-f", "s16le", "-ac", "1", "-ar", "16000", "-"], capture_output=True, check=True).stdout
a = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
script = open(sys.argv[2], encoding="utf-8").read()
seg = list(WhisperModel("medium", device="cpu", compute_type="int8").transcribe(a, language="ur")[0])
norm = lambda t: re.sub(r"[^\w]", "", t.replace("ي", "ی").replace("ك", "ک"))
print("RESULT", sys.argv[1], f"{len(a) / 16000:.1f}s heard:", " | ".join(f"{x.start:.1f} {x.text.strip()}" for x in seg))
print("RESULT", sys.argv[1], "letters matching script: %.0f%%" % (100 * difflib.SequenceMatcher(None, norm(script), norm(" ".join(x.text for x in seg)), autojunk=False).ratio()))
