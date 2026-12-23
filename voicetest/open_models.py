"""Free open voice models on the runner's CPU: the same three story lines. open_models.py MODEL OUT.wav"""
import os, sys, time
import numpy as np, soundfile as sf
M, OUT = sys.argv[1:3]
UR = ["سر، آپ میری امی کو فیل کر دیں گے؟", "اس نے جیب سے دو ٹافیاں نکالیں، اور میری میز پر رکھ دیں۔", "سر، ابو کا آخری خط، چودہ مہینے پہلے آیا تھا۔ اس کے بعد والے سارے خط، میں خود بناتا ہوں۔"]
HI = ["सर, आप मेरी अम्मी को फ़ेल कर देंगे?", "उस ने जेब से दो टॉफ़ियाँ निकालीं, और मेरी मेज़ पर रख दीं।", "सर, अब्बू का आख़िरी ख़त, चौदह महीने पहले आया था। उस के बाद वाले सारे ख़त, मैं ख़ुद बनाता हूँ।"]
t0 = time.time()
if M == "kokoro":
    from kokoro import KPipeline
    p = KPipeline(lang_code="h", repo_id="hexgrad/Kokoro-82M"); sr = 24000
    say = lambda i: np.concatenate([np.asarray(a) for _, _, a in p(HI[i], voice="hm_omega", speed=0.95)])
elif M == "chatterbox":
    import torch
    from chatterbox.mtl_tts import ChatterboxMultilingualTTS
    m = ChatterboxMultilingualTTS.from_pretrained(device="cpu"); sr = m.sr
    say = lambda i: m.generate(HI[i], language_id="hi").squeeze().cpu().numpy()
elif M == "voxcpm":
    from voxcpm import VoxCPM
    m = VoxCPM.from_pretrained("openbmb/VoxCPM2", load_denoiser=False); sr = m.tts_model.sample_rate
    D = "(A warm middle-aged South Asian man, deep gentle storyteller voice, slow and emotional)"
    ref = {}
    def say(i):
        a = m.generate(text=(D if not ref else "") + HI[i], cfg_value=2.0, inference_timesteps=10, **ref)
        if not ref:      # keep one speaker: later lines follow the first line's (designed) voice
            sf.write("ref.wav", a, sr); ref["reference_wav_path"] = "ref.wav"
        return a
elif M == "kani":
    from kani_tts import KaniTTS
    m = KaniTTS("mahwizzzz/kani-tts-400m-ur"); sr = getattr(m, "sample_rate", 22050)
    say = lambda i: np.asarray(m(UR[i])[0]).squeeze()
elif M == "parler":
    import torch
    from parler_tts import ParlerTTSForConditionalGeneration
    from transformers import AutoTokenizer
    N = "ai4bharat/indic-parler-tts"; T = os.environ.get("HF_TOKEN")
    m = ParlerTTSForConditionalGeneration.from_pretrained(N, token=T); sr = m.config.sampling_rate
    tk = AutoTokenizer.from_pretrained(N, token=T); dt = AutoTokenizer.from_pretrained(m.config.text_encoder._name_or_path)
    d = dt("A mature male storyteller with a deep, warm voice speaks slowly and emotionally in a very close, clean recording.", return_tensors="pt")
    def say(i):
        torch.manual_seed(7); q = tk(UR[i], return_tensors="pt")
        return m.generate(input_ids=d.input_ids, attention_mask=d.attention_mask, prompt_input_ids=q.input_ids, prompt_attention_mask=q.attention_mask).cpu().numpy().squeeze()
print("RESULT", M, f"loaded in {time.time() - t0:.0f}s", flush=True)
t0, parts = time.time(), []
for i in range(3):
    parts += [np.asarray(say(i), np.float32), np.zeros(int(sr * 0.5), np.float32)]
v = np.concatenate(parts); took = time.time() - t0
sf.write(OUT, v, sr)
open("open.txt", "w", encoding="utf-8").write(" ".join(UR))
print("RESULT", M, f"{len(v) / sr:.1f}s of voice in {took:.0f}s of computer time", flush=True)
