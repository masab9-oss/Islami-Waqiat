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
b("ایک تنگ پہاڑی گھاٹی۔ رات کو بچوں کے بھوک سے رونے کی آوازیں دور تک سنائی دیتیں۔", "a",
  "Night: a narrow rocky mountain valley outside Mecca, a few small tents and stone shelters with one weak lamp glowing, a cold lonely moon, no people visible.",
  "a narrow valley with tents at night")
b("لوگ درختوں کے پتے کھا کر گزارا کرتے۔ اور یہ سب تین سال تک چلتا رہا۔", "a",
  "Close-up: a thin dry thorny desert tree with most of its leaves stripped away, a few dry leaves in a bare wooden bowl below, harsh light, no people.",
  "a stripped tree and dry leaves in a bowl")
b("یہ کہانی ہے شعبِ ابی طالب کی، جب قریش نے پورے خاندان کا بائیکاٹ کر دیا۔", "a",
  "Wide view of the bare brown mountains around Mecca at dusk, one narrow dark gorge cutting between them, solemn mood, no people.",
  "a dark gorge between bare mountains")

# 2 INTRO
scene(chapter="سیرت النبی ﷺ  ·  قسط 12")
b("پچھلی قسط میں ہم نے دیکھا کہ حضرت حمزہ اور حضرت عمر مسلمان ہو گئے، اور مسلمانوں کو نئی طاقت ملی۔", "p",
  "A group of men in simple cloaks walking together openly toward the Kaaba courtyard in bright morning light, seen from behind.",
  "men walking openly toward the Kaaba")
b("قریش نے دیکھا کہ اسلام پھیلتا جا رہا ہے، اور ابو طالب اپنے بھتیجے کی حفاظت سے پیچھے نہیں ہٹتے۔", "p",
  "An elderly man in a cloak standing protectively before a soft pure white light in a lamp-lit doorway, seen from behind, men in rich cloaks muttering outside.",
  "an old man standing protectively before a white light")

# 3 THE PACT
scene(chapter="ظالمانہ معاہدہ")
b("قریش کے سردار اکٹھے ہوئے اور ایک معاہدہ لکھا: بنو ہاشم اور بنو مطلب سے نہ کوئی شادی کرے گا، نہ خرید و فروخت۔", "p",
  "Men in rich cloaks and turbans seated in a circle in a dim council house, one of them writing on a long sheet of leather with a reed pen, seen from behind, no letters visible.",
  "chiefs writing a document in a council house")
b("جب تک وہ محمد کو ہمارے حوالے نہ کر دیں۔", "a",
  "Close-up: a rolled leather document tied with a cord lying on a carpet in dim lamp light, a dark ominous mood, no letters.",
  "a tied leather document")
b("یہ معاہدہ کعبہ کے اندر لٹکا دیا گیا، تاکہ سب اس کی پابندی کریں۔", "a",
  f"Dusk: {KAABA}, a rolled leather document hanging by a cord just inside the small open wooden door, gloomy sky, no people.",
  "a document hanging inside the Kaaba door")

# 4 INTO THE VALLEY
scene(chapter="شعبِ ابی طالب")
b("ابو طالب اپنے پورے خاندان کو لے کر شعبِ ابی طالب کی گھاٹی میں چلے گئے۔ مسلمان بھی، اور وہ بھی جو ابھی مسلمان نہیں تھے، سب نے ساتھ دیا۔", "p",
  "A long line of men, women and children in simple clothes walking into a narrow rocky valley carrying bundles, seen from behind, an elderly man leading with a staff.",
  "a family line walking into a rocky valley")
b("صرف ابو لہب اپنے خاندان کو چھوڑ کر قریش کے ساتھ جا ملا۔", "p",
  "A heavy-set man in a rich red cloak walking away in the opposite direction toward the town, seen from behind, his back to the valley.",
  "a man in a rich cloak walking away")
b("یہ نبوت کا ساتواں سال تھا، اور یہ قید تقریباً تین سال رہی۔", "a",
  "Time passing in the rocky valley: the sun setting behind the mountain ridge, long shadows over small stone shelters, dust, no people.",
  "sunset over stone shelters in a valley")

# 5 HUNGER
scene(chapter="بھوک")
b("کھانا ختم ہو گیا۔ لوگ پتے اور سوکھی گھاس تک کھانے پر مجبور ہو گئے۔", "p",
  "Close-up: thin hands in rough sleeves picking dry leaves from a bare thorny bush, harsh sunlight, no face.",
  "hands picking dry leaves")
b("سیرت کی کتابوں میں آتا ہے کہ ایک رات حضرت سعد بن ابی وقاص کو اونٹ کی ایک سوکھی کھال ملی، انہوں نے اسے دھو کر آگ پر بھونا اور کھایا۔", "a",
  "Night: a small fire in the rocky valley, a dry piece of old leather on a stick over the flames, the light flickering on the stones, no people visible.",
  "dry leather over a small fire at night")
b("باہر سے کوئی تاجر آتا تو ابو لہب کہتا: ان سے کئی گنا قیمت مانگو، تاکہ یہ کچھ خرید نہ سکیں۔", "p",
  "A market in ancient Mecca: a trader in a cloak holding up a small sack of grain, a heavy-set man in a rich red cloak whispering in his ear, seen from the side with faces turned away.",
  "a rich man whispering to a grain trader")
b("حضرت خدیجہ رضی اللہ عنہا، جو کبھی مکہ کی امیر ترین خاتون تھیں، اب اسی گھاٹی میں بھوک برداشت کر رہی تھیں۔", "a",
  "Inside a bare stone shelter: an empty clay pot, a worn rug and a dim oil lamp, a fine embroidered shawl folded in a corner, quiet patience, no people.",
  "an empty pot and a folded fine shawl in a shelter")

# 6 KIND HEARTS
scene(chapter="رحم دل لوگ")
b("کچھ رحم دل لوگ چھپ کر مدد کرتے۔ حکیم بن حزام اپنی پھوپھی حضرت خدیجہ کے لیے گندم لے کر جا رہے تھے کہ ابو جہل نے راستہ روک لیا۔", "p",
  "Night: a young man in a cloak leading a camel with a sack of wheat on a dark path, a stern man in a rich cloak blocking the way ahead, seen from the side with faces turned away.",
  "a man with a wheat sack stopped on a path")
b("ابو البختری نے بیچ میں آ کر کہا: ایک آدمی اپنی پھوپھی کو کھانا پہنچا رہا ہے، تم اسے روکتے ہو؟ اور اسے جانے دیا۔", "p",
  "A third man in a cloak stepping between the two on the dark path, his arm out, the camel with the wheat sack moving on behind him, seen from behind.",
  "a man stepping between two others on a path")
b("ہشام بن عمرو رات کے اندھیرے میں اونٹ پر کھانا لاد کر گھاٹی کے منہ تک لاتے، اور اونٹ کو اندر ہانک دیتے۔", "p",
  "Night: a man in a dark cloak at the mouth of a rocky valley, pushing a camel loaded with sacks of food into the darkness of the valley, seen from behind, moonlight.",
  "a man sending a loaded camel into a valley at night")

# 7 TEARING THE PACT
scene(chapter="معاہدہ ٹوٹ گیا")
b("آخر ہشام بن عمرو نے کچھ شریف لوگوں کو ساتھ ملایا: زہیر بن ابی امیہ، مطعم بن عدی، ابو البختری اور زمعہ بن اسود۔", "p",
  "Night: five men in cloaks meeting secretly in a dark corner of a lane, heads close together, a single lamp between them, seen from behind.",
  "five men meeting secretly at night")
b("صبح زہیر نے کعبہ کے پاس اعلان کیا: اے مکہ والو! ہم کھائیں پیئیں اور بنو ہاشم بھوکے مریں؟ میں یہ ظالمانہ معاہدہ پھاڑ کر رہوں گا!", "p",
  "Morning in the Kaaba courtyard: one man in a cloak standing on a step and calling out to a crowd of men in cloaks, seen from behind, the crowd turning toward him.",
  "a man calling out to a crowd")
b("ابو جہل نے مخالفت کی، مگر باقی سب زہیر کے ساتھ کھڑے ہو گئے۔", "p",
  "A stern man in a rich cloak alone on one side of the courtyard, raising a fist, while a larger group of men stands together on the other side, seen from a distance.",
  "one angry man against a group")

# 8 THE TERMITES
scene(chapter="دیمک")
b("ادھر آپ صلی اللہ علیہ وسلم نے ابو طالب کو بتایا تھا کہ اللہ نے اس معاہدے پر دیمک بھیج دی ہے، اور اللہ کے نام کے سوا سب کچھ کھا گئی ہے۔", "pl",
  "In a bare stone shelter in the valley: an elderly man in a cloak listening closely to a soft pure white light, a dim lamp between them, seen from behind.",
  "an old man listening to a white light")
b("مطعم بن عدی معاہدہ پھاڑنے گئے، تو دیکھا کہ واقعی دیمک سارا معاہدہ کھا چکی تھی، صرف باسمک اللہم کے الفاظ باقی تھے۔", "a",
  "Close-up: an old leather document eaten away almost entirely by termites, crumbling holes and dust, a few termites on it, only a tiny corner left intact, no readable letters.",
  "a leather document eaten by termites")
b("یوں تین سال کی یہ قید ختم ہوئی، اور بنو ہاشم گھاٹی سے باہر نکل آئے۔", "p",
  "A long line of thin tired men, women and children walking out of a narrow rocky valley into bright morning light, seen from behind, an elderly man leading.",
  "people walking out of a valley into light")

# 9 LESSON
scene(chapter="ہمارے لیے سبق", quran="فَإِنَّ مَعَ الْعُسْرِ يُسْرًا ۝ إِنَّ مَعَ الْعُسْرِ يُسْرًا")
b("پس بےشک مشکل کے ساتھ آسانی ہے۔ بےشک مشکل کے ساتھ آسانی ہے۔", "card",
  "Dawn light rising over a dark rocky valley, gentle golden haze, wide calm sky with lots of empty space in the centre for text, no people.")
b("تین سال کی بھوک بھی ان کا ایمان نہ توڑ سکی۔ اور ظلم کے بیچ بھی کچھ دل انصاف کے لیے کھڑے ہو گئے۔", "a",
  "A small green plant growing strong through a crack in a heavy rock in the desert, morning light, no people.",
  "a plant growing through a rock")

# 10 OUTRO
scene()
b("اگلی قسط میں: غم کا سال، جب ابو طالب اور حضرت خدیجہ دنیا سے رخصت ہوئے، اور آپ صلی اللہ علیہ وسلم طائف گئے۔", "a",
  "A green walled mountain town with gardens and vineyards on high hills at dusk, seen from far away, a lonely mood, no people.",
  "a walled mountain town with gardens")
b("اگر یہ ویڈیو آپ کو اچھی لگی تو لائک اور شیئر کریں، اور سیرت النبی کی اگلی قسط کے لیے Islami Waqiat کو Subscribe کریں۔", "a",
  f"At sunset, warm golden light: {KAABA}, low mud-brick houses around, bare brown mountains.",
  "the Kaaba at sunset")

TITLE = "شعبِ ابی طالب: تین سال کا بائیکاٹ | سیرت النبی ﷺ قسط 12 | Islami Waqiat"
DESC = "سیرت النبی ﷺ سیریز کی بارہویں قسط: قریش کا ظالمانہ معاہدہ، بنو ہاشم کا شعبِ ابی طالب میں تین سال کا محاصرہ، بھوک اور صبر، حکیم بن حزام اور ہشام بن عمرو کی مدد، اور دیمک کا معاہدہ کھا جانا۔\n\nحوالہ جات: قرآن مجید، سورۃ الشرح؛ صحیح بخاری؛ سیرت ابنِ ہشام (ابنِ اسحاق)۔\n\nThe three-year boycott in the valley of Abu Talib. Seerah series, episode 12.\n\n#Seerah #IslamicHistory #ShibAbiTalib #Boycott #IslamiWaqiat"
TAGS = ["seerah", "islamic history", "shib abi talib", "boycott of banu hashim", "abu talib", "khadijah", "termites document", "islami waqiat", "urdu islamic story", "سیرت النبی", "شعب ابی طالب", "بائیکاٹ"]
MDHEAD = "Ep12 Shib-e-Abi Talib"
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
