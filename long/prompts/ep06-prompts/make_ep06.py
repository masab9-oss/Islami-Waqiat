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
b("مکہ سے کچھ میل دور، ایک پہاڑ کی چوٹی کے قریب ایک چھوٹا سا غار تھا، جہاں ایک شخص راتوں کو اکیلا اپنے رب کو یاد کرتا تھا۔", "l",
  "Night: the dark rocky peak of a tall mountain near Mecca under bright stars, a tiny cave opening near the top with a faint soft pure white light inside.",
  "a mountain cave at night")
b("ایک رات اسی غار میں ایک ایسا پیغام اترا، جس نے پوری انسانیت کی تاریخ بدل دی۔", "l",
  "Inside a narrow cave of rough granite at night: an immense brilliant white-gold light flooding in through the cave mouth, dust glowing in the air, the rock walls lit bright.",
  "brilliant light flooding a cave")
b("اور اس پیغام کا پہلا حکم تھا: پڑھو۔", "a",
  "Close-up: a blank open parchment scroll lying on a flat rock, bathed in brilliant soft light, no writing, no letters, no people.",
  "a blank scroll in bright light")
b("یہ کہانی ہے غارِ حرا کی، اور پہلی وحی کی۔", "a",
  "Golden sunrise behind a tall steep rocky mountain near the Mecca valley, its sharp peak glowing, soft haze over the valley below, no people.",
  "sunrise behind a steep mountain")

# 2 INTRO
scene(chapter="سیرت النبی ﷺ  ·  قسط 6")
b("پچھلی قسط میں ہم نے دیکھا کہ پینتیس سال کی عمر میں آپ صلی اللہ علیہ وسلم نے حجرِ اسود کا جھگڑا حکمت سے ختم کر دیا۔", "p",
  "Several men in cloaks and turbans each holding one edge of a plain cloak and lifting it together, a smooth black stone resting in its centre, seen from the side.",
  "men lifting a black stone on a cloak")
b("آج کی قسط میں ہم چالیس سال کی عمر تک پہنچیں گے، جب اللہ تعالیٰ نے آپ کو نبوت عطا فرمائی۔", "l",
  "Sun rays breaking through clouds over the ancient Mecca valley at dawn, a gentle pure white light glowing softly from the town, calm and hopeful.",
  "sun rays over a desert town")

# 3 SOLITUDE
scene(chapter="تنہائی کی محبت")
b("مکہ کے لوگ بتوں کی پوجا کرتے تھے۔ صحیح بخاری کے مطابق کعبہ کے اردگرد تین سو ساٹھ بت رکھے ہوئے تھے۔", "a",
  "Rows of crude carved stone idols of different sizes standing in a dusty open courtyard, in deep shadow, cold and lifeless, no people.",
  "rows of crude stone idols")
b("آپ صلی اللہ علیہ وسلم کو یہ سب دیکھ کر دکھ ہوتا۔ آپ نے کبھی کسی بت کو سجدہ نہیں کیا تھا۔", "l",
  "A soft pure white light standing apart at the edge of a dusty courtyard, turned away from rows of crude stone idols that fade into shadow.",
  "a light turned away from idols")
b("صحیح بخاری میں حضرت عائشہ رضی اللہ عنہا فرماتی ہیں: وحی کی ابتدا سچے خوابوں سے ہوئی۔ آپ جو خواب دیکھتے، وہ صبح کی روشنی کی طرح سچ ہو کر سامنے آتا۔", "a",
  "The first light of dawn breaking bright and clear over the dark mountains around Mecca, the sky turning from deep blue to gold, no people.",
  "dawn breaking over mountains")
b("پھر آپ کو تنہائی محبوب ہو گئی۔ آپ غارِ حرا میں جا کر کئی کئی راتیں اللہ کی عبادت میں گزارتے۔", "l",
  "Inside a narrow cave of rough granite at night: a soft pure white light sitting calmly, the small cave opening behind it showing stars.",
  "a light sitting in a cave at night")
b("غارِ حرا جبلِ نور پر ہے، مسجدِ حرام سے تقریباً تین میل دور۔", "map",
  "Top-down hand-drawn ink map of the Mecca valley and its surrounding mountains on aged parchment: a small town in a valley in the southwest, mountains drawn as small hatched peaks, one tall steep peak in the northeast with a tiny cave mark near its top, a dotted path between the town and the peak, empty spaces for labels, no letters, no words.",
  "", places=[["مکہ", 21.4225, 39.8262], ["غارِ حرا", 21.4576, 39.8613]], route=["مکہ", "غارِ حرا"])
b("یہ ایک چھوٹا سا تنگ غار ہے، اونچے پہاڑ کی چوٹی کے قریب، جہاں تک پہنچنا آسان نہیں۔", "a",
  "A steep rocky mountainside near Mecca with a narrow path climbing between huge boulders toward a small dark cave opening near the peak, late afternoon light, no people.",
  "a steep path to a small cave")
b("آپ کھانے پینے کا کچھ سامان ساتھ لے جاتے، اور جب وہ ختم ہو جاتا تو حضرت خدیجہ کے پاس آ کر اور لے جاتے۔", "pl",
  "Close-up at a doorway: a woman's hands in long dark sleeves handing a small leather bag of dates and bread and a water skin toward a soft pure white light, early morning light.",
  "provisions handed over at a doorway")
b("رات کی خاموشی، صحرا کی وسعت، اور اکیلا غار: آپ کائنات کے پیدا کرنے والے کے بارے میں غور و فکر کرتے رہتے۔", "l",
  "View from inside a cave mouth at night: a soft pure white light sitting at the opening, beyond it the vast starry sky over dark desert mountains and the faint lamps of a far town.",
  "a light at a cave mouth under the stars")

# 4 FIRST WAHI
scene(chapter="پہلی وحی")
b("آپ کی عمر چالیس سال تھی، اور رمضان کا مہینہ تھا۔", "a",
  "A thin crescent moon above the dark peak of a tall rocky mountain near Mecca, clear night sky full of stars, no people.",
  "a crescent moon over a mountain")
b("اچانک غار میں اللہ کا فرشتہ، حضرت جبریل علیہ السلام آئے، اور کہا: پڑھو۔", "l",
  "Inside a narrow cave of rough granite at night: an overwhelming brilliant white-gold light suddenly filling the whole cave mouth, a smaller soft pure white light inside the cave facing it, the rock walls lit bright. The brilliant light has no wings, no face, no body.",
  "brilliant light filling a cave mouth")
b("آپ نے فرمایا: میں پڑھا ہوا نہیں ہوں۔", "l",
  "Close-up inside the dark cave: a small soft pure white light, still and quiet, facing the brilliant white-gold light at the entrance. The brilliant light has no wings, no face, no body.",
  "a small light facing a brilliant light")
b("فرشتے نے آپ کو پکڑ کر زور سے بھینچا، یہاں تک کہ آپ کو سخت مشقت ہوئی، پھر چھوڑ کر کہا: پڑھو۔", "l",
  "Inside the cave: the brilliant white-gold light wrapping tightly around the small soft white light, the rough rock walls trembling, dust and small stones falling. The brilliant light has no wings, no face, no body.",
  "brilliant light wrapping around a small light")
b("آپ نے پھر وہی جواب دیا۔ تین بار ایسا ہی ہوا۔", "l",
  "The cave mouth at night seen from outside on the mountainside, brilliant white-gold light pulsing from inside the cave, dust falling from the rocks above. The light has no wings, no face, no body.",
  "pulsing light from a cave")

# 5 IQRA 1
scene(chapter="اِقْرَأْ", quran="اقْرَأْ بِاسْمِ رَبِّكَ الَّذِي خَلَقَ ۝ خَلَقَ الْإِنسَانَ مِنْ عَلَقٍ")
b("پھر فرشتے نے سورۃ العلق کی وہ آیات پڑھیں، جو قرآن مجید کی سب سے پہلی نازل ہونے والی آیات ہیں۔", "a",
  "Soft golden dawn light glowing out of a small cave opening high on a dark rocky mountainside, the sky still deep blue with fading stars, no people.",
  "golden light from a cave at dawn")
b("اللہ تعالیٰ فرماتا ہے: پڑھو اپنے رب کے نام سے جس نے پیدا کیا۔ انسان کو جمے ہوئے خون سے پیدا کیا۔", "card",
  "Soft dawn light over dark desert mountains, gentle haze, wide calm sky with lots of empty space in the centre for text, no people.")

# 6 IQRA 2
scene(chapter="اِقْرَأْ", quran="اقْرَأْ وَرَبُّكَ الْأَكْرَمُ ۝ الَّذِي عَلَّمَ بِالْقَلَمِ ۝ عَلَّمَ الْإِنسَانَ مَا لَمْ يَعْلَمْ")
b("پڑھو، اور تمہارا رب بڑا کریم ہے، جس نے قلم کے ذریعے علم سکھایا، انسان کو وہ سکھایا جو وہ نہیں جانتا تھا۔", "card",
  "Soft morning sunlight over bare brown mountains, gentle haze, wide calm sky with lots of empty space in the centre for text, no people.")
b("پہلی وحی کا پہلا ہی حکم پڑھنا اور علم تھا۔", "a",
  "Close-up: an old reed pen and a small clay ink pot resting beside a blank sheet of parchment on a rock, soft morning light, no writing, no people.",
  "a reed pen and blank parchment")

# 7 ZAMMILUNI
scene(chapter="مجھے کمبل اوڑھا دو")
b("آپ کانپتے ہوئے دل کے ساتھ گھر واپس آئے۔", "l",
  "Night: a soft pure white light hurrying down a steep rocky mountain path toward the distant lamps of the Mecca valley.",
  "a light hurrying down a mountain path")
b("حضرت خدیجہ رضی اللہ عنہا سے فرمایا: مجھے کمبل اوڑھا دو، مجھے کمبل اوڑھا دو۔", "pl",
  "Inside a lamp-lit room of a mud-brick house: a woman's hands in long dark sleeves spreading a thick wool blanket over a soft pure white light resting on a mat.",
  "hands spreading a blanket over a light")
b("جب گھبراہٹ کچھ کم ہوئی تو آپ نے سارا واقعہ سنایا اور فرمایا: مجھے اپنی جان کا ڈر ہے۔", "pl",
  "A dim room at night: a soft pure white light resting under a wool blanket, a woman fully wrapped in a dark cloak sitting close beside it, one oil lamp glowing low.",
  "a woman sitting beside a resting light")
b("حضرت خدیجہ نے کہا: ہرگز نہیں! اللہ کی قسم، اللہ آپ کو کبھی رسوا نہیں کرے گا۔", "pl",
  "Close-up: a woman's hand in a long dark sleeve resting gently and firmly on a wool blanket beside a soft pure white light, warm lamp light, comfort.",
  "a comforting hand on a blanket")
b("آپ رشتے داروں سے اچھا سلوک کرتے ہیں، کمزوروں کا بوجھ اٹھاتے ہیں، اور ناداروں کے لیے کماتے ہیں۔", "pl",
  "A lane of ancient Mecca: a soft pure white light helping lift a heavy bundle of firewood onto the back of an old bent man in a worn robe, afternoon light.",
  "a light helping an old man with firewood")
b("مہمانوں کی خاطر داری کرتے ہیں، اور حق کے کاموں میں لوگوں کی مدد کرتے ہیں۔", "pl",
  "A doorway at evening: a soft pure white light welcoming a dusty traveler in a robe and turban, bread and a jug of water waiting inside, warm lamp light.",
  "a traveler welcomed at a doorway")
b("یوں حضرت خدیجہ نے سب سے پہلے آپ کو تسلی دی، اور وہ سب سے پہلے آپ پر ایمان لائیں۔", "pl",
  "A quiet room at dawn: a woman fully wrapped in a dark cloak sitting beside a soft pure white light, the first rays of morning coming through a small window onto them both.",
  "a woman beside a light at dawn")

# 8 WARAQA
scene(chapter="ورقہ بن نوفل")
b("پھر حضرت خدیجہ آپ کو اپنے چچا زاد بھائی ورقہ بن نوفل کے پاس لے گئیں۔", "pl",
  "A narrow lane of ancient Mecca: a woman fully wrapped in a dark cloak walking beside a soft pure white light toward a small house with a lamp glowing in its window, seen from behind.",
  "walking toward a lamp-lit house")
b("ورقہ جاہلیت کے دور میں عیسائی ہو گئے تھے، اور عبرانی میں انجیل لکھا کرتے تھے۔ اب وہ بہت بوڑھے اور نابینا ہو چکے تھے۔", "p",
  "Inside a dim room: a very old man in a plain robe and head cloth sitting with old parchment scrolls and a reed pen beside him, his hand resting on a closed old book, lamp light.",
  "an old man with old scrolls")
b("حضرت خدیجہ نے کہا: اے میرے چچا زاد! اپنے بھتیجے کی بات سنیے۔", "pl",
  "The dim room: a woman fully wrapped in a dark cloak seated near the very old man, gesturing gently toward a soft pure white light seated across from him, lamp light.",
  "a woman introducing a light to an old man")
b("آپ نے جو کچھ دیکھا تھا، وہ سب بیان فرمایا۔", "pl",
  "Close-up: the very old man leaning forward and listening closely, his head tilted, a soft pure white light before him, the oil lamp flickering between them.",
  "an old man listening closely")
b("ورقہ نے کہا: یہ وہی ناموس، یعنی وحی لانے والا فرشتہ ہے، جسے اللہ نے حضرت موسیٰ علیہ السلام پر نازل کیا تھا۔", "p",
  "Close-up: the old man's wrinkled hand pressed on a closed old manuscript, the oil lamp flame beside it suddenly burning brighter, warm glow.",
  "an old hand on a manuscript, lamp brightening")
b("کاش میں اُس وقت جوان ہوتا! کاش میں اُس وقت زندہ رہوں، جب آپ کی قوم آپ کو نکال دے گی۔", "a",
  "A lonely dusty road leading out of the Mecca valley at night under a pale moon, long dark shadows, no people.",
  "a road leaving the valley at night")
b("آپ نے حیرت سے پوچھا: کیا وہ مجھے نکال دیں گے؟", "pl",
  "The dim room: a soft pure white light facing the very old man, the lamp between them, a moment of stillness and surprise.",
  "a light facing an old man in stillness")
b("ورقہ نے کہا: ہاں! جو بھی آپ جیسا پیغام لے کر آیا، لوگوں نے اس سے دشمنی کی۔ اگر میں نے آپ کا وہ دن دیکھا، تو آپ کی بھرپور مدد کروں گا۔", "p",
  "Close-up: the very old man's trembling hand raised in a firm promise, his other hand gripping a walking staff, lamp light.",
  "an old hand raised in a promise")
b("مگر کچھ ہی دن بعد ورقہ کا انتقال ہو گیا، اور کچھ عرصے کے لیے وحی رک گئی۔", "a",
  "Close-up: an oil lamp just gone out beside a closed old manuscript and a reed pen, a thin line of smoke rising, quiet and still, no people.",
  "a lamp gone out beside a manuscript")

# 9 LESSON
scene(chapter="ہمارے لیے سبق")
b("اسلام کا آغاز ایک لفظ سے ہوا: پڑھو۔ علم حاصل کرنا ہر مسلمان کی ذمہ داری ہے۔", "a",
  "Close-up: an old reed pen and a small clay ink pot beside a stack of blank parchment sheets, warm lamp light, no writing, no people.",
  "a reed pen and parchment by lamp light")
b("حضرت خدیجہ ہمیں سکھاتی ہیں کہ مشکل وقت میں اپنوں کو حوصلہ دینا کتنی بڑی نیکی ہے۔", "p",
  "Close-up: a woman's hand in a long dark sleeve resting gently on another person's hand, warm lamp light, comfort.",
  "a comforting hand")
b("اور ہمارے اچھے اخلاق ہی مشکل وقت میں ہمارا سہارا بنتے ہیں۔", "p",
  "Close-up: a strong hand reaching down and firmly gripping a weaker hand to help someone up from the dusty ground, warm light.",
  "a hand helping another up")

# 10 OUTRO
scene()
b("اگلی قسط میں: وحی کا دوبارہ آنا، چپکے چپکے دعوت، اور وہ خوش نصیب لوگ جو سب سے پہلے ایمان لائے۔", "l",
  "Dawn over the quiet lanes of ancient Mecca, a few doors with soft lamp light inside, a gentle pure white light glowing from one house.",
  "lamps glowing in houses at dawn")
b("اگر یہ ویڈیو آپ کو اچھی لگی تو لائک اور شیئر کریں، اور سیرت النبی کی اگلی قسط کے لیے Islami Waqiat کو Subscribe کریں۔", "a",
  f"At sunset, warm golden light: {KAABA}, low mud-brick houses around, bare brown mountains.",
  "the Kaaba at sunset")

# ---------- outputs ----------
def full_prompt(bt):
    k = bt["kind"]
    p = "16:9 wide landscape image. " + bt["desc"] + " " + STYLE
    if "p" in k: p += " " + FACE
    if "l" in k and k != "a": p += " " + LIGHT
    return p

ep = {
  "title": "غارِ حرا اور پہلی وحی | سیرت النبی ﷺ قسط 6 | Islami Waqiat",
  "description": "سیرت النبی ﷺ سیریز کی چھٹی قسط: سچے خواب، غارِ حرا میں عبادت، چالیس سال کی عمر میں پہلی وحی (سورۃ العلق)، حضرت خدیجہ کی تسلی، اور ورقہ بن نوفل کی گواہی۔\n\nحوالہ جات: قرآن مجید، سورۃ العلق؛ صحیح بخاری (کتاب بدء الوحی)؛ سیرت ابنِ ہشام (ابنِ اسحاق)۔\n\nThe cave of Hira and the first revelation to Prophet Muhammad ﷺ. Seerah series, episode 6.\n\n#Seerah #IslamicHistory #ProphetMuhammad #Hira #IslamiWaqiat",
  "tags": ["seerah", "islamic history", "cave hira", "first revelation", "iqra", "waraqa bin nawfal", "khadijah", "islami waqiat", "urdu islamic story", "سیرت النبی", "غار حرا", "پہلی وحی"],
  "scenes": []
}
md = ["# Ep6 Ghar-e-Hira + pehli wahi: image prompts\n",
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
