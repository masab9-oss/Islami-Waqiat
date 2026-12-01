import os, shutil, sys
from gradio_client import Client
S=("Epic cinematic digital painting in the style of a high-end animated Islamic history documentary, semi-realistic graphic-novel art, "
   "dramatic volumetric light, rich warm desert colours, highly detailed, 6th century Arabia, no text, no watermark. ")
P=[("kaaba", S+"The ancient Kaaba in Makkah: a plain black cloth-covered cube with a flat top, no windows or domes, standing alone in a dry rocky valley ringed by bare brown mountains, a few low mud-brick houses, golden hour, wide establishing shot."),
   ("army", S+"A huge ancient Yemeni army marching across the desert led by a giant armoured war elephant, soldiers in bronze helmets and chainmail seen from behind and far away, faces not visible, dust clouds, banners, dramatic sunset."),
   ("birds", S+"A dark sky filled with thousands of small birds, each carrying tiny burning stones, swooping down over a desert valley where an ancient army with war elephants scatters in panic, seen from far away, no faces visible, dramatic stormy light.")]
tok=os.environ.get("HF_TOKEN","").strip() or None
os.makedirs("samples",exist_ok=True)
for space in ["black-forest-labs/FLUX.1-dev","black-forest-labs/FLUX.1-schnell"]:
    try:
        c=Client(space, token=tok)
    except Exception as e:
        print("no",space,e); continue
    for n,p in P:
        if os.path.exists(f"samples/{n}.webp"): continue
        try:
            kw=dict(prompt=p, seed=7, randomize_seed=False, width=1344, height=768, num_inference_steps=(28 if "dev" in space else 4), api_name="/infer")
            if "dev" in space: kw["guidance_scale"]=3.5
            out=c.predict(**kw)
            f=out[0] if isinstance(out,(list,tuple)) else out
            shutil.copy(f, f"samples/{n}.webp"); print("ok",space,n)
        except Exception as e:
            print("fail",space,n,str(e)[:200])
