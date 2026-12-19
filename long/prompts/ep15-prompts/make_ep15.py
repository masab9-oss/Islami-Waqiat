import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
from seerah_lib import *

# Sources: Sahih Bukhari 3892 (Ubadah bin Samit, first pledge terms); Musnad Ahmad (Rabi'ah bin Abbad, Abu Lahab
# following at Dhul-Majaz); Sirat Ibn Hisham / Ibn Ishaq (six men of Khazraj, Banu Amir, Mus'ab, Usayd, Sa'd bin Mu'adh).
# Rules: the Prophet = soft white light; nobody's face shown.

# 1 HOOK
scene()
b("یثرب کے ایک باغ میں ایک آدمی غصے سے نیزہ لہراتا ہوا آیا: تم ہمارے کمزوروں کو بہکانے آئے ہو؟", "p",
  "A shady date-palm garden with a small well: a tall strong man in a cloak striding in angrily, holding a long spear, seen from behind, tense mood.",
  "an angry man with a spear entering a garden")
b("سامنے ایک نوجوان بیٹھا تھا۔ اس نے نرمی سے کہا: ذرا بیٹھ کر سن لیجیے۔ اچھا لگے تو مان لیجیے، برا لگے تو ہم خود چلے جائیں گے۔", "p",
  "Under the palms a calm young man in a simple cloak sitting on the ground with a few listeners, raising one open hand gently toward the man with the spear, seen from the side, faces turned away.",
  "a calm young man inviting with an open hand")
b("نیزہ زمین میں گڑ گیا۔ اور تھوڑی دیر بعد وہی آدمی کہہ رہا تھا: یہ کلام کتنا خوبصورت ہے!", "a",
  "Close-up: a long spear planted upright in the soft earth of a palm garden, its shadow on the ground, calm afternoon light, no people.",
  "a spear planted in the earth")

# 2 INTRO
scene(chapter="سیرت النبی ﷺ  ·  قسط 15")
b("پچھلی قسط میں ہم نے اسرا اور معراج کا سفر دیکھا، اور پانچ نمازوں کا تحفہ۔", "a",
  "A deep starry night sky with a faint path of white light rising into the stars over the desert, no figure, no people.",
  "a path of light rising into the stars")
b("مگر مکہ کے دل ابھی بھی بند تھے۔ اب آپ صلی اللہ علیہ وسلم نے مکہ کے باہر سے آنے والوں کو پکارنا شروع کیا۔", "l",
  f"Daytime: {KAABA}, pilgrims in simple cloaks walking around it, a soft pure white light standing at the edge of the crowd.",
  "pilgrims around the Kaaba, a white light at the edge")

# 3 FAIRS
scene(chapter="قبیلوں کے دروازے پر")
b("حج کے دنوں میں عرب کے قبیلے مکہ آتے، اور عکاظ، مجنہ اور ذوالمجاز کے بازار لگتے۔", "a",
  "A busy desert market fair of old Arabia: many tents, camels, colourful cloth and goods, traders and travellers in cloaks seen from far away, dust in the air.",
  "a busy desert market fair")
b("آپ ایک ایک خیمے میں جاتے اور فرماتے: لوگو! لا الہ الا اللہ کہو، کامیاب ہو جاؤ گے۔", "pl",
  "At the entrance of a large tent, a soft pure white light standing before a group of seated tribesmen in cloaks, seen from behind.",
  "a white light at a tent before seated tribesmen")
b("مسند احمد میں ہے کہ پیچھے پیچھے ابو لہب چلتا اور کہتا: اس کی بات مت سنو، یہ جھوٹا ہے۔ اور لوگ کہتے: اس کا اپنا چچا ہی اسے جانتا ہے۔", "p",
  "In the market lane, a heavy man in a rich red cloak walking behind and pointing, shouting to the crowd, seen from behind, people turning away.",
  "a man in a red cloak following and shouting")
b("بنو عامر نے کہا: ہم ساتھ دیں تو آپ کے بعد حکومت ہماری ہو؟ آپ نے فرمایا: یہ معاملہ اللہ کے ہاتھ میں ہے، وہ جسے چاہے دے۔", "pl",
  "Inside a tribal tent, a proud chief in a rich cloak leaning forward and bargaining with his hand raised, seen from behind, a soft pure white light calmly before him.",
  "a chief bargaining before a white light")
b("اور انہوں نے انکار کر دیا۔ سال گزرتے گئے، مگر کوئی قبیلہ ساتھ دینے کو تیار نہ ہوا۔", "a",
  "Empty tents being packed up at the end of a desert fair, camels leaving in a line at sunset, dust and long shadows, no faces.",
  "tents packed up, camels leaving at sunset")

# 4 SIX MEN
scene(chapter="عقبہ کی گھاٹی")
b("نبوت کے گیارہویں سال، حج کی ایک رات، منیٰ کے پاس عقبہ کی گھاٹی میں آپ کو چھ آدمی ملے۔", "map",
  "Top-down hand-drawn ink map on aged parchment: western Arabia, Mecca in the south and the oasis of Yathrib in the north, a small mark for the valley of Mina near Mecca, mountains drawn as small hatched peaks, empty spaces for labels, no letters, no words.",
  "", places=[["مکہ", 21.42, 39.83], ["عقبہ، منیٰ", 21.42, 39.87], ["یثرب", 24.47, 39.61]], route=["عقبہ، منیٰ", "یثرب"])
b("وہ یثرب کے قبیلہ خزرج سے تھے۔ آپ نے پوچھا: کیا تم بیٹھ کر میری بات سنو گے؟", "pl",
  "Night in a narrow rocky valley: six travellers in simple cloaks sitting on the rocks, seen from behind, a soft pure white light standing before them, stars above.",
  "six travellers before a white light at night")
b("آپ نے انہیں اسلام کی دعوت دی اور قرآن سنایا۔", "pl",
  "Close view: the six men leaning forward listening intently, a soft pure white light glowing gently before them, moonlight on the rocks.",
  "six men leaning forward to listen")
b("یثرب کے یہودی اکثر کہتے تھے: ایک نبی آنے والا ہے، ہم اس کے ساتھ مل کر تمہیں ختم کریں گے۔ ان چھ نے ایک دوسرے سے کہا: یہ وہی نبی ہیں، کہیں یہودی ہم سے آگے نہ نکل جائیں۔", "p",
  "The six men turning to each other and whispering in the moonlight, seen from behind, excitement, a soft glow on the rocks.",
  "six men whispering to each other")
b("سب نے کلمہ پڑھ لیا۔ ان میں اسعد بن زرارہ بھی تھے۔", "p",
  "The six men raising their right index fingers toward the starry sky in the rocky valley, seen from behind, a soft white glow around them.",
  "six men raising fingers to the sky")
b("انہوں نے کہا: ہماری قوم آپس کی جنگوں میں برباد ہے، شاید اللہ آپ کے ذریعے ہمیں جوڑ دے۔ اور وہ یثرب لوٹ گئے۔", "p",
  "At dawn, six riders on camels leaving the valley on the road north, seen from behind, first light over the mountains.",
  "six riders leaving north at dawn")

# 5 FIRST PLEDGE
scene(chapter="بیعتِ عقبہ اولیٰ")
b("یثرب کے گھر گھر میں آپ کا ذکر ہونے لگا۔ اگلے سال حج پر بارہ آدمی آئے۔", "p",
  "Night in the same rocky valley of Aqabah: twelve men in simple cloaks walking quietly in a line between the rocks, seen from behind, moonlight.",
  "twelve men walking quietly at night")
b("صحیح بخاری میں حضرت عبادہ بن صامت بتاتے ہیں کہ ہم نے آپ کے ہاتھ پر بیعت کی:", "pl",
  "Close-up: several men's hands in plain sleeves reaching forward toward a soft pure white light in the dark valley, no faces.",
  "hands reaching toward a white light")
b("کہ اللہ کے ساتھ کسی کو شریک نہیں کریں گے، چوری نہیں کریں گے، زنا نہیں کریں گے، اپنی اولاد کو قتل نہیں کریں گے۔", "a",
  "A starry night sky over the rocky hills of Mina, a calm sacred mood, a soft white glow behind the rocks, no people.",
  "starry sky over rocky hills")
b("کسی پر جھوٹا بہتان نہیں باندھیں گے، اور نیکی کے کام میں آپ کی نافرمانی نہیں کریں گے۔ اسے بیعتِ عقبہ اولیٰ کہتے ہیں۔", "pl",
  "Twelve men in simple cloaks standing in a half circle around a soft pure white light in the moonlit valley, seen from behind, solemn.",
  "twelve men standing around a white light")

# 6 MUSAB
scene(chapter="حضرت مصعب بن عمیر")
b("آپ نے ان کے ساتھ حضرت مصعب بن عمیر کو بھیجا، تاکہ وہ یثرب میں قرآن اور دین سکھائیں۔", "p",
  "A young man in a simple patched cloak riding a camel north with a small group of travellers, seen from behind, the desert road ahead.",
  "a young man in a patched cloak riding north")
b("مصعب کبھی مکہ کے سب سے خوش لباس نوجوان تھے، جن کی خوشبو گلیوں میں پہچانی جاتی۔ اسلام کے لیے انہوں نے سب کچھ چھوڑ دیا۔", "a",
  "Still life: a fine embroidered silk robe and a small glass perfume bottle left on a wooden chest, beside it a plain rough patched cloak, soft light, no people.",
  "a silk robe and perfume beside a patched cloak")
b("وہ حضرت اسعد بن زرارہ کے گھر ٹھہرے، اور لوگ انہیں مقری کہنے لگے، یعنی قرآن پڑھانے والا۔", "p",
  "A courtyard of a mud-brick house among date palms in Yathrib: a young man sitting on a mat reciting, a small circle of listeners around him, seen from behind.",
  "a young man teaching a circle in a courtyard")

# 7 USAYD
scene(chapter="اُسید بن حضیر")
b("ایک دن وہ بنی عبدالاشہل کے ایک باغ میں بیٹھے تھے۔ قبیلے کے سردار سعد بن معاذ نے سنا تو اپنے ساتھی اُسید بن حضیر سے کہا: جاؤ، انہیں روکو۔", "p",
  "Inside a mud-brick house, a tall chief in a fine cloak pointing toward the door, speaking to another strong man holding a spear, seen from behind.",
  "a chief sending a man with a spear")
b("اُسید نیزہ لے کر آئے اور کہا: یہاں سے چلے جاؤ، ورنہ جان کی خیر نہیں۔", "p",
  "The strong man with a long spear standing over a small seated group under the palms, his spear pointed down in anger, seen from behind.",
  "a man with a spear standing over a seated group")
b("حضرت مصعب نے کہا: کیا آپ بیٹھ کر سنیں گے؟ اچھا لگے تو مان لیں، ورنہ ہم وہ کام چھوڑ دیں گے جو آپ کو ناپسند ہے۔ اُسید نے کہا: انصاف کی بات ہے۔", "p",
  "The calm young man in a patched cloak sitting on the ground and gesturing gently to the space beside him, the man with the spear lowering it, seen from the side, faces turned away.",
  "a young man gesturing to sit, the spear lowering")
b("مصعب نے قرآن پڑھا۔ اُسید کا غصہ پگھل گیا، اور انہوں نے کہا: یہ کتنا اچھا اور خوبصورت کلام ہے! اس دین میں کیسے داخل ہوتے ہیں؟", "p",
  "The strong man now sitting on the ground listening with his spear planted beside him, the young man reciting, soft golden afternoon light through the palms, seen from behind.",
  "the spear man sitting and listening")
b("انہوں نے غسل کیا، پاک کپڑے پہنے، کلمہ پڑھا، اور دو رکعت نماز پڑھی۔", "p",
  "A man in clean white clothes praying alone in the shade of date palms, seen from behind, peaceful light.",
  "a man praying alone under palms")

# 8 SAAD
scene(chapter="سعد بن معاذ")
b("اُسید واپس گئے تو سعد بن معاذ نے دیکھتے ہی کہا: یہ وہ چہرہ نہیں جس کے ساتھ گیا تھا۔", "p",
  "A tall chief in a fine cloak standing at a doorway, watching a man with a spear walking back toward him through the palms, seen from behind.",
  "a chief watching a man return")
b("پھر سعد خود غصے میں گئے، اور مصعب نے ان سے بھی یہی کہا: بیٹھ کر سن لیجیے۔ سعد نے بھی سنا، اور سعد نے بھی کلمہ پڑھ لیا۔", "p",
  "Under the palms the tall chief in a fine cloak sitting on the ground listening, the young man reciting beside him, seen from behind, soft light.",
  "the tall chief sitting and listening")
b("سعد اپنے قبیلے میں آئے اور پوچھا: میں تمہارے لیے کیسا ہوں؟ سب نے کہا: آپ ہمارے سردار ہیں، اور سب سے سمجھدار۔", "p",
  "An open gathering place among mud-brick houses: a crowd of men, women and children of a tribe gathered before the tall chief, seen from behind.",
  "a tribe gathered before their chief")
b("سعد نے کہا: تو جب تک تم اللہ اور اس کے رسول پر ایمان نہ لاؤ، تم سے بات کرنا مجھ پر حرام ہے۔", "p",
  "The tall chief standing firm with one hand raised, the crowd silent before him, dramatic evening light, seen from behind.",
  "the chief speaking firmly to his tribe")
b("ابنِ اسحاق لکھتے ہیں کہ شام تک بنی عبدالاشہل کا ہر مرد اور ہر عورت مسلمان ہو چکی تھی۔", "a",
  "Sunset over the date-palm oasis of Yathrib, smoke rising from many homes, a peaceful golden glow over the whole village, no faces.",
  "sunset over the palm oasis of Yathrib")

# 9 LESSON
scene(chapter="ہمارے لیے سبق")
b("مکہ میں برسوں کی محنت کے بعد، مدینہ کے دروازے ایک نرم لہجے اور قرآن کی تلاوت نے کھولے۔", "a",
  "An old wooden door of a mud-brick house slowly opening, warm light pouring out into a lane among date palms, no people.",
  "a wooden door opening with warm light")
b("غصے والے کو غصے سے نہیں، نرمی اور سچائی سے جیتا جاتا ہے۔", "a",
  "Close-up: a long spear lying on the ground under a date palm, a few fallen palm leaves around it, soft calm light, no people.",
  "a spear lying on the ground")

# 10 OUTRO
scene()
b("اگلی قسط میں: آدھی رات، عقبہ کی گھاٹی، اور پچھتر لوگوں کا وہ وعدہ جس نے ہجرت کا راستہ کھول دیا۔", "p",
  "Dark night in a rocky valley: a large group of people in cloaks sitting hidden among the rocks, seen from far behind, moonlight, secrecy.",
  "a large group hidden among rocks at night")
b("اگر یہ ویڈیو آپ کو اچھی لگی تو لائک اور شیئر کریں، اور سیرت النبی کی اگلی قسط کے لیے Islami Waqiat کو Subscribe کریں۔", "a",
  f"At sunset, warm golden light: {KAABA}, low mud-brick houses around, bare brown mountains.",
  "the Kaaba at sunset")

TITLE = "یثرب کے پہلے مسلمان اور بیعتِ عقبہ اولیٰ | سیرت النبی ﷺ قسط 15 | Islami Waqiat"
DESC = ("سیرت النبی ﷺ سیریز کی پندرھویں قسط: حج کے میلوں میں قبیلوں کو دعوت، ابو لہب کی مخالفت، عقبہ میں یثرب کے چھ آدمیوں کا اسلام، "
        "بیعتِ عقبہ اولیٰ، حضرت مصعب بن عمیر کی یثرب روانگی، اور اُسید بن حضیر اور سعد بن معاذ کا اسلام۔\n\n"
        "حوالہ جات: صحیح بخاری؛ مسند احمد؛ سیرت ابنِ ہشام (ابنِ اسحاق)۔\n\n"
        "The first Muslims of Yathrib and the First Pledge of Aqabah. Seerah series, episode 15.\n\n#Seerah #IslamicHistory #Aqabah #MusabBinUmair #IslamiWaqiat")
TAGS = ["seerah", "islamic history", "pledge of aqabah", "bayat e aqaba", "musab bin umair", "saad bin muaz",
        "usaid bin hudair", "yathrib", "madinah", "islami waqiat", "urdu islamic story", "سیرت النبی", "بیعت عقبہ", "مصعب بن عمیر"]
EXTRA = {"yt_title": "نیزہ لے کر مارنے آیا، کلمہ پڑھ کر لوٹا | مصعب بن عمیر اور مدینہ | سیرت النبی ﷺ قسط 15",
         "thumb_text": "نیزہ لے کر آیا|کلمہ پڑھ کر گیا",
         "short_title": "Neza Le Kar Aaya, Kalma Parh Kar Kyun Gaya?"}
write(15, TITLE, DESC, TAGS, "Ep15 Yasrib ke pehle Musalman", EXTRA)
