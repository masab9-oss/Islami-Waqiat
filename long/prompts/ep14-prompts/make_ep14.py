import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
from seerah_lib import *

# Sources: Quran 17:1, 53:13-18; Sahih Bukhari 3207, 3886, 349; Sahih Muslim 162, 172; Ibn Hisham.
# Rules: the Prophet = soft white light; angels/Jibril = white-gold light, no wings/face/body;
# other prophets never drawn (gates of light only); Buraq never drawn (streak of light only);
# Bait-ul-Maqdis in 7th c. = ancient stone city + open sacred stone platform, NO Dome of the Rock.

AQSA = ("the ancient stone city of Jerusalem on its hills as it was in the 7th century, a wide open sacred stone platform "
        "with old massive walls and ruins, no domes, no golden dome, no minarets, no modern buildings")

# 1 HOOK
scene()
b("ایک رات، مکہ سے بیت المقدس، اور وہاں سے آسمانوں کے پار۔ اور یہ سب ایک ہی رات میں ہوا۔", "a",
  "A deep starry night sky over the dark desert of Mecca, one brilliant streak of white light racing across the sky toward the north, no figure, no animal, no people.",
  "a streak of white light across a starry sky")
b("صبح جب آپ صلی اللہ علیہ وسلم نے یہ بتایا، تو مکہ کے سردار ہنس پڑے، تالیاں بجانے لگے۔", "p",
  "Morning in a sandy square of old Mecca: a crowd of proud men in rich cloaks laughing and clapping their hands, seen from behind, mocking mood.",
  "proud men laughing and clapping")
b("وہ دوڑ کر ایک شخص کے پاس گئے کہ اب تو یہ بھی نہیں مانے گا۔ مگر اس نے بنا دیکھے کہا: اگر آپ نے یہ کہا ہے، تو سچ کہا ہے۔", "p",
  "A calm man in a simple white cloak standing firm at the door of his house, seen from behind, a group of mocking men in front of him falling silent.",
  "a calm man at his door, mockers falling silent")

# 2 INTRO
scene(chapter="سیرت النبی ﷺ  ·  قسط 14")
b("پچھلی قسط میں ہم نے غم کا سال دیکھا: ابو طالب اور حضرت خدیجہ کی وفات، اور طائف کے پتھر۔", "a",
  "A lonely mountain path at dusk with small stones scattered on it, the green hills of Taif far behind, sad mood, no people.",
  "a lonely stony path at dusk")
b("ان غموں کے بعد اللہ تعالیٰ نے اپنے نبی کو اپنے پاس بلایا، اس سفر کو اسرا اور معراج کہتے ہیں۔", "l",
  "A soft pure white light standing alone in the dark night beside the Kaaba, looking up at a sky full of bright stars, peaceful.",
  "a white light by the Kaaba under bright stars")

# 3 QURAN
scene(chapter="سورۃ بنی اسرائیل", quran="سُبْحَانَ الَّذِي أَسْرَىٰ بِعَبْدِهِ لَيْلًا مِّنَ الْمَسْجِدِ الْحَرَامِ إِلَى الْمَسْجِدِ الْأَقْصَى الَّذِي بَارَكْنَا حَوْلَهُ")
b("پاک ہے وہ ذات جو اپنے بندے کو رات کے ایک حصے میں مسجد حرام سے مسجد اقصیٰ تک لے گئی، جس کے ارد گرد ہم نے برکت رکھی ہے۔", "card",
  "A dark blue night sky full of soft stars over a calm desert horizon, gentle glow, lots of empty space in the centre for text, no people.")

# 4 THE NIGHT
scene(chapter="وہ رات")
b("صحیح بخاری میں ہے کہ آپ خانہ کعبہ کے پاس حطیم میں لیٹے تھے، جب جبرائیل علیہ السلام آئے۔", "l",
  f"Night: {KAABA}, the low curved stone wall of the Hatim beside it, a soft pure white light resting there, and a brilliant white-gold light arriving from above, no wings, no face, no figure.",
  "a white light by the Kaaba and a white-gold light arriving")
b("آپ کا سینہ مبارک کھولا گیا، زمزم سے دھویا گیا، اور ایمان اور حکمت سے بھر دیا گیا۔", "a",
  "A golden basin filled with glowing clear water on a stone floor at night, soft light rising from it like mist, no people, no body.",
  "a golden basin of glowing water")
b("پھر ایک سفید سواری لائی گئی، جس کا نام براق تھا۔ اس کا ایک قدم وہاں پڑتا جہاں تک نظر جاتی۔", "a",
  "A brilliant streak of white light racing low over dark desert hills and valleys under the stars, leaving a glowing trail, no animal visible, no figure, no people.",
  "a streak of light racing over desert hills")

# 5 BAIT UL MAQDIS
scene(chapter="بیت المقدس")
b("مکہ سے بیت المقدس، جو قافلوں کے لیے ایک مہینے کا سفر تھا، رات کے ایک حصے میں طے ہوا۔", "map",
  "Top-down hand-drawn ink map on aged parchment: the Arabian Peninsula with the Red Sea on the left, the lands of Sham and the eastern Mediterranean coast at the top, mountains drawn as small hatched peaks, a dotted route line from the south to the north, empty spaces for labels, no letters, no words.",
  "", places=[["مکہ", 21.42, 39.83], ["بیت المقدس", 31.78, 35.23]], route=["مکہ", "بیت المقدس"])
b("آپ بیت المقدس پہنچے، اور براق کو اسی حلقے سے باندھا جہاں پچھلے نبی باندھا کرتے تھے۔", "a",
  f"Night: {AQSA}, an old iron ring set in a massive stone wall in the foreground, a soft glow, no people.",
  "an iron ring in an ancient stone wall")
b("صحیح مسلم میں ہے کہ وہاں سب نبیوں کو جمع کیا گیا، اور آپ نے امام بن کر انہیں نماز پڑھائی۔", "l",
  "Inside a vast ancient stone sacred courtyard at night: one soft pure white light in front, and many rows of gentle glowing lights behind it in perfect lines, no figures, no people, no faces.",
  "one light leading rows of glowing lights")
b("پھر جبرائیل دو پیالے لائے: ایک دودھ کا، ایک شراب کا۔ آپ نے دودھ چنا۔ جبرائیل نے کہا: آپ نے فطرت کو چنا۔", "a",
  "Close-up: two simple old clay cups on a stone ledge, one filled with white milk, the other with dark red liquid, soft white light falling on the milk cup, no people.",
  "two cups, milk and a dark drink")

# 6 MIRAJ
scene(chapter="معراج")
b("پھر آپ کو آسمانوں کی طرف لے جایا گیا۔ ہر آسمان کے دروازے پر پوچھا جاتا: کون ہے؟ جبرائیل کہتے: محمد۔ آواز آتی: خوش آمدید!", "a",
  "A tall glowing gate of pure light standing in the clouds high above the earth, starry sky all around, rays of soft light, no figure, no people.",
  "a gate of light in the clouds")
b("پہلے آسمان پر حضرت آدم ملے، دوسرے پر حضرت یحییٰ اور حضرت عیسیٰ، تیسرے پر حضرت یوسف علیہم السلام۔", "a",
  "Three glowing gates of light one above another rising through layers of clouds and stars, soft silver light, no figures, no people.",
  "three gates of light rising in the sky")
b("چوتھے پر حضرت ادریس، پانچویں پر حضرت ہارون، اور چھٹے پر حضرت موسیٰ علیہم السلام۔", "a",
  "Higher layers of the sky: more gates of light shining in a deep blue starry space, the earth far below as a small dim curve, no figures, no people.",
  "higher gates of light, earth far below")
b("ساتویں آسمان پر حضرت ابراہیم علیہ السلام ملے، جو بیت المعمور سے ٹیک لگائے بیٹھے تھے۔", "a",
  "A great glowing heavenly house of pure light standing in the highest sky, golden-white rays shining from it, no figures, no people.",
  "a heavenly house of light")
b("بیت المعمور میں ہر روز ستر ہزار فرشتے داخل ہوتے ہیں، اور جو ایک بار جاتا ہے، اس کی باری پھر کبھی نہیں آتی۔", "a",
  "Countless tiny points of white-gold light flowing in a long shining stream into a great house of light in the highest sky, no wings, no figures, no people.",
  "streams of tiny lights flowing into a house of light")

# 7 SIDRAH
scene(chapter="سدرۃ المنتہیٰ")
b("پھر آپ سدرۃ المنتہیٰ تک پہنچے، ایک بیری کا درخت، جس کے پتے ہاتھی کے کانوں جیسے، اور پھل بڑے مٹکوں جیسے تھے۔", "a",
  "A vast heavenly lote tree with enormous wide leaves and large round fruits, glowing with soft light in a golden sky above the clouds, no figures, no people.",
  "a vast glowing lote tree in the sky")
b("قرآن کہتا ہے: اس درخت کو ایسی چیز نے ڈھانپ لیا جس نے ڈھانپ لیا، اور آپ نے اپنے رب کی بڑی بڑی نشانیاں دیکھیں۔", "a",
  "The great heavenly lote tree covered in shimmering waves of many-coloured light, rays spreading in every direction, overwhelming beauty, no figures, no people.",
  "the lote tree covered in shimmering light")

# 8 SALAH
scene(chapter="نماز کا تحفہ")
b("وہیں اس امت کو تحفہ ملا: دن رات میں پچاس نمازیں۔", "l",
  "A soft pure white light standing at the edge of the shining heavenly sky, a gentle golden glow descending upon it, peaceful.",
  "a white light under a golden glow")
b("واپسی پر حضرت موسیٰ علیہ السلام نے پوچھا: کیا ملا؟ پھر کہا: آپ کی امت اتنی نمازیں نہیں پڑھ سکے گی، واپس جا کر کمی مانگیں۔", "a",
  "A glowing gate of light in the sixth sky with a soft light path leading back upward, clouds and stars all around, no figures, no people.",
  "a gate of light with a path leading back up")
b("آپ بار بار گئے، اور کمی ہوتی رہی، یہاں تک کہ پانچ نمازیں رہ گئیں۔", "a",
  "A glowing path of light going up and down between layers of clouds several times like a gentle zigzag, starry sky, no figures, no people.",
  "a path of light going up and down")
b("اور اللہ نے فرمایا: یہ پانچ ہیں، مگر ثواب پچاس کا ہے۔", "p",
  "Dawn in an old Arabian town: a row of men in simple cloaks praying in sujood on a sandy floor, seen from behind, first golden light.",
  "men praying in a row at dawn")

# 9 MORNING
scene(chapter="صبح")
b("صبح آپ نے لوگوں کو بتایا۔ ابو جہل نے سب کو جمع کر لیا تاکہ سب مذاق اڑائیں۔", "p",
  "A sandy square of old Mecca in the morning: a man in a rich red cloak waving people over, a crowd gathering, seen from behind.",
  "a man in a red cloak gathering a crowd")
b("کوئی تالیاں بجاتا، کوئی سر پر ہاتھ رکھتا: جو سفر ہم مہینوں میں کرتے ہیں، وہ ایک رات میں؟", "p",
  "Men in cloaks laughing, one with a hand on his head in disbelief, another clapping, seen from the side with faces turned away.",
  "men laughing in disbelief")
b("کچھ لوگ دوڑ کر حضرت ابوبکر کے پاس گئے۔ انہوں نے کہا: اگر آپ نے یہ فرمایا ہے، تو سچ ہے۔ میں تو اس سے بھی بڑی بات مانتا ہوں: کہ آسمان سے ان پر وحی آتی ہے۔", "p",
  "A calm man in a simple white cloak standing at his doorway in the morning light, seen from behind, raising one hand firmly, a group of men before him.",
  "a calm man answering at his door")
b("اسی دن سے انہیں صدیق کہا جانے لگا، یعنی بہت سچا ماننے والا۔", "p",
  "The same man in a white cloak walking calmly through the lanes of old Mecca toward the Kaaba, seen from behind, warm morning light.",
  "a man walking calmly toward the Kaaba")

# 10 PROOF
scene(chapter="نشانیاں")
b("قریش نے پوچھا: اچھا، بیت المقدس کیسا ہے؟ ان میں کچھ لوگ وہاں جا چکے تھے۔", "p",
  "Men in rich cloaks crowding around in the Hatim beside the Kaaba, pointing and asking, seen from behind, a soft pure white light standing before them.",
  "men crowding around a white light, asking")
b("صحیح بخاری میں ہے کہ اللہ نے بیت المقدس آپ کے سامنے کر دیا، اور آپ دیکھ دیکھ کر اس کی ایک ایک نشانی بتاتے گئے۔", "l",
  f"A soft pure white light standing in the Hatim, and before it in the air a glowing vision of {AQSA}, shining like a picture in the sky.",
  "a white light and a glowing vision of Jerusalem")
b("آپ نے راستے کے قافلوں کا بھی بتایا، اور وہ قافلے ویسے ہی پہنچے جیسے آپ نے بتایا تھا۔", "a",
  "A camel caravan arriving at the edge of old Mecca at sunrise, dust in the air, bare brown mountains behind, seen from far away.",
  "a caravan arriving at sunrise")
b("مگر جن کے دل بند تھے، وہ پھر بھی نہ مانے۔", "p",
  "Men in rich cloaks turning their backs and walking away into dark shadows of a lane, seen from behind, cold mood.",
  "men turning away into shadows")

# 11 LESSON
scene(chapter="ہمارے لیے سبق")
b("غم کے سال کے بعد معراج آئی۔ یعنی اللہ ہر مشکل کے بعد اپنے بندے کو اپنا قرب دیتا ہے۔", "a",
  "Dawn breaking over the mountains of Mecca after a dark night, golden rays of light rising into the sky, hopeful, no people.",
  "dawn after a dark night")
b("اور نماز وہ تحفہ ہے جو آسمانوں پر ملا۔ جب بھی نماز پڑھیں، یاد رکھیں: یہ معراج کا تحفہ ہے۔", "a",
  "A simple prayer mat on a clean sandy floor in a quiet room, soft light falling on it from a small window, no people.",
  "a prayer mat in soft light")

# 12 OUTRO
scene()
b("اگلی قسط میں: حج کے موسم میں آپ قبیلوں کے پاس گئے، اور یثرب کے چھ آدمیوں سے ملاقات نے تاریخ بدل دی۔", "p",
  "Night in a narrow rocky valley near Mina: a small group of travellers in simple cloaks sitting in a circle around a soft pure white light, seen from behind.",
  "travellers sitting around a white light in a valley")
b("اگر یہ ویڈیو آپ کو اچھی لگی تو لائک اور شیئر کریں، اور سیرت النبی کی اگلی قسط کے لیے Islami Waqiat کو Subscribe کریں۔", "a",
  f"At sunset, warm golden light: {KAABA}, low mud-brick houses around, bare brown mountains.",
  "the Kaaba at sunset")

TITLE = "اسرا اور معراج کا سفر | سیرت النبی ﷺ قسط 14 | Islami Waqiat"
DESC = ("سیرت النبی ﷺ سیریز کی چودھویں قسط: اسرا اور معراج۔ مسجد حرام سے مسجد اقصیٰ، انبیاء کی امامت، دودھ کا پیالہ، "
        "سات آسمان اور انبیاء سے ملاقات، بیت المعمور، سدرۃ المنتہیٰ، پانچ نمازوں کا تحفہ، اور حضرت ابوبکر کا لقب صدیق۔\n\n"
        "حوالہ جات: قرآن مجید، سورۃ بنی اسرائیل اور سورۃ النجم؛ صحیح بخاری؛ صحیح مسلم؛ سیرت ابنِ ہشام۔\n\n"
        "Isra and Mi'raj, the Night Journey and Ascension. Seerah series, episode 14.\n\n#Seerah #IslamicHistory #IsraMiraj #Miraj #IslamiWaqiat")
TAGS = ["seerah", "islamic history", "isra and miraj", "night journey", "miraj", "shab e meraj", "masjid al aqsa",
        "abu bakr siddiq", "five prayers", "islami waqiat", "urdu islamic story", "سیرت النبی", "معراج", "اسرا"]
EXTRA = {"yt_title": "ایک رات میں آسمانوں کا سفر، اور ایک شخص جس نے بنا دیکھے مان لیا | اسرا و معراج | سیرت النبی ﷺ قسط 14",
         "thumb_text": "ایک رات|آسمانوں کے پار",
         "short_title": "Ek Raat Mein Aasmanon Ka Safar Kaise Hua?"}
write(14, TITLE, DESC, TAGS, "Ep14 Isra aur Meraj", EXTRA)
