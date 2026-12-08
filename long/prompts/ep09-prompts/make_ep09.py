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
b("مکہ کی دوپہر، جب ریت آگ کی طرح جلتی تھی، ایک غلام کو اسی ریت پر لٹا دیا جاتا، اور سینے پر بھاری پتھر رکھ دیا جاتا۔", "a",
  "Blazing midday sun over burning desert sand outside Mecca, a heavy flat rock lying on the sand, shimmering heat waves, no people.",
  "a heavy rock on burning sand")
b("اس سے کہا جاتا: محمد کا دین چھوڑ دو۔ مگر اس کی زبان سے ایک ہی لفظ نکلتا: احد، احد۔ اللہ ایک ہے۔", "a",
  "Close-up: a strong hand pressed flat on hot desert sand, one finger pointing up to the blazing sky, no face visible.",
  "a hand with one finger raised")
b("یہ کہانی ہے اُن پہلے مسلمانوں کی، جنہوں نے ایمان کی قیمت اپنے خون اور پسینے سے ادا کی۔", "a",
  "A blood-red sunset over the desert mountains around Mecca, long dark shadows, solemn mood, no people.",
  "a red desert sunset")

# 2 INTRO
scene(chapter="سیرت النبی ﷺ  ·  قسط 9")
b("پچھلی قسط میں ہم نے دیکھا کہ کوہِ صفا سے کھلی دعوت شروع ہوئی، اور ابو طالب نے کہا کہ وہ آپ کو کبھی کسی کے حوالے نہیں کریں گے۔", "pl",
  "An elderly man in a cloak standing with his hand on his heart before a soft pure white light, warm lamp light, a promise.",
  "an old man with hand on heart")
b("آپ صلی اللہ علیہ وسلم کو خاندان کی حفاظت حاصل تھی، مگر جن کا کوئی سہارا نہیں تھا، ان پر قریش نے ظلم کی انتہا کر دی۔", "p",
  "Poor men and slaves in rough worn clothes standing alone in a harsh sunlit courtyard of ancient Mecca, stern men in rich cloaks watching them from the shade.",
  "the poor watched by the powerful")

# 3 BILAL
scene(chapter="احد، احد")
b("حضرت بلال رضی اللہ عنہ امیہ بن خلف کے غلام تھے۔ جب امیہ کو ان کے اسلام کا پتہ چلا تو وہ غصے سے پاگل ہو گیا۔", "p",
  "A heavy-set rich man in an ornate cloak shouting in a courtyard, pointing at a tall man in rough slave's clothes seen from behind.",
  "a master shouting at a slave")
b("ابنِ اسحاق لکھتے ہیں کہ وہ دوپہر کی سخت گرمی میں حضرت بلال کو مکہ کی تپتی ریت پر لٹا دیتا۔", "p",
  "Wide view: a tall man in rough clothes lying on his back on burning desert sand under a blazing midday sun, seen from a distance, other men standing over him, no injuries shown.",
  "a man lying on burning sand, far view")
b("پھر ان کے سینے پر ایک بھاری پتھر رکھوا دیتا، اور کہتا: یا مر جاؤ، یا محمد کا انکار کر کے لات اور عزیٰ کو پوجو۔", "a",
  "Close-up: a large heavy flat rock pressing down on rough worn cloth on hot sand, harsh sunlight, no face.",
  "a heavy rock on cloth")
b("مگر حضرت بلال ہر بار ایک ہی جواب دیتے: احد، احد۔", "a",
  "A single rough hand raised from the burning sand toward the blazing sky, one finger pointing up, harsh sunlight, no face.",
  "a raised hand pointing up")

# 4 ABU BAKR FREES
scene(chapter="ابو بکر کی سخاوت")
b("ایک دن حضرت ابو بکر صدیق رضی اللہ عنہ وہاں سے گزرے اور یہ منظر دیکھا۔", "p",
  "A dignified man in a fine cloak and turban stopping in a dusty street, seen from behind, looking toward a cruel scene in the distance under the hot sun.",
  "a dignified man stopping to look")
b("انہوں نے امیہ سے حضرت بلال کو خرید لیا، اور اللہ کی رضا کے لیے آزاد کر دیا۔", "p",
  "Close-up: one hand passing a heavy leather pouch of coins to another hand, and a cut rope falling to the dusty ground.",
  "coins handed over, a rope falling")
b("صحیح بخاری میں حضرت عمر رضی اللہ عنہ فرماتے ہیں: ابو بکر ہمارے سردار ہیں، اور انہوں نے ہمارے سردار، یعنی بلال کو آزاد کیا۔", "p",
  "Two men in cloaks walking side by side out of a dusty courtyard into soft evening light, seen from behind, one tall in rough clothes, free.",
  "two men walking out together")
b("سیرت ابنِ ہشام کے مطابق، حضرت ابو بکر نے اسی طرح سات غلاموں کو خرید کر آزاد کیا، جنہیں اسلام کی وجہ سے ستایا جا رہا تھا۔", "p",
  "Several men and women in rough clothes, seen from behind, walking free through an open gate into morning light.",
  "freed people walking through a gate")

# 5 AAL-E-YASIR
scene(chapter="آلِ یاسر")
b("حضرت یاسر، ان کی اہلیہ حضرت سمیہ، اور بیٹے حضرت عمار رضی اللہ عنہم غریب تھے، اور ان کا کوئی طاقتور حمایتی نہیں تھا۔", "p",
  "A poor family seen from behind: an older man, a woman in a long dark robe and head covering, and a young man, standing outside a small mud-brick house at dusk.",
  "a poor family of three")
b("بنو مخزوم کے لوگ اس پورے گھرانے کو مکہ کی تپتی دھوپ میں لے جا کر سخت تکلیفیں دیتے۔", "p",
  "Far view: three figures in rough clothes standing in an open stony place under a harsh blazing sun, stern men in rich cloaks around them, no injuries shown.",
  "a family under the harsh sun, far view")
b("آپ صلی اللہ علیہ وسلم ان کے پاس سے گزرتے تو فرماتے: صبر کرو اے آلِ یاسر، تمہارے لیے جنت کا وعدہ ہے۔", "pl",
  "A soft pure white light passing beside three figures in rough clothes in a stony sunlit place, a gentle glow falling over them.",
  "a light passing a suffering family")
b("سیرت کی کتابوں کے مطابق، ابو جہل نے حضرت سمیہ رضی اللہ عنہا کو نیزہ مار کر شہید کر دیا۔ وہ اسلام کی پہلی شہید ہیں۔", "a",
  "A lone spear stuck upright in the dusty ground at sunset, long shadow, solemn mood, no people, no blood.",
  "a spear in the ground at sunset")
b("حضرت یاسر رضی اللہ عنہ بھی انہی تکلیفوں میں شہید ہو گئے۔", "a",
  "Two simple desert graves marked with plain stones under a quiet evening sky outside Mecca, no people.",
  "two simple graves at dusk")
b("حضرت عمار پر اتنا ظلم کیا گیا کہ مجبور ہو کر انہوں نے زبان سے وہ کہہ دیا جو کفار چاہتے تھے، اور روتے ہوئے آپ کے پاس آئے۔", "p",
  "A young man in rough clothes, seen from behind, kneeling in grief in a dim lamp-lit room, his head bowed.",
  "a young man kneeling in grief")
b("آپ نے پوچھا: تمہارا دل کیسا ہے؟ عرض کیا: ایمان پر مطمئن ہے۔ تو اللہ تعالیٰ نے سورۃ النحل میں فرمایا کہ جس پر زبردستی کی جائے اور اس کا دل ایمان پر مطمئن ہو، اس پر کوئی گناہ نہیں۔", "pl",
  "A young man in rough clothes kneeling before a soft pure white light in a lamp-lit room, the light glowing warmly over him, comfort.",
  "a young man comforted by a light")

# 6 KHABBAB
scene(chapter="حضرت خباب")
b("حضرت خباب بن ارت رضی اللہ عنہ لوہار تھے۔ سیرت میں آتا ہے کہ ان کی مالکن ام انمار گرم لوہے سے انہیں داغتی تھی۔", "a",
  "Close-up: an iron rod glowing red-hot in the coals of a blacksmith's forge in a dark workshop, sparks, no people.",
  "a red-hot iron in a forge")
b("صحیح بخاری میں ہے کہ حضرت خباب آپ صلی اللہ علیہ وسلم کے پاس آئے، آپ کعبہ کے سائے میں تشریف فرما تھے۔ عرض کیا: کیا آپ ہمارے لیے اللہ سے مدد نہیں مانگیں گے؟", "pl",
  f"In the shade of {KAABA}: a man in rough clothes kneeling, seen from behind, before a soft pure white light resting in the shade.",
  "a man kneeling in the Kaaba's shade")
b("آپ نے فرمایا: تم سے پہلے لوگوں کو آرے سے چیر دیا جاتا، مگر وہ اپنا دین نہیں چھوڑتے تھے۔", "a",
  "An ancient dark desert landscape at dusk with old ruins, a sense of long-ago trials, solemn, no people.",
  "ancient ruins at dusk")
b("اللہ کی قسم، یہ دین پورا ہو کر رہے گا، یہاں تک کہ ایک سوار صنعا سے حضرموت تک جائے گا اور اسے اللہ کے سوا کسی کا ڈر نہ ہوگا۔ لیکن تم جلدی کرتے ہو۔", "a",
  "A lone rider on a camel crossing a vast peaceful desert at sunrise, tiny in the distance, seen from far behind, safe and calm.",
  "a lone rider crossing a calm desert")

# 7 ABU BAKR & KAABA
scene(chapter="کعبہ میں")
b("صحیح بخاری میں ہے کہ ایک بار آپ صلی اللہ علیہ وسلم کعبہ کے پاس نماز پڑھ رہے تھے کہ عقبہ بن ابی معیط نے اپنی چادر آپ کی گردن میں ڈال کر زور سے کھینچی۔", "pl",
  f"Beside {KAABA}: a soft pure white light, and an angry man in a cloak pulling hard on a long twisted cloth, dramatic shadows.",
  "an angry man pulling a cloth by the Kaaba")
b("حضرت ابو بکر دوڑ کر آئے، اسے دھکا دے کر ہٹایا، اور فرمایا: کیا تم ایک شخص کو صرف اس لیے قتل کرو گے کہ وہ کہتا ہے میرا رب اللہ ہے؟", "p",
  "A dignified man in a fine cloak pushing an angry man away, seen from behind, in the courtyard of the Kaaba, dust in the air.",
  "a man pushing an attacker away")
b("سیرت کی کتابوں میں آتا ہے کہ ایک دن حضرت ابو بکر نے کعبہ کے پاس کھڑے ہو کر لوگوں کو اسلام کی دعوت دی، تو مشرکین نے انہیں اتنا مارا کہ وہ بےہوش ہو گئے۔", "p",
  "A crowd of angry men in cloaks surging around one man in the courtyard of the Kaaba, seen from a distance, dust rising, no injuries shown.",
  "an angry crowd at the Kaaba")
b("ہوش آیا تو ان کا پہلا سوال تھا: رسول اللہ صلی اللہ علیہ وسلم کیسے ہیں؟", "p",
  "A wounded man in a fine cloak lying on cushions in a lamp-lit room, seen from the side with his face turned away, a worried woman beside him.",
  "a man waking on cushions")

# 8 UTBAH'S OFFER
scene(chapter="عتبہ کی پیشکش")
b("ابنِ اسحاق لکھتے ہیں کہ ایک دن قریش کا سردار عتبہ بن ربیعہ آپ کے پاس آیا اور کہا:", "pl",
  "An older dignified man in a rich cloak and turban sitting down across from a soft pure white light near the Kaaba courtyard, afternoon light.",
  "a chief sitting across from a light")
b("اگر تم دولت چاہتے ہو تو ہم تمہیں سب سے امیر بنا دیں گے، سرداری چاہتے ہو تو سردار بنا دیں گے، بادشاہی چاہتے ہو تو بادشاہ بنا لیں گے۔", "a",
  "A heap of gold coins, a jewelled crown and a rich embroidered robe laid on a carpet, warm light, no people.",
  "gold, a crown and a rich robe")
b("آپ نے پوری بات سنی، پھر فرمایا: ابو الولید، کیا تم نے بات ختم کر لی؟ اب میری سنو۔ اور سورۃ حم السجدہ کی تلاوت شروع کی۔", "pl",
  "The dignified older man in a rich cloak sitting silent and still, listening, before a soft pure white light, the air calm.",
  "a chief listening in silence")

scene(chapter="سورۃ فصلت", quran="حم ۝ تَنزِيلٌ مِّنَ الرَّحْمَٰنِ الرَّحِيمِ ۝ كِتَابٌ فُصِّلَتْ آيَاتُهُ قُرْآنًا عَرَبِيًّا لِّقَوْمٍ يَعْلَمُونَ")
b("حا میم۔ یہ نہایت مہربان، بہت رحم والے کی طرف سے اتاری گئی ہے۔ ایک ایسی کتاب جس کی آیتیں کھول کھول کر بیان کی گئی ہیں، عربی قرآن، اُن لوگوں کے لیے جو علم رکھتے ہیں۔", "card",
  "Soft evening light over dark desert mountains, gentle haze, wide calm sky with lots of empty space in the centre for text, no people.")
b("عتبہ واپس گیا تو قریش نے کہا: یہ وہ چہرہ نہیں جس کے ساتھ یہ گیا تھا۔", "p",
  "Men in cloaks and turbans waiting in a group as an older dignified man in a rich cloak walks back toward them slowly, deep in thought, seen from behind.",
  "a chief walking back to his group")
b("عتبہ نے کہا: میں نے ایسا کلام سنا ہے جو نہ شعر ہے، نہ جادو، نہ کاہنوں کی بات۔ اس شخص کو اس کے حال پر چھوڑ دو۔", "p",
  "An older man in a rich cloak speaking to a circle of seated men at dusk, the others turning away unconvinced, seen from the side.",
  "a chief speaking to doubtful men")

# 9 LESSON
scene(chapter="ہمارے لیے سبق")
b("یہ پہلے مسلمان کمزور تھے، غریب تھے، غلام تھے، مگر ایمان کے آگے ہر ظلم ہار گیا۔", "a",
  "A small green plant growing strong through a crack in a heavy rock in the desert, morning light, no people.",
  "a plant growing through rock")
b("آج اگر ہمیں دین پر چلنے میں تھوڑی سی مشکل آئے، تو یاد رکھیں: احد، احد کی صدا آج بھی ہمیں ہمت دیتی ہے۔", "a",
  "Dawn breaking over the mountains of Mecca, the first rays of sun piercing through the darkness, hopeful, no people.",
  "dawn breaking over mountains")

# 10 OUTRO
scene()
b("اگلی قسط میں: جب مکہ کی زمین تنگ ہو گئی، تو مسلمانوں نے سمندر پار ایک نیک بادشاہ کے ملک حبشہ کی طرف ہجرت کی۔", "a",
  "A small wooden sailing boat on a calm blue sea at dawn, heading toward a distant green coastline, no people visible.",
  "a boat crossing the sea at dawn")
b("اگر یہ ویڈیو آپ کو اچھی لگی تو لائک اور شیئر کریں، اور سیرت النبی کی اگلی قسط کے لیے Islami Waqiat کو Subscribe کریں۔", "a",
  f"At sunset, warm golden light: {KAABA}, low mud-brick houses around, bare brown mountains.",
  "the Kaaba at sunset")

TITLE = "بلال کی احد احد اور پہلی شہید | سیرت النبی ﷺ قسط 9 | Islami Waqiat"
DESC = "سیرت النبی ﷺ سیریز کی نویں قسط: کمزور مسلمانوں پر قریش کا ظلم، حضرت بلال کی احد احد، ابو بکر صدیق کا غلاموں کو آزاد کرنا، آلِ یاسر اور اسلام کی پہلی شہید حضرت سمیہ، حضرت خباب، اور عتبہ کی پیشکش۔\n\nحوالہ جات: قرآن مجید، سورۃ النحل، سورۃ فصلت؛ صحیح بخاری؛ سیرت ابنِ ہشام (ابنِ اسحاق)۔\n\nThe persecution of the first Muslims: Bilal, Sumayyah, Ammar and Khabbab. Seerah series, episode 9.\n\n#Seerah #IslamicHistory #Bilal #Sumayyah #IslamiWaqiat"
TAGS = ["seerah", "islamic history", "bilal ahad ahad", "sumayyah first martyr", "ammar bin yasir", "khabbab", "abu bakr", "islami waqiat", "urdu islamic story", "سیرت النبی", "حضرت بلال", "آل یاسر"]
MDHEAD = "Ep9 Pehle Musalmanon pe zulm"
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
