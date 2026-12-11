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
b("ایک بادشاہ کا دربار۔ ایک طرف قریش کے دو ہوشیار سفیر، قیمتی تحفوں کے ساتھ۔ دوسری طرف چند غریب پردیسی مسلمان۔", "p",
  "A grand ancient African royal hall with tall stone pillars and carved wooden beams, a richly robed king on a carved wooden throne seen from far behind, two men in fine Arab cloaks with gifts of leather on one side, a small group of poor travellers in simple clothes on the other side. No crosses, no religious symbols.",
  "a royal hall with a king, envoys and poor travellers")
b("بادشاہ کو فیصلہ کرنا تھا: ان پناہ گزینوں کو واپس مکہ کے ظالموں کے حوالے کر دے، یا انہیں پناہ دے؟", "p",
  "Close-up from behind the throne: a king's hand resting on the carved arm of a wooden throne, in the blurred distance a small group of travellers in simple clothes waiting. No crosses, no religious symbols.",
  "a king's hand on a throne")
b("یہ کہانی ہے ہجرتِ حبشہ کی، اور اُس دن کی جب ایک عیسائی بادشاہ قرآن سن کر رو پڑا۔", "a",
  "A small wooden sailing boat on a calm Red Sea at dawn, heading toward a distant green mountainous coastline of Africa, no people visible.",
  "a boat sailing toward a green coast")

# 2 INTRO
scene(chapter="سیرت النبی ﷺ  ·  قسط 10")
b("پچھلی قسط میں ہم نے دیکھا کہ حضرت بلال، آلِ یاسر اور کمزور مسلمانوں پر قریش نے کیسے ظلم کیے۔", "a",
  "Blazing midday sun over burning desert sand outside Mecca, a heavy flat rock lying on the sand, shimmering heat waves, no people.",
  "a heavy rock on burning sand")
b("ظلم بڑھتا گیا، اور مسلمانوں کے لیے مکہ میں رہنا مشکل ہو گیا۔", "p",
  "A narrow lane of ancient Mecca in harsh light, a few poor men in rough clothes walking close to the wall, seen from behind, stern men in rich cloaks watching from a doorway.",
  "poor men watched in a narrow lane")

# 3 THE COMMAND
scene(chapter="نیک بادشاہ کا ملک")
b("تب آپ صلی اللہ علیہ وسلم نے صحابہ سے فرمایا: حبشہ چلے جاؤ، وہاں ایک ایسا بادشاہ ہے جس کے ہاں کسی پر ظلم نہیں ہوتا۔", "pl",
  "Night, a lamp-lit room of an old Arabian house: a soft pure white light, and a few men in simple cloaks sitting around it listening, seen from behind.",
  "men listening around a white light")
b("ابنِ اسحاق لکھتے ہیں کہ آپ نے فرمایا: وہ سچائی کی سرزمین ہے، وہاں رہو یہاں تک کہ اللہ تمہارے لیے کوئی راستہ نکال دے۔", "a",
  "Far view across the sea: green mountains and highlands of ancient Abyssinia under a calm golden sky, peaceful, no people.",
  "green highlands across the sea")
b("حبشہ، جسے آج ایتھوپیا کہتے ہیں، بحیرۂ احمر کے پار تھا، اور وہاں کے بادشاہ کو نجاشی کہا جاتا تھا۔", "map",
  "Top-down hand-drawn ink map on aged parchment: western Arabia on the right, the Red Sea in the middle, the coast and highlands of Abyssinia in Africa on the left, mountains drawn as small hatched peaks, a dotted route line across the sea, empty spaces for labels, no letters, no words.",
  "", places=[["مکہ", 21.42, 39.83], ["شعیبہ", 20.85, 39.4], ["حبشہ", 14.13, 38.72]], route=["مکہ", "شعیبہ", "حبشہ"])

# 4 FIRST GROUP
scene(chapter="پہلا قافلہ")
b("نبوت کے پانچویں سال، رجب کے مہینے میں، پہلا چھوٹا سا قافلہ نکلا: سیرت کی کتابوں کے مطابق بارہ مرد اور چار عورتیں۔", "p",
  "Night: a small group of men and women in simple cloaks and long dark robes leaving the edge of ancient Mecca on foot, carrying small bundles, seen from behind under the stars.",
  "a small group leaving at night")
b("ان میں حضرت عثمان بن عفان رضی اللہ عنہ اور ان کی اہلیہ، آپ صلی اللہ علیہ وسلم کی بیٹی حضرت رقیہ رضی اللہ عنہا بھی تھیں۔", "p",
  "A man in a fine cloak and a woman fully covered in a long dark robe and veil walking side by side on a moonlit desert path, seen from behind.",
  "a man and a veiled woman walking at night")
b("وہ چپکے سے نکلے اور سمندر کے کنارے شعیبہ کی بندرگاہ پہنچے۔", "a",
  "Dawn at a small ancient harbour on the Red Sea coast: wooden sailing boats at a simple wooden jetty, calm water, no people.",
  "boats at a small harbour")
b("وہاں دو تجارتی کشتیاں روانگی کے لیے تیار کھڑی تھیں، جنہوں نے انہیں آدھے دینار کرائے پر سوار کر لیا۔", "p",
  "Close-up: a hand dropping a small gold coin into a sailor's open rough palm beside a wooden boat, sea water behind.",
  "a coin given beside a boat")
b("قریش کو خبر ہوئی تو وہ پیچھا کرتے ہوئے ساحل تک آئے، مگر کشتیاں جا چکی تھیں۔", "p",
  "Angry riders on horses reining in at an empty beach, seen from behind, far out on the sea two small sailing boats on the horizon.",
  "riders at an empty shore, boats far away")

# 5 SECOND HIJRAH
scene(chapter="دوسری ہجرت")
b("کچھ عرصے بعد افواہ پھیلی کہ قریش نے اسلام قبول کر لیا ہے۔ کچھ لوگ واپس آئے، مگر خبر جھوٹی نکلی، اور ظلم پہلے سے بڑھ چکا تھا۔", "p",
  "Travellers in simple cloaks arriving at the edge of ancient Mecca at dusk, seen from behind, stopping still as stern men in rich cloaks block the lane ahead.",
  "travellers stopped by stern men")
b("تب ایک بڑا قافلہ حبشہ روانہ ہوا: ابنِ اسحاق کے مطابق تراسی مرد، اور ان کے ساتھ اٹھارہ کے قریب عورتیں۔", "p",
  "A large group of men and women in simple cloaks and long robes boarding several wooden sailing boats at a harbour, seen from behind, calm morning sea.",
  "a large group boarding boats")
b("ان میں آپ صلی اللہ علیہ وسلم کے چچا زاد بھائی حضرت جعفر بن ابی طالب رضی اللہ عنہ بھی تھے۔", "p",
  "A tall young man in a simple cloak standing at the front of a wooden sailing boat, seen from behind, looking at the coast of Africa, wind in his cloak.",
  "a young man at the front of a boat")
b("حبشہ میں انہیں امن ملا، وہ آزادی سے اللہ کی عبادت کرنے لگے۔", "a",
  "A peaceful green valley in the highlands of ancient Abyssinia, simple round huts with straw roofs, morning mist, no people.",
  "a peaceful green valley with huts")

# 6 QURAYSH ENVOYS
scene(chapter="قریش کا وفد")
b("مگر قریش کو یہ بھی برداشت نہ ہوا۔ انہوں نے دو ہوشیار آدمی بھیجے: عمرو بن العاص اور عبداللہ بن ابی ربیعہ۔", "p",
  "Two men in rich Arab cloaks and turbans on camels setting out from ancient Mecca, seen from behind, loaded with bundles of gifts.",
  "two riders with gifts leaving Mecca")
b("وہ نجاشی اور اس کے درباری پادریوں کے لیے چمڑے کے قیمتی تحفے لے کر گئے۔", "a",
  "Close-up: rolls of fine tanned leather and rich gifts laid on a carpet, warm light, no people.",
  "rolls of fine leather gifts")
b("پہلے انہوں نے پادریوں کو تحفے دیے اور کہا: بادشاہ کو مشورہ دینا کہ ان لوگوں سے بات کیے بغیر انہیں ہمارے حوالے کر دے۔", "p",
  "An Arab envoy in a rich cloak handing a roll of leather to robed elders in long dark robes holding old scrolls, in a stone corridor, seen from the side. No crosses, no religious symbols.",
  "an envoy giving gifts to robed elders")
b("پھر دربار میں کہا: بادشاہ سلامت! ہمارے کچھ نادان لوگوں نے اپنی قوم کا دین چھوڑ دیا، اور آپ کا دین بھی نہیں اپنایا۔ انہیں ہمیں واپس کر دیں۔", "p",
  "In an ancient African royal hall with stone pillars, two Arab envoys in rich cloaks bowing before a king on a carved wooden throne seen from far behind. No crosses, no religious symbols.",
  "envoys bowing before a king")

# 7 JUSTICE
scene(chapter="نجاشی کا انصاف")
b("پادریوں نے بھی ہاں میں ہاں ملائی۔ مگر نجاشی نے کہا: نہیں! جو لوگ میری پناہ میں آئے ہیں، ان کی بات سنے بغیر میں انہیں کسی کے حوالے نہیں کروں گا۔", "p",
  "A king on a carved wooden throne raising one hand firmly to stop the room, seen from behind, envoys and robed elders falling silent below. No crosses, no religious symbols.",
  "a king raising his hand to stop")
b("اس نے مسلمانوں کو دربار میں بلا لیا۔", "p",
  "A small group of men in simple cloaks walking calmly through tall open wooden doors into a royal hall, seen from behind, light falling on them.",
  "men walking into a royal hall")

# 8 JAFAR
scene(chapter="جعفر کی تقریر")
b("مسلمانوں نے آپس میں طے کر لیا تھا: ہم وہی کہیں گے جو ہمارے نبی نے سکھایا، چاہے کچھ بھی ہو۔", "p",
  "A few men in simple cloaks standing close together in a stone corridor, heads together in quiet agreement, seen from behind, a lamp on the wall.",
  "men agreeing quietly")
b("حضرت جعفر آگے بڑھے اور کہا: اے بادشاہ! ہم جاہل لوگ تھے۔ بتوں کو پوجتے، مردار کھاتے، اور بےحیائی کے کام کرتے تھے۔", "p",
  "A tall young man in a simple cloak standing alone in the middle of a royal hall, seen from behind, speaking toward a distant king on a throne. No crosses, no religious symbols.",
  "a young man speaking before a king")
b("رشتے توڑتے، پڑوسیوں سے برا سلوک کرتے، اور ہم میں جو طاقتور تھا وہ کمزور کو کھا جاتا۔", "a",
  "Old stone idols standing far away in a dusty dim courtyard of ancient Mecca, dark stormy light, broken pots on the ground, no people.",
  "old idols in a dark courtyard")
b("پھر اللہ نے ہم میں سے ایک رسول بھیجا، جس کے خاندان، سچائی، امانت اور پاک دامنی کو ہم سب جانتے تھے۔", "l",
  "A soft pure white light glowing gently above the valley of ancient Mecca at dawn, the darkness lifting over the houses.",
  "a white light over Mecca at dawn")
b("انہوں نے ہمیں ایک اللہ کی عبادت کا حکم دیا، اور سچ بولنے، امانت ادا کرنے، رشتے جوڑنے اور پڑوسیوں سے اچھا سلوک کرنے کا۔", "p",
  "Close-up: one hand giving a cloth bundle back into another hand at a doorway, warm lamp light, a returned trust.",
  "a bundle handed back at a doorway")
b("ہم ان پر ایمان لائے، تو ہماری قوم ہم پر ٹوٹ پڑی۔ اسی لیے ہم آپ کے ملک آئے، اس امید پر کہ یہاں ہم پر ظلم نہیں ہوگا۔", "p",
  "The tall young man in a simple cloak standing before the king's throne, seen from behind, the king listening still, robed elders silent along the walls. No crosses, no religious symbols.",
  "the young man before the listening king")

# 9 SURAH MARYAM
scene(chapter="سورۃ مریم", quran="كهيعص ۝ ذِكْرُ رَحْمَتِ رَبِّكَ عَبْدَهُ زَكَرِيَّا")
b("نجاشی نے پوچھا: کیا تمہارے پاس اُس کلام میں سے کچھ ہے جو تمہارا نبی اللہ کی طرف سے لایا ہے؟ حضرت جعفر نے سورۃ مریم کی آیتیں پڑھنا شروع کیں۔", "p",
  "The royal hall gone completely quiet, the young man in a simple cloak standing with his head slightly raised, seen from behind, soft light from a high window falling on him. No crosses, no religious symbols.",
  "a young man reciting in a quiet hall")
b("کاف، ہا، یا، عین، صاد۔ یہ ذکر ہے تیرے رب کی رحمت کا، اپنے بندے زکریا پر۔", "card",
  "Soft golden light over green misty highlands, gentle haze, wide calm sky with lots of empty space in the centre for text, no people.")
b("نجاشی اتنا رویا کہ اس کی داڑھی آنسوؤں سے تر ہو گئی، اور اس کے پادری بھی روئے یہاں تک کہ ان کے صحیفے بھیگ گئے۔", "a",
  "Close-up: an old open scroll on a wooden table with a few tear drops falling on it, soft window light, no people, no letters.",
  "tear drops on an old scroll")
b("نجاشی نے کہا: یہ کلام اور جو عیسیٰ لائے تھے، ایک ہی چراغ دان سے نکلے ہیں۔ جاؤ، میں انہیں کبھی تمہارے حوالے نہیں کروں گا۔", "a",
  "A single old oil lamp burning brightly in a dark stone niche, its warm light spreading across the wall, no people.",
  "one oil lamp in a niche")

# 10 SECOND TRICK
scene(chapter="دوسری چال")
b("اگلے دن عمرو بن العاص نے نئی چال چلی، اور بادشاہ سے کہا: یہ لوگ عیسیٰ کے بارے میں بہت بڑی بات کہتے ہیں۔", "p",
  "An Arab envoy in a rich cloak leaning forward and whispering toward the throne in a royal hall, seen from the side with his face turned away. No crosses, no religious symbols.",
  "an envoy whispering to the throne")
b("حضرت جعفر نے بلا خوف کہا: ہم وہی کہتے ہیں جو ہمارے نبی لائے: عیسیٰ اللہ کے بندے، اس کے رسول، اس کی روح اور اس کا کلمہ ہیں، جو اس نے پاک دامن مریم کی طرف ڈالا۔", "p",
  "The tall young man in a simple cloak standing firm and calm in the royal hall, seen from behind, his back straight, light falling on him. No crosses, no religious symbols.",
  "a young man standing firm")
b("نجاشی نے زمین سے ایک تنکا اٹھایا اور کہا: اللہ کی قسم، عیسیٰ اس سے اس تنکے کے برابر بھی زیادہ نہیں تھے۔", "a",
  "Close-up: a royal hand with a ring holding up one small dry twig picked from the floor, soft light, no face.",
  "a hand holding up a small twig")
b("اس نے قریش کے تحفے واپس کر دیے، اور مسلمانوں سے کہا: تم میرے ملک میں امن سے ہو۔ قریش کے سفیر ناکام لوٹ گئے۔", "p",
  "Two Arab envoys in rich cloaks leading camels loaded with the returned gifts away from a stone palace, seen from behind, heads down, evening light.",
  "envoys leaving with returned gifts")

# 11 NAJASHI
scene(chapter="نجاشی کا انجام")
b("بعد میں نجاشی نے اسلام قبول کر لیا۔ صحیح بخاری میں ہے کہ جس دن ان کا انتقال ہوا، آپ صلی اللہ علیہ وسلم نے فرمایا: آج ایک نیک آدمی فوت ہو گیا ہے۔", "pl",
  "Rows of men in simple cloaks standing behind a soft pure white light in an open desert place outside Medina, seen from behind, quiet sorrow, evening sky.",
  "men standing in rows behind a white light")
b("اور آپ نے صحابہ کے ساتھ ان کی غائبانہ نمازِ جنازہ پڑھی۔", "a",
  "A calm evening sky over the sea between Arabia and Africa, a soft golden light on the water, peaceful, no people.",
  "a calm evening sea")

# 12 LESSON
scene(chapter="ہمارے لیے سبق")
b("حضرت جعفر نے بادشاہ کو خوش کرنے کے لیے ایک لفظ بھی نہیں بدلا۔ وہ سچ پر قائم رہے، اور اللہ نے انہیں عزت دی۔", "a",
  "A tall straight palm tree standing firm in a strong desert wind, the sky clearing behind it, no people.",
  "a palm tree firm in the wind")
b("اور جو دل انصاف کرنا جانتا ہو، اللہ اسے حق کے لیے کھول دیتا ہے، چاہے وہ سمندر پار ہی کیوں نہ ہو۔", "a",
  "Dawn breaking over the sea, first rays of sun lighting a distant green coast, hopeful, no people.",
  "dawn over the sea")

# 13 OUTRO
scene()
b("اگلی قسط میں: مکہ کے دو بہادر، حضرت حمزہ اور حضرت عمر رضی اللہ عنہما، کیسے اسلام لائے، اور مسلمانوں کو نئی طاقت ملی۔", "p",
  "Two strong men in cloaks seen from behind walking toward the Kaaba courtyard in bright morning light, one carrying a bow on his shoulder.",
  "two strong men walking toward the Kaaba")
b("اگر یہ ویڈیو آپ کو اچھی لگی تو لائک اور شیئر کریں، اور سیرت النبی کی اگلی قسط کے لیے Islami Waqiat کو Subscribe کریں۔", "a",
  f"At sunset, warm golden light: {KAABA}, low mud-brick houses around, bare brown mountains.",
  "the Kaaba at sunset")

TITLE = "ہجرتِ حبشہ اور نجاشی کا دربار | سیرت النبی ﷺ قسط 10 | Islami Waqiat"
DESC = "سیرت النبی ﷺ سیریز کی دسویں قسط: ظلم سے تنگ مسلمانوں کی حبشہ کی طرف ہجرت، حضرت عثمان اور حضرت رقیہ، قریش کا وفد عمرو بن العاص، حضرت جعفر کی تقریر، سورۃ مریم سن کر نجاشی کا رونا، اور نجاشی کا انصاف۔\n\nحوالہ جات: قرآن مجید، سورۃ مریم؛ صحیح بخاری؛ مسند احمد (حدیثِ ام سلمہ)؛ سیرت ابنِ ہشام (ابنِ اسحاق)۔\n\nThe migration to Abyssinia and the just king Najashi. Seerah series, episode 10.\n\n#Seerah #IslamicHistory #Najashi #Abyssinia #IslamiWaqiat"
TAGS = ["seerah", "islamic history", "hijrah to abyssinia", "najashi", "jafar bin abi talib", "surah maryam", "uthman ruqayyah", "islami waqiat", "urdu islamic story", "سیرت النبی", "ہجرت حبشہ", "نجاشی"]
MDHEAD = "Ep10 Hijrat-e-Habasha"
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
