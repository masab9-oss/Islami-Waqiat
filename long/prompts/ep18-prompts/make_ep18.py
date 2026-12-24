import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
from seerah_lib import *

# Sources: Quran 9:108; Sahih Bukhari 3906 (ten-odd nights in Quba, mosque on taqwa, the camel kneels at the land of
# Sahl and Suhayl, bought not taken, carrying bricks), 3925 (al-Bara: Madinah never so happy), 446 (mud brick, palm
# trunks, palm-leaf roof); Sahih Muslim 2053 (Abu Ayyub's house, lower floor); Tirmidhi 2485 (Abdullah bin Salam);
# Sirat Ibn Hisham / Ibn Ishaq (first Friday in Banu Salim, tribes holding the rein, "leave her, she is commanded").
# Rules: the Prophet = soft white light; nobody's face shown; "Tala'al Badru" NOT used (weak chain).

# 1 HOOK
scene()
b("ہر قبیلہ آگے بڑھ کر اونٹنی کی لگام پکڑتا: یا رسول اللہ، ہمارے پاس رکیے، ہمارے پاس گھر بھی ہے، طاقت بھی۔", "p",
  "A crowded street of a palm oasis town: many men in cloaks reaching out toward the rein of a tall camel, seen from behind, excited, sunlight through palm fronds.",
  "men reaching for a camel's rein")
b("آپ فرماتے: اسے چھوڑ دو، یہ اللہ کے حکم سے چل رہی ہے۔", "pl",
  "A tall camel walking slowly through a joyful crowd in a palm-lined street, a soft pure white light upon the camel's saddle, people stepping aside, seen from behind.",
  "a camel walking on, people stepping aside")
b("پورا شہر سانس روکے دیکھ رہا تھا۔ اونٹنی کہاں بیٹھے گی؟", "a",
  "Close-up: a camel's legs and padded feet stepping slowly on a dusty sandy path between mud-brick walls, palm shadows, no people.",
  "a camel's feet on a dusty path")

# 2 INTRO
scene(chapter="سیرت النبی ﷺ  ·  قسط 18")
b("پچھلی قسط میں ہم نے دیکھا کہ آپ ہجرت کی رات تلواروں کے بیچ سے نکلے، غارِ ثور میں تین راتیں رہے، اور قبا پہنچے۔", "a",
  "A small palm village on the edge of a black stone plain at sunrise, mud-brick houses among date palms, peaceful, no people.",
  "a palm village at sunrise")

# 3 QUBA
scene(chapter="قبا میں قیام")
b("صحیح بخاری میں ہے کہ آپ قبا میں بنو عمرو بن عوف کے پاس دس سے کچھ زیادہ راتیں ٹھہرے۔", "pl",
  "A simple courtyard of a mud-brick house among date palms, a soft pure white light under a palm tree, men in cloaks sitting around in respect, seen from behind.",
  "a white light in a palm courtyard")
b("یہیں وہ مسجد بنی جس کی بنیاد پہلے دن سے تقویٰ پر رکھی گئی۔", "p",
  "Men in cloaks laying the first rows of mud bricks for a simple low square mosque among date palms, seen from behind, morning light.",
  "men laying the first mud bricks of a mosque")

scene(chapter="سورۃ التوبہ", quran="لَّمَسْجِدٌ أُسِّسَ عَلَى التَّقْوَىٰ مِنْ أَوَّلِ يَوْمٍ أَحَقُّ أَن تَقُومَ فِيهِ")
b("وہ مسجد جس کی بنیاد پہلے دن سے تقویٰ پر رکھی گئی، زیادہ حق رکھتی ہے کہ آپ اس میں کھڑے ہوں۔", "card",
  "A low simple mud-brick mosque wall among date palms in soft dawn light, lots of empty space in the centre for text, no people.")
b("اسی دوران حضرت علی بھی، مکہ میں امانتیں لوٹا کر، پیدل چلتے ہوئے قبا آ پہنچے۔", "p",
  "A tired young man in a dusty dark cloak walking alone on a long desert road toward green palm trees, seen from behind, evening light.",
  "a tired young man walking toward the palms")

# 4 FIRST FRIDAY
scene(chapter="پہلا جمعہ")
b("پھر آپ مدینہ کی طرف چلے۔ ابنِ اسحاق لکھتے ہیں کہ راستے میں بنو سالم کی وادی میں جمعہ کا وقت ہوا، اور آپ نے وہیں پہلا جمعہ پڑھایا۔", "pl",
  "A green valley with palm trees: rows of men in cloaks sitting on the ground facing a soft pure white light in front of them, seen from behind, midday light.",
  "rows of men sitting before a white light in a valley")
b("یہ مدینہ کے لیے ایک نئی زندگی کا آغاز تھا۔", "a",
  "Wide view of the palm oasis of Yathrib from a low hill, mud-brick houses and green palm groves spreading to the horizon, bright day, no people.",
  "the palm oasis of Yathrib from a hill")

scene(chapter="مدینہ کا سفر")
b("قبا سے مدینہ کا فاصلہ تھوڑا سا ہی تھا۔", "map",
  "Top-down hand-drawn ink map on aged parchment: the oasis of Yathrib with palm groves, a small village to its south, black lava fields on both sides, a dotted route line, empty spaces for labels, no letters, no words.",
  "", places=[["قبا", 24.44, 39.62], ["مدینہ", 24.47, 39.61]], route=["قبا", "مدینہ"])

# 5 THE WELCOME
scene(chapter="استقبال")
b("صحیح بخاری میں حضرت براء کہتے ہیں: میں نے مدینہ والوں کو کبھی کسی چیز پر اتنا خوش نہیں دیکھا جتنا آپ کے آنے پر۔", "p",
  "A crowd of men and boys in cloaks on flat mud-brick rooftops and along a palm-lined street, waving their arms in joy, seen from behind, bright sunlight.",
  "a crowd on rooftops waving in joy")
b("چھوٹے بچے اور خادم گلیوں میں دوڑ رہے تھے اور پکار رہے تھے: اللہ کے رسول آ گئے، اللہ کے رسول آ گئے!", "p",
  "Small boys in simple tunics and head cloths running happily down a dusty lane between mud-brick houses, seen from behind, dust in the sunlight.",
  "boys running happily down a lane")
b("ہر انصاری چاہتا تھا کہ مہمان اسی کے گھر اترے۔", "p",
  "Several men in cloaks standing at the open doors of their mud-brick houses, arms open in welcome, seen from behind, looking down the street.",
  "men at their doors, arms open")

# 6 THE CAMEL KNEELS
scene(chapter="اونٹنی بیٹھ گئی")
b("اونٹنی چلتی رہی، چلتی رہی، اور ایک کھلی جگہ پر جا کر بیٹھ گئی۔ یہ کھجوریں سکھانے کی جگہ تھی۔", "a",
  "An open sandy yard with dates drying on palm mats, a few palm trunks, a camel kneeling down in the middle with its saddle, no people.",
  "a camel kneeling in a date-drying yard")
b("آپ نے فرمایا: ان شاء اللہ، یہی ٹھکانا ہے۔", "l",
  "A soft pure white light beside a kneeling camel in a sunny open yard among palm trees, calm and peaceful.",
  "a white light beside a kneeling camel")
b("یہ زمین دو یتیم بچوں، سہل اور سہیل کی تھی۔ انہوں نے کہا: ہم یہ آپ کو تحفہ دیتے ہیں۔", "p",
  "Two young boys in simple tunics and head cloths standing in the sunny yard, one offering with open hands, seen from behind, palm shadows.",
  "two boys offering the yard")
b("مگر آپ نے تحفے میں لینے سے انکار کیا، اور زمین کی پوری قیمت ادا کر کے خریدی۔", "a",
  "Close-up: a small leather pouch of silver coins placed on a wooden board beside a palm-leaf mat, sunlight, no faces, no hands.",
  "a pouch of coins on a board")

# 7 ABU AYYUB
scene(chapter="ابو ایوب انصاری کا گھر")
b("سب سے قریب گھر حضرت ابو ایوب انصاری کا تھا۔ وہ خوشی سے آپ کا سامان اٹھا کر اپنے گھر لے گئے۔", "p",
  "A man in a dark cloak carrying saddle bags joyfully toward a two-storey mud-brick house, seen from behind, afternoon light.",
  "a man carrying saddle bags to his house")
b("صحیح مسلم میں ہے کہ آپ نیچے کی منزل میں ٹھہرے، اور ابو ایوب اوپر۔ ابو ایوب کو یہ گوارا نہ تھا کہ وہ آپ کے اوپر چلیں۔", "p",
  "Night inside an upper room of a mud-brick house: a man and a woman in cloaks moving quietly to one corner, the woman fully covered, seen from behind, a small lamp.",
  "a couple tiptoeing in an upper room")
b("ابنِ اسحاق لکھتے ہیں کہ ایک رات پانی کا گھڑا ٹوٹ گیا۔ میاں بیوی نے اپنی واحد چادر سے پانی سکھایا کہ کہیں ایک قطرہ بھی نیچے نہ ٹپکے۔", "a",
  "Close-up: a broken clay water jar on a wooden floor, a wool blanket pressed onto the spilled water, lamp light, no faces, no hands.",
  "a blanket soaking up spilled water")

# 8 THE MOSQUE
scene(chapter="مسجدِ نبوی")
b("پھر اسی زمین پر مسجد بننے لگی۔ کچی اینٹوں کی دیواریں، کھجور کے تنوں کے ستون، اور کھجور کے پتوں کی چھت۔", "p",
  "Men in cloaks building a simple mosque: low mud-brick walls, palm trunks standing as pillars, others laying palm-leaf roofing, seen from behind, warm sunlight.",
  "men building a mud-brick mosque")
b("آپ خود بھی صحابہ کے ساتھ اینٹیں اٹھاتے رہے۔", "pl",
  "A soft pure white light among the workers carrying mud bricks, men in cloaks passing bricks hand to hand, seen from behind, dust in the light.",
  "a white light among men carrying bricks")
b("اور صحابہ کام کرتے ہوئے پڑھتے: اے اللہ، اصل اجر تو آخرت کا اجر ہے، انصار اور مہاجرین پر رحم فرما۔", "p",
  "Rows of men in cloaks carrying mud bricks on their shoulders in a line, singing together, seen from behind, a sunny yard with palm trees.",
  "a line of men carrying bricks, singing")
b("صحیح بخاری میں ہے کہ اس وقت قبلہ بیت المقدس کی طرف تھا، اور بارش ہوتی تو مسجد کا فرش کیچڑ ہو جاتا۔", "a",
  "Inside the finished simple mosque: palm-trunk pillars, a palm-leaf roof with light coming through, a bare earth floor, rain drops at the open side, no people.",
  "inside a palm-roofed mosque")
b("ساتھ ہی آپ کے رہنے کے لیے چھوٹے چھوٹے کچے حجرے بنائے گئے۔", "a",
  "A row of small plain mud-brick rooms with palm-leaf roofs and cloth curtains at the doors beside the simple mosque, evening light, no people.",
  "small mud-brick rooms beside the mosque")

# 9 ABDULLAH BIN SALAM
scene(chapter="عبداللہ بن سلام")
b("مدینہ میں یہودیوں کے ایک بڑے عالم عبداللہ بن سلام بھی آپ کو دیکھنے آئے۔", "p",
  "An older scholar in a dark scholarly cloak and wrapped head cloth walking through a crowd toward the mosque, holding a scroll, seen from behind.",
  "a scholar walking through a crowd")
b("وہ کہتے ہیں: جیسے ہی میں نے دیکھا، میں جان گیا کہ یہ کسی جھوٹے کا چہرہ نہیں۔", "pl",
  "The scholar standing still at the edge of a crowd before a soft pure white light, his scroll lowered, seen from behind, awe.",
  "a scholar standing still before a white light")
b("اور سب سے پہلی بات جو میں نے آپ سے سنی وہ یہ تھی:", "a",
  "Evening light falling through palm fronds onto the bare floor of the simple mosque, peaceful, no people.",
  "evening light in the mosque")
b("لوگو! سلام پھیلاؤ، کھانا کھلاؤ، اور رات کو نماز پڑھو جب لوگ سو رہے ہوں، تو سلامتی سے جنت میں داخل ہو جاؤ گے۔", "a",
  "Night over the palm oasis town, a few lamps glowing in windows, a bowl of food set at an open door, stars above, no people.",
  "lamps glowing at night, food at a door")

# 10 LESSON
scene(chapter="ہمارے لیے سبق")
b("مدینہ کی پہلی بنیاد کوئی محل نہیں تھا، ایک کچی مسجد تھی۔ اور پہلا پیغام تھا: سلام، کھانا، اور رات کی نماز۔", "a",
  "A small plain mud-brick mosque with a palm-leaf roof at sunset, long shadows of palm trees, humble and peaceful, no people.",
  "the humble mosque at sunset")
b("اور ابو ایوب کا گھڑا ہمیں سکھاتا ہے کہ محبت چھوٹی چھوٹی باتوں سے ظاہر ہوتی ہے۔", "a",
  "Close-up: a clay water jar standing on a wooden floor in soft lamp light, a folded wool blanket beside it, no people.",
  "a clay jar and a folded blanket")

# 11 OUTRO
scene()
b("اگلی قسط میں: انصار نے مہاجرین کو اپنا آدھا مال کیسے دیا، اور پہلی اذان کیسے ہوئی۔", "a",
  "Dawn over the palm oasis town, the first light touching the flat roofs, a quiet open rooftop, no people.",
  "dawn over the flat roofs")
b("اگر یہ ویڈیو آپ کو اچھی لگی تو لائک اور شیئر کریں، اور سیرت النبی کی اگلی قسط کے لیے Islami Waqiat کو Subscribe کریں۔", "a",
  f"At sunset, warm golden light: {KAABA}, low mud-brick houses around, bare brown mountains.",
  "the Kaaba at sunset")

TITLE = "مدینہ میں آمد اور مسجدِ نبوی | سیرت النبی ﷺ قسط 18 | Islami Waqiat"
DESC = ("سیرت النبی ﷺ سیریز کی اٹھارھویں قسط: قبا میں قیام اور مسجدِ قبا، پہلا جمعہ، مدینہ کا استقبال، اونٹنی کا بیٹھنا، "
        "سہل اور سہیل کی زمین، ابو ایوب انصاری کا گھر، مسجدِ نبوی کی تعمیر، اور عبداللہ بن سلام۔\n\n"
        "حوالہ جات: قرآن مجید، سورۃ التوبہ؛ صحیح بخاری؛ صحیح مسلم؛ جامع ترمذی؛ سیرت ابنِ ہشام (ابنِ اسحاق)۔\n\n"
        "Arrival in Madinah and the building of the Prophet's Mosque. Seerah series, episode 18.\n\n#Seerah #IslamicHistory #Madinah #MasjidNabawi #IslamiWaqiat")
TAGS = ["seerah", "islamic history", "madinah", "masjid nabawi", "quba", "abu ayyub ansari", "abdullah bin salam",
        "hijrah", "islami waqiat", "urdu islamic story", "سیرت النبی", "مدینہ", "مسجد نبوی", "ابو ایوب انصاری"]
EXTRA = {"yt_title": "اونٹنی کہاں بیٹھے گی؟ مدینہ میں آمد | سیرت النبی ﷺ قسط 18",
         "thumb_text": "اونٹنی کہاں بیٹھی؟|مدینہ میں آمد",
         "short_title": "Untni Kahan Baithi?"}
write(18, TITLE, DESC, TAGS, "Ep18 Madinah mein aamad aur Masjid-e-Nabawi", EXTRA)
