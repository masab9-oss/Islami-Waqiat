import json, sys

STYLE = ("Hand-drawn graphic novel illustration, fine ink line art with dense cross-hatching, "
         "muted palette of sand, warm brown and faded teal, matte textured paper grain, "
         "shallow depth of field, soft cinematic light, 6th-century Arabia, historically accurate, "
         "no text, no letters, no watermark.")
FACE = ("Every person's face is fully wrapped in cloth, only a thin glowing white line where the eyes are, "
        "no facial features visible.")
LIGHT = "The white light has no shape, no figure, no child, no person inside it."
KAABA = ("the Kaaba as it was in the 6th century: a plain solid cube with a completely flat top and four flat walls, "
         "fully draped in plain black cloth, one small plain wooden door set high in one wall, no arches, no domes, "
         "no minarets, no modern mosque")

# kinds: a = scene only, p = people (face line), l = holy light (light line), pl = people + light,
#        map = map beat (places, route), card = Quran card
S = []

def scene(chapter=None, quran=None):
    s = {"beats": []}
    if chapter: s["chapter"] = chapter
    if quran: s["quran"] = quran
    S.append(s)

def b(text, kind, desc, need="", **extra):
    S[-1]["beats"].append(dict(text=text, kind=kind, desc=desc, need=need, **extra))



# 1 HOOK
scene()
b("ایک ہی سال میں دو سہارے چلے گئے: باہر کا محافظ، اور گھر کی ساتھی۔", "a",
  "Night: two oil lamps on a low wooden shelf in a bare room of an old Arabian house, one lamp just gone out with a thin line of smoke, the other still glowing, no people.",
  "two lamps, one just gone out")
b("پھر آپ صلی اللہ علیہ وسلم ایک نئے شہر میں امید لے کر گئے، مگر وہاں سے پتھر ملے۔", "a",
  "Close-up: small sharp stones scattered on a dusty mountain path beside a worn leather sandal, harsh afternoon light, no people, no blood.",
  "stones on a path beside a sandal")
b("یہ کہانی ہے غم کے سال کی، اور طائف کی، جہاں رحمت نے بدلہ لینے سے انکار کر دیا۔", "a",
  "A green walled mountain town with gardens and vineyards on high hills at dusk, seen from far away, a lonely mood, no people.",
  "a walled mountain town at dusk")

# 2 INTRO
scene(chapter="سیرت النبی ﷺ  ·  قسط 13")
b("پچھلی قسط میں ہم نے دیکھا کہ تین سال بعد شعبِ ابی طالب کا بائیکاٹ ختم ہوا، اور بنو ہاشم گھاٹی سے باہر آئے۔", "p",
  "A long line of thin tired men, women and children walking out of a narrow rocky valley into bright morning light, seen from behind.",
  "people walking out of a valley into light")
b("مگر بھوک اور تکلیف کے ان برسوں نے بوڑھے ابو طالب کو بہت کمزور کر دیا تھا۔", "p",
  "An elderly man in a cloak sitting tired on cushions in a dim room, leaning on a wooden staff, seen from behind, a lamp low beside him.",
  "a tired old man leaning on a staff")

# 3 ABU TALIB
scene(chapter="ابو طالب")
b("نبوت کے دسویں سال ابو طالب بیمار پڑے۔ آپ صلی اللہ علیہ وسلم ان کے پاس تشریف لائے۔", "pl",
  "A lamp-lit room: an elderly man lying on a simple bed under a blanket, seen from the side with his face turned away, a soft pure white light beside the bed.",
  "an old man in bed and a white light beside him")
b("صحیح بخاری میں ہے کہ وہاں ابو جہل اور عبداللہ بن ابی امیہ بھی بیٹھے تھے۔", "p",
  "Two men in rich cloaks and turbans sitting at the other side of the sickroom, seen from behind, watching, dark shadows.",
  "two men in rich cloaks watching in a sickroom")
b("آپ نے فرمایا: چچا جان! ایک بار لا الہ الا اللہ کہہ دیجیے، میں اللہ کے ہاں آپ کے لیے گواہی دوں گا۔", "pl",
  "Close-up: a soft pure white light leaning close over an old hand resting on a blanket, warm lamp light, tenderness.",
  "a white light close over an old hand")
b("مگر ابو جہل بار بار کہتا: کیا عبدالمطلب کا دین چھوڑ دو گے؟ اور ابو طالب کی آخری بات یہی رہی کہ وہ عبدالمطلب کے دین پر ہیں۔", "p",
  "A man in a rich cloak leaning toward the bed and speaking, seen from behind, the old man's hand slipping from the blanket, the lamp flickering.",
  "a man leaning over the bed, a lamp flickering")
b("آپ کو بہت دکھ ہوا۔ تب اللہ تعالیٰ نے یہ آیت اتاری۔", "l",
  "A soft pure white light alone in a dark quiet room beside an empty bed, the lamp almost out, deep sorrow, no people.",
  "a white light beside an empty bed")

# 4 QURAN
scene(chapter="سورۃ القصص", quran="إِنَّكَ لَا تَهْدِي مَنْ أَحْبَبْتَ وَلَٰكِنَّ اللَّهَ يَهْدِي مَن يَشَاءُ")
b("بےشک آپ جسے چاہیں ہدایت نہیں دے سکتے، بلکہ اللہ جسے چاہتا ہے ہدایت دیتا ہے۔", "card",
  "A dark night sky with a faint glow on the horizon over the mountains of Mecca, gentle haze, lots of empty space in the centre for text, no people.")
b("ابو طالب نے چالیس سال سے زیادہ آپ کی حفاظت کی تھی۔ ان کے جانے سے قریش کو کھل کر ستانے کا موقع مل گیا۔", "a",
  "An old wooden staff leaning against a bare wall in an empty room, a folded cloak on the floor, dim morning light, no people.",
  "an old staff and a folded cloak")

# 5 KHADIJAH
scene(chapter="حضرت خدیجہ")
b("کچھ ہی عرصے بعد حضرت خدیجہ رضی اللہ عنہا بھی دنیا سے رخصت ہو گئیں۔", "a",
  "A quiet room of an old Arabian house at dawn, an empty cushion, a folded fine embroidered shawl and an unlit lamp, deep sorrow, no people.",
  "an empty cushion and a folded shawl")
b("وہ پہلی تھیں جو ایمان لائیں۔ آپ فرمایا کرتے: جب لوگوں نے انکار کیا، وہ ایمان لائیں؛ جب لوگوں نے جھٹلایا، انہوں نے سچا مانا، اور اپنے مال سے میرا ساتھ دیا۔", "l",
  "A soft pure white light sitting quietly in a lamp-lit room beside an empty cushion, remembering, gentle warm glow.",
  "a white light beside an empty cushion")
b("صحیح بخاری میں ہے کہ جبرائیل نے انہیں جنت میں موتیوں کے ایک گھر کی خوشخبری دی تھی، جہاں نہ شور ہوگا نہ تھکن۔", "a",
  "A beautiful calm palace of shining pearl-white stone among green gardens and flowing water under a soft golden sky, peaceful, no people.",
  "a pearl palace in green gardens")
b("اسی لیے اس سال کو غم کا سال کہا جاتا ہے۔", "a",
  "Grey clouds over the bare brown mountains of Mecca, a gentle rain beginning, a sad quiet mood, no people.",
  "grey clouds over Mecca's mountains")

# 6 TAIF
scene(chapter="طائف کا سفر")
b("مکہ میں تکلیفیں بڑھ گئیں۔ آپ نے سوچا کہ شاید طائف کے لوگ بات سن لیں۔ آپ حضرت زید بن حارثہ کے ساتھ پیدل طائف گئے۔", "pl",
  "A soft pure white light and a young man in a simple cloak walking side by side on a long rocky mountain path, seen from behind, the green hills of Taif far ahead.",
  "a white light and a young man walking a mountain path")
b("وہاں قبیلہ ثقیف کے تین سردار بھائیوں سے ملے: عبدیالیل، مسعود اور حبیب۔", "p",
  "Three proud men in rich cloaks seated on cushions in a stone house with a garden view, seen from behind, a soft pure white light standing before them.",
  "three proud chiefs seated before a white light")
b("انہوں نے بہت سختی سے انکار کیا، اور مذاق اڑایا۔", "p",
  "The three men in rich cloaks laughing and waving their hands dismissively, seen from the side with faces turned away, cold mood.",
  "chiefs laughing and waving away")
b("پھر انہوں نے شہر کے لڑکوں اور غلاموں کو پیچھے لگا دیا، جو پتھر مارتے اور شور مچاتے۔", "p",
  "A narrow lane of a walled mountain town: a crowd of boys and men in rough clothes shouting and throwing small stones, seen from far behind, two figures far ahead walking away, no injuries shown.",
  "a crowd throwing stones in a lane")
b("آپ کے پاؤں مبارک زخمی ہو گئے، اور حضرت زید آپ کو بچاتے ہوئے خود بھی زخمی ہوئے۔", "p",
  "A young man in a simple cloak spreading his arms to shield a soft pure white light from flying small stones on a path, seen from behind, dust in the air, no blood.",
  "a young man shielding a white light from stones")

# 7 THE GARDEN
scene(chapter="باغ میں")
b("آپ ایک باغ کی دیوار کے سائے میں بیٹھ گئے۔ سیرت ابنِ اسحاق میں آتا ہے کہ آپ نے دعا کی:", "l",
  "In the shade of a stone garden wall with grapevines: a soft pure white light resting quietly on the ground, afternoon light, calm and sad.",
  "a white light resting in a garden's shade")
b("اے اللہ! میں تجھ ہی سے اپنی کمزوری اور بےبسی کی شکایت کرتا ہوں۔ اگر تو مجھ سے ناراض نہیں، تو مجھے کسی کی پروا نہیں۔", "l",
  "A soft pure white light glowing upward toward a clear evening sky over a quiet vineyard, a single bird flying, deep peace, no people.",
  "a white light glowing toward the evening sky")
b("باغ کے مالکوں نے اپنے غلام عداس کے ہاتھ انگوروں کا ایک خوشہ بھیجا۔ آپ نے بسم اللہ کہہ کر کھانا شروع کیا۔", "p",
  "Close-up: a man's hands in plain sleeves offering a plate with a bunch of grapes toward a soft pure white light in a garden, no face.",
  "hands offering grapes to a white light")
b("عداس حیران ہوا، اور جب پتہ چلا کہ آپ اللہ کے نبی ہیں، جیسے نینوا کے یونس تھے، تو وہ آپ کے ہاتھ پاؤں چومنے لگا۔", "p",
  "A man in plain clothes kneeling in respect before a soft pure white light under the grapevines, seen from behind, warm evening light.",
  "a man kneeling before a white light in a garden")

# 8 MERCY
scene(chapter="رحمت")
b("صحیح بخاری میں ہے کہ واپسی پر ایک بادل نے آپ پر سایہ کیا، اور اس میں جبرائیل تھے۔ ان کے ساتھ پہاڑوں کا فرشتہ تھا۔", "a",
  "A great white cloud glowing with a brilliant white-gold light over two huge dark mountains, rays of light, no wings, no face, no figure, no people.",
  "a glowing cloud over two mountains")
b("فرشتے نے کہا: آپ حکم دیں تو میں ان دونوں پہاڑوں کو ملا کر انہیں پیس دوں۔", "a",
  "Two massive dark mountains on either side of a valley with a small town far below, dramatic storm light, no people.",
  "two massive mountains around a valley")
b("آپ نے فرمایا: نہیں، مجھے امید ہے کہ اللہ ان کی نسل سے ایسے لوگ پیدا کرے گا جو صرف ایک اللہ کی عبادت کریں گے۔", "l",
  "A soft pure white light standing calm on a mountain pass, the storm clearing and golden sunlight falling over the green valley and town below.",
  "a white light as the storm clears over a valley")
b("پھر آپ مطعم بن عدی کی پناہ میں مکہ واپس آئے۔", "p",
  "Evening: a man in a cloak on horseback waiting at the edge of Mecca, his sons with him holding spears upright, seen from behind, a soft pure white light approaching on the path.",
  "a rider and his sons waiting at Mecca's edge")

# 9 LESSON
scene(chapter="ہمارے لیے سبق")
b("سب سے مشکل دن میں بھی آپ نے بدلہ نہیں مانگا، دعا مانگی۔ اور وہی طائف بعد میں مسلمان ہوا۔", "a",
  "A green valley with vineyards and a walled town under a bright clear sky, peaceful and blooming, no people.",
  "a blooming green valley and town")
b("غم آئیں تو شکایت صرف اللہ سے کریں، کیونکہ وہی سب سے بڑا سہارا ہے۔", "a",
  "Dawn breaking over the mountains, the first rays of sun piercing through the darkness, hopeful, no people.",
  "dawn breaking over mountains")

# 10 OUTRO
scene()
b("اگلی قسط میں: اس غم کے بعد اللہ نے اپنے نبی کو ایک عظیم سفر پر بلایا: اسرا اور معراج۔", "a",
  "A deep starry night sky over the desert, a brilliant path of white light rising up into the stars, no figure, no people.",
  "a path of light rising into the stars")
b("اگر یہ ویڈیو آپ کو اچھی لگی تو لائک اور شیئر کریں، اور سیرت النبی کی اگلی قسط کے لیے Islami Waqiat کو Subscribe کریں۔", "a",
  f"At sunset, warm golden light: {KAABA}, low mud-brick houses around, bare brown mountains.",
  "the Kaaba at sunset")

TITLE = "غم کا سال اور طائف کا سفر | سیرت النبی ﷺ قسط 13 | Islami Waqiat"
DESC = "سیرت النبی ﷺ سیریز کی تیرہویں قسط: ابو طالب کی وفات، حضرت خدیجہ کی وفات اور غم کا سال، طائف کا سفر، ثقیف کا انکار اور پتھر، عداس کا ایمان، اور پہاڑوں کے فرشتے کے سامنے آپ ﷺ کی رحمت۔\n\nحوالہ جات: قرآن مجید، سورۃ القصص؛ صحیح بخاری؛ سیرت ابنِ ہشام (ابنِ اسحاق)۔\n\nThe Year of Sorrow and the journey to Taif. Seerah series, episode 13.\n\n#Seerah #IslamicHistory #Taif #YearOfSorrow #IslamiWaqiat"
TAGS = ["seerah", "islamic history", "year of sorrow", "journey to taif", "abu talib death", "khadijah", "addas", "islami waqiat", "urdu islamic story", "سیرت النبی", "طائف", "عام الحزن"]
MDHEAD = "Ep13 Aam-ul-Huzn aur Taif"
# ---------- outputs ----------
def full_prompt(bt):
    k = bt["kind"]
    p = "16:9 wide landscape image. " + bt["desc"] + " " + STYLE
    if "p" in k: p += " " + FACE
    if "l" in k and k != "a": p += " " + LIGHT
    return p

ep = {
  "title": TITLE,
  "description": DESC,
  "tags": TAGS,
  "scenes": []
}
md = ["# "+MDHEAD+": image prompts\n",
      "Har prompt ka box copy karo, Google Flow (ya Gemini) mein paste karo. Image ka naam beat number rakhna (e.g. 5.3) jab bot ko bhejo.\n",
      "Video banani ho to Frames to Video ka Harkat prompt: `Slow gentle camera push-in, subtle dust and cloth movement, no new objects, faces stay wrapped.`\n"]
n = 0; words = 0
for si, s in enumerate(S, 1):
    out = {k: v for k, v in s.items() if k != "beats"}
    out["beats"] = []
    for bi, bt in enumerate(s["beats"], 1):
        n += 1; words += len(bt["text"].split())
        k = bt["kind"]
        if k == "map":
            vis = {"type": "map", "places": bt["places"], "route": bt["route"], "bg_prompt": bt["desc"]}
        elif k == "card":
            vis = {"type": "card", "bg_prompt": bt["desc"]}
        elif bt.get("type") == "light":
            vis = {"type": "light", "prompt": bt["desc"], "need": bt["need"]}
        else:
            vis = {"type": "ai", "prompt": bt["desc"], "need": bt["need"]}
        out["beats"].append({"text": bt["text"], "visual": vis})
        md.append(f"## {n}. Beat {si}.{bi}\n{bt['text']}\n")
        if k == "map":
            md.append("> Map beat: sirf background map. Naam aur route Claude video mein khud lagayega.\n")
        if k == "card":
            md.append("> Quran card: sirf background. Arabic aayat aur tarjuma Claude khud likhega.\n")
        md.append("```\n" + full_prompt(bt) + "\n```\n")
    ep["scenes"].append(out)

json.dump(ep, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
open(sys.argv[2], "w").write("\n".join(md))
print(n, "beats,", sum(len(b["text"]) for s in ep["scenes"] for b in s["beats"]), "chars")
print("beats", n, "words", words)
