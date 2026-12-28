"""More takes of the key lines, same voice as say.py cb"""
import os, numpy as np, soundfile as sf, torch
from chatterbox.tts import ChatterboxTTS
os.makedirs("out", exist_ok=True)
m = ChatterboxTTS.from_pretrained(device="cpu")
L = {"c": ["That's the vet!", "Dude. That's the vet.", "No, no, no. That's the vet!"], "a": ["Dude! He said we're going to the park!"],
     "e": ["He packed my blanket!"], "j": ["Okay. Fine. We're going in."], "l": ["Tell my ball, I love him."], "b": ["Wait, wait, wait... what?"]}
for k, v in L.items():
    for i, t in enumerate(v):
        for n in range(4):
            torch.manual_seed(500 + 10 * i + n)
            a = m.generate(t, exaggeration=.7 if n % 2 else .6, cfg_weight=.35, temperature=.8).squeeze().cpu().numpy()
            sf.write(f"out/cx{i}_{k}{n}.flac", a, m.sr); print(k, i, n, round(len(a) / m.sr, 2), flush=True)
