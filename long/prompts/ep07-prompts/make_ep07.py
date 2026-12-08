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
b("غارِ حرا کی اُس رات کے بعد، آسمان سے آنے والا پیغام اچانک رک گیا۔", "l",
  "Night: the mouth of a small cave near the top of a dark rocky mountain near Mecca, silent and empty, only a faint fading pure white glow inside, stars above.",
  "an empty cave at night")
b("دن گزرتے گئے، اور آپ صلی اللہ علیہ وسلم کا دل بےچین رہنے لگا۔", "l",
  "Dusk: a soft pure white light alone on a high rocky ridge, looking out over the wide empty valley of Mecca, long shadows, a lonely waiting mood.",
  "a light alone on a ridge at dusk")
b("پھر ایک دن آسمان نے دوبارہ پکارا، اور ایک ایسی دعوت شروع ہوئی جو پہلے چپکے چپکے پھیلی، گھر گھر، دل دل۔", "a",
  "Dusk over ancient Mecca: warm lamp light appearing one by one in the small windows of low mud-brick houses along quiet lanes, no people.",
  "lamps lighting up house by house")
b("یہ کہانی ہے وحی کے دوبارہ آنے کی، اور اُن خوش نصیبوں کی جو سب سے پہلے ایمان لائے۔", "a",
  "Golden dawn rising over the Mecca valley and its bare brown mountains, soft haze, hopeful, no people.",
  "golden dawn over the valley")

# 2 INTRO
scene(chapter="سیرت النبی ﷺ  ·  قسط 7")
b("پچھلی قسط میں ہم نے دیکھا کہ غارِ حرا میں پہلی وحی اتری، اور ورقہ بن نوفل نے گواہی دی کہ یہ وہی فرشتہ ہے جو حضرت موسیٰ علیہ السلام پر آیا تھا۔", "p",
  "An old man with a long white beard seated on cushions in a lamp-lit room of an old Arabian house, an old closed book beside him.",
  "an old man with an old book")
b("آج ہم دیکھیں گے کہ وحی دوبارہ کیسے آئی، اور اسلام کی دعوت پہلے تین سال کس طرح خاموشی سے پھیلی۔", "a",
  "A narrow lane of ancient Mecca at night, one wooden door slightly open with warm lamp light spilling onto the dust, no people.",
  "a half-open lit door at night")

# 3 PAUSE
scene(chapter="وحی کا رک جانا")
b("صحیح بخاری کے مطابق، اس کے کچھ ہی عرصے بعد ورقہ بن نوفل کا انتقال ہو گیا، اور وحی کا سلسلہ کچھ عرصے کے لیے رک گیا۔", "a",
  "An old clay oil lamp burning out on a wooden shelf beside a closed old book, a thin trail of smoke rising, dim room, no people.",
  "an oil lamp going out")
b("اس وقفے کو فترتِ وحی کہا جاتا ہے۔ آپ صلی اللہ علیہ وسلم کو اس کا بہت غم تھا، اور آپ وحی کا انتظار کرتے رہتے۔", "l",
  "Sunset: a soft pure white light on a rocky mountain path above Mecca, the wide empty sky above it, a mood of waiting.",
  "a light waiting on a mountain path")
b("یہ وقفہ بھی اللہ کی حکمت تھی، تاکہ پہلی وحی کا خوف ختم ہو جائے، اور دل اگلے پیغام کے لیے پوری طرح تیار ہو جائے۔", "a",
  "Calm still morning in a desert valley, a gentle breeze lifting fine sand, first sunlight touching the mountain peaks, peaceful, no people.",
  "a calm desert morning")

# 4 RETURN
scene(chapter="مجھے کمبل اوڑھا دو")
b("صحیح بخاری میں حضرت جابر رضی اللہ عنہ روایت کرتے ہیں کہ ایک دن آپ صلی اللہ علیہ وسلم چل رہے تھے کہ آسمان سے ایک آواز سنی۔", "l",
  "Midday: a soft pure white light on a dusty path through a rocky valley near Mecca, the wide bright sky above, as if a sound is coming from the sky.",
  "a light on a valley path, sky above")
b("آپ نے نظر اٹھائی تو وہی فرشتہ دیکھا جو غارِ حرا میں آیا تھا، آسمان اور زمین کے درمیان ایک کرسی پر بیٹھا ہوا۔", "l",
  "An immense brilliant white-gold light filling the whole sky between the earth and the clouds above a rocky desert valley, so vast it covers the horizon, no shape, no figure, no wings.",
  "vast light filling the sky", type="light")
b("آپ پر خوف طاری ہو گیا۔ آپ گھر لوٹے اور فرمایا: مجھے کمبل اوڑھا دو، مجھے کمبل اوڑھا دو۔", "l",
  "A simple lamp-lit room of an old Arabian house: a thick folded woolen blanket on a low bed, a soft pure white light resting beside it, calm night.",
  "a woolen blanket in a lamp-lit room")
b("تب اللہ تعالیٰ نے سورۃ المدثر کی پہلی آیات نازل فرمائیں۔", "a",
  "Brilliant beams of light streaming down from parting clouds over the Mecca valley at dawn, no people.",
  "light beams through clouds")

# 5 QURAN
scene(chapter="يَا أَيُّهَا الْمُدَّثِّرُ", quran="يَا أَيُّهَا الْمُدَّثِّرُ ۝ قُمْ فَأَنذِرْ ۝ وَرَبَّكَ فَكَبِّرْ ۝ وَثِيَابَكَ فَطَهِّرْ ۝ وَالرُّجْزَ فَاهْجُرْ")
b("اللہ تعالیٰ فرماتا ہے: اے کپڑا اوڑھنے والے! اٹھیے اور لوگوں کو خبردار کیجیے، اور اپنے رب کی بڑائی بیان کیجیے، اور اپنے کپڑے پاک رکھیے، اور گندگی، یعنی بتوں سے، دور رہیے۔", "card",
  "Soft golden sunrise over dark desert mountains, gentle haze, wide calm sky with lots of empty space in the centre for text, no people.")
b("یعنی اب صرف عبادت کا وقت نہیں تھا۔ اب اٹھنے کا، اور لوگوں تک اللہ کا پیغام پہنچانے کا وقت آ گیا تھا۔", "l",
  "Sunrise: a soft pure white light standing on a hilltop, looking down over the waking town of ancient Mecca, the sun rising behind.",
  "a light on a hilltop over the town")
b("صحیح بخاری کے مطابق، اس کے بعد وحی لگاتار آنے لگی۔", "l",
  "Night sky over the Mecca mountains full of bright stars, gentle streams of white-gold light falling softly toward one small house below.",
  "streams of light falling on a house")

# 6 SECRET DAWAT
scene(chapter="خاموش دعوت")
b("مکہ کے لوگ بتوں کے پجاری تھے، اور اپنے باپ دادا کے دین پر سختی سے جمے ہوئے تھے۔ اس لیے دعوت کا آغاز خاموشی سے ہوا۔", "a",
  "Crude carved stone idols in a dusty courtyard of ancient Mecca at dusk, long dark shadows, cold and lifeless, no people.",
  "stone idols at dusk")
b("سیرت ابنِ ہشام کے مطابق، تقریباً تین سال تک آپ صلی اللہ علیہ وسلم صرف اُن لوگوں کو دعوت دیتے رہے جن پر آپ کو بھروسہ تھا۔", "pl",
  "A man in a plain cloak sitting and listening closely in a dim lamp-lit room of an old Arabian house, a soft pure white light glowing across from him, quiet trust.",
  "a man listening by lamp light")

# 7 FIRST BELIEVERS
scene(chapter="سب سے پہلے ایمان لانے والے")
b("سب سے پہلے ایمان لانے والی آپ کی زوجہ، حضرت خدیجہ رضی اللہ عنہا تھیں۔ انہوں نے ذرا بھی دیر نہیں کی۔", "p",
  "A woman in a long dark robe and head covering, seen from behind, standing in the lamp-lit doorway of an old Arabian house at night, calm and steadfast.",
  "a woman in a lit doorway")
b("انہوں نے اپنا دل، اپنا مال اور اپنا ساتھ، سب کچھ اللہ کے دین کے لیے پیش کر دیا۔", "p",
  "Close-up: a woman's hands in long dark sleeves placing a small leather pouch of coins on a wooden table, warm lamp light.",
  "hands giving a coin pouch")
b("بچوں میں سب سے پہلے حضرت علی رضی اللہ عنہ ایمان لائے، جو اُس وقت تقریباً دس سال کے تھے اور آپ ہی کے گھر میں رہتے تھے۔", "p",
  "A boy of about ten in a simple tunic, seen from behind, standing in the courtyard of an old Arabian house in morning light.",
  "a boy in a courtyard")
b("آزاد کیے ہوئے غلاموں میں سب سے پہلے حضرت زید بن حارثہ رضی اللہ عنہ ایمان لائے، جنہیں آپ نے اپنا بیٹا بنا رکھا تھا۔", "p",
  "A young man in a plain cloak, seen from behind, standing at the gate of an old Arabian house, warm afternoon light.",
  "a young man at a gate")
b("اور آزاد مردوں میں سب سے پہلے آپ کے پرانے دوست، حضرت ابو بکر صدیق رضی اللہ عنہ ایمان لائے۔", "p",
  "A dignified man in a fine cloak and turban walking through a lane of ancient Mecca, seen from behind, morning light.",
  "a dignified man walking")

# 8 ABU BAKR
scene(chapter="ابو بکر صدیق")
b("ابنِ اسحاق کی روایت ہے کہ آپ صلی اللہ علیہ وسلم نے فرمایا: میں نے جسے بھی اسلام کی دعوت دی، اس نے کچھ نہ کچھ ہچکچاہٹ کی، سوائے ابو بکر کے۔", "pl",
  "A man in a fine cloak and turban sitting across from a soft pure white light in a lamp-lit room, his right hand placed on his chest, firm acceptance.",
  "a man with hand on chest")
b("حضرت ابو بکر مکہ کے ایک عزت دار تاجر تھے۔ لوگ ان سے مشورہ لیتے اور ان کی صحبت پسند کرتے تھے۔", "p",
  "A busy marketplace in ancient Mecca, merchants in cloaks and turbans, bales of cloth and spice sacks, people gathered around one respected man in the centre.",
  "a busy old marketplace")
b("ایمان لاتے ہی انہوں نے اپنے بھروسے کے دوستوں کو بھی چپکے چپکے دعوت دینا شروع کر دی۔", "p",
  "Two men in cloaks walking side by side in a quiet narrow lane of ancient Mecca in the evening, one speaking softly to the other.",
  "two men talking in a lane")
b("ان کی دعوت پر حضرت عثمان بن عفان، حضرت زبیر بن عوام، اور حضرت عبدالرحمٰن بن عوف رضی اللہ عنہم ایمان لائے۔", "p",
  "Three men in cloaks and turbans, seen from behind, entering the lamp-lit doorway of an old Arabian house at night.",
  "three men entering a house")
b("اور حضرت سعد بن ابی وقاص اور حضرت طلحہ بن عبید اللہ رضی اللہ عنہما بھی ایمان لے آئے۔", "p",
  "Two more men in cloaks, seen from behind, walking toward a lamp-lit house in ancient Mecca at night.",
  "two men walking to a lit house")
b("یہ پانچوں آگے چل کر اُن دس صحابہ میں شامل ہوئے جنہیں دنیا ہی میں جنت کی خوشخبری دی گئی۔", "a",
  "A peaceful garden with flowing streams and green trees under soft golden light, dreamlike, no people.",
  "a peaceful garden with streams")

# 9 THE WEAK
scene(chapter="کمزور مگر سچے")
b("اسلام صرف بڑے لوگوں تک محدود نہیں رہا۔ غریب اور غلام بھی اس روشنی کی طرف بڑھے۔", "p",
  "Poor workers and slaves in rough worn clothes carrying heavy loads in a dusty street of ancient Mecca, a soft white light falling across them from an open doorway.",
  "poor workers in a dusty street")
b("حضرت بلال رضی اللہ عنہ، جو امیہ بن خلف کے غلام تھے، ایمان لے آئے۔", "p",
  "A tall man in rough worn slave's clothes, seen from behind, standing in a dusty courtyard at dawn, looking up at the sky.",
  "a slave looking at the sky")
b("حضرت یاسر، ان کی اہلیہ حضرت سمیہ، اور ان کے بیٹے حضرت عمار رضی اللہ عنہم، پورا گھرانہ ایمان لایا۔", "p",
  "A poor family seen from behind: an older man, a woman in a long dark robe and head covering, and a young man, standing together outside a small mud-brick house at dusk.",
  "a poor family of three")
b("اور حضرت خباب بن ارت رضی اللہ عنہ، جو تلواریں بنانے والے لوہار تھے، وہ بھی اسلام لے آئے۔", "p",
  "A blacksmith in a leather apron at a glowing forge in a small workshop, hammering a sword blade, sparks flying, seen from the side.",
  "a blacksmith at a forge")
b("صحیح بخاری میں حضرت عمار رضی اللہ عنہ فرماتے ہیں: میں نے رسول اللہ صلی اللہ علیہ وسلم کو اس حال میں دیکھا کہ آپ کے ساتھ صرف پانچ غلام، دو عورتیں اور ابو بکر تھے۔", "pl",
  "A very small group of people in simple clothes, seen from behind, sitting close together on the floor of a dim room around a soft pure white light, few in number.",
  "a tiny group around a light")

# 10 VALLEYS
scene(chapter="گھاٹیوں میں نماز")
b("نماز پڑھنے کے لیے مسلمان مکہ کی سنسان گھاٹیوں میں چلے جاتے، تاکہ کوئی انہیں دیکھ نہ لے۔", "p",
  "A few men in cloaks, seen from far away, walking into a narrow rocky gorge outside Mecca at dawn, hidden among the rocks.",
  "men walking into a rocky gorge")
b("ابنِ اسحاق لکھتے ہیں کہ ایک بار ابو طالب نے آپ صلی اللہ علیہ وسلم اور حضرت علی کو ایک گھاٹی میں نماز پڑھتے دیکھ لیا۔", "pl",
  "An elderly man in a cloak and turban standing on a rock at the edge of a gorge, watching from a distance a soft pure white light and a boy below in a quiet rocky valley.",
  "an old man watching from a rock")
b("انہوں نے پوچھا یہ کون سا دین ہے؟ پھر کہا: میں اپنے باپ دادا کا دین نہیں چھوڑ سکتا، مگر جب تک میں زندہ ہوں، کوئی آپ کو تکلیف نہیں دے گا۔", "pl",
  "An elderly man in a cloak and turban standing beside a soft pure white light in a rocky valley at sunset, his hand raised in a promise of protection.",
  "an old man promising protection")
b("اور حضرت علی سے کہا: ان کا ساتھ کبھی نہ چھوڑنا، یہ تمہیں بھلائی ہی کی طرف بلائیں گے۔", "pl",
  "A boy, seen from behind, walking close beside a soft pure white light along a rocky valley path at sunset.",
  "a boy walking beside a light")

# 11 DAR AL-ARQAM
scene(chapter="دارِ ارقم")
b("جب مسلمانوں کی تعداد بڑھنے لگی تو ایک محفوظ جگہ کی ضرورت پڑی۔ یہ جگہ تھی حضرت ارقم بن ابی ارقم رضی اللہ عنہ کا گھر، صفا پہاڑی کے پاس۔", "a",
  "A modest two-storey mud-brick house at the foot of a small rocky hill in ancient Mecca, a plain wooden door, quiet evening light, no people.",
  "a house at the foot of a hill")
b("یہاں مسلمان چپکے چپکے جمع ہوتے، قرآن سیکھتے، نماز پڑھتے، اور اپنا ایمان مضبوط کرتے۔", "pl",
  "Inside a lamp-lit room of an old Arabian house: a few men in cloaks seated on the floor in a circle, listening, a soft pure white light at the head of the circle, a closed wooden door.",
  "men seated in a circle by lamp light")
b("اسی دارِ ارقم میں بہت سے لوگ اسلام لائے، اور یہ گھر اسلام کا پہلا مرکز بن گیا۔", "a",
  "Night view of a small house in ancient Mecca with warm light shining through its small window, the dark town around it asleep, stars above.",
  "a lit window in a sleeping town")

# 12 LESSON
scene(chapter="ہمارے لیے سبق")
b("یہ پہلے مسلمان تعداد میں تھوڑے تھے، مگر ان کا ایمان پہاڑ کی طرح مضبوط تھا۔", "a",
  "A lone strong rocky mountain standing firm under a dramatic sky, golden light on its peak, no people.",
  "a strong lone mountain")
b("یہ ہمیں سکھاتا ہے کہ نیکی کی شروعات چھوٹی ہو سکتی ہے، مگر اخلاص سے کی جائے تو اللہ اسے بڑھا دیتا ہے۔", "a",
  "Close-up: a single small green sprout growing from dry cracked desert ground in warm morning light.",
  "a green sprout in dry ground")

# 13 OUTRO
scene()
b("اگلی قسط میں: کوہِ صفا کی پکار، کھلی دعوت کا آغاز، اور ابو لہب کا جواب۔", "a",
  "Sunrise over a small rocky hill at the edge of ancient Mecca, dramatic sky, the town quiet below, no people.",
  "sunrise over a small hill")
b("اگر یہ ویڈیو آپ کو اچھی لگی تو لائک اور شیئر کریں، اور سیرت النبی کی اگلی قسط کے لیے Islami Waqiat کو Subscribe کریں۔", "a",
  f"At sunset, warm golden light: {KAABA}, low mud-brick houses around, bare brown mountains.",
  "the Kaaba at sunset")

TITLE = "وحی کا دوبارہ آنا اور خفیہ دعوت | سیرت النبی ﷺ قسط 7 | Islami Waqiat"
DESC = "سیرت النبی ﷺ سیریز کی ساتویں قسط: فترتِ وحی، سورۃ المدثر کا نزول، تین سال کی خاموش دعوت، اور سب سے پہلے ایمان لانے والے: حضرت خدیجہ، علی، زید، ابو بکر صدیق، بلال، عمار اور دارِ ارقم۔\n\nحوالہ جات: قرآن مجید، سورۃ المدثر؛ صحیح بخاری؛ سیرت ابنِ ہشام (ابنِ اسحاق)۔\n\nRevelation resumes and the first secret call to Islam. Seerah series, episode 7.\n\n#Seerah #IslamicHistory #ProphetMuhammad #AbuBakr #IslamiWaqiat"
TAGS = ["seerah", "islamic history", "surah muddaththir", "first muslims", "abu bakr siddiq", "khadijah", "dar al arqam", "islami waqiat", "urdu islamic story", "سیرت النبی", "خفیہ دعوت", "پہلے مسلمان"]
MDHEAD = "Ep7 Wahi ka dobara aana + khufiya dawat"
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
