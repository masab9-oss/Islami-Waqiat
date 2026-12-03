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
b("بارہ سال کا ایک یتیم بچہ اپنے چچا کی اونٹنی کی مہار تھامے کھڑا تھا۔ قافلہ شام جا رہا تھا، اور وہ اپنے چچا سے جدا نہیں ہونا چاہتا تھا۔", "pl",
  "Close-up at ground level: the legs of a loaded camel in the sand at dawn, a rope rein hanging down, and a small soft pure white light standing beside the camel holding the rein, an older man's sandaled feet next to it.",
  "a camel's rein at dawn")
b("کسے خبر تھی کہ اسی سفر میں ایک بوڑھا راہب اس بچے کو دیکھ کر پہچان لے گا کہ یہ کون ہے۔", "p",
  "An old Christian monk in a dark hooded wool robe standing at the small arched window of an old stone monastery, seen from behind, looking down at a distant camel caravan crossing the desert.",
  "a monk at a monastery window watching a caravan")
b("اور یہی بچہ جوان ہو کر پورے مکہ میں صادق اور امین کے نام سے پہچانا جائے گا۔", "a",
  "Wide shot of the ancient Mecca valley at golden morning light, low mud-brick houses, bare brown mountains, long soft shadows, calm and peaceful, no people.",
  "an ancient desert town at morning")
b("یہ کہانی ہے نبی کریم صلی اللہ علیہ وسلم کی جوانی کی: سچائی، امانت اور انصاف کی کہانی۔", "l",
  "Golden sunrise over bare brown mountains around the Mecca valley, a gentle pure white light rising softly from the valley and spreading over the land, calm and hopeful.",
  "sunrise over desert mountains")

# 2 INTRO
scene(chapter="سیرت النبی ﷺ  ·  قسط 3")
b("پچھلی قسط میں ہم نے دیکھا کہ آٹھ سال کی عمر تک آپ صلی اللہ علیہ وسلم والد، والدہ اور دادا، تینوں کے سائے سے محروم ہو گئے۔", "a",
  "Close-up: three small clay oil lamps standing in a row on a dim mud-brick shelf, all three just blown out, thin lines of smoke rising from each, quiet and sad, no people.",
  "three oil lamps blown out")
b("وفات سے پہلے دادا حضرت عبدالمطلب نے آپ کو اپنے بیٹے ابو طالب کے سپرد کیا، جو آپ کے والد کے سگے بھائی تھے۔", "pl",
  "The doorway of a humble mud-brick house in ancient Mecca at dusk: a middle-aged Arab man in a brown cloak and turban standing at the door, seen from behind, and a small soft pure white light beside him at his side.",
  "a man at a doorway at dusk")
b("آج کی قسط میں ہم آپ کی زندگی کا اگلا سفر دیکھیں گے: بارہ سال کی عمر سے لے کر جوانی تک۔", "a",
  "A narrow dusty path winding north out of the Mecca valley into the open desert at golden hour, camel footprints in the sand, long soft shadows, no people.",
  "a desert path leaving a town")

# 3 ABU TALIB
scene(chapter="چچا ابو طالب کا گھر")
b("ابو طالب مکہ کے معزز سردار تھے، مگر ان کے پاس مال کم تھا اور گھر میں بچے زیادہ۔", "p",
  "Inside a humble mud-brick house: a dignified middle-aged man in a plain brown cloak sitting on a worn woven mat, seen from the side, a few clay pots and one small sack of grain, several small children's sandals by the door, warm oil lamp light.",
  "a humble home with a seated man")
b("اس کے باوجود وہ اپنے یتیم بھتیجے کو اپنی اولاد سے بڑھ کر چاہتے تھے۔ رات کو اپنے پاس سلاتے، اور جہاں جاتے ساتھ لے جاتے۔", "pl",
  "Close-up at night inside a dim room: a man's large protective hand resting on a rough wool blanket beside a small soft pure white light lying on a sleeping mat, one oil lamp glowing low.",
  "a hand resting near a soft light at night")
b("ابو طالب کی اہلیہ حضرت فاطمہ بنت اسد بھی آپ کا ماں کی طرح خیال رکھتی تھیں۔", "pl",
  "Close-up: a woman's gentle hands with cloth sleeves pouring fresh milk from a clay jug into a small wooden bowl, set down beside a small soft pure white light, warm morning light in a simple kitchen.",
  "a woman's hands pouring milk")
b("آپ بچپن ہی سے باقی بچوں سے مختلف تھے: کم بولتے، سچ بولتے، اور کبھی کسی کو تکلیف نہ دیتے۔", "pl",
  "A narrow lane of ancient Mecca in afternoon light: a small soft pure white light standing calmly in the shade of a wall in the foreground, out of focus in the background a few children in robes playing with a ball of cloth.",
  "a quiet lane with children playing far away")

# 4 JOURNEY TO SHAM
scene(chapter="شام کا سفر")
b("جب آپ کی عمر بارہ سال ہوئی تو ابو طالب نے قریش کے تجارتی قافلے کے ساتھ شام جانے کا ارادہ کیا۔", "p",
  "Early morning in ancient Mecca: men in robes and turbans loading bundles of leather and cloth onto kneeling camels, ropes being tied, dust in the air, seen from behind and the side.",
  "men loading camels at dawn")
b("روانگی کا وقت آیا تو آپ نے چچا کی اونٹنی کی مہار پکڑ لی۔ جدائی کا غم آپ کو بے چین کر رہا تھا۔", "pl",
  "Close-up: a rough rope rein of a camel held tightly, the rein leading into a small soft pure white light, the camel's legs and an older man's hand reaching down in the background, dawn light.",
  "a hand holding a camel rein")
b("ابو طالب کا دل بھر آیا۔ کہنے لگے: اللہ کی قسم، میں اسے اپنے ساتھ لے جاؤں گا، نہ یہ مجھ سے جدا ہو گا، نہ میں اس سے۔", "pl",
  "A man's strong arms gently helping a small soft pure white light up onto the saddle of a kneeling camel, other camels of the caravan standing ready behind, warm dawn light.",
  "a man helping someone onto a camel")
b("یہ قافلہ مکہ سے نکلا، یثرب کے قریب سے گزرا، اور ہفتوں کا سفر طے کر کے شام کے شہر بُصریٰ پہنچا۔", "map",
  "Top-down hand-drawn ink map of western Arabia and southern Syria on aged parchment: the Red Sea coast on the left, mountains drawn as small hatched peaks, a long dotted route line from a valley town in the south north past an oasis with date palms to a walled stone town in the far north, tiny camel drawings, empty spaces for labels, no letters, no words.",
  "", places=[["مکہ", 21.42, 39.83], ["یثرب", 24.47, 39.61], ["بُصریٰ", 32.52, 36.48]], route=["مکہ", "یثرب", "بُصریٰ"])
b("روایات میں آتا ہے کہ راستے میں سخت گرمی تھی، مگر بادل کا ایک ٹکڑا قافلے کے اوپر سایہ کیے ساتھ ساتھ چل رہا تھا۔", "pl",
  "Wide shot from a rocky ridge: a long camel caravan crossing hot rolling sand dunes under a harsh sun, one single small white cloud floating low directly above the caravan casting a soft shadow on it, a tiny soft white light among the riders.",
  "a caravan under a small cloud")
b("بُصریٰ کے قریب ایک پرانی خانقاہ تھی، جہاں بحیرا نام کا ایک عیسائی راہب رہتا تھا۔", "a",
  "An old stone Christian monastery with thick walls and a small bell-less tower on a low hill near the town of Bosra in Syria, a few olive trees, afternoon light, no people.",
  "an old stone monastery on a hill")
b("بحیرا پچھلی آسمانی کتابوں کا بڑا عالم تھا۔ قافلے اکثر وہاں سے گزرتے، مگر وہ کبھی کسی کی طرف توجہ نہ دیتا تھا۔", "p",
  "Close-up inside a dim stone cell: an old monk's wrinkled hands in dark wool sleeves turning the pages of a large old handwritten manuscript by candle light, the writing too blurred to read.",
  "old hands turning pages of an old book")

# 5 BAHIRA
scene(chapter="بحیرا راہب")
b("اس دن بحیرا نے کچھ عجیب دیکھا۔ ایک بادل قافلے کے ساتھ ساتھ چل رہا تھا۔", "p",
  "Over the shoulder of an old monk in a dark hooded robe at a stone window: far below, a camel caravan approaching across the plain, a single small white cloud floating right above it.",
  "a monk watching a caravan with a cloud")
b("قافلہ خانقاہ کے قریب ایک درخت کے نیچے ٹھہرا، تو درخت کا سایہ آپ کی طرف جھک گیا۔", "l",
  "A lone wide old tree near a stone monastery, its leafy branches leaning down low and casting a deep cool shade over a small soft pure white light sitting beneath it, resting camels nearby, bright hot afternoon.",
  "a tree's shade bending over a soft light")
b("بحیرا نے فوراً کھانا تیار کروایا، اور قریش کے پورے قافلے کو دعوت بھیجی: چھوٹا، بڑا، غلام، آزاد، سب آئیں۔", "a",
  "Close-up: a long low wooden table inside a stone hall laid with flat bread, bowls of dates, olives and clay cups of water, warm window light, waiting for guests, no people.",
  "a table set with bread and dates")
b("قافلے والے حیران ہوئے۔ ایک شخص نے کہا: بحیرا! ہم برسوں سے یہاں سے گزر رہے ہیں، آج تمہیں کیا ہو گیا؟", "p",
  "A group of Arab merchants in travel robes and turbans standing at the stone door of a monastery, one of them raising his open hand in surprise, the old monk in a dark hooded robe welcoming them, seen from the side.",
  "merchants at a monastery door")
b("سب کھانے پر آ گئے، مگر کم عمر ہونے کی وجہ سے آپ کو سامان کے پاس درخت کے نیچے چھوڑ آئے۔", "l",
  "Bundles of trade goods and leather saddle bags piled under the shade of an old tree, a small soft pure white light sitting quietly beside them, camels resting, the monastery in soft focus behind.",
  "baggage under a tree")
b("بحیرا نے سب کو غور سے دیکھا، مگر جن نشانیوں کی اسے تلاش تھی، وہ کسی میں نظر نہ آئیں۔", "p",
  "Inside a stone hall: merchants in robes and turbans seated along a low table eating, in the foreground the old monk in a dark hooded robe standing and looking over them, seen from behind.",
  "a monk looking over seated guests")
b("اس نے پوچھا: کیا کوئی پیچھے رہ گیا ہے؟ کہا گیا: صرف ایک لڑکا، سامان کے پاس۔ بحیرا نے کہا: اسے بھی بلا لاؤ۔", "p",
  "Close-up: the old monk's wrinkled hand pointing out through the open stone doorway toward a distant tree where camels rest, a merchant's head turning to look.",
  "a hand pointing out of a doorway")
b("جب آپ تشریف لائے تو بحیرا آپ کو بہت غور سے دیکھتا رہا، اور آپ سے کئی سوال کیے۔", "pl",
  "The old monk in a dark hooded robe kneeling slightly in a stone hall, facing a small soft pure white light standing before him, warm window light falling between them, merchants blurred in the background.",
  "a monk facing a soft light")
b("اس نے کہا: میں تمہیں لات اور عُزّیٰ کی قسم دے کر پوچھتا ہوں۔ آپ نے فرمایا: مجھ سے ان کے نام پر کچھ نہ پوچھیں، اللہ کی قسم مجھے ان سے زیادہ کسی چیز سے نفرت نہیں۔", "a",
  "Two crude carved stone idols standing in a dark corner, cracked and covered in dust, fading into shadow, while bright clean daylight shines from the other side of the frame, no people.",
  "old stone idols in shadow")
b("پھر بحیرا نے اللہ کے نام پر سوال کیے، اور آپ کے ہر جواب میں وہی باتیں پائیں جو اس کی کتابوں میں لکھی تھیں۔", "p",
  "Close-up: an old monk's finger tracing lines of faded handwriting in a large old manuscript, his other hand resting on his chest, candle light, the writing too blurred to read.",
  "a finger tracing lines in an old book")
b("پھر اس نے آپ کے دونوں کندھوں کے درمیان مہرِ نبوت دیکھی، بالکل ویسی ہی جیسی کتابوں میں بیان ہوئی تھی۔", "pl",
  "Close-up: an old monk's trembling hands lowered in awe, in front of him a soft pure white light glowing a little brighter at its centre, dust floating in a beam of window light.",
  "a monk's hands lowered in awe before a light")
b("بحیرا نے ابو طالب سے پوچھا: یہ لڑکا تمہارا کیا لگتا ہے؟ کہا: میرا بیٹا۔ بحیرا نے کہا: یہ تمہارا بیٹا نہیں، اس کا والد زندہ نہیں ہو سکتا۔", "p",
  "Two men standing face to face in profile in a stone hall: the old monk in a dark hooded robe and a dignified Arab man in a brown cloak and turban, serious conversation, warm side light.",
  "two men talking in a stone hall")
b("ابو طالب نے کہا: یہ میرا بھتیجا ہے، اس کا والد اس کی پیدائش سے پہلے وفات پا گیا تھا۔ بحیرا نے کہا: تم نے سچ کہا۔", "p",
  "Close-up: the old monk's hand resting firmly on the shoulder of the Arab man in a brown cloak, both seen from the side, soft light, quiet and serious.",
  "a hand on a man's shoulder")
b("پھر بحیرا نے کہا: اپنے بھتیجے کو واپس لے جاؤ، اور اسے دشمنوں سے بچا کر رکھو۔ تمہارے اس بھتیجے کی بڑی شان ہونے والی ہے۔", "p",
  "The old monk in a dark hooded robe standing at the monastery gate at sunset, raising one hand toward the south as if giving a warning, the Arab man in a brown cloak listening, camels behind.",
  "a monk giving advice at a gate")
b("ابو طالب نے جلد تجارت مکمل کی، اور آپ کو حفاظت کے ساتھ مکہ واپس لے آئے۔", "pl",
  "Wide shot at dusk: a small group of camels with riders in robes heading south across the desert back home, a small soft pure white light riding close beside the lead camel, long shadows.",
  "a small caravan returning at dusk")

# 6 SHEPHERD
scene(chapter="محنت کی کمائی")
b("مکہ واپس آ کر آپ نے کسی پر بوجھ بننا پسند نہ کیا، بلکہ اپنی محنت سے روزی کمانا شروع کی۔", "a",
  "Close-up: a simple wooden shepherd's staff leaning against a rock on a hillside outside Mecca at sunrise, a small flock of sheep and goats out of focus behind, no people.",
  "a shepherd's staff at sunrise")
b("صحیح بخاری میں ہے کہ آپ صلی اللہ علیہ وسلم نے فرمایا: اللہ نے کوئی نبی ایسا نہیں بھیجا جس نے بکریاں نہ چرائی ہوں۔", "a",
  "Wide shot: a flock of sheep and goats grazing peacefully on a rocky slope of the bare brown mountains of Mecca, soft morning haze, no people.",
  "sheep grazing on a mountain slope")
b("صحابہ نے پوچھا: اور آپ نے بھی؟ فرمایا: ہاں، میں چند قیراط کے بدلے مکہ والوں کی بکریاں چرایا کرتا تھا۔", "a",
  "Close-up: a few small old copper coins resting on a flat rock beside a wooden shepherd's staff and a leather water skin, sheep's hooves passing in the background, no people.",
  "a few coins beside a shepherd's staff")
b("بکریاں چرانا صبر، نرمی اور ذمہ داری سکھاتا ہے۔ اور ایک دن یہی چرواہا پوری انسانیت کی رہنمائی کرنے والا تھا۔", "l",
  "Wide shot at golden hour: a flock of sheep and goats calmly following a soft pure white light down a hillside path toward the Mecca valley, long gentle shadows.",
  "sheep following a soft light down a hill")

# 7 FIJAR
scene(chapter="حرب الفجار")
b("جب آپ کی عمر چودہ یا پندرہ سال تھی، تو قریش اور قبیلہ قیس عیلان کے درمیان ایک بڑی جنگ ہوئی۔", "p",
  "Wide shot: two lines of warriors in robes and turbans with spears and shields standing far apart on two opposite desert ridges, banners in the wind, dust rising, tiny distant figures.",
  "two groups of warriors on desert ridges")
b("یہ جنگ حرمت والے مہینوں میں لڑی گئی، جن میں عرب لڑائی کو حرام سمجھتے تھے۔ اسی لیے اسے حرب الفجار کہا گیا، یعنی حرمت توڑنے کی جنگ۔", "a",
  "A thin crescent moon over a silent desert valley at night, a few campfires far below, cold blue shadows, no people visible.",
  "a crescent moon over a desert camp")
b("آپ نے خود لڑائی نہیں کی۔ آپ فرماتے ہیں: میں اپنے چچاؤں کو تیر اٹھا اٹھا کر دیتا تھا۔", "pl",
  "Close-up: a bundle of wooden arrows held out by a small soft pure white light toward an older man's open hand in a robe sleeve, a leather quiver hanging at his side, dusty light.",
  "arrows being handed to a man")
b("جنگ ختم ہوئی، مگر بہت سے گھروں میں دکھ چھوڑ گئی۔ مکہ کے سمجھدار لوگ سوچنے لگے کہ ظلم کا یہ سلسلہ کیسے رکے۔", "p",
  "Inside a dim courtyard at night: a few elderly men in cloaks and turbans sitting in a circle around a small oil lamp, heads lowered in thought, seen from behind and the side.",
  "elders thinking around a lamp")

# 8 HILF AL FUDUL
scene(chapter="حلف الفضول")
b("انہی دنوں یمن کے قبیلہ زبید کا ایک تاجر مکہ آیا، اور اپنا سامان مکہ کے ایک سردار عاص بن وائل کو بیچا۔", "p",
  "A traveling Yemeni merchant in a simple robe and turban unloading bales of goods from a camel in front of a large house in ancient Mecca, a richly dressed man in a fine cloak standing at the door, seen from the side.",
  "a merchant selling goods at a big house")
b("عاص بن وائل نے سامان تو رکھ لیا، مگر قیمت دینے سے صاف انکار کر دیا۔", "p",
  "Close-up: a rich man's ringed hand pushing away a poor merchant's open empty palm, the bales of goods stacked behind the rich man, harsh shadow.",
  "a hand pushing away an empty palm")
b("پردیسی تاجر کا مکہ میں کوئی مددگار نہ تھا۔ وہ جبلِ ابو قبیس پر چڑھا، اور بلند آواز سے قریش کو انصاف کے لیے پکارا۔", "p",
  "Wide shot: a lone man in a robe standing on the rocky top of a mountain above the ancient Mecca valley, both arms raised, calling out, the small Kaaba and mud-brick houses far below, morning light.",
  "a man calling out from a mountain top")
b("یہ پکار سن کر آپ کے چچا زبیر بن عبدالمطلب اٹھے، اور قریش کے کئی خاندانوں کو عبداللہ بن جُدعان کے گھر جمع کیا۔", "p",
  "The open courtyard of a large mud-brick house in ancient Mecca in the evening: many men in cloaks and turbans arriving and gathering, oil lamps and torches on the walls, seen from behind.",
  "men gathering in a courtyard at evening")
b("بنو ہاشم، بنو مطلب، بنو اسد، بنو زہرہ اور بنو تیم نے مل کر عہد کیا: مکہ میں کسی پر بھی ظلم ہو، مقامی ہو یا پردیسی، ہم سب مظلوم کا ساتھ دیں گے، جب تک اسے اس کا حق نہ مل جائے۔", "p",
  "Close-up: many men's hands in robe sleeves placed one on top of another in the centre of a circle, firm promise, warm lamp light.",
  "many hands placed together in a promise")
b("پھر یہ سب عاص بن وائل کے پاس گئے، اور اس تاجر کا مال اسے واپس دلوایا۔", "p",
  "Close-up: the bales of goods being handed back into the Yemeni merchant's grateful hands, several men in cloaks standing firmly behind him, daylight.",
  "goods handed back to a merchant")
b("اس عہد کو حلف الفضول کہا جاتا ہے۔ نوجوان محمد صلی اللہ علیہ وسلم بھی اس میں شریک تھے، اس وقت آپ کی عمر تقریباً بیس سال تھی۔", "pl",
  "The lamp-lit courtyard of the gathering, men in cloaks standing in a circle seen from behind, and among them a tall soft pure white light standing calmly.",
  "a soft light among men in a courtyard")
b("نبوت کے بعد آپ نے فرمایا: میں عبداللہ بن جدعان کے گھر ایک ایسے عہد میں شریک ہوا کہ اس کے بدلے مجھے سرخ اونٹ بھی ملیں تو پسند نہ کروں۔ اگر اسلام میں بھی مجھے اس کی طرف بلایا جائے تو میں ضرور جاؤں گا۔", "a",
  "A herd of fine reddish-brown camels standing in the desert at sunset, their coats glowing warm red in the low sun, no people.",
  "red camels at sunset")

# 9 AL AMEEN
scene(chapter="الصادق الامین")
b("جوانی کی عمر وہ ہوتی ہے جب انسان آسانی سے بھٹک جاتا ہے۔ مگر اللہ نے آپ کو ہر برائی سے محفوظ رکھا۔", "l",
  "Night in ancient Mecca: a small soft pure white light walking alone along a dark quiet lane away from a noisy lit gathering of torches in the far background.",
  "a soft light walking away from a lit gathering at night")
b("روایت ہے کہ ایک رات آپ نے شہر میں ہونے والی ایک محفل دیکھنے کا ارادہ کیا، مگر راستے ہی میں اللہ نے آپ پر نیند طاری کر دی، اور آنکھ تب کھلی جب دھوپ نکل آئی تھی۔", "l",
  "A soft pure white light resting on the sand beside a low mud-brick wall at the edge of town, early sunrise rays just touching it, the lane empty and quiet.",
  "a soft light at sunrise by a wall")
b("آپ نے کبھی کسی بت کے آگے سر نہیں جھکایا، کبھی شراب کو ہاتھ نہیں لگایا، اور کبھی جھوٹ نہیں بولا۔", "a",
  "Close-up: an untouched clay wine cup left full on a stone ledge beside a small crude stone idol covered in dust, in deep shadow, cold and abandoned, no people.",
  "an untouched cup beside a dusty idol")
b("آپ کی سچائی اور امانت داری ایسی تھی کہ مکہ کے لوگ آپ کو الصادق اور الامین کہنے لگے، یعنی سچا اور امانت دار۔", "pl",
  "A busy market street of ancient Mecca: merchants in robes and turbans at stalls of cloth and dates turning their heads respectfully toward a soft pure white light passing by, morning light.",
  "people in a market looking toward a light")
b("لوگ اپنی قیمتی چیزیں آپ کے پاس امانت رکھواتے، اور جانتے تھے کہ یہ ہر حال میں انہیں واپس ملیں گی۔", "pl",
  "Close-up: a man's hands in robe sleeves carefully handing a small tied leather pouch toward a soft pure white light, warm lamp light, trust.",
  "hands giving a leather pouch")
b("حتیٰ کہ جو لوگ بعد میں آپ کے مخالف بنے، وہ بھی آپ کی سچائی کی گواہی دیتے تھے۔", "p",
  "A group of Quraysh chiefs in rich cloaks and turbans standing together in the shade near the Kaaba, seen from behind, one nodding in agreement, late afternoon light, the Kaaba a plain cube draped in black cloth in soft focus.",
  "chiefs standing near the Kaaba")

# 10 LESSON
scene(chapter="اعلیٰ اخلاق", quran="وَإِنَّكَ لَعَلَىٰ خُلُقٍ عَظِيمٍ")
b("اللہ تعالیٰ نے سورۃ القلم میں فرمایا: اور بے شک آپ اخلاق کے بہت بلند مرتبے پر ہیں۔", "card",
  "Soft morning sunlight over the bare mountains of Mecca, gentle haze, wide calm sky with lots of empty space in the centre for text, no people.")
b("یہ اخلاق نبوت سے پہلے ہی آپ کی پہچان بن چکا تھا۔ لوگ دلیل سے پہلے آپ کا کردار دیکھتے تھے۔", "l",
  "Sun rays breaking through clouds over the ancient Mecca valley, a gentle pure white light glowing softly from the town, calm and hopeful.",
  "sun rays over a desert town")
b("آج ہمارے لیے سبق یہ ہے: سچ بولنا، امانت لوٹانا، اور مظلوم کا ساتھ دینا۔ یہی نبی کریم صلی اللہ علیہ وسلم کی پیاری سنت ہے۔", "p",
  "Close-up: a strong hand reaching down and firmly gripping a weaker hand to help someone up from the dusty ground, warm light.",
  "a hand helping another up")
b("بازار ہو یا گھر، دوستی ہو یا کاروبار، ہمارا کردار ہی ہماری اصل پہچان ہے۔", "p",
  "Close-up: an old brass balance scale on a market stall perfectly level, a merchant's honest hands weighing dates, soft morning light.",
  "a balanced scale in a market")

# 11 OUTRO
scene()
b("اگلی قسط میں: حضرت خدیجہ رضی اللہ عنہا کا تجارتی قافلہ، اور وہ مبارک نکاح جس نے تاریخ کا رخ بدل دیا۔", "p",
  "Wide shot: a rich trade caravan of many loaded camels leaving the Mecca valley at dawn heading north, riders in robes and turbans, dust glowing in the low sun.",
  "a rich caravan leaving at dawn")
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
  "title": "بحیرا راہب اور صادق و امین کی جوانی | سیرت النبی ﷺ قسط 3 | Islami Waqiat",
  "description": ("سیرت النبی ﷺ سیریز کی تیسری قسط: چچا ابو طالب کی کفالت، بارہ سال کی عمر میں شام کا سفر اور بحیرا راہب کا واقعہ، "
                  "بکریاں چرانا، حرب الفجار، حلف الفضول، اور مکہ میں الصادق الامین کا لقب۔\n\n"
                  "حوالہ جات: قرآن مجید، سورۃ القلم؛ صحیح بخاری؛ جامع ترمذی؛ سیرت ابنِ ہشام (ابنِ اسحاق)؛ طبقات ابنِ سعد۔\n\n"
                  "The youth of Prophet Muhammad ﷺ: the journey to Syria with Abu Talib, the monk Bahira, shepherding, Hilf al-Fudul and the title Al-Amin. Seerah series, episode 3.\n\n"
                  "Background nasheed: \"Alhamdulillah (Vocal Only Nasheed)\" by Jawad Syed, CC BY 3.0, via Wikimedia Commons.\n\n"
                  "#Seerah #IslamicHistory #ProphetMuhammad #IslamiWaqiat"),
  "tags": ["seerah", "islamic history", "bahira monk", "abu talib", "hilf al fudul", "al amin",
           "prophet muhammad youth", "islami waqiat", "urdu islamic story", "سیرت النبی", "بحیرا راہب", "صادق امین"],
  "scenes": []
}
md = ["# Ep3 Bahira + Sadiq Ameen: image prompts\n",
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
