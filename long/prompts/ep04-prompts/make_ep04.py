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
b("مکہ کی ایک مالدار تاجر خاتون کو ایک ایسے شخص کی تلاش تھی، جسے وہ اپنا سارا مال بھروسے کے ساتھ سونپ سکیں۔", "p",
  "Close-up: a woman's hands in long dark cloth sleeves tying shut a heavy leather bag of trade goods on a wooden chest, bolts of fine cloth and sealed clay jars around, warm lamp light in a rich mud-brick house.",
  "hands tying a bag of trade goods")
b("پورے مکہ میں ایک ہی نوجوان تھا جس کی امانت داری پر سب متفق تھے: محمد بن عبداللہ صلی اللہ علیہ وسلم۔", "pl",
  "A busy market street of ancient Mecca at morning: merchants in robes and turbans seen from behind, all turning their heads respectfully toward a tall soft pure white light walking calmly through the market.",
  "people in a market turning toward a light")
b("یہ ایک تجارتی سفر تھا، مگر اسی سفر سے ایک ایسے مبارک رشتے کی شروعات ہوئی جو پچیس سال تک محبت اور وفا کی مثال بنا رہا۔", "a",
  "Two clay oil lamps burning side by side on a carved wooden shelf in a warm mud-brick home at night, their flames leaning gently toward each other, peaceful, no people.",
  "two lamps burning side by side")
b("یہ کہانی ہے حضرت خدیجہ رضی اللہ عنہا کے تجارتی قافلے کی، اور نبی کریم صلی اللہ علیہ وسلم سے ان کے مبارک نکاح کی۔", "p",
  "Wide shot: a long rich trade caravan of loaded camels leaving the Mecca valley at golden dawn, riders in robes and turbans, dust glowing in the low sun.",
  "a rich caravan leaving at dawn")

# 2 INTRO
scene(chapter="سیرت النبی ﷺ  ·  قسط 4")
b("پچھلی قسط میں ہم نے دیکھا کہ جوانی ہی میں مکہ والے آپ صلی اللہ علیہ وسلم کو الصادق اور الامین کہنے لگے تھے۔", "pl",
  "Close-up: a man's hands in robe sleeves carefully handing a small tied leather pouch toward a soft pure white light, warm lamp light, trust.",
  "hands giving a leather pouch")
b("آپ نے حلف الفضول میں یہ عہد کیا تھا کہ مکہ میں جس پر بھی ظلم ہو، اس کا ساتھ دیا جائے گا۔", "p",
  "Close-up: many men's hands in robe sleeves placed one on top of another in the centre of a circle, firm promise, warm lamp light.",
  "many hands placed together in a promise")
b("آج کی قسط میں ہم دیکھیں گے کہ پچیس سال کی عمر میں آپ کی زندگی میں کون سا نیا موڑ آیا۔", "a",
  "A dusty desert road forking beside a large rock outside the Mecca valley at golden hour, one path leading north toward far mountains, long soft shadows, no people.",
  "a desert road forking at golden hour")

# 3 KHADIJA
scene(chapter="حضرت خدیجہ رضی اللہ عنہا")
b("حضرت خدیجہ بنت خُوَیلد قریش کے قبیلہ بنو اسد سے تھیں۔ وہ شریف، سمجھدار، اور مکہ کی بڑی مالدار تاجر تھیں۔", "p",
  "Inside a spacious well-kept mud-brick house in ancient Mecca: rolls of fine cloth, sacks of goods, sealed clay jars and wooden chests stacked neatly, a woman's hand in a long dark sleeve resting on a closed wooden chest, warm window light.",
  "a rich merchant house full of goods")
b("اپنی پاکیزہ زندگی کی وجہ سے جاہلیت کے دور میں بھی لوگ انہیں طاہرہ، یعنی پاکیزہ خاتون کہتے تھے۔", "a",
  "Close-up: a clean white linen veil folded neatly on a carved wooden chest beside a small burning oil lamp, soft morning light, pure and calm, no people.",
  "a folded white veil by a lamp")
b("وہ خود سفر نہیں کرتی تھیں، بلکہ دیانت دار لوگوں کو اپنا مال دے کر شام بھیجتیں، اور منافع میں انہیں حصہ دیتیں۔", "p",
  "The courtyard of a rich house in ancient Mecca: hired men in robes and turbans loading bales of goods onto kneeling camels, a male servant counting bundles, seen from behind and the side.",
  "men loading goods onto camels in a courtyard")
b("جب انہوں نے آپ صلی اللہ علیہ وسلم کی سچائی، امانت داری اور اعلیٰ اخلاق کے بارے میں سنا، تو آپ کو پیغام بھیجا۔", "p",
  "A male servant in a plain robe and turban walking quickly through a narrow lane of ancient Mecca toward the wooden door of a humble mud-brick house, afternoon light, seen from behind.",
  "a servant walking to a house with a message")
b("انہوں نے پیشکش کی کہ آپ ان کا مال لے کر شام جائیں، اور وہ آپ کو دوسروں سے زیادہ حصہ دیں گی۔", "pl",
  "The doorway of a humble mud-brick house: a servant in a robe and turban standing respectfully and speaking before a tall soft pure white light, warm afternoon light.",
  "a servant speaking at a doorway")
b("آپ نے یہ پیشکش قبول فرما لی۔ سفر میں حضرت خدیجہ کا غلام میسرہ بھی آپ کے ساتھ تھا۔", "pl",
  "At dawn beside a loaded camel: a young servant in a simple robe and turban holding the camel's rope, and a tall soft pure white light standing next to him, ready to travel.",
  "a young servant and a light beside a camel at dawn")

# 4 SHAM
scene(chapter="شام کا تجارتی سفر")
b("اس وقت آپ کی عمر پچیس سال تھی۔ قافلہ مکہ سے نکلا، یثرب کے قریب سے گزرا، اور شام کے شہر بُصریٰ پہنچا۔", "map",
  "Top-down hand-drawn ink map of western Arabia and southern Syria on aged parchment: the Red Sea coast on the left, mountains drawn as small hatched peaks, a long dotted route line from a valley town in the south north past an oasis with date palms to a walled stone town in the far north, tiny camel drawings, empty spaces for labels, no letters, no words.",
  "", places=[["مکہ", 21.42, 39.83], ["یثرب", 24.47, 39.61], ["بُصریٰ", 32.52, 36.48]], route=["مکہ", "یثرب", "بُصریٰ"])
b("راستے بھر آپ قافلے والوں کے ساتھ نرمی اور انصاف سے پیش آتے رہے، اور میسرہ یہ سب حیرت سے دیکھتا رہا۔", "pl",
  "Evening camp of a caravan in the desert: travelers in robes sitting around a small fire, a soft pure white light sharing flat bread with them, a young servant in a turban watching from the side.",
  "a caravan camp around a fire")
b("بُصریٰ کے قریب آپ ایک درخت کے سائے میں بیٹھے۔ پاس ہی ایک خانقاہ تھی، جس میں نسطورا نام کا ایک راہب رہتا تھا۔", "l",
  "A lone wide old tree near a small stone monastery on a low hill outside the stone town of Bosra in Syria, a soft pure white light sitting in its shade, resting camels nearby, afternoon light.",
  "a light under a tree near a monastery")
b("راہب نے میسرہ سے پوچھا: یہ درخت کے نیچے کون بیٹھا ہے؟ میسرہ نے کہا: یہ حرم والوں میں سے، قریش کا ایک شخص ہے۔", "p",
  "An old Christian monk in a dark hooded wool robe talking with a young servant in a robe and turban at the stone gate of a monastery, the monk pointing toward a tree in the distance, seen from the side.",
  "a monk asking a servant at a gate")
b("راہب نے کہا: اس درخت کے نیچے آج تک نبی کے سوا کوئی نہیں بیٹھا۔", "pl",
  "Over the shoulder of an old monk in a dark hooded robe: in the distance a lone old tree with a soft pure white light resting in its shade, golden afternoon light.",
  "a monk looking at a light under a tree")
b("آپ نے وہاں اپنا مال بیچا، اور جو خریدنا تھا وہ خریدا۔ ہر سودے میں پوری سچائی اور ایمانداری تھی۔", "pl",
  "A busy market in a Syrian stone town: a merchant's honest hands weighing goods on a level brass balance scale, bales of cloth on the stall, and a soft pure white light at the stall, daylight.",
  "trading at a market stall with a scale")
b("روایات میں آتا ہے کہ واپسی کے سفر میں، دوپہر کی سخت گرمی میں میسرہ دیکھتا کہ دو فرشتے آپ پر سایہ کیے ہوئے ہیں۔", "pl",
  "Wide shot: a caravan crossing hot sand dunes under a harsh noon sun, a soft cool shade falling only over a soft pure white light riding a camel, two faint soft golden glows high in the air above it with no figures and no wings, a young servant on another camel looking up.",
  "a cool shade over one rider in the heat")

# 5 PROFIT
scene(chapter="برکت والی تجارت")
b("قافلہ مکہ واپس آیا۔ حضرت خدیجہ نے لایا ہوا سامان بیچا، تو منافع دوگنا یا اس کے قریب ہوا۔", "a",
  "Close-up: silver and copper coins spilling from two heavy leather purses onto a wooden table beside bales of fine Syrian cloth, warm lamp light, no people.",
  "coins spilling beside fine cloth")
b("میسرہ نے انہیں سفر کی ساری باتیں سنائیں: آپ کی سچائی اور نرمی، راہب کی بات، اور سائے کا واقعہ۔", "p",
  "Inside a rich mud-brick house: a young servant in a robe and turban sitting on a mat and speaking with open hands toward a woman seated behind a hanging cloth curtain, only her long dark sleeve visible, lamp light.",
  "a servant telling a story behind a curtain")
b("حضرت خدیجہ آپ کے کردار سے بہت متاثر ہوئیں۔", "p",
  "Close-up: a woman's hand in a long dark sleeve resting thoughtfully on a closed wooden chest beside a window, the evening light of the Mecca valley outside.",
  "a hand resting by a window at evening")

# 6 PROPOSAL
scene(chapter="نکاح کا پیغام")
b("حضرت خدیجہ اس سے پہلے بیوہ ہو چکی تھیں۔ قریش کے بڑے بڑے سردار ان سے نکاح کے خواہش مند تھے، مگر وہ سب کو انکار کر چکی تھیں۔", "p",
  "Several richly dressed men in fine cloaks and turbans holding gifts of small carved boxes and rolled silk, turning away from the closed wooden door of a rich house, seen from behind.",
  "rich men turning away from a closed door")
b("انہوں نے اپنی سہیلی نفیسہ بنت مُنیہ کو آپ کے پاس بھیجا۔", "p",
  "A woman fully covered in a long dark cloak and head cloth walking through a lane of ancient Mecca toward a humble mud-brick house, seen from behind, afternoon light.",
  "a cloaked woman walking down a lane")
b("نفیسہ نے پوچھا: آپ نکاح کیوں نہیں کرتے؟ آپ نے فرمایا: میرے پاس نکاح کے لیے مال نہیں۔", "pl",
  "Inside a humble mud-brick room: a woman fully wrapped in a dark cloak sitting at a respectful distance on a mat, facing a soft pure white light, a near-empty clay pot and simple belongings around, lamp light.",
  "a humble room with few belongings")
b("نفیسہ نے کہا: اگر آپ کو ایسی خاتون کا پیغام ملے جو مال، شرافت اور عزت سب رکھتی ہو، تو؟ آپ نے پوچھا: وہ کون ہیں؟ کہا: خدیجہ۔", "a",
  "A dignified large mud-brick house in ancient Mecca at golden evening, its carved wooden door closed and a lamp glowing in the window, no people.",
  "a dignified house at evening")
b("آپ نے رضامندی ظاہر فرمائی، اور اپنے چچاؤں کو بتایا۔", "pl",
  "Inside a humble home: a few older men in cloaks and turbans seated on a woven mat, listening and nodding, a soft pure white light seated with them, lamp light.",
  "older men listening on a mat")

# 7 NIKAH
scene(chapter="مبارک نکاح")
b("آپ اپنے چچاؤں ابو طالب اور حمزہ کے ساتھ حضرت خدیجہ کے خاندان کے پاس گئے، اور نکاح کا پیغام دیا۔", "pl",
  "A small group of men in cloaks and turbans walking up a lane of ancient Mecca at evening toward a large lamp-lit house, a soft pure white light among them, seen from behind.",
  "men walking to a lamp-lit house")
b("نکاح کا خطبہ ابو طالب نے پڑھا۔ انہوں نے اللہ کی حمد کی، اور کہا کہ میرا یہ بھتیجا شرافت، فضیلت اور عقل میں ہر ایک سے بڑھ کر ہے۔", "p",
  "A lamp-lit hall: a dignified middle-aged man in a brown cloak and turban standing and speaking with one hand raised, men seated on mats listening around him, seen from behind.",
  "a man giving a speech in a hall")
b("مہر میں بیس جوان اونٹنیاں دی گئیں۔", "a",
  "Twenty young she-camels standing together in a dusty yard of ancient Mecca in golden light, simple woven halters on their heads, no people.",
  "a group of young camels")
b("اس وقت آپ صلی اللہ علیہ وسلم کی عمر پچیس سال تھی، اور مشہور روایت کے مطابق حضرت خدیجہ کی عمر چالیس سال تھی۔", "a",
  "The lamp-lit courtyard of a large mud-brick house at night after a wedding: guests' sandals by the door, oil lamps on the walls, a simple meal laid on mats, no people.",
  "a lamp-lit courtyard at night")
b("یہ نکاح سادگی اور عزت کا نمونہ تھا: نہ فضول خرچی، نہ دکھاوا۔", "a",
  "Close-up: a simple meal of dates, flat bread and clay cups of milk laid on a woven mat, lamp light, humble and dignified, no people.",
  "a simple meal of dates and bread")

# 8 TOGETHER
scene(chapter="پچیس سال کا ساتھ")
b("حضرت خدیجہ نے اپنا مال اور اپنا دل، سب آپ کے لیے وقف کر دیا۔", "p",
  "Close-up: a woman's hands in long dark sleeves opening a wooden chest of coins and fine cloth and pushing it gently forward, warm lamp light.",
  "hands offering an open chest")
b("آپ نے ان کے ساتھ پچیس سال گزارے، اور صحیح مسلم کے مطابق ان کی زندگی میں آپ نے کوئی دوسرا نکاح نہیں کیا۔", "a",
  "A peaceful mud-brick house in ancient Mecca at calm dusk, thin smoke rising from its roof, a date palm beside it, lamps lit in the window, no people.",
  "a peaceful home at dusk")
b("اللہ نے انہیں اولاد عطا فرمائی: دو صاحبزادے، قاسم اور عبداللہ، اور چار صاحبزادیاں: زینب، رقیہ، ام کلثوم اور فاطمہ رضی اللہ عنہن۔", "a",
  "Close-up: six small pairs of children's leather sandals in a neat row at the doorway of a mud-brick house, morning light, no people.",
  "six pairs of children's sandals")
b("دونوں صاحبزادے بچپن ہی میں وفات پا گئے۔ قاسم کے نام پر آپ کی کنیت ابو القاسم ہوئی۔", "a",
  "Two tiny pairs of children's sandals set apart on a quiet doorstep in soft evening light, a single oil lamp nearby, quiet and sad, no people.",
  "two small pairs of sandals at evening")
b("بعد میں آپ نے ان کے بارے میں فرمایا: اللہ نے مجھے ان کی محبت عطا کی ہے۔ یہ حدیث صحیح مسلم میں ہے۔", "l",
  "A gentle pure white light glowing softly in a warm lamp-lit room of a mud-brick house at night, a woven blanket and a clay water jug nearby, calm and loving.",
  "a warm lamp-lit room at night")
b("اور صحیح بخاری میں ہے کہ آپ نے فرمایا: اپنے زمانے کی عورتوں میں سب سے بہتر خدیجہ ہیں۔", "a",
  "A tall graceful date palm standing alone, heavy with ripe dates, in golden morning light at the edge of the Mecca valley, no people.",
  "a tall date palm at morning")
b("حضرت عائشہ رضی اللہ عنہا فرماتی ہیں کہ آپ اکثر حضرت خدیجہ کو یاد کرتے، اور بکری ذبح کرتے تو اس کا گوشت ان کی سہیلیوں کو بھیجتے۔ یہ بھی صحیح بخاری میں ہے۔", "p",
  "Close-up: a man's hands in robe sleeves handing a portion of meat wrapped in a clean cloth at a doorway, toward a woman's hands in long dark sleeves, warm morning light.",
  "a gift of meat handed at a doorway")

# 9 LESSON
scene(chapter="ہمارے لیے سبق")
b("حضرت خدیجہ نے آپ کو مال کی وجہ سے نہیں، بلکہ سچائی اور کردار کی وجہ سے چنا تھا۔", "a",
  "Close-up: an empty leather purse lying on a plain wooden shelf beside a small oil lamp whose flame glows brightly, the lamp shining brighter than anything else, no people.",
  "an empty purse beside a bright lamp")
b("تجارت میں دیانت داری برکت لاتی ہے، اور سچا تاجر اللہ کی رحمت پاتا ہے۔", "p",
  "Close-up: a merchant's honest hands pouring dates onto a perfectly level brass balance scale at a market stall, soft morning light.",
  "honest hands weighing dates")
b("اور نکاح میں دین اور اخلاق کو دیکھنا، یہی نبی کریم صلی اللہ علیہ وسلم کی پیاری سنت ہے۔", "a",
  "Two clay cups of milk and a small plate of dates on a simple woven mat by an open window at dawn, peaceful, no people.",
  "two cups of milk by a window at dawn")

# 10 OUTRO
scene()
b("اگلی قسط میں: خانہ کعبہ کی تعمیرِ نو، حجرِ اسود کا جھگڑا، اور کس طرح الامین نے قریش کو خون خرابے سے بچا لیا۔", "a",
  "Close-up: a smooth dark black oval stone resting in the centre of a plain cloak spread on the dusty ground, soft morning light, no people.",
  "a black stone on a spread cloak")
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
  "title": "حضرت خدیجہ کا تجارتی قافلہ اور مبارک نکاح | سیرت النبی ﷺ قسط 4 | Islami Waqiat",
  "description": "سیرت النبی ﷺ سیریز کی چوتھی قسط: حضرت خدیجہ رضی اللہ عنہا کا تجارتی قافلہ، میسرہ کے ساتھ شام کا سفر، نسطورا راہب کی گواہی، اور پچیس سال کی عمر میں حضرت خدیجہ سے مبارک نکاح۔\n\nحوالہ جات: صحیح بخاری؛ صحیح مسلم؛ سیرت ابنِ ہشام (ابنِ اسحاق)؛ طبقات ابنِ سعد۔\n\nThe trade journey of Prophet Muhammad ﷺ for Khadijah (RA) to Syria, the monk Nestor, and the blessed marriage. Seerah series, episode 4.\n\n#Seerah #IslamicHistory #ProphetMuhammad #Khadijah #IslamiWaqiat",
  "tags": ["seerah", "islamic history", "khadijah", "khadija nikah", "maysarah", "prophet muhammad marriage", "islami waqiat", "urdu islamic story", "سیرت النبی", "حضرت خدیجہ", "نکاح"],
  "scenes": []
}
md = ["# Ep4 Khadija ka qafila + nikah: image prompts\n",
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
