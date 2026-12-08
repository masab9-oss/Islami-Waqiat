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
b("مکہ کی ایک صبح، صفا پہاڑی سے ایک پکار گونجی: یا صباحاہ! یعنی اے لوگو، خطرہ ہے، جمع ہو جاؤ!", "pl",
  "Early morning: a soft pure white light on top of a small rocky hill at the edge of ancient Mecca, the town below waking, men in the lanes turning to look up.",
  "a light on a hilltop above the town")
b("قریش کے لوگ دوڑے چلے آئے کہ آخر ہوا کیا ہے۔", "p",
  "Crowds of men in cloaks and turbans hurrying through the dusty lanes of ancient Mecca toward a small rocky hill, morning light, dust rising.",
  "crowds hurrying to a hill")
b("مگر اس دن جو بات کہی گئی، اس نے مکہ کو دو حصوں میں بانٹ دیا۔", "a",
  "A dramatic sky over ancient Mecca split between bright sunlight on one side and dark storm clouds on the other, the town below, no people.",
  "a sky split between sun and storm")
b("یہ کہانی ہے کھلی دعوت کی، کوہِ صفا کی، اور ابو لہب کی۔", "a",
  "Golden light on a small rocky hill beside the Kaaba valley of ancient Mecca, wide view, no people.",
  "a small hill in golden light")

# 2 INTRO
scene(chapter="سیرت النبی ﷺ  ·  قسط 8")
b("پچھلی قسط میں ہم نے دیکھا کہ تین سال تک اسلام کی دعوت چپکے چپکے دی گئی، اور دارِ ارقم اسلام کا پہلا مرکز بنا۔", "pl",
  "Inside a lamp-lit room of an old Arabian house: a few men in cloaks seated on the floor in a circle, a soft pure white light at the head of the circle, a closed wooden door.",
  "men seated in a circle by lamp light")
b("آج ہم دیکھیں گے کہ اللہ کے حکم سے یہ دعوت کس طرح کھل کر سامنے آئی، اور مکہ نے اس کا کیا جواب دیا۔", "a",
  "A heavy wooden door of an old Arabian house swinging wide open onto a sunlit lane, bright light pouring in, no people.",
  "a door swinging open to light")

# 3 COMMAND
scene(chapter="اپنے قریبی رشتہ داروں کو خبردار کیجیے")
b("تین سال کی خاموش دعوت کے بعد، اللہ تعالیٰ کی طرف سے نیا حکم آیا۔", "a",
  "Bright white-gold light breaking through clouds above the mountains of Mecca, rays falling on the town below, no people.",
  "light rays over the town")

scene(chapter="وَأَنذِرْ", quran="وَأَنذِرْ عَشِيرَتَكَ الْأَقْرَبِينَ")
b("اللہ تعالیٰ فرماتا ہے: اور اپنے سب سے قریبی رشتہ داروں کو خبردار کیجیے۔", "card",
  "Soft morning sunlight over bare brown mountains, gentle haze, wide calm sky with lots of empty space in the centre for text, no people.")
b("یعنی اب دعوت کا آغاز اپنے خاندان سے، کھل کر کرنا تھا۔", "a",
  "Several old mud-brick houses of one family clan clustered around a shared courtyard in ancient Mecca, warm afternoon light, no people.",
  "family houses around a courtyard")

# 4 FAMILY FEAST
scene(chapter="خاندان کی دعوت")
b("سیرت کی کتابوں میں آتا ہے کہ آپ صلی اللہ علیہ وسلم نے حضرت علی رضی اللہ عنہ سے کھانا تیار کروایا، اور بنو عبدالمطلب کے تقریباً چالیس افراد کو بلایا۔", "p",
  "A boy preparing a simple meal in a courtyard: a large clay pot over a fire, bowls of bread and a jug of milk, warm evening light.",
  "a boy preparing a meal")
b("کھانے کے بعد جب آپ نے بات کرنا چاہی تو ابو لہب نے بات کاٹ دی، اور لوگ اٹھ کر چلے گئے۔", "p",
  "Men in cloaks and turbans rising and leaving a room after a meal, empty bowls on the floor mat, one heavy-set man in a red cloak in the doorway waving his hand dismissively.",
  "men leaving after a meal")
b("آپ نے دوبارہ دعوت کی، اور اس بار فرمایا: میں تمہارے پاس دنیا اور آخرت کی بھلائی لے کر آیا ہوں۔ کون اس کام میں میرا ساتھ دے گا؟", "pl",
  "A room of men in cloaks seated on mats after a meal, all turned toward a soft pure white light at the head of the room, lamp light.",
  "seated men facing a light")
b("سب خاموش رہے۔ پھر سب سے کم عمر، حضرت علی کھڑے ہوئے اور کہا: میں آپ کا ساتھ دوں گا۔", "p",
  "In a room of seated men in cloaks, a boy standing up alone among them, seen from behind, lamp light.",
  "a boy standing up among men")

# 5 SAFA
scene(chapter="کوہِ صفا کی پکار")
b("پھر صحیح بخاری کے مطابق، ایک دن آپ صلی اللہ علیہ وسلم صفا پہاڑی پر چڑھے۔", "l",
  "Morning: a soft pure white light on the rocky slope of a small hill at the edge of ancient Mecca, the Kaaba valley below.",
  "a light climbing a small hill")
b("آپ نے قریش کے قبیلوں کو نام لے لے کر پکارا: اے بنی فہر! اے بنی عدی! یہاں تک کہ سب جمع ہو گئے۔", "pl",
  "Men in cloaks and turbans gathering from every lane at the foot of a small rocky hill, a soft pure white light on the hilltop above them.",
  "crowd gathering below a hilltop")
b("جو خود نہ آ سکا، اس نے اپنا آدمی بھیج دیا کہ دیکھے کیا معاملہ ہے۔ ابو لہب بھی وہاں موجود تھا۔", "p",
  "A large crowd of men in cloaks and turbans at the foot of a small rocky hill, a heavy-set man in a rich red cloak standing at the front with arms crossed.",
  "a crowd, a man in red at the front")
b("آپ نے فرمایا: اگر میں تمہیں بتاؤں کہ اس وادی کے پیچھے گھڑ سواروں کا ایک لشکر ہے جو تم پر حملہ کرنا چاہتا ہے، تو کیا تم میری بات مانو گے؟", "a",
  "View from a hilltop over a desert valley: beyond the low ridge, a distant cloud of dust on the horizon, ancient Mecca below, no people.",
  "a dust cloud beyond the valley")
b("سب نے کہا: ہاں، ہم نے آپ کو ہمیشہ سچا ہی پایا ہے۔", "p",
  "A crowd of men in cloaks and turbans at the foot of a hill, many raising their hands in agreement, morning light.",
  "a crowd raising hands")
b("تب آپ نے فرمایا: تو سنو، میں تمہیں ایک سخت عذاب سے پہلے خبردار کرنے والا ہوں۔", "pl",
  "A soft pure white light on the hilltop shining over the silent crowd below, dramatic morning sky, ancient Mecca in the background.",
  "a light shining over a silent crowd")
b("صحیح بخاری ہی میں ہے کہ آپ نے فرمایا: اے قریش کے لوگو! اپنے آپ کو آگ سے بچا لو، میں اللہ کے سامنے تمہارے کچھ کام نہیں آ سکوں گا۔", "pl",
  "Wide view: a vast crowd at the foot of a small hill under a soft pure white light, their long shadows stretched on the dusty ground.",
  "a vast crowd with long shadows")
b("یہاں تک کہ اپنی بیٹی سے بھی فرمایا: اے فاطمہ! میرے مال میں سے جو چاہو مانگ لو، مگر اللہ کے سامنے میں تمہارے کچھ کام نہیں آ سکوں گا۔", "a",
  "Close-up: an open wooden chest with a few coins and folded plain cloth inside, warm light, no people.",
  "an open wooden chest")

# 6 ABU LAHAB
scene(chapter="ابو لہب")
b("یہ سن کر ابو لہب، جو آپ کا سگا چچا تھا، غصے سے بولا: تم ہلاک ہو جاؤ! کیا تم نے ہمیں اسی لیے جمع کیا تھا؟", "p",
  "A heavy-set man in a rich red cloak at the front of a crowd, his arm raised angrily toward the hilltop, dust in the air.",
  "an angry man in a red cloak")
b("اور لوگ منہ موڑ کر واپس چلے گئے۔", "p",
  "A crowd of men in cloaks walking away from a small rocky hill, backs turned, dust rising, late morning light.",
  "a crowd walking away")
b("ابو لہب کا اصل نام عبدالعزیٰ تھا۔ وہ مکہ کا مالدار سردار تھا، اور آپ کا پڑوسی بھی۔", "a",
  "A large rich house with a heavy carved wooden door in ancient Mecca, right next to a much simpler house, afternoon light, no people.",
  "a rich house beside a simple one")
b("تب اللہ تعالیٰ نے ابو لہب کے بارے میں پوری ایک سورۃ نازل فرمائی۔", "a",
  "Beams of brilliant light streaming down from parting clouds over the Mecca valley, no people.",
  "light beams through clouds")

scene(chapter="سورۃ المسد", quran="تَبَّتْ يَدَا أَبِي لَهَبٍ وَتَبَّ ۝ مَا أَغْنَىٰ عَنْهُ مَالُهُ وَمَا كَسَبَ")
b("اللہ تعالیٰ فرماتا ہے: ابو لہب کے دونوں ہاتھ ٹوٹ جائیں، اور وہ برباد ہو گیا۔ نہ اس کا مال اس کے کام آیا، اور نہ وہ جو اس نے کمایا۔", "card",
  "Dark red sunset over bare desert mountains, gentle haze, wide calm sky with lots of empty space in the centre for text, no people.")

scene(chapter="سورۃ المسد", quran="سَيَصْلَىٰ نَارًا ذَاتَ لَهَبٍ ۝ وَامْرَأَتُهُ حَمَّالَةَ الْحَطَبِ ۝ فِي جِيدِهَا حَبْلٌ مِّن مَّسَدٍ")
b("وہ جلد بھڑکتی ہوئی آگ میں جائے گا، اور اس کی بیوی بھی، جو لکڑیاں ڈھونے والی ہے۔ اس کی گردن میں مونج کی بٹی ہوئی رسی ہوگی۔", "card",
  "Dusk over dark desert mountains, deep orange glow on the horizon, wide calm sky with lots of empty space in the centre for text, no people.")
b("مفسرین لکھتے ہیں کہ اس کی بیوی ام جمیل آپ کے راستے میں کانٹے بچھایا کرتی تھی۔", "a",
  "A narrow dusty lane of ancient Mecca at night, dry thorny branches scattered across the path, no people.",
  "thorns scattered on a lane")
b("سوچیے، قرآن نے پہلے ہی بتا دیا کہ ابو لہب ایمان نہیں لائے گا۔ وہ اس کے بعد برسوں زندہ رہا، مگر کبھی ایمان نہ لایا۔ یہ قرآن کی سچائی کی ایک بڑی دلیل ہے۔", "a",
  "An old hourglass on a stone ledge with its sand running out, desert sunset behind it, no people.",
  "an hourglass running out")

# 7 OPPOSITION
scene(chapter="قریش کی مخالفت")
b("اب قریش کھل کر مخالفت پر اتر آئے۔ کوئی آپ کو جادوگر کہتا، کوئی شاعر، اور کوئی دیوانہ۔", "p",
  "Groups of men in cloaks and turbans gathered in a corner of a dusty marketplace in ancient Mecca, pointing and whispering, hostile mood.",
  "men whispering and pointing")
b("مگر آپ صلی اللہ علیہ وسلم صبر سے اللہ کا پیغام پہنچاتے رہے، اور لوگ ایک ایک کر کے اسلام میں آتے رہے۔", "pl",
  "A soft pure white light moving calmly through a crowded lane of ancient Mecca, people stepping aside, warm daylight.",
  "a light moving through a crowded lane")
b("ابنِ اسحاق کے مطابق، قریش کے سردار ابو طالب کے پاس گئے اور کہا: آپ کا بھتیجا ہمارے معبودوں کو برا کہتا ہے، اسے روکیے، یا اسے ہمارے حوالے کر دیجیے۔", "p",
  "Several stern men in rich cloaks and turbans standing before an elderly seated man in a courtyard, one of them gesturing angrily.",
  "stern men before an old man")
b("ابو طالب نے نرمی سے بات کر کے انہیں واپس بھیج دیا۔", "p",
  "An elderly man in a cloak raising a calm hand, the stern visitors turning to leave through a courtyard gate.",
  "visitors leaving through a gate")
b("کچھ عرصے بعد وہ پھر آئے، اس بار دھمکی کے ساتھ: یا اسے روکیے، یا پھر ہم دونوں میں سے ایک فریق ختم ہو جائے گا۔", "p",
  "The same stern men in rich cloaks crowding around the elderly man in his courtyard at dusk, fists clenched, threatening.",
  "men threatening an old man at dusk")

# 8 SUN AND MOON
scene(chapter="سورج اور چاند")
b("ابو طالب پریشان ہو گئے۔ انہوں نے آپ کو بلایا اور کہا: بھتیجے، مجھ پر اتنا بوجھ نہ ڈالو جو میں اٹھا نہ سکوں۔", "pl",
  "An elderly man in a cloak sitting worried in a dim room, a soft pure white light before him, lamp light.",
  "a worried old man in a dim room")
b("آپ صلی اللہ علیہ وسلم نے فرمایا: چچا جان! اللہ کی قسم، اگر یہ لوگ میرے داہنے ہاتھ پر سورج اور بائیں ہاتھ پر چاند بھی رکھ دیں،", "a",
  "A bright sun and a full moon facing each other in a dramatic twilight sky above the desert mountains of Mecca, no people.",
  "sun and moon in one sky")
b("کہ میں یہ کام چھوڑ دوں، تب بھی نہیں چھوڑوں گا، یہاں تک کہ اللہ اسے غالب کر دے، یا میں اسی راہ میں جان دے دوں۔", "l",
  "A soft pure white light standing firm in a lamp-lit room, glowing stronger, the shadows in the room retreating.",
  "a light glowing stronger")
b("یہ سن کر ابو طالب کا دل بھر آیا۔ انہوں نے کہا: بھتیجے، جاؤ، جو چاہو کہو۔ اللہ کی قسم، میں تمہیں کبھی کسی کے حوالے نہیں کروں گا۔", "pl",
  "An elderly man in a cloak standing with his hand on his heart before a soft pure white light, warm lamp light, a promise.",
  "an old man with hand on heart")

# 9 LESSON
scene(chapter="ہمارے لیے سبق")
b("صفا کی پکار ہمیں سکھاتی ہے کہ سچ کہنے والے کی سب سے بڑی طاقت اس کا کردار ہے۔ پہلے لوگوں نے مانا کہ آپ ہمیشہ سچ بولتے ہیں، پھر آپ نے انہیں حق کی طرف بلایا۔", "a",
  "A small rocky hill at golden hour under a clear sky, calm and strong, no people.",
  "a small hill at golden hour")
b("اور حق کی راہ میں مخالفت آئے، تب بھی اپنا اصول نہیں چھوڑنا چاہیے۔", "a",
  "A lone palm tree standing firm in a strong desert wind, sand blowing around it, sunset, no people.",
  "a palm tree in desert wind")

# 10 OUTRO
scene()
b("اگلی قسط میں: کمزور مسلمانوں پر ظلم، حضرت بلال کی احد احد کی صدا، اور اسلام کی پہلی شہید۔", "a",
  "Hot midday sun over burning desert sand outside Mecca, a heavy flat rock lying on the sand, shimmering heat, no people.",
  "a heavy rock on hot sand")
b("اگر یہ ویڈیو آپ کو اچھی لگی تو لائک اور شیئر کریں، اور سیرت النبی کی اگلی قسط کے لیے Islami Waqiat کو Subscribe کریں۔", "a",
  f"At sunset, warm golden light: {KAABA}, low mud-brick houses around, bare brown mountains.",
  "the Kaaba at sunset")

TITLE = "کوہِ صفا کی پکار اور کھلی دعوت | سیرت النبی ﷺ قسط 8 | Islami Waqiat"
DESC = "سیرت النبی ﷺ سیریز کی آٹھویں قسط: قریبی رشتہ داروں کو دعوت کا حکم، بنو عبدالمطلب کی دعوت، کوہِ صفا کی پکار، ابو لہب اور سورۃ المسد، قریش کی مخالفت، اور ابو طالب سے آپ ﷺ کا تاریخی جواب۔\n\nحوالہ جات: قرآن مجید، سورۃ الشعراء، سورۃ المسد؛ صحیح بخاری؛ سیرت ابنِ ہشام (ابنِ اسحاق)۔\n\nThe call from Mount Safa and the open invitation to Islam. Seerah series, episode 8.\n\n#Seerah #IslamicHistory #ProphetMuhammad #Safa #IslamiWaqiat"
TAGS = ["seerah", "islamic history", "mount safa", "abu lahab", "surah masad", "abu talib", "open dawah", "islami waqiat", "urdu islamic story", "سیرت النبی", "کوہ صفا", "ابو لہب"]
MDHEAD = "Ep8 Koh-e-Safa ki pukar + khuli dawat"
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
