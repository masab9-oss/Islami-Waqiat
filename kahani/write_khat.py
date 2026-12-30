"""Abu ka aakhri khat (Masab's own script, 30 Dec 2026). Writes khat0.json (portraits) and khat1.json (episode 1)."""
import json
look = ("modern hand-drawn anime film still, clean dark ink outlines, cel shading, detailed painterly background, warm golden lamplight, strong rim light, "
        "soft shadows, rich colours, expressive faces, vertical composition, no text, no letters, no watermark")
cast = {
 "hamid": "a gentle 68-year-old Pakistani father with neat short white hair, a short white beard, thin round glasses, a cream shalwar kameez and a brown knitted sleeveless vest",
 "ali": "a 36-year-old Pakistani man with short neat black hair, a short trimmed black beard, a light blue office shirt with rolled-up sleeves and dark grey trousers"}
D = "; the expression, pose and background must be completely different from the reference image"
R = "in the dining room of a modest Pakistani family home, wooden dining table, turquoise wall, framed pattern tiles, hanging brass lamp"
B = "in his small old bedroom at night, one warm table lamp, dark wooden wardrobe, turquoise wall, moonlight through a lattice window"
V = ("Read this Urdu family story like a gifted Pakistani drama narrator: intimate, slow, soft and emotional, natural pace, never theatrical. "
     "The father's lines are gentle and tired, the son's line is quick and distracted. Hushed when the diary falls, quiet suspense in the last two lines. Short natural pauses.")
def s(t, *p, sfx=(), f=()):
    p = [x + D if "{" in x else x for x in p]
    d = {"text": t, "sfx": [list(x) for x in sfx]}
    if f: d["f_words"] = list(f)
    d.update({"prompts": p} if len(p) > 1 else {"prompt": p[0]})
    return d
def w(n, title, shots, refs):
    o = {"title": title, "voice_style": V, "look": look, "max_seconds": 88, "quiet": True, "cast": cast, "ambient": [], "shots": shots}
    if refs: o["refs"] = {k: f"khat0/p{i:02d}" for i, k in enumerate(cast)}
    json.dump(o, open(f"kahani/{n}.json", "w"), ensure_ascii=False, indent=1)
    print(n, sum(len(x["text"]) for x in shots), len(shots))
w("khat0", "cards", [{"text": "-", "sfx": [], "prompt": "character portrait, waist up, neutral calm face, closed mouth, looking at the viewer, plain light beige empty background, soft even light: {%s}, only one person" % k} for k in cast], False)
w("khat1", "Abu ka aakhri khat (Qist 1)", [
 s("ایک باپ نے اپنے بیٹے سے، صرف دس منٹ مانگے تھے۔ مگر بیٹے کے پاس، وہ دس منٹ بھی نہیں تھے!",
   "wide shot: {hamid} sitting all alone at a dining table laid with food for two, looking sadly at the empty wooden chair opposite him, " + R + ", night",
   "close-up of {ali} walking away through a dark hallway, his face lit blue by the mobile phone in his hand, not looking up; far behind him through an open doorway {hamid} sits alone at a dining table under a warm hanging lamp", sfx=[("boom", .3, .2)], f=["صرف"]),
 s("حامد صاحب کھانے کی میز پر بیٹھے تھے۔ بولے، علی بیٹا، آج میرے ساتھ کھانا کھا لو۔ بہت دن ہو گئے، تمہارے ساتھ بیٹھے ہوئے۔",
   "{hamid} sitting at a dining table with plates of roti and curry, looking up with a hopeful warm smile, one hand inviting someone to the empty chair beside him, " + R,
   "close-up of {hamid} speaking softly with hopeful wet eyes, " + R),
 s("علی موبائل دیکھتے ہوئے بولا، ابو! پلیز، ابھی بہت کام ہے۔ کل بیٹھتے ہیں۔",
   "{ali} standing beside the dining table with a laptop bag on his shoulder, staring down at the mobile phone in one hand, impatient, other hand raised to say not now, " + R),
 s("حامد صاحب مسکرائے۔ کوئی بات نہیں بیٹا، کل سہی۔",
   "tight close-up of the face of {hamid}, seated at the dining table, a gentle forgiving smile with raised cheeks but wet sad eyes looking down, " + R,
   "still life, no people: one empty wooden chair at a dining table, an untouched plate of food and a full glass of water in front of it, warm hanging lamp above, dark room, turquoise wall, lonely mood"),
 s("رات کو انہوں نے اپنی پرانی الماری کھولی۔ وہاں ایک ڈائری تھی، کچھ تصویریں، اور ایک بند لفافہ۔",
   "seen from the side: {hamid} opening the doors of an old dark wooden wardrobe, " + B,
   "still life, no people: on a shelf inside an old wooden wardrobe lie a worn brown leather diary, a few old faded photographs face down and one sealed cream paper envelope with blank front, warm lamp light", f=["لفافہ"]),
 s("ایک تصویر میں، ننھا علی، ان کے کندھوں پر بیٹھا تھا۔",
   "close-up of an old man's wrinkled hands holding one old faded photograph with white border; in the photograph a young black-haired bearded Pakistani father laughs with his happy little 4-year-old son sitting on his shoulders, warm lamp light"),
 s("وہ آہستہ سے بولے، وقت بھی کتنا بدل جاتا ہے۔ کبھی یہ بچہ میرے بغیر نہیں سوتا تھا۔ اور آج میرے لیے، اس کے پاس وقت نہیں۔",
   "{hamid} sitting on the edge of his bed looking down at a small old photograph in his hands, tears in his eyes, " + B,
   "a warm memory scene: a young black-haired bearded Pakistani father in a cream shalwar kameez sitting on a bed, his little 4-year-old son in blue pyjamas sleeping peacefully against his arm, soft golden light, old bedroom"),
 s("پھر ڈائری کھول کر لکھا، آج سے میں اپنے بچوں کے لیے، کچھ چھوڑ کر جاؤں گا۔ مگر دولت نہیں۔",
   "{hamid} sitting at a small wooden desk writing with a fountain pen in an open brown leather diary, thoughtful determined face, the pages are blurred and unreadable, " + B),
 s("اچانک، ان کی طبیعت خراب ہوئی، اور ڈائری ہاتھ سے گر گئی۔",
   "{hamid} leaning on a small wooden desk with one hand pressed on his chest, eyes tightly closed in discomfort, dramatic side light, " + B,
   "still life, no people: an open brown leather diary falling onto a dark wooden floor beside a fountain pen, loose pages in the air, motion, one beam of lamp light, dramatic low angle", sfx=[("boom", .35, .6)]),
 s("آخری ورق پر لکھا تھا۔ جب میں نہیں رہوں گا، تب انہیں میری بات سمجھ آئے گی۔",
   "extreme close-up, no people: the last page of an open old diary lying on a dark wooden floor, faint soft blurred unreadable ink lines, round glasses lying beside it, one narrow beam of warm light, deep shadows"),
 s("لیکن حامد صاحب نے اپنی ڈائری میں، ایسا کیا لکھا تھا، جس نے پورے خاندان کی زندگی بدل دینی تھی؟",
   "seen from behind: {ali} standing in a dark hallway in front of a half-open wooden bedroom door, warm light coming out through the gap, he hesitates, suspense",
   "still life, no people: one sealed cream paper envelope with blank front standing on a wooden desk beside a closed brown leather diary, moonlight, deep shadows, mysterious"),
 s("کہانی ابھی ختم نہیں ہوئی۔ اگلی قسط میں، ایک نیا راز کھلے گا!",
   "still life, no people: one empty wooden chair at the end of a wooden dining table in a dark room, cool blue moonlight from a window falls on the chair, no lamp anywhere, turquoise wall, deep shadows, mysterious lonely mood", sfx=[("boom", .3, .3)]),
], True)
