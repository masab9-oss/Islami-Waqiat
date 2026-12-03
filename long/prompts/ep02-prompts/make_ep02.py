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
b("مکہ کی ایک پرسکون صبح تھی۔ اسی صبح اس وادی میں ایک ایسا نور اترا جس نے انسانیت کی تاریخ بدل دی۔", "l",
  "Wide shot of the ancient Mecca valley at first dawn light: a soft pure white light glowing gently from one humble mud-brick house and spreading calmly over the sleeping valley, bare mountains, last stars fading.",
  "soft light over an ancient desert town at dawn")
b("لیکن یہ بچہ دنیا میں آنے سے پہلے ہی اپنے والد کے سائے سے محروم ہو چکا تھا۔", "a",
  "Close-up inside a dim mud-brick room: a man's simple folded white cloak and a leather water skin lying untouched on a woven mat, one small oil lamp burning beside them, empty and quiet, no people.",
  "an empty room with a folded cloak and oil lamp")
b("چھ سال کی عمر میں ماں کی جدائی دیکھی، اور آٹھ سال کی عمر میں دادا کی۔", "a",
  "A lonely simple desert grave, a low mound of sand and small stones with one upright stone at its head, at dusk under a vast fading sky, wind blowing thin lines of sand, no people.",
  "a lonely desert grave at dusk")
b("یہ کہانی ہے اس یتیم بچے کی، جسے اللہ نے سارے جہانوں کے لیے رحمت بنا کر بھیجا۔", "l",
  "Golden sunrise over bare brown mountains around the Mecca valley, a gentle pure white light rising softly from the valley and spreading over the land, calm and hopeful.",
  "sunrise over desert mountains")

# 2 INTRO
scene(chapter="سیرت النبی ﷺ  ·  قسط 2")
b("پچھلی قسط میں ہم نے دیکھا کہ ابرہہ کا ہاتھیوں والا لشکر کیسے تباہ ہوا، اور اسی سال، عام الفیل میں، نبی کریم حضرت محمد صلی اللہ علیہ وسلم کی ولادت ہوئی۔", "a",
  "Close-up at ground level: a huge old elephant footprint half filled with sand in the empty desert, far behind it a flock of small swallow-like birds with forked tails flying over bare mountains, no sea, no people.",
  "an elephant footprint in desert sand")
b("آج کی قسط میں ہم آپ صلی اللہ علیہ وسلم کے بچپن کا سفر کریں گے: ولادت سے لے کر آٹھ سال کی عمر تک۔", "a",
  "A narrow dusty path winding from the open desert down into the Mecca valley at golden hour, low mud-brick houses in the distance, long soft shadows, no people.",
  "a desert path leading to an ancient town")

# 3 FATHER
scene(chapter="والد حضرت عبداللہ")
b("آپ کے والد حضرت عبداللہ، حضرت عبدالمطلب کے سب سے پیارے بیٹے تھے۔ ان کا نکاح بنو زہرہ کے سردار وہب کی بیٹی، حضرت آمنہ سے ہوا۔", "p",
  "A dignified young Arab man in simple white robes and a plain turban standing in the courtyard of a mud-brick house in ancient Mecca, seen from behind, soft afternoon light, palm-leaf shade.",
  "a young man in white robes, seen from behind")
b("نکاح کے کچھ عرصے بعد حضرت عبداللہ ایک تجارتی قافلے کے ساتھ شام کی طرف روانہ ہوئے۔", "p",
  "Wide shot from a rocky ridge: a long trade caravan of loaded camels leaving the Mecca valley at dawn, heading north into the desert, tiny riders in robes, dust rising.",
  "a camel caravan leaving at dawn")
b("واپسی پر یثرب میں، جو بعد میں مدینہ کہلایا، وہ بیمار ہو گئے، اور اپنے ننھیالی رشتہ داروں بنو عدی بن نجار کے ہاں ٹھہر گئے۔", "a",
  "Close-up inside a mud-brick room in ancient Yathrib: a man's tired hand resting on a rough wool blanket on a low bed, a clay oil lamp and a water cup beside it, date palms visible through a small window, dim and quiet.",
  "a sick man's hand on a blanket, oil lamp")
b("وہیں ان کا انتقال ہو گیا۔ ان کی عمر تقریباً پچیس سال تھی، اور ان کا بیٹا ابھی دنیا میں نہیں آیا تھا۔", "a",
  "A simple sand grave with small stones under tall date palms in the ancient Yathrib oasis at sunset, long shadows, falling palm leaves, no people.",
  "a grave under date palms at sunset")
b("مکہ میں جب یہ خبر حضرت آمنہ تک پہنچی تو گھر پر غم کے بادل چھا گئے۔", "p",
  "Close-up: a young woman's hands, wrapped in a dark cloth shawl, holding a folded cloth tightly in her lap, seated in a dim doorway of a mud-brick house, evening light, sorrowful mood, her figure blurred behind.",
  "a grieving woman's hands in a doorway")

# 4 BIRTH
scene(chapter="ولادتِ مبارک")
b("پھر ربیع الاول کا مہینہ آیا۔ پیر کا دن تھا، اور مشہور قول کے مطابق بارہ ربیع الاول کی تاریخ۔", "a",
  "Pre-dawn sky over the dark mountains of the Mecca valley, the last stars fading, the first thin line of light on the horizon, low mud-brick houses asleep below, no people.",
  "pre-dawn sky over desert mountains")
b("اسی صبح مکہ میں حضرت آمنہ کے گھر نبی کریم حضرت محمد صلی اللہ علیہ وسلم کی ولادت ہوئی۔", "l",
  "Close view of a humble mud-brick house in ancient Mecca at dawn: a soft pure white light glowing warmly from its small doorway and window, gently lighting the dusty lane, no people outside.",
  "soft light from a humble house at dawn", type="light")
b("حضرت آمنہ فرماتی تھیں کہ ولادت کے وقت ان سے ایک نور نکلا، جس سے انہیں شام کے محل روشن نظر آئے۔", "l",
  "Epic wide view: a long calm beam of soft pure white light stretching north across the dark desert from the Mecca valley to the distant stone palaces and columned buildings of Byzantine Syria on the far horizon, which glow faintly, starry sky.",
  "a beam of light across the desert to distant palaces")
b("خوشخبری دادا حضرت عبدالمطلب تک پہنچی، تو وہ خوشی سے دوڑتے ہوئے گھر آئے۔", "p",
  "An elderly dignified Arab chief in white robes and a white turban, with a long white beard covered by his face cloth, hurrying joyfully through a narrow lane of mud-brick houses in ancient Mecca, seen from behind, his robe flowing, morning light.",
  "an elderly man hurrying through an old lane")
b("انہوں نے ننھے پوتے کو گود میں لیا، خانہ کعبہ لے گئے، اور اللہ کا شکر ادا کیا۔", "pl",
  f"An elderly Arab chief in white robes seen from behind, standing before {KAABA}, holding in his arms a small bundle of white cloth that glows with soft pure white light, no baby visible, morning light.",
  "an old man before the Kaaba holding a glowing bundle")
b("پھر انہوں نے اس بچے کا نام رکھا: محمد، یعنی وہ جس کی بہت تعریف کی جائے۔ لوگوں نے حیران ہو کر کہا: یہ نام تو آپ کے خاندان میں کسی کا نہیں۔", "a",
  "Close-up: old weathered hands with prominent veins raised in prayer, the plain black cloth of the Kaaba blurred behind, warm morning light, dust floating.",
  "old hands raised in prayer")
b("حضرت عبدالمطلب نے فرمایا: میں چاہتا ہوں کہ آسمان میں اللہ اس کی تعریف کرے، اور زمین پر اس کی مخلوق۔", "a",
  "Wide view of the Mecca valley under a vast open sky at golden hour, huge soft clouds lit gold, low houses and the small black cube of the Kaaba tiny in the centre, bare mountains all around, no people.",
  "a desert valley under a vast golden sky")
b("چند دن آپ کو ابو لہب کی کنیز حضرت ثویبہ نے دودھ پلایا، اور گھر میں حضرت امِ ایمن آپ کی دیکھ بھال کرتی تھیں۔", "pl",
  "Inside a humble mud-brick room lit by an oil lamp: a woman in a dark cloth wrap gently rocking a simple wooden cradle, soft pure white light glowing from inside the cradle, nothing visible in it, warm and calm.",
  "a woman rocking a wooden cradle in lamp light")

# 5 HALIMA
scene(chapter="دائی حلیمہ سعدیہ")
b("مکہ کے شریف گھرانوں کا دستور تھا کہ وہ اپنے بچوں کو صحرا کے قبیلوں میں دودھ پلانے والی دائیوں کے سپرد کرتے۔", "a",
  "Black goat-hair Bedouin tents spread across an open desert plain at morning, goats and sheep around them, thin smoke from a cooking fire, wide sky.",
  "Bedouin tents in the desert")
b("صحرا کی کھلی فضا، صاف ہوا اور خالص عربی زبان بچوں کو مضبوط اور فصیح بناتی تھی۔", "a",
  "Wide open desert plain with dry grass tufts bending in the wind, clean clear air, soft clouds, distant hatched mountains, peaceful, no people.",
  "open desert with wind and clear sky")
b("اس سال سخت قحط تھا۔ قبیلہ بنو سعد کی کچھ عورتیں دودھ پیتے بچوں کی تلاش میں مکہ آئیں۔ ان میں حضرت حلیمہ سعدیہ بھی تھیں۔", "p",
  "A small group of Bedouin women in dark robes riding thin donkeys and camels down a dry rocky slope toward the Mecca valley, cracked dry earth, dead bushes, harsh drought light, seen from the side.",
  "Bedouin women riding to a town in a drought")
b("ساتھ میں ان کے شوہر حارث تھے، ان کا اپنا ننھا بیٹا تھا، ایک کمزور سی گدھی، اور ایک بوڑھی اونٹنی جس کے تھنوں میں ایک قطرہ دودھ نہ تھا۔", "a",
  "Close-up: a thin weak grey donkey with bony ribs and an old bony she-camel standing on cracked dry ground, dust on their coats, tired eyes, harsh sun.",
  "a weak donkey and an old thin camel")
b("بھوک کی وجہ سے ان کا بچہ رات بھر روتا رہتا، اور کوئی سو نہ پاتا۔", "p",
  "Night inside a Bedouin tent lit by one small oil lamp: a mother in a dark cloth wrap seen from behind, holding a swaddled baby close to her shoulder, a tired man sitting by the tent pole, deep shadows.",
  "a mother holding a crying baby in a tent at night")
b("مکہ پہنچ کر ہر عورت کو نبی کریم صلی اللہ علیہ وسلم پیش کیے گئے، مگر سب نے انکار کر دیا، کیونکہ آپ یتیم تھے۔ وہ سوچتیں: یتیم بچے کی ماں اور دادا ہمیں کیا دے سکیں گے؟", "p",
  "Several Bedouin women in dark robes walking away from the small wooden door of a humble mud-brick house in ancient Mecca, seen from behind, dusty lane, afternoon light.",
  "women walking away from a house door")
b("دو دن کے اندر سب عورتوں کو بچے مل گئے، صرف حضرت حلیمہ خالی ہاتھ رہ گئیں۔", "p",
  "A lone Bedouin woman in a dark robe standing still beside her thin donkey in a dusty Mecca lane, while in the background the other women ride away carrying wrapped babies, seen from the side.",
  "a lone woman with a donkey while others leave")
b("انہوں نے شوہر سے کہا: خالی ہاتھ لوٹنا اچھا نہیں لگتا، میں اسی یتیم بچے کو لے لیتی ہوں۔ حارث نے کہا: ضرور لے لو، شاید اللہ اسی میں ہمارے لیے برکت رکھ دے۔", "p",
  "A Bedouin husband and wife standing close together talking beside their small tent outside Mecca at sunset, side view, the man leaning on a wooden staff, warm low light.",
  "a Bedouin couple talking at sunset")
b("وہ آپ کو لینے گئیں، اور یہی فیصلہ ان کی زندگی کا سب سے بابرکت فیصلہ بن گیا۔", "pl",
  "Close-up in a doorway: one woman's hands gently passing a small bundle of white cloth glowing with soft pure white light into another woman's waiting hands, no baby visible, warm light.",
  "hands passing a glowing cloth bundle")

# 6 BARAKAH
scene(chapter="برکتوں کا آغاز")
b("جیسے ہی حضرت حلیمہ نے آپ کو گود میں لیا، اللہ نے ان کا دودھ بڑھا دیا۔ آپ نے بھی جی بھر کر پیا، اور ان کے اپنے بیٹے نے بھی۔", "pl",
  "Inside a Bedouin tent: a woman in a dark cloth wrap sitting peacefully, holding close to her chest a small bundle of cloth glowing with soft pure white light, a second swaddled baby sleeping calmly beside her, warm lamp light.",
  "a woman in a tent holding a glowing bundle")
b("حارث اٹھ کر بوڑھی اونٹنی کے پاس گئے، تو دیکھا کہ اس کے تھن دودھ سے بھرے ہوئے ہیں۔", "p",
  "Close-up at night by lamp light: a man's hands milking an old she-camel into a wooden bowl, the bowl filling with white foaming milk, the camel's legs and full udder, stars above.",
  "hands milking a camel into a wooden bowl")
b("اس رات پورے گھر نے پیٹ بھر کر دودھ پیا اور سکون سے سوئے۔ حارث نے کہا: حلیمہ، اللہ کی قسم! تم بہت بابرکت جان لے آئی ہو۔", "a",
  "A small Bedouin tent at night under a sky full of stars, a calm glow from inside, the old camel and the donkey resting peacefully beside it, quiet desert.",
  "a calm tent under a starry sky")
b("واپسی کے سفر میں وہی کمزور گدھی سب سے آگے نکل گئی۔ ساتھ کی عورتیں حیران ہو کر پوچھتیں: حلیمہ، کیا یہ وہی گدھی ہے؟", "p",
  "Wide desert view: a small donkey carrying a woman in a dark robe trotting far ahead of a group of other riders on camels and donkeys, a long dust trail behind it, morning light.",
  "a donkey rider far ahead of a caravan")
b("بنو سعد کا علاقہ مکہ کے جنوب مشرق میں، طائف کی طرف پہاڑی صحرا میں تھا۔", "map",
  "Top-down hand-drawn ink map of western Arabia on aged parchment: the Red Sea coast on the left edge, mountains drawn as small hatched peaks, a small valley town (Mecca), a dotted route line going south-east into a hilly desert area with tiny tent drawings, empty spaces for labels, no letters, no words.",
  "", places=[["مکہ", 21.42, 39.83], ["طائف", 21.27, 40.42], ["بنو سعد", 21.0, 40.55]], route=["مکہ", "بنو سعد"])
b("وہاں بھی قحط تھا، لیکن حلیمہ کی بکریاں شام کو پیٹ بھر کر اور دودھ سے بھری لوٹتیں، جبکہ دوسروں کی بکریاں بھوکی واپس آتیں۔", "a",
  "A healthy flock of goats returning at sunset over dry brown hills toward black Bedouin tents, their bodies full and strong, golden dust in the air.",
  "goats returning to tents at sunset")
b("لوگ اپنے چرواہوں سے کہتے: وہیں چراؤ جہاں حلیمہ کی بکریاں چرتی ہیں! مگر برکت جگہ میں نہیں، اس بچے میں تھی۔", "p",
  "Close-up: a shepherd's hand gripping a long wooden staff on a dry hillside, many goats blurred behind, the far hills hazy, afternoon light.",
  "a shepherd's hand on a staff")
b("آپ بہت تیزی سے بڑھے، اور دو سال میں ایک مضبوط اور تندرست بچے بن گئے۔", "l",
  "Close-up on desert sand beside a Bedouin tent: a line of small child-sized footprints leading away, a soft pure white light glowing gently at the end of the footprints, morning sun.",
  "small footprints in the sand")

# 7 BACK TO MECCA
scene(chapter="واپس مکہ")
b("دو سال پورے ہوئے تو حضرت حلیمہ آپ کو حضرت آمنہ کے پاس لائیں، مگر ان کا دل جدائی پر راضی نہ تھا۔", "pl",
  "A Bedouin woman in a dark robe leading a small donkey toward the low mud-brick houses of Mecca, seen from behind, a soft pure white light glowing gently on the donkey's saddle, evening light.",
  "a woman leading a donkey toward a town")
b("انہی دنوں مکہ میں وبا پھیلی ہوئی تھی۔ حلیمہ نے درخواست کی کہ بچے کو کچھ اور عرصہ ہمارے پاس رہنے دیں۔ حضرت آمنہ مان گئیں۔", "p",
  "Two women in cloth wraps talking at the wooden door of a humble mud-brick house in ancient Mecca, side view, one with her hand on her chest pleading, dusty lane, late afternoon.",
  "two women talking at a doorway")
b("اور آپ پھر سے بنو سعد کی کھلی وادیوں میں لوٹ آئے۔", "a",
  "A wide quiet desert valley with scattered acacia trees and black Bedouin tents at morning, sheep grazing, soft clouds, far mountains.",
  "a desert valley with tents and sheep")

# 8 SHAQ-E-SADR
scene(chapter="شقِ صدر")
b("ایک دن آپ اپنے رضاعی بھائی کے ساتھ خیموں کے پیچھے بکریاں چرا رہے تھے۔", "a",
  "Behind a row of black Bedouin tents: a few young lambs and goats grazing on a gentle sandy slope, a child's small wooden staff lying on the sand, bright day.",
  "lambs grazing behind tents")
b("اچانک رضاعی بھائی گھبرایا ہوا دوڑتا آیا اور چلایا: میرے قریشی بھائی کو سفید لباس والے دو آدمیوں نے پکڑ لیا ہے!", "p",
  "A small Bedouin boy in a simple tunic running in panic toward the tents, seen from behind, kicking up sand, his headcloth flying, the tents ahead.",
  "a boy running toward tents")
b("صحیح مسلم کی روایت کے مطابق حضرت جبرائیل علیہ السلام آئے، آپ کا سینہ مبارک چاک کیا، دل نکالا، اور اس میں سے ایک لوتھڑا نکال کر فرمایا: یہ شیطان کا حصہ تھا۔", "l",
  "A quiet desert hillside where a column of soft pure white light comes down from an opening in the clouds and touches the ground, the light falls on the sand, no figures, no wings, no person, calm and holy.",
  "a column of light from the sky on a hillside")
b("پھر دل کو سونے کے ایک طشت میں زمزم کے پانی سے دھویا، اور واپس اس کی جگہ رکھ دیا۔", "a",
  "Close-up: an ornate golden basin filled with clear shining water resting on desert sand, soft white light reflecting from the water, fine rays in the air, no people.",
  "a golden basin of water glowing")
b("حلیمہ اور حارث دوڑتے ہوئے پہنچے تو آپ کھڑے تھے، چہرے کا رنگ بدلا ہوا تھا، مگر آپ بالکل خیریت سے تھے۔", "pl",
  "A Bedouin man and woman running up a sandy hillside, seen from behind, toward a small calm soft pure white light standing on top of the hill, dramatic sky.",
  "two people running up a hill toward a light")
b("حضرت انس رضی اللہ عنہ فرماتے ہیں کہ میں نے آپ کے سینہ مبارک پر اس سلائی کا نشان خود دیکھا تھا۔", "a",
  "Close-up still life: old blank parchment sheets, a reed pen and a clay ink pot on a wooden desk lit by an oil lamp, no writing on the pages.",
  "old parchment and reed pen")
b("اس واقعے کے بعد حلیمہ ڈر گئیں، اور آپ کو حضرت آمنہ کے پاس مکہ چھوڑ گئیں۔ اس وقت آپ کی عمر چار یا پانچ سال تھی۔", "p",
  "A Bedouin woman in a dark robe walking away alone with her donkey down a dusty lane of ancient Mecca at dusk, seen from behind, looking back over her shoulder, long shadows.",
  "a woman with a donkey walking away at dusk")

# 9 MOTHER
scene(chapter="ماں کی جدائی")
b("جب آپ چھ سال کے ہوئے تو حضرت آمنہ نے یثرب جانے کا ارادہ کیا، تاکہ رشتہ داروں سے ملیں اور شوہر کی قبر کی زیارت کریں۔", "p",
  "A small caravan of two camels leaving the Mecca valley at dawn, a woman in a dark cloth wrap seated in a simple camel litter, seen from behind, mountains ahead.",
  "two camels leaving at dawn")
b("ساتھ میں حضرت امِ ایمن تھیں۔ یہ چھوٹا سا قافلہ کئی دن کا سفر طے کر کے یثرب پہنچا۔", "pl",
  "Wide desert view at golden hour: two camels walking in a line across endless sand dunes, a woman walking beside them holding the rope, a soft pure white light riding gently on the second camel, long shadows.",
  "two camels crossing sand dunes")
b("وہاں وہ تقریباً ایک مہینہ بنو عدی بن نجار کے ہاں ٹھہرے۔", "a",
  "The ancient Yathrib oasis: green date palm groves, low mud-brick houses, a stone well with a wooden pulley, black volcanic rocks in the distance, calm morning, no people.",
  "a desert oasis with date palms")
b("برسوں بعد، ہجرت کے بعد، آپ نے وہ گھر دیکھ کر فرمایا: یہیں میری والدہ میرے ساتھ ٹھہری تھیں، اور اسی تالاب میں میں نے تیرنا سیکھا تھا۔", "a",
  "A small calm pond among date palms in ancient Yathrib, gentle ripples on the water, reflections of palm leaves, soft morning light, no people.",
  "a small pond among date palms")
b("واپسی کے سفر میں، مکہ اور یثرب کے درمیان ابواء کے مقام پر، حضرت آمنہ بیمار ہو گئیں۔", "map",
  "Top-down hand-drawn ink map of western Arabia on aged parchment: the Red Sea coast on the left, mountains drawn as small hatched peaks, a dotted route line from a valley town in the south (Mecca) north to an oasis with date palms (Yathrib), and a small marked stop halfway back, tiny camel drawings, empty spaces for labels, no letters, no words.",
  "", places=[["مکہ", 21.42, 39.83], ["یثرب", 24.47, 39.61], ["ابواء", 23.09, 39.05]], route=["مکہ", "یثرب", "ابواء"])
b("اور وہیں ان کا انتقال ہو گیا۔ چھ سال کا وہ بچہ، جس نے کبھی اپنے والد کو نہیں دیکھا تھا، اب ماں سے بھی جدا ہو گیا۔", "l",
  "A lone fresh desert grave of sand and small stones at Abwa at sunset, a small soft pure white light resting quietly beside the grave, a camel kneeling in the distance, vast empty sky.",
  "a lone grave at sunset with soft light")
b("حضرت امِ ایمن آپ کو سینے سے لگائے مکہ واپس لائیں۔", "pl",
  "Night in the desert: a woman in a dark cloth wrap walking beside a camel under a sky full of stars, seen from behind, holding close a soft pure white light against her shoulder, cold blue moonlight.",
  "a woman and camel walking at night")
b("کئی سال بعد آپ صلی اللہ علیہ وسلم اپنی والدہ کی قبر پر گئے، اور اتنا روئے کہ ساتھ کے صحابہ بھی رو پڑے۔", "pl",
  "A group of men in simple robes standing quietly at a distance with heads bowed, seen from behind, around a lone old desert grave, a soft pure white light standing beside the grave, evening light.",
  "men standing with bowed heads near a grave")

# 10 GRANDFATHER
scene(chapter="دادا کی شفقت")
b("اب آپ کی کفالت دادا حضرت عبدالمطلب نے سنبھالی، جو آپ سے بے پناہ محبت کرتے تھے۔", "pl",
  "An elderly Arab chief in white robes walking slowly through a lane of ancient Mecca, seen from behind, a small soft pure white light walking beside him at his hand, warm evening light.",
  "an old man walking in an old lane")
b("خانہ کعبہ کے سائے میں حضرت عبدالمطلب کے لیے ایک خاص فرش بچھایا جاتا۔ ادب کی وجہ سے ان کے بیٹے بھی اس پر نہیں بیٹھتے تھے، بلکہ اس کے گرد بیٹھتے۔", "p",
  f"In the shade beside {KAABA}: a woven carpet spread on the stone ground, several Arab men in robes sitting respectfully around its edges, nobody on the carpet itself, afternoon light.",
  "a carpet in the shade with men sitting around it")
b("ننھے محمد صلی اللہ علیہ وسلم آتے اور سیدھے اس فرش پر جا بیٹھتے۔ چچا آپ کو ہٹانے لگتے۔", "pl",
  "Close-up of a woven carpet in the shade of a black-draped stone wall, a small soft pure white light resting in the middle of the carpet, men's hands reaching toward it from the edge of the frame.",
  "a glowing light on a carpet, hands reaching")
b("تو حضرت عبدالمطلب فرماتے: میرے بیٹے کو چھوڑ دو، اللہ کی قسم! اس کی شان نرالی ہے۔ اور پیار سے آپ کی پیٹھ پر ہاتھ پھیرتے۔", "l",
  "Close-up: an old weathered hand resting gently and lovingly on a small soft pure white light, a woven carpet below, warm golden light.",
  "an old hand resting gently on a soft light")
b("لیکن یہ سایہ بھی زیادہ دیر نہ رہا۔ جب آپ آٹھ سال کے ہوئے تو حضرت عبدالمطلب کا بھی انتقال ہو گیا۔", "a",
  f"The same woven carpet lying empty in the shade beside {KAABA}, at dusk, dust settling, nobody around.",
  "an empty carpet at dusk")
b("روایت ہے کہ ان کے جنازے کے پیچھے چلتے ہوئے آپ روتے جا رہے تھے۔", "pl",
  "A funeral procession of men in white robes carrying a covered bier on their shoulders through a lane of ancient Mecca at dusk, seen from behind, a small soft pure white light following at the end of the procession.",
  "a funeral procession at dusk")
b("وفات سے پہلے حضرت عبدالمطلب نے آپ کو اپنے بیٹے ابو طالب کے سپرد کیا، جو آپ کے والد حضرت عبداللہ کے سگے بھائی تھے۔", "a",
  "Close-up: an old frail hand firmly clasping the strong hand of a middle-aged man, both in white sleeves, lamp light, emotional.",
  "an old hand clasping a younger hand")
b("ابو طالب کے پاس مال کم اور اولاد زیادہ تھی، لیکن انہوں نے آپ کو اپنی اولاد سے بھی بڑھ کر چاہا۔", "pl",
  "Inside a humble mud-brick house: several children in simple clothes sitting around a small meal of dates and bread on a mat, a middle-aged man seen from behind sitting with them, a small soft pure white light sitting beside him, oil lamp light.",
  "a family meal in a humble home")

# 11 LESSON
scene(chapter="یتیمی کا سبق",
      quran="أَلَمْ يَجِدْكَ يَتِيمًا فَآوَىٰ\nوَوَجَدَكَ ضَالًّا فَهَدَىٰ\nوَوَجَدَكَ عَائِلًا فَأَغْنَىٰ")
b("اللہ تعالیٰ نے سورۃ الضحیٰ میں فرمایا: کیا اس نے آپ کو یتیم نہیں پایا، پھر ٹھکانا دیا؟ اور آپ کو راہ سے ناواقف پایا تو راہ دکھائی۔ اور تنگدست پایا تو غنی کر دیا۔", "card",
  "Soft morning sunlight over the bare mountains of Mecca, gentle haze, wide calm sky with lots of empty space in the centre for text, no people.",
  "")
b("اللہ نے اپنے محبوب کو یتیمی کے دکھ سے گزارا، تاکہ وہ ہر یتیم، ہر غریب اور ہر دکھی دل کا درد خود سمجھیں۔", "a",
  "Golden sun rays breaking through clouds over the Mecca valley, low houses below lit warmly, hopeful and calm, no people.",
  "sun rays over a desert town")
b("اسی لیے آپ صلی اللہ علیہ وسلم نے فرمایا: میں اور یتیم کی کفالت کرنے والا جنت میں اس طرح ہوں گے، اور اپنی دو انگلیوں کو ملا کر دکھایا۔", "p",
  "Close-up at sunset: an adult's hand gently holding a small child's hand as they walk together on a desert path, only hands and sleeves visible, warm golden light.",
  "an adult holding a child's hand")
b("آج ہمارے آس پاس بھی کوئی نہ کوئی یتیم ضرور ہے۔ اس کے سر پر شفقت کا ہاتھ رکھنا، اس کا خیال رکھنا، نبی کریم صلی اللہ علیہ وسلم کی پیاری سنت ہے۔", "p",
  "Close-up: a kind adult's hand resting gently on the cloth-wrapped head of a small child, seen from behind, soft warm light, simple background.",
  "a hand gently on a child's head")

# 12 OUTRO
scene()
b("اگلی قسط میں: ابو طالب کے ساتھ شام کا تجارتی سفر، اور بحیرا راہب کا وہ واقعہ جس نے سب کو حیران کر دیا۔", "p",
  "Wide shot: a trade caravan of camels crossing the desert toward an old stone Christian monastery with a small bell-less tower on a hill near Bosra in Syria, a small cloud floating above the caravan giving it shade, afternoon light.",
  "a caravan approaching an old stone monastery")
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
  "title": "نبی کریم ﷺ کا بچپن: ولادت، دائی حلیمہ اور یتیمی | سیرت النبی ﷺ قسط 2 | Islami Waqiat",
  "description": ("سیرت النبی ﷺ سیریز کی دوسری قسط: والد حضرت عبداللہ کی وفات، ولادتِ مبارک، دائی حلیمہ سعدیہ کے گھر برکتیں، "
                  "شقِ صدر کا واقعہ، والدہ حضرت آمنہ کی وفات، اور دادا حضرت عبدالمطلب کی شفقت۔\n\n"
                  "حوالہ جات: قرآن مجید، سورۃ الضحیٰ؛ صحیح مسلم؛ صحیح بخاری؛ سیرت ابنِ ہشام (ابنِ اسحاق)؛ طبقات ابنِ سعد۔\n\n"
                  "The childhood of Prophet Muhammad ﷺ: birth, Halima Sa'diyah, the opening of the chest, losing his mother and grandfather. Seerah series, episode 2.\n\n"
                  "Background nasheed: \"Alhamdulillah (Vocal Only Nasheed)\" by Jawad Syed, CC BY 3.0, via Wikimedia Commons.\n\n"
                  "#Seerah #IslamicHistory #ProphetMuhammad #IslamiWaqiat"),
  "tags": ["seerah", "islamic history", "prophet muhammad childhood", "halima sadia", "amina", "abdul muttalib",
           "surah ad duha", "islami waqiat", "urdu islamic story", "سیرت النبی", "حلیمہ سعدیہ"],
  "scenes": []
}
md = ["# Ep2 Bachpan: Gemini image prompts\n",
      "Har prompt ka box copy karo, Gemini app mein paste karo. Image ka naam beat number rakhna (e.g. 2.1) jab bot ko bhejo.\n"]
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
print("beats", n, "words", words)
