"""Acted English lines for the funny dog reel, on open voice models (runner CPU, no keys). say.py JOB (vox1 vox2 cb turbo)"""
import sys, os, time, re
import numpy as np, soundfile as sf, torch
J = sys.argv[1]; os.makedirs("out", exist_ok=True)
# id, plain words, turbo text, acting direction
L = [("a", "Dude! He said we're going to the park!", "Dude! He said we're going to the park!", "super excited, happy, fast, almost laughing"),
     ("b", "Wait... what?", "Wait... what?", "confused, suspicious, quiet"),
     ("c", "That's... that's the vet.", "[sigh] That's... that's the vet.", "shocked, betrayed, voice dropping"),
     ("d", "Oh, I knew it.", "Oh, I knew it.", "annoyed, muttering to himself"),
     ("e", "He packed my blanket!", "He packed my blanket!", "outraged, whisper-shouting"),
     ("f", "Who brings a blanket to the park?", "Who brings a blanket to the park?", "outraged, incredulous, voice going up"),
     ("g", "Okay, okay, okay.", "Okay, okay, okay.", "nervous, thinking fast, hushed"),
     ("h", "If I don't move, he can't see me.", "If I don't move, he can't see me.", "whispering, sneaky, tense"),
     ("i", "Yeah... he can see me.", "[sigh] Yeah... he can see me.", "defeated, flat, tired"),
     ("j", "Ugh. Fine. We're going in.", "[sigh] Fine. We're going in.", "resigned, big sigh, brave"),
     ("k", "And if I don't come back...", "And if I don't come back...", "dramatic, trembling, emotional"),
     ("l", "tell my ball... I love him.", "Tell my ball... I love him.", "about to cry, voice breaking, tender")]
V = {"vox1": "A goofy American guy in his early thirties, casual and natural, slightly raspy voice, talking to a friend on a phone video call",
     "vox2": "A deep, gravelly middle-aged American man, dry deadpan comedian, relaxed and natural, chatting to his phone camera"}
t0 = time.time()
if J.startswith("vox"):
    from voxcpm import VoxCPM
    m = VoxCPM.from_pretrained("openbmb/VoxCPM2", load_denoiser=False); sr = m.tts_model.sample_rate
    torch.manual_seed(11)
    r = m.generate(text=f"({V[J]})So, uh, hey guys. It's me again. You're not gonna believe what happened today, man.", cfg_value=2.0, inference_timesteps=10)
    sf.write("ref.wav", r, sr); sf.write(f"out/{J}_ref.flac", r, sr)
    say = lambda x, n: m.generate(text=f"({x[3]}, casual natural speech)" + x[1], reference_wav_path="ref.wav", cfg_value=2.0, inference_timesteps=10)
elif J == "cb":
    from chatterbox.tts import ChatterboxTTS
    m = ChatterboxTTS.from_pretrained(device="cpu"); sr = m.sr
    say = lambda x, n: m.generate(x[1], exaggeration=[.7, 1.0][n], cfg_weight=.3, temperature=.85).squeeze().cpu().numpy()
else:
    from chatterbox.tts_turbo import ChatterboxTurboTTS
    m = ChatterboxTurboTTS.from_pretrained(device="cpu"); sr = m.sr
    say = lambda x, n: m.generate(x[2]).squeeze().cpu().numpy()
print("loaded", round(time.time() - t0), flush=True)
for n in range(2):
    for x in L:
        torch.manual_seed(100 * n + ord(x[0]))
        try: a = np.asarray(say(x, n), np.float32)
        except Exception as e: print("FAIL", J, x[0], repr(e)[:300], flush=True); continue
        sf.write(f"out/{J}_{x[0]}{n}.flac", a, sr); print(J, x[0], n, round(len(a) / sr, 2), round(time.time() - t0), flush=True)
