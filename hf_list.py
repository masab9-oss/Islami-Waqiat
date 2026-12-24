"""List official Hugging Face Spaces that are running on the free shared GPU, with GPU seconds asked and API names. No token, nothing generated."""
import re, urllib.request
from concurrent.futures import ThreadPoolExecutor
from huggingface_hub import HfApi
api = HfApi(token=False)
ORGS = ("black-forest-labs Tongyi-MAI Qwen Wan-AI Lightricks tencent zai-org HiDream-ai stabilityai ByteDance ByteDance-Seed baidu briaai "
        "meituan-longcat nvidia ResembleAI stepfun-ai multimodalart Kwai-Kolors FunAudioLLM openbmb hexgrad ACE-Step facebook microsoft google "
        "Alpha-VLLM NewBie-AI ideogram-ai krea lodestones Skywork THUDM fishaudio IndexTeam k2-fsa coqui bosonai Supertone").split()


def look(s):
    try:
        i = api.space_info(s.id)
        rt = i.runtime
        hw = str(getattr(rt, "hardware", "")); st = str(getattr(rt, "stage", ""))
        if "RUNNING" not in st or "zero" not in hw:
            return None
        c = i.card_data or {}
        src = urllib.request.urlopen(f"https://huggingface.co/spaces/{s.id}/raw/main/{c.get('app_file') or 'app.py'}", timeout=20).read().decode(errors="replace")
        dur = re.findall(r"spaces\.GPU\(([^)]*)\)", src)[:3]
        return f"{s.id} | likes {i.likes} | upd {str(i.last_modified)[:10]} | {c.get('license')} | GPU {dur} | {' '.join((i.models or [])[:3])} | {c.get('short_description') or c.get('title')}"
    except Exception as e:  # noqa: BLE001
        return f"{s.id} | ERR {str(e)[:80]}"


sp = []
for o in ORGS:
    try:
        sp += list(api.list_spaces(author=o, sort="likes", limit=25))
    except Exception as e:  # noqa: BLE001
        print("ORG", o, str(e)[:80])
print("spaces", len(sp))
with ThreadPoolExecutor(6) as ex:
    for r in ex.map(look, sp):
        if r:
            print("SPACE", r, flush=True)
