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
b("مکہ میں تلواریں نکل آئی تھیں۔ قریش کے قبیلے ایک پتھر کی خاطر ایک دوسرے کا خون بہانے کو تیار تھے۔", "p",
  "Close-up: several men's hands in robe sleeves gripping the hilts of half-drawn swords, tense, in the dusty shade of a courtyard in ancient Mecca, harsh light.",
  "hands gripping half-drawn swords")
b("یہ پتھر تھا حجرِ اسود، اور ہر قبیلہ چاہتا تھا کہ اسے اپنی جگہ رکھنے کی عزت صرف اسی کو ملے۔", "a",
  "Close-up: a smooth dark black oval stone resting on a low stone ledge in the dust, soft light falling on it, no people.",
  "a smooth black stone on a ledge")
b("پھر ایک شخص آیا، اور سب نے ایک آواز ہو کر کہا: یہ الامین ہیں، ہم ان کے فیصلے پر راضی ہیں۔", "pl",
  "Early morning in the open sanctuary courtyard of ancient Mecca: a crowd of men in cloaks and turbans seen from behind, all turning toward a tall soft pure white light entering through a gateway.",
  "a crowd turning toward a light at a gateway")
b("یہ کہانی ہے خانہ کعبہ کی تعمیرِ نو کی، اور اُس دانائی کی جس نے مکہ کو خون خرابے سے بچا لیا۔", "a",
  f"Golden morning light: {KAABA}, low mud-brick houses around, bare brown mountains.",
  "the Kaaba at morning")

# 2 INTRO
scene(chapter="سیرت النبی ﷺ  ·  قسط 5")
b("پچھلی قسط میں ہم نے دیکھا کہ پچیس سال کی عمر میں آپ صلی اللہ علیہ وسلم کا نکاح حضرت خدیجہ رضی اللہ عنہا سے ہوا۔", "a",
  "The lamp-lit courtyard of a large mud-brick house at night after a wedding: guests' sandals by the door, oil lamps on the walls, a simple meal of dates and bread laid on mats, no people.",
  "a lamp-lit wedding courtyard")
b("آج کی قسط میں ہم آپ کی زندگی کے اگلے دس سال دیکھیں گے، پچیس سے پینتیس سال کی عمر تک۔", "a",
  "The Mecca valley seen from a hill as the sun moves across the sky, long sweeping shadows over mud-brick houses and bare brown mountains, passing time, no people.",
  "shadows moving over a desert town")

# 3 ZAYD
scene(chapter="زید بن حارثہ")
b("حضرت خدیجہ کے بھتیجے حکیم بن حزام نے انہیں ایک نوجوان غلام تحفے میں دیا، جس کا نام زید بن حارثہ تھا۔", "p",
  "The doorway of a rich house in ancient Mecca: a well-dressed man in a fine cloak presenting a young man in a plain rough robe and turban, seen from the side, afternoon light.",
  "a young man presented at a doorway")
b("زید بچپن میں ایک حملے کے دوران اپنے گھر والوں سے بچھڑ گئے تھے، اور غلام بنا کر بیچ دیے گئے تھے۔", "p",
  "Night in the desert: horsemen in robes riding away fast from a camp of black tents, dust and torch light, a small child's sandal left behind in the sand in the foreground.",
  "raiders riding away from a camp at night")
b("حضرت خدیجہ نے زید کو آپ صلی اللہ علیہ وسلم کے حوالے کر دیا، اور آپ نے انہیں بیٹوں جیسی محبت دی۔", "pl",
  "Inside a warm mud-brick home: a young man in a plain robe and turban sitting on a mat eating bread, a soft pure white light beside him sharing the food, lamp light.",
  "a young man sharing a meal by a light")
b("ادھر زید کے والد حارثہ بیٹے کی جدائی میں روتے پھرتے رہے۔ آخر انہیں خبر ملی کہ زید مکہ میں ہیں۔", "p",
  "An older man in a travel-worn robe and turban sitting alone on a rock in the desert at dusk, head bowed in grief, his camel resting beside him.",
  "a grieving father in the desert")
b("وہ اپنے بھائی کعب کے ساتھ فدیہ لے کر مکہ آئے، اور درخواست کی کہ ہمارا بیٹا ہمیں لوٹا دیں۔", "p",
  "Two older men in travel robes and turbans standing at the doorway of a house in ancient Mecca, one holding out a heavy leather purse, seen from the side.",
  "two men offering a purse at a door")
b("آپ نے فرمایا: زید کو بلا کر اسے اختیار دے دو۔ اگر وہ تمہیں چنے تو اسے بغیر فدیہ کے لے جاؤ۔", "pl",
  "Inside a courtyard: the two older travelers facing a tall soft pure white light, and a young man in a plain robe standing between them, calm afternoon light.",
  "a young man standing between two sides")
b("زید نے کہا: میں ان کے مقابلے میں کسی کو نہیں چنوں گا، آپ ہی میرے لیے باپ بھی ہیں اور چچا بھی۔", "pl",
  "The young man in a plain robe stepping to stand close beside the tall soft pure white light, the two older travelers watching in surprise, warm light.",
  "a young man choosing to stand beside a light")
b("آپ زید کو کعبہ کے پاس لے گئے، اور قریش کے سامنے اعلان فرمایا کہ زید میرا بیٹا ہے۔", "pl",
  f"Near {KAABA}: men in cloaks and turbans gathered and listening, a tall soft pure white light and a young man in a plain robe standing together before them, seen from behind.",
  "an announcement near the Kaaba")
b("یہ اسلام سے پہلے کا دستور تھا۔ بعد میں قرآن نے منہ بولا بیٹا بنانے کا حکم بدل دیا، اور زید پھر زید بن حارثہ ہی کہلائے۔", "a",
  "Close-up: an old reed pen resting beside a blank sheet of parchment on a wooden stand, soft morning light, no writing, no people.",
  "a reed pen beside blank parchment")
b("زید کے والد اور چچا کا دل مطمئن ہو گیا، اور وہ خوشی خوشی واپس لوٹ گئے۔", "p",
  "Two older men in travel robes and turbans riding camels away from Mecca at sunset, one looking back over his shoulder, calm and content.",
  "two riders leaving at sunset")

# 4 ALI
scene(chapter="حضرت علی رضی اللہ عنہ")
b("انہی برسوں میں مکہ میں سخت قحط پڑا، اور ابو طالب کے لیے بڑے گھرانے کا خرچ اٹھانا مشکل ہو گیا۔", "a",
  "Cracked dry earth and an empty dried-up well outside ancient Mecca, a few withered date palms, harsh sun, no people.",
  "dry cracked earth and an empty well")
b("آپ نے اپنے چچا عباس سے فرمایا: آئیں، ابو طالب کا بوجھ ہلکا کریں۔", "pl",
  "A narrow lane of ancient Mecca: a soft pure white light walking beside a well-dressed man in a fine cloak and turban, seen from behind, afternoon light.",
  "a light walking beside a man in a lane")
b("عباس نے جعفر کو اپنے ساتھ لیا، اور آپ علی کو اپنے گھر لے آئے۔ علی آپ ہی کے گھر میں پلے بڑھے۔", "pl",
  "The doorway of a mud-brick house: a small boy in a simple robe holding the side of a soft pure white light as they walk inside together, warm evening light.",
  "a small boy entering a home with a light")

# 5 KAABA
scene(chapter="خانہ کعبہ کی حالت")
b("اب آپ کی عمر پینتیس سال تھی۔ اس وقت خانہ کعبہ کی دیواریں قد آدم سے کچھ ہی اونچی تھیں، اور اس پر چھت نہیں تھی۔", "a",
  "The ancient Kaaba before its rebuilding: a low roofless cube enclosure of rough stacked stones, only a little taller than a man, open to the sky, in the middle of the Mecca valley, no people.",
  "a low roofless stone enclosure")
b("پھر ایک زوردار سیلاب آیا، جس نے کعبہ کی دیواروں کو کمزور کر دیا۔", "a",
  "Muddy flood water rushing through the Mecca valley around the low roofless stone walls of the ancient Kaaba, cracked stones, dark stormy sky, no people.",
  "a flood around low stone walls")
b("قریش نے فیصلہ کیا کہ کعبہ کو گرا کر نئے سرے سے بنایا جائے، اور اس پر چھت ڈالی جائے۔", "p",
  "Quraysh elders in cloaks and turbans standing in a circle beside the damaged low stone walls of the ancient Kaaba, one pointing upward, seen from behind.",
  "elders discussing beside damaged walls")
b("انہی دنوں جدہ کے ساحل پر ایک رومی تاجر کا جہاز ٹوٹ گیا۔ قریش نے اس کی لکڑی لے لی، اور ایک ماہر بڑھئی کو بھی کام پر لگایا۔", "p",
  "The wreck of an old wooden sailing ship broken on the rocky shore of the Red Sea, men in robes carrying long wooden planks and beams away on camels.",
  "men carrying planks from a shipwreck")

# 6 HALAL
scene(chapter="صرف حلال مال")
b("قریش نے اعلان کیا: کعبہ کی تعمیر میں صرف پاک اور حلال کمائی لگے گی۔", "p",
  "Close-up: men's hands in robe sleeves placing clean silver coins one by one into a large wooden collection chest, lamp light.",
  "hands placing coins into a chest")
b("نہ سود کا پیسہ، نہ ظلم سے چھینا ہوا مال، اور نہ کوئی حرام کمائی۔", "p",
  "Close-up: a firm hand pushing back a purse of coins being offered by another hand, a clear refusing gesture, harsh shadow.",
  "a hand refusing a purse")
b("جاہلیت کے دور میں بھی وہ جانتے تھے کہ اللہ کے گھر میں صرف پاک مال لگنا چاہیے۔", "a",
  "A beam of morning light falling on a small heap of clean shining silver coins on a plain stone, no people.",
  "clean coins in a beam of light")

# 7 REBUILD
scene(chapter="تعمیرِ نو")
b("مگر کعبہ کو گرانے سے سب ڈر رہے تھے۔ کوئی پہلا پتھر ہٹانے کی ہمت نہیں کر رہا تھا۔", "p",
  "Men in cloaks standing hesitantly at a distance from the low stone walls of the ancient Kaaba, holding pickaxes but not moving, seen from behind.",
  "men hesitating with tools")
b("آخر ولید بن مغیرہ نے کدال اٹھائی اور کہا: اے اللہ! ہمارا ارادہ صرف بھلائی کا ہے۔ پھر اس نے دیوار کا کچھ حصہ گرایا۔", "p",
  "Close-up: a man's hands in a fine cloak sleeve swinging an old iron pickaxe against a rough stone wall, dust and small stones flying.",
  "a pickaxe striking a stone wall")
b("لوگوں نے ایک رات انتظار کیا کہ کہیں کوئی آفت تو نہیں آتی۔ صبح سب خیریت تھی، تو سب نے مل کر گرانا شروع کیا۔", "p",
  "Dawn over the Mecca valley: many men in robes with pickaxes and baskets starting work around the low partly demolished stone walls of the ancient Kaaba, dust in golden light.",
  "many men starting work at dawn")
b("کھودتے کھودتے وہ حضرت ابراہیم علیہ السلام کی بنیادوں تک پہنچ گئے، جو اونٹ کے کوہان جیسے بڑے بڑے سبز پتھروں کی تھیں۔", "a",
  "Close-up: huge rounded greenish foundation stones tightly locked together deep in freshly dug earth, shaped like the humps of camels, dust settling, no people.",
  "huge green foundation stones")
b("قریش کے ہر قبیلے نے دیوار کا ایک حصہ اپنے ذمے لیا، اور تعمیر شروع ہو گئی۔", "p",
  "Wide shot: groups of men in robes building the walls of a cube-shaped structure with alternating layers of grey stone and wooden beams, baskets and ropes, morning light.",
  "groups of men building stone walls")
b("صحیح بخاری میں ہے کہ نبی کریم صلی اللہ علیہ وسلم بھی اپنے چچا عباس کے ساتھ کندھوں پر پتھر اٹھا اٹھا کر لاتے رہے۔", "pl",
  "A rocky path down into the Mecca valley: an older man in a cloak carrying a large stone on his shoulder, and a soft pure white light beside him with a large stone lifted at its side, both heading toward the building site.",
  "stones being carried down a path")
b("مال کم پڑ گیا، اس لیے پوری بنیادوں پر تعمیر نہ ہو سکی۔ ایک حصہ باہر چھوڑ دیا گیا، جسے آج حطیم کہتے ہیں۔", "a",
  "A low curved semicircular stone wall standing on one side of the new cube walls of the Kaaba, an open space between them, morning light, no people.",
  "a low curved wall beside the Kaaba")
b("اور دروازہ زمین سے اونچا رکھا گیا، تاکہ وہ جسے چاہیں اندر جانے دیں، اور جسے چاہیں روک دیں۔ یہ بات بھی صحیح بخاری میں ہے۔", "a",
  "Close-up: a small plain wooden door set high in a new stone wall well above the ground, a wooden ladder leaning nearby, no people.",
  "a high door in a stone wall")

# 8 STONE
scene(chapter="حجرِ اسود کا جھگڑا")
b("جب دیواریں اس جگہ تک پہنچیں جہاں حجرِ اسود رکھنا تھا، تو جھگڑا شروع ہو گیا۔", "p",
  "Men in cloaks and turbans arguing loudly beside a half-built stone and wood wall, hands raised, a smooth black stone resting on the ground between them, seen from behind and the side.",
  "men arguing over a black stone")
b("ہر قبیلہ کہتا: یہ عزت ہمیں ملے گی۔ چار پانچ راتیں یہ جھگڑا چلتا رہا۔", "a",
  "Night over the half-built walls of the Kaaba, separate groups of torches burning far apart across the courtyard, tense shadows, a thin moon, no people visible.",
  "separate torches at night by half-built walls")
b("بنو عبدالدار نے خون سے بھرا ایک پیالہ منگوایا، اور بنو عدی کے ساتھ اس میں ہاتھ ڈال کر مرنے مارنے کی قسم کھائی۔", "p",
  "Close-up: men's hands in robe sleeves dipped into a large clay bowl of dark red liquid, a grim oath, torch light.",
  "hands dipped in a bowl, a grim oath")
b("تب قریش کے سب سے بوڑھے شخص ابو اُمیہ بن مغیرہ نے کہا: کل صبح جو شخص سب سے پہلے مسجدِ حرام کے اس دروازے سے داخل ہو، وہ فیصلہ کرے گا۔", "p",
  "An elderly man in a cloak and turban leaning on a walking staff and raising it toward a stone gateway, men listening around him, torch light.",
  "an old man pointing his staff at a gateway")
b("سب مان گئے۔ اگلی صبح سب کی نظریں اسی دروازے پر لگی تھیں۔", "p",
  "Dawn: a crowd of men in cloaks seen from behind, all staring silently at an empty stone gateway, soft blue morning light.",
  "a crowd watching an empty gateway")
b("اور سب سے پہلے داخل ہونے والے تھے: محمد صلی اللہ علیہ وسلم۔", "l",
  "A soft pure white light stepping through a stone gateway in early dawn, golden rays streaming in behind it, dust glowing in the air.",
  "a light entering through a gateway")
b("سب خوش ہو کر بولے: یہ الامین ہیں، ہم ان کے فیصلے پر راضی ہیں۔", "pl",
  "Men in cloaks and turbans seen from behind raising their hands in relief and welcome toward a tall soft pure white light standing in the gateway, morning light.",
  "men welcoming a light with raised hands")

# 9 WISDOM
scene(chapter="الامین کا فیصلہ")
b("آپ نے فرمایا: ایک چادر لاؤ۔ پھر آپ نے حجرِ اسود اٹھا کر اس چادر کے بیچ میں رکھ دیا۔", "pl",
  "Close-up: a smooth black stone being placed in the centre of a plain cloak spread on the ground, a soft pure white light right beside it, men's feet in sandals around the edges.",
  "a black stone placed on a cloak")
b("پھر فرمایا: ہر قبیلے کا سردار چادر کا ایک کنارہ پکڑ لے، اور سب مل کر اسے اٹھائیں۔", "p",
  "Several men in cloaks and turbans each holding one edge of a plain cloak and lifting it together, the smooth black stone resting in its centre, seen from the side.",
  "men lifting a cloak together")
b("جب چادر اپنی جگہ تک پہنچ گئی، تو آپ نے اپنے مبارک ہاتھوں سے حجرِ اسود اٹھا کر دیوار میں لگا دیا۔", "pl",
  "Close-up: the smooth black stone set into the corner of a new stone wall, a soft pure white light right beside it, men's hands lowering the empty cloak below.",
  "a black stone set into a wall corner")
b("یوں ایک لمحے میں وہ جھگڑا ختم ہو گیا جو خون خرابے تک پہنچ سکتا تھا، اور ہر قبیلے کو عزت مل گئی۔", "p",
  "Close-up: men's hands sliding swords back into their sheaths, calm warm light.",
  "swords going back into sheaths")
b("پھر تعمیر مکمل ہوئی، اور کعبہ پہلے سے کہیں اونچا بنا، اور اس پر چھت بھی ڈال دی گئی۔", "a",
  f"Golden afternoon light: {KAABA}, standing tall and newly finished, low mud-brick houses around, bare brown mountains.",
  "the finished Kaaba")

# 10 LESSON
scene(chapter="ہمارے لیے سبق")
b("اس واقعے سے پتا چلتا ہے کہ نبوت سے پہلے ہی پورا مکہ آپ کی امانت اور انصاف پر متفق تھا۔", "pl",
  f"Quraysh elders in rich cloaks and turbans seen from behind, standing respectfully around a tall soft pure white light near {KAABA}, late afternoon light.",
  "elders standing around a light near the Kaaba")
b("ہمارے لیے سبق یہ ہے: جھگڑے کو بڑھانا نہیں، بلکہ حکمت سے ایسا حل نکالنا جس میں سب کی عزت رہے۔", "p",
  "Close-up: four hands holding the four corners of one cloth together, lifting evenly, warm light.",
  "four hands holding one cloth")
b("اور یہ کہ اللہ کے کام میں صرف حلال اور پاک مال لگانا چاہیے۔", "a",
  "Close-up: clean silver coins shining in a beam of morning light on a plain wooden table, no people.",
  "clean coins in morning light")

# 11 OUTRO
scene()
b("اگلی قسط میں: غارِ حرا، پہلی وحی، اور وہ رات جب نبوت کا آغاز ہوا۔", "l",
  "Night: the dark rocky peak of a tall mountain near Mecca under bright stars, a tiny cave opening near the top with a faint soft pure white light inside.",
  "a mountain cave at night")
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
  "title": "کعبہ کی تعمیر اور حجرِ اسود کا فیصلہ | سیرت النبی ﷺ قسط 5 | Islami Waqiat",
  "description": "سیرت النبی ﷺ سیریز کی پانچویں قسط: حضرت زید بن حارثہ کا واقعہ، حضرت علی کی کفالت، خانہ کعبہ کی تعمیرِ نو، حلال مال کی شرط، حطیم، اور حجرِ اسود کا جھگڑا جسے الامین نے حکمت سے ختم کیا۔\n\nحوالہ جات: صحیح بخاری؛ سیرت ابنِ ہشام (ابنِ اسحاق)؛ طبقات ابنِ سعد۔\n\nZayd ibn Harithah, the rebuilding of the Kaaba and how Al-Amin ﷺ settled the Black Stone dispute. Seerah series, episode 5.\n\n#Seerah #IslamicHistory #ProphetMuhammad #Kaaba #IslamiWaqiat",
  "tags": ["seerah", "islamic history", "kaaba rebuilding", "black stone", "hajar e aswad", "zayd ibn harithah", "al amin", "islami waqiat", "urdu islamic story", "سیرت النبی", "حجر اسود", "تعمیر کعبہ"],
  "scenes": []
}
md = ["# Ep5 Kaaba ki tameer + Hajr-e-Aswad: image prompts\n",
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
