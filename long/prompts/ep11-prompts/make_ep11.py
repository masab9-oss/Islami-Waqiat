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
b("ایک شخص ننگی تلوار لے کر نکلا، ارادہ تھا کہ آج محمد کا قصہ ہی ختم کر دے۔", "p",
  "A tall powerful man in a dark cloak striding fast through a dusty lane of ancient Mecca at midday, a sheathed sword at his side, seen from behind, people stepping out of his way.",
  "a tall man with a sword striding through a lane")
b("مگر چند گھنٹے بعد وہی شخص اسی نبی کے سامنے کھڑا تھا، اور اس کی زبان پر کلمہ تھا۔", "pl",
  "The same tall man in a dark cloak standing with his head bowed before a soft pure white light in a lamp-lit room, the sword lowered to the floor, seen from behind.",
  "a tall man bowing before a white light")
b("یہ کہانی ہے مکہ کے دو بہادروں کی: حضرت حمزہ اور حضرت عمر رضی اللہ عنہما، جن کے اسلام سے مسلمانوں کو نئی طاقت ملی۔", "a",
  "Bright morning sun rising over the mountains of Mecca, strong golden rays breaking through dark clouds, no people.",
  "sunrise breaking through clouds")

# 2 INTRO
scene(chapter="سیرت النبی ﷺ  ·  قسط 11")
b("پچھلی قسط میں ہم نے دیکھا کہ مسلمان ہجرت کر کے حبشہ گئے، اور نجاشی نے قریش کے سفیروں کو خالی ہاتھ لوٹا دیا۔", "a",
  "A small wooden sailing boat on a calm Red Sea at dawn, heading toward a distant green mountainous coastline, no people visible.",
  "a boat sailing toward a green coast")
b("مکہ میں رہ جانے والے مسلمانوں پر ظلم جاری تھا، اور ابو جہل ہر موقع پر آپ صلی اللہ علیہ وسلم کو تکلیف دیتا۔", "p",
  "A stern heavy-set man in a rich cloak and turban standing with arms crossed near the Kaaba courtyard, seen from the side with his face turned away, a few men laughing behind him.",
  "a stern rich man with arms crossed")

# 3 HAMZA
scene(chapter="حضرت حمزہ")
b("ابنِ اسحاق لکھتے ہیں کہ ایک دن ابو جہل نے کوہِ صفا کے پاس آپ کو بہت برا بھلا کہا، مگر آپ خاموش رہے۔", "pl",
  "Near a low rocky hill in ancient Mecca: a soft pure white light, calm and still, while an angry man in a rich cloak shouts and points at it, seen from behind.",
  "an angry man shouting at a calm white light")
b("ایک کنیز یہ سب دیکھ رہی تھی۔", "p",
  "A woman fully covered in a long dark robe and veil standing in a doorway of a mud-brick house, watching quietly, seen from the side.",
  "a veiled woman watching from a doorway")
b("شام کو آپ کے چچا حمزہ شکار سے لوٹے، کندھے پر کمان۔ وہ قریش کے سب سے طاقتور جوانوں میں تھے۔", "p",
  "A strong man in a hunting cloak riding a horse back into Mecca at sunset, a long bow over his shoulder, seen from behind, dust in the golden light.",
  "a hunter with a bow riding at sunset")
b("کنیز نے کہا: اے ابو عمارہ! کاش آپ دیکھتے کہ ابو جہل نے آج آپ کے بھتیجے کے ساتھ کیا کیا۔", "p",
  "The hunter stopping his horse beside the veiled woman in a lane, leaning down to listen, seen from behind, evening light.",
  "a rider listening to a veiled woman")
b("حمزہ غصے سے بھر گئے۔ سیدھے کعبہ پہنچے، جہاں ابو جہل اپنی محفل میں بیٹھا تھا۔", "p",
  "The strong hunter with the bow walking fast and angry into the Kaaba courtyard, seen from behind, a group of seated men in rich cloaks ahead.",
  "a hunter walking angrily into a gathering")
b("حمزہ نے کمان اس کے سر پر دے ماری اور کہا: تم انہیں گالیاں دیتے ہو؟ سن لو، میں بھی انہی کے دین پر ہوں، جو وہ کہتے ہیں میں بھی کہتا ہوں!", "p",
  "Close-up: a strong hand raising a wooden hunting bow high in anger in the Kaaba courtyard, seated men in rich cloaks shrinking back below, no blood, faces turned away.",
  "a hand raising a bow in anger")
b("بنو مخزوم کے لوگ اٹھ کھڑے ہوئے، مگر ابو جہل نے کہا: رہنے دو، میں نے واقعی اس کے بھتیجے کو بہت برا کہا تھا۔", "p",
  "Several men in cloaks rising to their feet in a courtyard, one seated man raising his hand to stop them, seen from a distance, tense mood.",
  "men rising, one hand stopping them")
b("یوں حضرت حمزہ رضی اللہ عنہ نے اسلام قبول کر لیا، اور قریش سمجھ گئے کہ اب محمد کو تنہا نہیں چھیڑا جا سکتا۔", "pl",
  "The strong man with a bow on his back standing beside a soft pure white light at the edge of the Kaaba courtyard, protective, seen from behind.",
  "a strong man standing beside a white light")

# 4 THE DUA
scene(chapter="ایک دعا")
b("ترمذی کی حدیث میں ہے کہ آپ صلی اللہ علیہ وسلم دعا کرتے: اے اللہ! ابو جہل اور عمر بن خطاب میں سے جو تجھے زیادہ پیارا ہو، اس کے ذریعے اسلام کو عزت دے۔", "l",
  "Night: a soft pure white light on a rooftop of an old Arabian house under a sky full of stars, quiet prayer, the sleeping town below.",
  "a white light under the stars at night")
b("عمر بن خطاب قریش کے بہادر اور سخت مزاج جوان تھے، اور اسلام کے شدید دشمن۔", "p",
  "A very tall broad-shouldered man in a dark cloak standing alone on a rocky hill above Mecca, seen from behind, wind in his cloak, dramatic clouds.",
  "a tall strong man alone on a hill")

# 5 UMAR SETS OUT
scene(chapter="عمر کی تلوار")
b("ایک دن عمر تلوار لے کر نکلے کہ آج محمد کو قتل کر دوں گا۔", "p",
  "Close-up: a strong hand gripping the hilt of a sword in its leather sheath, a dark cloak behind, harsh midday light.",
  "a hand gripping a sword hilt")
b("راستے میں نعیم بن عبداللہ ملے اور پوچھا: کہاں کا ارادہ ہے؟ پھر کہا: پہلے اپنے گھر کی خبر لو، تمہاری بہن اور بہنوئی مسلمان ہو چکے ہیں۔", "p",
  "Two men in cloaks meeting in a narrow lane, one tall with a sword at his side, the other speaking and pointing back down the lane, seen from the side with faces turned away.",
  "two men meeting in a lane, one pointing")
b("عمر غصے سے پلٹے اور بہن فاطمہ کے گھر پہنچے۔ اندر حضرت خباب انہیں قرآن پڑھا رہے تھے۔", "p",
  "Inside a small lamp-lit room: a man and a woman in a long dark robe and veil sitting on a mat, listening to another man reading softly from a sheet of parchment, seen from behind.",
  "people reading from a parchment in a small room")
b("قدموں کی آہٹ سنی تو خباب چھپ گئے، اور فاطمہ نے صحیفہ چھپا لیا۔", "p",
  "Close-up: a woman's hands in long dark sleeves quickly hiding a rolled parchment under a cushion, a shadow falling across the door.",
  "hands hiding a parchment under a cushion")
b("عمر نے بہنوئی سعید بن زید کو مارا، اور جب بہن بیچ میں آئیں تو انہیں بھی ایسی چوٹ لگی کہ خون بہنے لگا۔", "a",
  "A small lamp-lit room in disorder: an overturned clay cup, a cushion knocked aside, a lamp flickering, shadows on the wall, no people, no blood.",
  "a disordered room with a flickering lamp")
b("فاطمہ نے کہا: عمر! جو کرنا ہے کر لو، ہم مسلمان ہو چکے ہیں۔", "p",
  "A woman fully covered in a long dark robe and veil standing firm and straight in a lamp-lit room, facing a very tall man in a dark cloak who is seen from behind.",
  "a veiled woman standing firm before a tall man")

# 6 TA-HA
scene(chapter="سورۃ طٰہٰ", quran="طه ۝ مَا أَنزَلْنَا عَلَيْكَ الْقُرْآنَ لِتَشْقَىٰ ۝ إِلَّا تَذْكِرَةً لِّمَن يَخْشَىٰ")
b("بہن کو زخمی دیکھا تو عمر کا دل نرم پڑ گیا۔ کہا: مجھے وہ صحیفہ دکھاؤ جو تم پڑھ رہے تھے۔", "p",
  "The very tall man in a dark cloak sitting down slowly on a mat in the lamp-lit room, his head lowered, the sword lying on the floor beside him, seen from behind.",
  "a tall man sitting down, sword on the floor")
b("بہن نے کہا: پہلے پاک ہو جاؤ۔ عمر نے غسل کیا، اور سورۃ طٰہٰ پڑھنا شروع کی۔", "a",
  "Close-up: an old parchment sheet held open in two strong hands in warm lamp light, no letters visible, gentle glow.",
  "hands holding an old parchment in lamp light")
b("طٰہٰ۔ ہم نے آپ پر یہ قرآن اس لیے نہیں اتارا کہ آپ مشقت میں پڑیں، بلکہ یہ نصیحت ہے اس کے لیے جو اللہ سے ڈرتا ہے۔", "card",
  "Soft warm lamp light in a dark room fading into a calm night sky, gentle haze, lots of empty space in the centre for text, no people.")
b("عمر بول اٹھے: یہ کلام کتنا خوبصورت اور کتنا عظیم ہے! مجھے محمد کے پاس لے چلو۔", "p",
  "The tall man in a dark cloak standing up in the lamp-lit room, holding the parchment to his chest, seen from behind, a soft light on him.",
  "a tall man holding a parchment to his chest")

# 7 DAR AL-ARQAM
scene(chapter="دارِ ارقم")
b("آپ صلی اللہ علیہ وسلم صفا کے پاس دارِ ارقم میں صحابہ کے ساتھ تھے۔ دروازے پر عمر کو تلوار کے ساتھ دیکھ کر سب پریشان ہو گئے۔", "p",
  "A simple house near a rocky hill, a wooden door half open, men inside in simple cloaks turning toward the door in alarm, a tall shadow of a man with a sword on the ground outside.",
  "men alarmed by a tall shadow at the door")
b("حضرت حمزہ نے کہا: آنے دو۔ اچھی نیت سے آیا ہے تو ٹھیک، ورنہ اسی کی تلوار سے اس کا فیصلہ ہوگا۔", "p",
  "The strong man with a bow on his back standing calmly beside the door inside the house, one hand near his own sword, seen from behind.",
  "a strong man standing guard at a door")
b("آپ نے آگے بڑھ کر عمر کا دامن پکڑا اور فرمایا: عمر! کیا تم باز نہیں آؤ گے؟", "pl",
  "A soft pure white light close before the very tall man in a dark cloak in a doorway, his cloak drawn toward the light, the man standing still, seen from behind.",
  "a white light before a tall man at a doorway")
b("عمر نے کہا: میں اللہ اور اس کے رسول پر ایمان لانے آیا ہوں۔ آپ نے اتنی زور سے اللہ اکبر کہا کہ گھر کے سب لوگ جان گئے کہ عمر مسلمان ہو گئے۔", "pl",
  "Inside the simple house: men in simple cloaks raising their hands in joy around a soft pure white light, the tall man in a dark cloak kneeling before it, seen from behind, warm light.",
  "men rejoicing around a white light and a kneeling man")

# 8 STRENGTH
scene(chapter="نئی طاقت")
b("صحیح بخاری میں حضرت عبداللہ بن مسعود فرماتے ہیں: جب سے عمر مسلمان ہوئے، ہم ہمیشہ عزت والے رہے۔", "p",
  "A group of men in simple cloaks walking together openly toward the Kaaba courtyard in bright morning light, seen from behind, a tall man and a strong man with a bow at the front.",
  "men walking openly toward the Kaaba")
b("پہلے مسلمان کعبہ کے پاس کھلے عام نماز نہیں پڑھ سکتے تھے۔ عمر کے اسلام کے بعد انہوں نے وہاں نماز پڑھی۔", "a",
  f"Morning light: {KAABA}, prayer mats laid on the sand of the open courtyard, a calm and safe mood, no people.",
  "prayer mats near the Kaaba")

# 9 LESSON
scene(chapter="ہمارے لیے سبق")
b("جو دل آج سب سے سخت لگتا ہے، قرآن کی ایک آیت اسے بدل سکتی ہے۔ کسی کو ہدایت سے مایوس مت ہوں۔", "a",
  "A hard dry desert rock with a small spring of clear water starting to flow from a crack, morning light, no people.",
  "water flowing from a cracked rock")
b("اور دعا کبھی ضائع نہیں جاتی۔ آپ کی ایک دعا نے اسلام کو عمر جیسا بہادر دے دیا۔", "l",
  "A soft pure white light glowing under a wide starry night sky over the quiet desert, peaceful, no people.",
  "a white light under a starry sky")

# 10 OUTRO
scene()
b("اگلی قسط میں: قریش نے بنو ہاشم کا بائیکاٹ کیا، اور مسلمان تین سال شعبِ ابی طالب کی گھاٹی میں قید رہے۔", "a",
  "A narrow rocky mountain valley outside Mecca at dusk, a few small tents and stone shelters deep inside, harsh and lonely, no people.",
  "a narrow rocky valley with tents")
b("اگر یہ ویڈیو آپ کو اچھی لگی تو لائک اور شیئر کریں، اور سیرت النبی کی اگلی قسط کے لیے Islami Waqiat کو Subscribe کریں۔", "a",
  f"At sunset, warm golden light: {KAABA}, low mud-brick houses around, bare brown mountains.",
  "the Kaaba at sunset")

TITLE = "حضرت حمزہ اور حضرت عمر کا اسلام | سیرت النبی ﷺ قسط 11 | Islami Waqiat"
DESC = "سیرت النبی ﷺ سیریز کی گیارہویں قسط: ابو جہل کی گستاخی پر حضرت حمزہ کا اسلام، آپ ﷺ کی دعا، حضرت عمر کی تلوار، بہن فاطمہ کے گھر سورۃ طٰہٰ، دارِ ارقم میں قبولِ اسلام، اور مسلمانوں کی نئی طاقت۔\n\nحوالہ جات: قرآن مجید، سورۃ طٰہٰ؛ صحیح بخاری؛ جامع ترمذی؛ سیرت ابنِ ہشام (ابنِ اسحاق)۔\n\nHow Hamza and Umar accepted Islam. Seerah series, episode 11.\n\n#Seerah #IslamicHistory #Hamza #UmarFarooq #IslamiWaqiat"
TAGS = ["seerah", "islamic history", "hamza accepts islam", "umar accepts islam", "surah taha", "dar al arqam", "umar farooq", "islami waqiat", "urdu islamic story", "سیرت النبی", "حضرت عمر", "حضرت حمزہ"]
MDHEAD = "Ep11 Hamza aur Umar ka Islam"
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
