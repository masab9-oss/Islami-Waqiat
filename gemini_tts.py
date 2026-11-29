"""Human-like, emotional Urdu narration with Google Gemini TTS (free tier, uses the GEMINI_KEY secret).
Used when GEMINI_VOICE is set; otherwise the old Microsoft voice is used."""
import base64
import json
import os
import subprocess
import time
import urllib.request

MODELS = ["gemini-3.1-flash-tts-preview", "gemini-2.5-flash-preview-tts"]
STYLE = ("Read this Urdu script like a warm, natural human storyteller with real emotion: "
         "soft and calm at the start, sad or tense in hard moments, hopeful and joyful at good moments, "
         "clear natural pauses between sentences, Pakistani Urdu accent. Read the closing 'subscribe' line "
         "warmly and clearly.\n\n")


def speak(text, path, voice=None, style=STYLE):
    key = os.environ.get("GEMINI_KEY", "").strip()
    voice = voice or os.environ.get("GEMINI_VOICE", "").strip()
    if not key or not voice:
        return False
    for attempt in range(3):
        for model in MODELS:
            body = {"contents": [{"parts": [{"text": style + text}]}],
                    "generationConfig": {"responseModalities": ["AUDIO"],
                                         "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voice}}}}}
            req = urllib.request.Request(
                f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={key}",
                data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
            try:
                r = json.loads(urllib.request.urlopen(req, timeout=180).read())
                pcm = base64.b64decode(r["candidates"][0]["content"]["parts"][0]["inlineData"]["data"])
            except Exception as e:  # noqa: BLE001
                print("gemini voice", voice, model, "failed:", str(e)[:150])
                continue
            if len(pcm) < 48000:
                continue
            open(path + ".pcm", "wb").write(pcm)
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "s16le", "-ar", "24000", "-ac", "1",
                            "-i", path + ".pcm", "-b:a", "128k", path], check=True)
            os.remove(path + ".pcm")
            print("voice: Gemini", voice, model)
            return True
        time.sleep(40 * (attempt + 1))
    return False
