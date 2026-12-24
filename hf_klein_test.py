"""Does the official Black Forest Labs Space (same FLUX.2 klein-4B, own daily limit, not Cloudflare's) work for Seerah's light beats?
The Hugging Face token goes only to black-forest-labs, as long/gen_pics.py already does. Pictures are only measured, not saved."""
import os, sys, time
sys.path.insert(0, "m/long")
from gradio_client import Client
from PIL import Image
import gen_pics as g

c = Client("black-forest-labs/FLUX.2-klein-4B", token=os.environ["HF_TOKEN"].strip(), verbose=False)
for k, v in c.view_api(return_format="dict", print_info=False)["named_endpoints"].items():
    print("API", k, [p["parameter_name"] for p in v["parameters"]], flush=True)
for b in [b for b in g.beats_of("17") if "white light" in b["scene"].lower()][:3]:
    t = time.time()
    try:
        o = c.predict(prompt=b["prompt"][:2000], input_images=[], mode_choice="Distilled (4 steps)", seed=7, randomize_seed=True, width=1024, height=576,
                      num_inference_steps=4, guidance_scale=1.0, prompt_upsampling=False, api_name=os.environ.get("API", "/infer"))
        p = o[0] if isinstance(o, (list, tuple)) else o
        p = p.get("path") if isinstance(p, dict) else p
        print("MADE", b["n"], f"{time.time() - t:.0f}s", Image.open(p).size, flush=True)
    except Exception as e:  # noqa: BLE001
        print("ERR", b["n"], f"{time.time() - t:.0f}s", str(e)[:300], flush=True)
