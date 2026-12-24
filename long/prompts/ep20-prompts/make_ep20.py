import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
from seerah_lib import *

# Sources: Quran 2:142, 2:144, 2:183, 2:185; Sahih Bukhari 40 and 399 (16-17 months toward Bayt al-Maqdis, first
# prayer toward the Kaaba = Asr, a man tells others who turn while bowing), 403 (Quba told at Fajr), 4566 (Abdullah
# bin Ubayy about to be crowned), 3951 (going out for the caravan, no battle intended), 3957 (Badr = 310-odd, like
# Talut's men); Ibn Ishaq (Abu Sufyan's caravan from Sham, Damdam sent to Mecca).
# Rules: the Prophet = soft white light; nobody's face shown.

# 1 HOOK
scene()
b("مسجد میں لوگ نماز پڑھ رہے تھے، رکوع میں جھکے ہوئے تھے، کہ باہر سے ایک آدمی نے پکارا۔", "p",
  "Inside a simple mud-brick mosque with palm-trunk pillars: a row of men in cloaks bowing in prayer, hands on knees, seen from behind, a man standing at the open doorway calling in, afternoon light.",
  "men bowing in prayer, a man calling at the door")
b("میں گواہی دیتا ہوں کہ میں نے ابھی رسول اللہ کے ساتھ کعبہ کی طرف منہ کر کے نماز پڑھی ہے۔", "p",
  "Close-up from behind: a man in a dusty cloak at a mosque doorway, one arm stretched out pointing to the south, bright light outside.",
  "a man at a doorway pointing south")
b("اور وہ لوگ، رکوع ہی کی حالت میں، گھوم کر کعبہ کی طرف ہو گئے۔", "p",
  "The same row of men in cloaks, still bowing, all turning together toward the opposite wall of the mosque, motion in their cloaks, seen from behind, dust in the light.",
  "bowing men turning together")

# 2 INTRO
scene(chapter="سیرت النبی ﷺ  ·  قسط 20")
b("پچھلی قسط میں ہم نے انصار اور مہاجرین کا بھائی چارہ دیکھا، اور حضرت بلال کی پہلی اذان سنی۔", "a",
  "Dawn over the palm oasis of Madinah, a high flat rooftop against a golden sky, palm fronds, no people.",
  "a rooftop at dawn over the palms")

# 3 FACING JERUSALEM
scene(chapter="بیت المقدس کی طرف")
b("صحیح بخاری میں ہے کہ مدینہ آ کر سولہ یا سترہ مہینے مسلمان بیت المقدس کی طرف منہ کر کے نماز پڑھتے رہے۔", "map",
  "Top-down hand-drawn ink map on aged parchment: Arabia and the lands to its north, the oasis of Yathrib in the middle west, Mecca to the south, Jerusalem far to the north near the sea, a dotted line, empty spaces for labels, no letters, no words.",
  "", places=[["مدینہ", 24.47, 39.61], ["بیت المقدس", 31.78, 35.23], ["مکہ", 21.42, 39.83]], route=["مدینہ", "بیت المقدس"])
b("مگر آپ کا دل چاہتا تھا کہ قبلہ کعبہ ہو، جسے آپ کے جدِ امجد ابراہیم علیہ السلام نے بنایا تھا۔", "l",
  "Night: a soft pure white light in the open courtyard of the simple mosque under a vast sky full of stars, calm and longing.",
  "a white light under the stars")
b("آپ بار بار آسمان کی طرف دیکھتے، کہ شاید حکم آ جائے۔", "a",
  "A vast night sky full of stars over the palm oasis, a faint silver glow at the edge of the clouds, no people.",
  "a vast starry sky with a faint glow")

# 4 THE COMMAND
scene(chapter="سورۃ البقرہ", quran="قَدْ نَرَىٰ تَقَلُّبَ وَجْهِكَ فِي السَّمَاءِ ۖ فَلَنُوَلِّيَنَّكَ قِبْلَةً تَرْضَاهَا ۚ فَوَلِّ وَجْهَكَ شَطْرَ الْمَسْجِدِ الْحَرَامِ")
b("ہم آپ کا بار بار آسمان کی طرف منہ اٹھانا دیکھ رہے ہیں، تو ہم ضرور آپ کو اس قبلے کی طرف پھیر دیں گے جو آپ کو پسند ہے۔ تو اپنا منہ مسجدِ حرام کی طرف کر لیجیے۔", "card",
  "Clouds parting in a bright sky with soft golden rays falling toward the south over the desert, lots of empty space in the centre for text, no people.")
b("صحیح بخاری میں ہے کہ کعبہ کی طرف پہلی پوری نماز عصر کی تھی۔", "pl",
  "Afternoon in the simple mosque: rows of men in cloaks standing in prayer behind a soft pure white light, all facing the opposite wall from before, seen from behind.",
  "rows of men praying behind a white light")
b("نماز کے بعد ایک صحابی نکلے، ایک دوسری مسجد کے پاس سے گزرے، اور وہی ہوا جو آپ نے شروع میں دیکھا۔", "p",
  "A man in a dusty cloak walking quickly along a palm-lined path toward another small mud-brick mosque, seen from behind, late afternoon light.",
  "a man hurrying to another mosque")
b("اور قبا والوں کو اگلے دن فجر کی نماز میں خبر ملی، اور وہ بھی نماز ہی میں کعبہ کی طرف گھوم گئے۔", "p",
  "Dawn inside the small Quba mosque: rows of men in cloaks turning during prayer, a man at the door, first light through the doorway, seen from behind.",
  "men turning in the dawn prayer at Quba")

# 5 THE FOOLS
scene(chapter="اعتراض")
b("کچھ لوگوں نے فوراً باتیں بنائیں۔", "p",
  "A group of men in rich cloaks whispering together in the shade of a wall in a market lane, one pointing back toward the mosque, seen from behind.",
  "men whispering and pointing")

scene(chapter="سورۃ البقرہ", quran="سَيَقُولُ السُّفَهَاءُ مِنَ النَّاسِ مَا وَلَّاهُمْ عَن قِبْلَتِهِمُ الَّتِي كَانُوا عَلَيْهَا ۚ قُل لِّلَّهِ الْمَشْرِقُ وَالْمَغْرِبُ")
b("بےوقوف لوگ کہیں گے: انہیں ان کے پرانے قبلے سے کس چیز نے پھیر دیا؟ کہہ دیجیے: مشرق اور مغرب سب اللہ ہی کے ہیں۔", "card",
  "A wide desert horizon at sunrise with the sun on one side and the fading night on the other, lots of empty space in the centre for text, no people.")
b("یہ ایک امتحان تھا۔ جو صرف اللہ کے حکم کے پیچھے چلتا ہے، اور جو اپنی مرضی کے پیچھے۔", "a",
  "A fork in a desert path at dawn, one path leading toward a bright horizon, the other into shadow, no people.",
  "a fork in a desert path")

# 6 RAMADAN
scene(chapter="رمضان کے روزے")
b("اسی دوسرے سال رمضان کے روزے فرض ہوئے۔", "a",
  "A thin new crescent moon low in the evening sky over the palm oasis, the first stars appearing, peaceful, no people.",
  "a new crescent moon over the palms")

scene(chapter="سورۃ البقرہ", quran="يَا أَيُّهَا الَّذِينَ آمَنُوا كُتِبَ عَلَيْكُمُ الصِّيَامُ كَمَا كُتِبَ عَلَى الَّذِينَ مِن قَبْلِكُمْ لَعَلَّكُمْ تَتَّقُونَ")
b("اے ایمان والو! تم پر روزے فرض کیے گئے جیسے تم سے پہلے لوگوں پر فرض کیے گئے تھے، تاکہ تم پرہیزگار بنو۔", "card",
  "A clay bowl of dates and a cup of water on a palm mat at sunset, soft golden light, lots of empty space in the centre for text, no people.")
b("صحابہ دن بھر بھوکے پیاسے کام کرتے، اور شام کو چند کھجوروں اور پانی سے روزہ کھولتے۔", "p",
  "Sunset in the mosque courtyard: men in cloaks sitting in rows on palm mats with small plates of dates and cups of water before them, seen from behind, golden light.",
  "men breaking their fast with dates")

# 7 HYPOCRITES
scene(chapter="ایک چھپا دشمن")
b("مگر مدینہ میں سب خوش نہیں تھے۔ صحیح بخاری میں ہے کہ آپ کے آنے سے پہلے مدینہ والے عبداللہ بن اُبَی کو اپنا بادشاہ بنانے والے تھے۔", "p",
  "A proud man in a rich embroidered cloak standing alone in a fine courtyard, a simple gold circlet on a cushion before him, seen from behind, dark mood.",
  "a proud man before an unused crown")
b("اس کا تاج دھرا رہ گیا۔ اس نے اوپر سے اسلام قبول کیا، مگر دل میں حسد پلتا رہا۔ ایسے لوگوں کو منافق کہا گیا۔", "a",
  "Close-up: a simple gold circlet lying forgotten on a dusty cushion in a dim room, a thin beam of light, no people.",
  "a forgotten crown on a dusty cushion")

# 8 THE CARAVAN
scene(chapter="قریش کا قافلہ")
b("ادھر مکہ میں مہاجرین کے چھوڑے ہوئے گھر اور مال قریش کے قبضے میں تھے۔", "a",
  "Empty abandoned mud-brick houses in a lane of old Mecca, doors broken open, belongings scattered, bare brown mountains behind, no people.",
  "abandoned houses in Mecca")
b("ابنِ اسحاق لکھتے ہیں کہ ابو سفیان کی قیادت میں قریش کا ایک بہت بڑا تجارتی قافلہ شام سے واپس آ رہا تھا۔", "p",
  "A huge caravan of heavily loaded camels winding through a desert valley, riders in rich cloaks, dust rising, seen from far behind, afternoon light.",
  "a huge loaded caravan in a desert valley")
b("صحیح بخاری میں ہے کہ آپ صرف اس قافلے کو روکنے نکلے تھے، جنگ کا کوئی ارادہ نہیں تھا۔", "pl",
  "A small group of riders and men on foot leaving the palm oasis at dawn with only a few camels and two horses, a soft pure white light among them, seen from behind.",
  "a small group leaving the oasis at dawn")
b("ساتھ صرف تین سو دس سے کچھ زیادہ لوگ تھے، دو گھوڑے اور ستر اونٹ، جن پر باری باری سوار ہوتے تھے۔", "p",
  "Men in cloaks taking turns riding a camel, two walking beside it, a long thin line of travellers stretching across the desert, seen from behind.",
  "men taking turns riding a camel")

scene(chapter="بدر کی طرف")
b("اور یہ قافلہ بدر کی طرف بڑھا۔", "map",
  "Top-down hand-drawn ink map on aged parchment: western Arabia, the oasis of Yathrib in the north, Mecca in the south, a well-place near the coast between them, mountains as small hatched peaks, a dotted route line, empty spaces for labels, no letters, no words.",
  "", places=[["مدینہ", 24.47, 39.61], ["بدر", 23.78, 38.79], ["مکہ", 21.42, 39.83]], route=["مدینہ", "بدر"])

# 9 LESSON
scene(chapter="ہمارے لیے سبق")
b("قبلے کی تبدیلی پر صحابہ نے یہ نہیں پوچھا کیوں۔ حکم آیا، اور وہ نماز ہی میں گھوم گئے۔", "a",
  "Empty prayer rows on the earth floor of the simple mosque, sunlight falling across them toward the opposite wall, peaceful, no people.",
  "empty prayer rows in sunlight")
b("سچا ایمان یہی ہے: اللہ کا حکم سنا، اور فوراً مان لیا۔", "a",
  "A bright desert path leading toward a clear golden horizon at sunrise, footprints on it, no people.",
  "a bright path toward sunrise")

# 10 OUTRO
scene()
b("اگلی قسط میں: قافلہ بچ کر نکل گیا، اور مکہ سے ایک ہزار کا لشکر آ گیا۔ بدر کی وادی میں اب کیا ہو گا؟", "a",
  "A wide desert valley with wells at dusk, dark dunes, a distant cloud of dust on the horizon, tense mood, no people.",
  "a desert valley with wells at dusk")
b("اگر یہ ویڈیو آپ کو اچھی لگی تو لائک اور شیئر کریں، اور سیرت النبی کی اگلی قسط کے لیے Islami Waqiat کو Subscribe کریں۔", "a",
  f"At sunset, warm golden light: {KAABA}, low mud-brick houses around, bare brown mountains.",
  "the Kaaba at sunset")

TITLE = "قبلہ کی تبدیلی، رمضان کے روزے اور بدر کی طرف | سیرت النبی ﷺ قسط 20 | Islami Waqiat"
DESC = ("سیرت النبی ﷺ سیریز کی بیسویں قسط: سولہ مہینے بیت المقدس کی طرف نماز، قبلہ کعبہ کی طرف بدلا، رکوع میں گھومنے والے صحابہ، "
        "بےوقوفوں کا اعتراض، رمضان کے روزوں کی فرضیت، عبداللہ بن ابی اور منافقین، اور قریش کے قافلے کی طرف روانگی۔\n\n"
        "حوالہ جات: قرآن مجید، سورۃ البقرہ؛ صحیح بخاری؛ سیرت ابنِ ہشام (ابنِ اسحاق)۔\n\n"
        "The change of the Qiblah, the fasts of Ramadan and the road to Badr. Seerah series, episode 20.\n\n#Seerah #IslamicHistory #Qiblah #Ramadan #Badr #IslamiWaqiat")
TAGS = ["seerah", "islamic history", "qiblah", "change of qibla", "masjid qiblatain", "ramadan", "fasting", "badr",
        "munafiqeen", "abu sufyan caravan", "islami waqiat", "urdu islamic story", "سیرت النبی", "قبلہ", "رمضان", "بدر"]
EXTRA = {"yt_title": "رکوع میں گھوم گئے! قبلہ کی تبدیلی | سیرت النبی ﷺ قسط 20",
         "thumb_text": "رکوع میں گھوم گئے|قبلہ بدل گیا",
         "short_title": "Ruku Mein Ghoom Gaye!"}
write(20, TITLE, DESC, TAGS, "Ep20 Qibla ki tabdeeli, Ramadan aur Badr ki taraf", EXTRA)
