"""VoxCPM2, one quarter of the script in ONE take, always the same 15 s sample of our own designed narrator as the speaker.
voice4.py PS (part 0-3, take 0-9). Saves voice_parts/PS.wav and PS.json (what Whisper heard, with times)."""
import difflib, json, os, re, subprocess, sys, time
import numpy as np, soundfile as sf, torch
from voxcpm import VoxCPM
from faster_whisper import WhisperModel
P, T = int(sys.argv[1][0]), int(sys.argv[1][1])
D = os.path.dirname(os.path.abspath(__file__)); R = D; D += "/" + os.environ["STORY"]; V = D + "/voice_parts"; os.makedirs(V, exist_ok=True)
lines = [s["hi"] for s in json.load(open(D + "/story.json"))["shots"]][P * 6:P * 6 + 6]
subprocess.check_call(["ffmpeg", "-y", "-v", "error", "-i", R + "/voice_ref.mp3", "-ac", "1", "ref.wav"])
torch.manual_seed(11 + T); t0 = time.time()
m = VoxCPM.from_pretrained("openbmb/VoxCPM2", load_denoiser=False); sr = m.tts_model.sample_rate
a = np.asarray(m.generate(text=" ".join(lines), cfg_value=2.0, inference_timesteps=10, reference_wav_path="ref.wav"), np.float32)
f = f"{V}/{P}{T}.wav"; sf.write(f, a, sr)
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-f", "s16le", "-ac", "1", "-ar", "16000", "-"], capture_output=True, check=True).stdout
ws = [(x.word, x.start, x.end) for g in WhisperModel("medium", device="cpu", compute_type="int8").transcribe(np.frombuffer(raw, np.int16).astype(np.float32) / 32768, language="hi", word_timestamps=True)[0] for x in g.words]
norm = lambda t: re.sub(r"[^\u0904-\u0939\u0958-\u0961\u093e-\u094c]", "", t.replace("\u093c", ""))
r = difflib.SequenceMatcher(None, norm("".join(lines)), norm("".join(x[0] for x in ws)), autojunk=False).ratio()
json.dump({"match": r, "words": ws}, open(f"{V}/{P}{T}.json", "w"), ensure_ascii=False)
print("RESULT", P, T, f"{len(a) / sr:.1f}s match {r:.0%}", "".join(x[0] for x in ws), f"[{time.time() - t0:.0f}s]")
