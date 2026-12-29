import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
from seerah_lib import *

# Ep21 = Ghazwa-e-Badr, LONG detailed episode (Masab 29 Dec: 10-15 min, detail like the Seerah books).
# Sources: Quran 8:5-19, 3:123, 22:19, 54:45; Sahih Muslim 1763 (the night prayer, cloak, Abu Bakr; 1000 vs 319),
# 1779 (places where each would fall), 1901 (Umair bin al-Humam's dates); Sahih Bukhari 3952 (Miqdad), 3953
# (sayuhzamu al-jam'), 3965-3967 (the duels: Hamzah, Ali, Ubaydah), 3141 + 3962 (the two Mu'adhs, Abu Jahl),
# 2301 (Bilal and Umayyah), 3976 (al-Qalib), 3986 (70 killed, 70 captured), 3956 (Bara' and Ibn Umar too young);
# Ibn Ishaq / Ibn Hisham (Abu Sufyan's coast route, Abu Jahl's boast, Banu Zuhrah, Sa'd bin Mu'adh's words,
# al-Hubab's advice, the rain, the arish, Sawad bin Ghaziyyah, the handful of pebbles, 14 martyrs, captives fed bread);
# Musnad Ahmad (captives who could write taught ten children).
# Rules: the Prophet = soft white light, no figure inside it; angels are never drawn; no faces, no blood or gore.

# 1 HOOK
scene()
b("بدر کی رات تھی۔ پورا لشکر سو رہا تھا، مگر ایک چھوٹے سے سائبان کے نیچے کوئی ساری رات جاگ رہا تھا۔", "l",
  "Night in a desert valley: a small simple shelter of palm branches on a low rise, a soft pure white light glowing inside it, hundreds of tiny sleeping figures wrapped in cloaks far below in the sand, starry sky.",
  "a white light in a small palm shelter at night")
b("صحیح مسلم میں حضرت عمر بتاتے ہیں کہ آپ قبلہ کی طرف منہ کر کے ہاتھ اٹھائے دعا کرتے رہے، یہاں تک کہ کندھوں سے چادر گر گئی۔ آپ فرما رہے تھے: اے اللہ، اگر یہ چھوٹی سی جماعت آج ہلاک ہو گئی تو زمین پر تیری عبادت کرنے والا کوئی نہ رہے گا۔", "l",
  "Close view inside a palm-branch shelter at night: a soft pure white light rising upward, a plain cloak lying fallen on the sand beside it, stars through the gaps of the branches.",
  "a white light and a fallen cloak")
b("حضرت ابوبکر آگے بڑھے، چادر اٹھا کر واپس کندھوں پر ڈالی، اور کہا: یا رسول اللہ، بس کیجیے۔ اللہ نے آپ سے جو وعدہ کیا ہے وہ ضرور پورا کرے گا۔", "pl",
  "Inside a palm-branch shelter at night: a man in a brown cloak on the far right side gently holding out a plain cloak toward a soft pure white light on the far left side, seen from behind.",
  "a man beside a white light holding a cloak")
b("صبح ہونے والی تھی۔ ایک طرف تین سو تیرہ لوگ، دوسری طرف ایک ہزار کا لشکر۔ آج وہ دن آ رہا تھا جسے قرآن نے یوم الفرقان کہا، یعنی حق اور باطل کو الگ کر دینے والا دن۔", "a",
  "First grey light of dawn over a wide desert valley with wells, a small camp on one side and a huge camp with many tents and fires on the far side, mist on the sand, no people visible.",
  "two camps at dawn in a desert valley")

# 2 INTRO
scene(chapter="سیرت النبی ﷺ  ·  قسط 21")
b("پچھلی قسط میں ہم نے دیکھا کہ قبلہ کعبہ کی طرف بدلا، رمضان کے روزے فرض ہوئے، اور آپ تین سو سے کچھ زیادہ ساتھیوں کے ساتھ قریش کے قافلے کو روکنے نکلے۔ آج ہم بدر کی پوری کہانی سنیں گے، شروع سے آخر تک۔", "map",
  "Top-down hand-drawn ink map on aged parchment: western Arabia, the oasis of Yathrib in the north, Mecca in the south, a well-place near the coast between them, mountains as small hatched peaks, a dotted route line, empty spaces for labels, no letters, no words.",
  "", places=[["مدینہ", 24.47, 39.61], ["بدر", 23.78, 38.79], ["مکہ", 21.42, 39.83]], route=["مدینہ", "بدر"])

# 2b LEAVING MADINAH
scene(chapter="مدینہ سے روانگی")
b("ہجرت کا دوسرا سال تھا اور رمضان کا مہینہ۔ آپ مدینہ سے نکلے تو پیچھے نماز پڑھانے کے لیے حضرت عبداللہ بن ام مکتوم کو مقرر کیا، جو نابینا تھے۔ یعنی آپ کی نظر میں کوئی کمزور نہیں تھا، ہر ایک کا اپنا مقام تھا۔", "p",
  "Early morning at the edge of the palm oasis of Madinah: a blind man in a simple cloak holding a walking stick at the doorway of a small mud-brick mosque, travellers leaving in the distance, seen from behind.",
  "a blind man at a mosque doorway as travellers leave")
b("حضرت عثمان اس سفر میں نہ جا سکے۔ ان کی بیوی، آپ کی بیٹی حضرت رقیہ سخت بیمار تھیں۔ صحیح بخاری میں ہے کہ آپ نے فرمایا: تمہارے لیے بھی بدر والوں جتنا اجر اور حصہ ہے۔", "p",
  "Inside a dim simple room in Madinah: a man in a cloak sitting beside a sleeping mat with a woman lying covered head to toe under a blanket, a clay lamp, seen from behind, sad and quiet mood.",
  "a man sitting beside a sick woman's bed")
b("لشکر روانہ ہونے سے پہلے آپ نے سب کو دیکھا، اور جو بہت کم عمر تھے انہیں واپس کر دیا۔ صحیح بخاری میں حضرت براء کہتے ہیں کہ میں اور ابنِ عمر اس دن چھوٹے سمجھے گئے۔", "p",
  "Two young teenage boys in cloaks walking back toward the palm oasis, heads down, while a line of grown men leaves into the desert behind them, seen from behind.",
  "two boys walking back sadly")
b("مگر ایک سولہ سال کا لڑکا، حضرت عمیر بن ابی وقاص، چھپتا پھر رہا تھا کہ کہیں اسے بھی واپس نہ کر دیا جائے۔ پکڑا گیا تو رونے لگا۔ آپ نے اس کا شوق دیکھا اور اجازت دے دی۔ وہ بدر میں شہید ہوا۔", "p",
  "A young teenage boy in a cloak hiding behind a kneeling camel at a desert camp, peeking out toward the gathering men, seen from behind, morning light.",
  "a boy hiding behind a camel")
b("سواریاں اتنی کم تھیں کہ ایک اونٹ پر تین تین آدمی باری باری بیٹھتے۔ آپ کے اونٹ پر آپ کے ساتھ حضرت علی اور حضرت ابو لبابہ تھے۔ وہ کہتے: یا رسول اللہ، آپ سوار رہیں، ہم پیدل چلتے ہیں۔ آپ فرماتے: تم مجھ سے زیادہ طاقتور نہیں ہو، اور میں ثواب کا تم سے کم محتاج نہیں۔", "pl",
  "A desert road at midday: one camel walking, two men in cloaks walking on its right side, a soft pure white light walking on the far left side, nobody inside the light, a long line of travellers far behind, seen from behind.",
  "two men and a white light walking beside a camel")

# 2c MECCA IN UPROAR
scene(chapter="مکہ میں ہلچل")
b("ادھر ابو سفیان نے خطرہ بھانپ لیا اور ضمضم غفاری کو مکہ دوڑایا۔ ابنِ اسحاق لکھتے ہیں کہ ضمضم پہنچا تو اونٹ کی ناک کاٹ دی، کجاوہ الٹا کیا، کرتا پھاڑا، اور چیخا: اے قریش! تمہارا قافلہ! تمہارا مال! محمد اور ان کے ساتھی اس کے پیچھے ہیں!", "p",
  "A crowded lane of old Mecca at evening: a man in a torn cloak shouting beside an overturned camel saddle, people in cloaks running toward him from every side, bare brown mountains behind, seen from behind.",
  "a man shouting in a crowded Mecca lane")
b("پورا مکہ اٹھ کھڑا ہوا۔ جو خود نہ جا سکا اس نے کسی اور کو بھیجا۔ ابو لہب خود نہیں گیا، اس نے اپنی جگہ عاص بن ہشام کو بھیجا، جس پر اس کا قرض تھا۔", "a",
  "Swords, spears and shields stacked against a mud-brick wall in old Mecca at night, torchlight flickering, camels being loaded in the lane, bare mountains in the dark, no people visible.",
  "weapons stacked by torchlight in Mecca")
b("امیہ بن خلف جانا نہیں چاہتا تھا۔ صحیح بخاری میں ہے کہ کچھ عرصہ پہلے حضرت سعد بن معاذ نے مکہ میں اس سے کہا تھا: میں نے رسول اللہ سے سنا ہے کہ وہ لوگ تمہیں قتل کریں گے۔ امیہ ڈر گیا تھا، اور اس نے قسم کھائی تھی کہ مکہ سے نہیں نکلے گا۔", "p",
  "A heavy-set man in a rich cloak sitting uneasily in the courtyard of a fine house at night, staring at the ground, a torch on the wall, seen from behind, worried mood.",
  "a worried man sitting in a courtyard")
b("مگر ابو جہل اس کے پاس آیا اور طعنہ دیا: تم مکہ کے سردار ہو، تم پیچھے رہے تو لوگ بھی رک جائیں گے۔ امیہ نے مجبور ہو کر مکہ کا سب سے تیز اونٹ خریدا، تاکہ موقع ملتے ہی بھاگ آئے۔ مگر جو لکھا تھا، وہ ہو کر رہنا تھا۔", "p",
  "A man in a rich red cloak gesturing angrily at a reluctant heavy-set man beside a tall fast camel in a Mecca lane at dawn, seen from behind.",
  "one man pressing another beside a tall camel")

# 3 THE CARAVAN ESCAPES
scene(chapter="قافلہ بچ نکلا")
b("ابو سفیان بہت ہوشیار تھا۔ وہ راستے میں ہر آنے جانے والے سے پوچھتا کہ مدینہ کے لوگ کہاں ہیں۔ بدر کے پاس اس نے اونٹوں کی مینگنیاں توڑ کر دیکھیں، اور ان میں کھجور کی گٹھلیاں نکلیں۔", "p",
  "A man in a rich cloak crouching in the desert sand near a well, examining something small in his hand, his camel behind him, seen from behind, tense afternoon light.",
  "a man crouching to examine the sand")
b("وہ فوراً سمجھ گیا: یہ مدینہ کی کھجور ہے، یعنی مسلمان یہاں سے گزر چکے ہیں۔ اس نے قافلے کا رخ موڑا اور سمندر کے کنارے والے راستے سے تیزی سے نکل گیا۔", "a",
  "A long caravan of loaded camels winding away along a flat coastal plain beside the Red Sea, waves and dunes, seen from far behind, dust rising.",
  "a caravan hurrying along the coast")
b("قافلہ بچ گیا تو اس نے قریش کو پیغام بھیجا: ہمارا مال محفوظ ہے، اب واپس چلے جاؤ۔", "p",
  "A lone rider on a camel delivering a message to a crowd of armed men in rich cloaks at a desert camp, seen from behind, evening light.",
  "a messenger reaching an armed camp")
b("مگر ابو جہل نے انکار کر دیا۔ ابنِ اسحاق لکھتے ہیں کہ اس نے کہا: ہم بدر جائیں گے، تین دن وہاں رہیں گے، اونٹ ذبح کریں گے، دعوتیں اڑائیں گے، تاکہ سارا عرب ہمارا رعب مانے۔", "p",
  "A proud man in a rich red embroidered cloak standing on a rock with his arm raised, armed men around him with spears and shields, many tents behind, seen from behind, harsh light.",
  "a proud man boasting before armed men")
b("کچھ لوگ اس ضد پر راضی نہیں تھے۔ بنو زہرہ کا پورا قبیلہ اسی جگہ سے واپس مکہ لوٹ گیا۔ پھر بھی تقریباً ایک ہزار کا لشکر، سو گھوڑوں اور سات سو اونٹوں کے ساتھ، بدر کی طرف بڑھتا رہا۔", "map",
  "Top-down hand-drawn ink map on aged parchment: western Arabia, Mecca in the south, a well-place near the coast to the north, mountains as small hatched peaks, a dotted route line, empty spaces for labels, no letters, no words.",
  "", places=[["مکہ", 21.42, 39.83], ["بدر", 23.78, 38.79], ["مدینہ", 24.47, 39.61]], route=["مکہ", "بدر"])

# 4 THE COUNCIL
scene(chapter="مشورہ")
b("اب مسلمانوں کے سامنے سوال بدل چکا تھا۔ وہ ایک قافلہ روکنے نکلے تھے، اور سامنے ایک پوری فوج تھی۔ آپ نے صحابہ کو جمع کیا اور مشورہ کیا۔", "pl",
  "Men in cloaks sitting in a wide circle on the sand at a desert camp in the evening, listening, all seen from behind, a soft pure white light on the far side of the circle, nobody inside it.",
  "men in a circle beside a white light")
b("حضرت ابوبکر کھڑے ہوئے اور بہت اچھی بات کی۔ پھر حضرت عمر کھڑے ہوئے اور انہوں نے بھی بہت اچھی بات کی۔", "p",
  "Two men in cloaks standing one after another at a desert camp circle, one speaking with an open hand, seated men listening, seen from behind, warm evening light.",
  "a man standing to speak in a circle")
b("صحیح بخاری میں حضرت ابنِ مسعود بتاتے ہیں کہ پھر حضرت مقداد کھڑے ہوئے اور کہا: یا رسول اللہ، ہم وہ نہیں کہیں گے جو بنی اسرائیل نے موسیٰ سے کہا تھا، کہ تم اور تمہارا رب جا کر لڑو۔", "p",
  "A strong man in a dark cloak standing tall in the evening circle with his fist on his chest, seated men turning toward him, seen from behind.",
  "a man standing with his fist on his chest")
b("ہم آپ کے دائیں بھی لڑیں گے، بائیں بھی، آگے بھی اور پیچھے بھی۔ حضرت ابنِ مسعود کہتے ہیں: میں نے دیکھا کہ آپ کا چہرہ خوشی سے چمک اٹھا۔", "l",
  "A soft pure white light glowing brighter and warmer at the edge of an evening desert camp, golden sparks of light in the air, calm.",
  "a white light glowing brighter")
b("مگر آپ پھر بھی فرماتے رہے: لوگو، مجھے مشورہ دو۔ آپ انصار کی بات سننا چاہتے تھے، کیونکہ عقبہ کے عہد میں انہوں نے صرف مدینہ کے اندر حفاظت کا وعدہ کیا تھا۔", "pl",
  "The circle of men at the evening camp, one group on the right side turning to look at each other, a soft pure white light on the far left side, nobody inside it, seen from behind.",
  "men looking at each other beside a white light")
b("انصار کے سردار حضرت سعد بن معاذ سمجھ گئے۔ وہ کھڑے ہوئے اور کہا: یا رسول اللہ، شاید آپ کا اشارہ ہماری طرف ہے؟ ہم آپ پر ایمان لائے، آپ کی تصدیق کی، اور آپ سے عہد کیا ہے۔", "p",
  "A tall dignified man in a fine cloak standing up in the evening circle, one hand raised, men behind him rising too, seen from behind.",
  "a tall man standing up in the circle")
b("اللہ کی قسم، اگر آپ ہمیں اس سمندر میں لے جائیں اور خود اس میں اتر جائیں، تو ہم بھی آپ کے ساتھ اتر جائیں گے۔ ہم میں سے ایک بھی پیچھے نہیں رہے گا۔ اللہ کی برکت پر ہمیں لے چلیں۔", "a",
  "Wild sea waves crashing on a dark rocky shore at dusk, spray in the air, powerful and determined mood, no people.",
  "waves crashing on a rocky shore")
b("آپ خوش ہو گئے اور فرمایا: چلو، اور خوشخبری سنو۔ اللہ نے مجھ سے دو میں سے ایک گروہ کا وعدہ کیا ہے۔ اللہ کی قسم، گویا میں ابھی ان لوگوں کے گرنے کی جگہیں دیکھ رہا ہوں۔", "pl",
  "Men in cloaks rising to their feet and gathering their camels at the evening camp, a soft pure white light ahead of them on the left side, nobody inside it, seen from behind.",
  "men rising to march behind a white light")

# 4b SCOUTS
scene(chapter="خبر لانے والے")
b("بدر کے قریب آپ نے حضرت علی، حضرت زبیر اور حضرت سعد بن ابی وقاص کو خبر لانے بھیجا۔ وہ بدر کے کنویں پر پہنچے تو قریش کے دو لڑکے پانی بھر رہے تھے۔ صحابہ انہیں پکڑ کر لے آئے۔", "p",
  "Dusk at a stone well in a desert valley: three men in cloaks leading two young water carriers with water skins away from the well, seen from behind, long shadows.",
  "three men leading two water carriers")
b("آپ نے ان سے پوچھا: قریش کتنے ہیں؟ انہوں نے کہا: بہت ہیں، گنتی معلوم نہیں۔ آپ نے پوچھا: روز کتنے اونٹ ذبح کرتے ہیں؟ کہا: ایک دن نو، ایک دن دس۔ آپ نے فرمایا: یعنی نو سو سے ایک ہزار کے درمیان۔", "pl",
  "Evening at a desert camp: two young water carriers seated on the sand on the right side, a soft pure white light on the far left side, nobody inside it, men in cloaks standing around, seen from behind.",
  "two water carriers before a white light")
b("پھر پوچھا: ان میں سردار کون کون ہیں؟ انہوں نے نام گنوائے: عتبہ، شیبہ، ابو جہل، امیہ۔ آپ نے صحابہ سے فرمایا: یہ مکہ ہے، جس نے اپنے جگر کے ٹکڑے تمہاری طرف پھینک دیے ہیں۔", "a",
  "A distant view across a dark desert valley at night: the many campfires of a huge army camp glowing on the far side, mountains under the stars, no people visible.",
  "the campfires of a huge army at night")

# 5 AL-HUBAB
scene(chapter="حباب بن منذر کا مشورہ")
b("لشکر بدر پہنچا اور ایک جگہ پڑاؤ ڈالا۔ تب حضرت حباب بن منذر آئے اور پوچھا: یا رسول اللہ، یہ جگہ اللہ کے حکم سے چنی گئی ہے، یا یہ جنگ کی تدبیر ہے؟", "p",
  "A man in a cloak standing respectfully and pointing toward several stone wells in a desert valley, other men unloading camels behind him, seen from behind, afternoon.",
  "a man pointing toward the wells")
b("آپ نے فرمایا: یہ تدبیر ہے۔ انہوں نے کہا: تو یہ ٹھیک جگہ نہیں۔ دشمن کے سب سے قریب والے کنویں پر چلیں، باقی کنویں بند کر دیں، اور اپنے لیے ایک حوض بنا لیں۔ پھر ہم پانی پئیں گے اور وہ نہیں۔", "p",
  "Men in cloaks filling old stone wells with sand and rocks using baskets, others digging a small water basin beside the last well, seen from behind, dusty evening light.",
  "men filling wells and digging a basin")
b("آپ نے ان کا مشورہ مان لیا۔ یہی بات ہمیں سکھاتی ہے کہ آپ اپنے ساتھیوں کی رائے کی کتنی قدر کرتے تھے۔", "a",
  "A small water basin full of clear water beside a stone well in a desert valley at sunset, reflections of the orange sky, no people.",
  "a water basin by a well at sunset")
b("پھر صحابہ نے ایک اونچی جگہ پر کھجور کی شاخوں کا ایک چھوٹا سا سائبان بنایا، جہاں سے سارا میدان نظر آتا تھا۔", "p",
  "Men in cloaks building a small simple shelter of palm branches on a low rise overlooking a desert battlefield, seen from behind, late afternoon.",
  "men building a palm-branch shelter")
b("ابنِ اسحاق لکھتے ہیں کہ حضرت سعد بن معاذ نے کہا: یا رسول اللہ، آپ اس سائبان میں رہیں، تیز سواریاں پاس تیار رہیں۔ اگر اللہ نے فتح دی تو یہی ہم چاہتے ہیں۔ اور اگر کچھ اور ہوا تو آپ مدینہ پہنچ جائیں، وہاں ایسے لوگ ہیں جو ہم سے بھی زیادہ آپ سے محبت کرتے ہیں۔ پھر وہ خود تلوار لے کر سائبان کے دروازے پر پہرہ دیتے رہے۔", "p",
  "Night: a tall man in a cloak with a sword standing guard at the entrance of a small palm-branch shelter on a low rise, two saddled camels waiting nearby, seen from behind, starlight.",
  "a man guarding a palm shelter at night")
b("جنگ کا جھنڈا حضرت مصعب بن عمیر کے ہاتھ میں تھا، وہی مصعب جو کبھی مکہ کا سب سے خوش لباس نوجوان تھا، اور جسے آپ نے سب سے پہلے مدینہ میں اسلام سکھانے بھیجا تھا۔", "p",
  "A young man in a plain worn cloak holding a simple white banner on a tall pole at the front of a small army at dawn, wind moving the cloth, seen from behind.",
  "a young man holding a plain banner")

# 6 THE RAIN
scene(chapter="سورۃ الانفال", quran="إِذْ يُغَشِّيكُمُ النُّعَاسَ أَمَنَةً مِّنْهُ وَيُنَزِّلُ عَلَيْكُم مِّنَ السَّمَاءِ مَاءً لِّيُطَهِّرَكُم بِهِ")
b("اس رات اللہ نے ایسی نیند اتاری کہ ڈر دلوں سے نکل گیا۔ اور آسمان سے بارش برسائی۔", "card",
  "Gentle rain falling at night over a dark desert valley, soft silver light in the clouds, calm, lots of empty space in the centre for text, no people.")
b("مسلمانوں کی طرف ریت جم کر سخت ہو گئی، پاؤں ٹکنے لگے۔ اور قریش کی طرف زمین کیچڑ بن گئی۔ اللہ فرماتا ہے: تاکہ تمہارے دل مضبوط کرے اور قدم جما دے۔", "a",
  "Close view of wet firm sand with clear footprints on one side, and deep muddy ground with water puddles on the other side, after rain at dawn, no people.",
  "firm wet sand and muddy ground after rain")

# 6b THE OTHER CAMP
scene(chapter="قریش کے کیمپ میں")
b("ادھر قریش نے عمیر بن وہب کو بھیجا کہ مسلمانوں کو گن کر آئے۔ وہ گھوڑے پر چکر لگا کر لوٹا اور کہا: تین سو کے قریب ہیں۔ مگر اے قریش، میں نے ایسے اونٹ دیکھے ہیں جو موت لادے ہوئے ہیں۔ ان میں سے کوئی نہیں مرے گا جب تک تم میں سے ایک کو نہ مار لے۔", "p",
  "A lone rider on a horse returning at a gallop to a huge army camp with many tents at dusk, men in rich cloaks gathering to hear him, seen from behind.",
  "a rider returning to a huge camp")
b("یہ سن کر حکیم بن حزام عتبہ کے پاس گئے، اور کہا: تم قریش کے بڑے ہو، لوگوں کو واپس لے چلو۔ عتبہ مان گیا۔ اس نے کھڑے ہو کر کہا: اے قریش، محمد سے لڑ کر تمہیں کیا ملے گا؟ کل ہر آدمی اپنے چچا زاد یا اپنے بھائی کے قاتل کو دیکھے گا۔ واپس چلو۔", "p",
  "An older dignified man in a fine cloak standing on a rock beside a red camel, speaking to a crowd of armed men at a desert camp, seen from behind, evening light.",
  "an older man speaking beside a red camel")
b("ابنِ اسحاق لکھتے ہیں کہ آپ نے دور سے اسے سرخ اونٹ پر دیکھا اور فرمایا: اگر ان میں کسی میں بھلائی ہے تو وہ اس سرخ اونٹ والے میں ہے۔ اگر یہ اس کی بات مان لیں تو صحیح راستے پر آ جائیں گے۔", "a",
  "A red camel standing alone on a low dune at sunset, far away across a desert valley, long shadow, no people.",
  "a red camel on a dune at sunset")
b("مگر ابو جہل نے اسے بزدل کہا، اور طعنہ دیا کہ تمہارا بیٹا ابو حذیفہ محمد کے ساتھ ہے، اس لیے ڈر رہے ہو۔ عتبہ کو غیرت آئی اور بولا: کل دیکھنا کون بزدل ہے۔ یہی ضد اسے اگلی صبح میدان میں لے آئی۔", "p",
  "Two men in rich cloaks arguing face to face in torchlight at a desert camp, one pointing a finger, armed men watching, seen from behind, tense mood.",
  "two men arguing in torchlight")
b("اگلی صبح قریش کا ایک آدمی، اسود مخزومی، قسم کھا کر نکلا کہ مسلمانوں کے حوض سے پانی پیے گا یا اسے توڑ دے گا۔ حضرت حمزہ آگے بڑھے اور اسے حوض کے کنارے ہی گرا دیا۔ یہ بدر کا پہلا مقتول تھا۔", "p",
  "Morning at a small water basin beside a stone well: a warrior in a cloak and headwrap standing firm in front of the basin with a shield, a man in a rich cloak fallen on the sand, seen from behind, no blood.",
  "a warrior guarding a water basin")

# 7 THE MORNING
scene(chapter="سترہ رمضان")
b("جمعہ کا دن تھا، رمضان کی سترہ تاریخ۔ آپ صفیں سیدھی کر رہے تھے، ہاتھ میں ایک تیر تھا جس سے لائن برابر کرتے۔", "pl",
  "Morning: long straight rows of men in cloaks with shields standing in the sand, seen from behind, a soft pure white light at the far left end of the front row, nobody inside it, an arrow lying in the sand.",
  "straight rows of men beside a white light")
b("ابنِ اسحاق لکھتے ہیں کہ حضرت سواد بن غزیہ صف سے ذرا آگے تھے۔ آپ نے تیر سے ان کے پیٹ کو ہلکا سا چھوا اور فرمایا: سیدھے ہو جاؤ سواد۔", "pl",
  "A man in a cloak stepping back into a straight row of soldiers, a soft pure white light on the far left side, morning desert light, seen from behind.",
  "a man stepping back into the row")
b("سواد نے کہا: یا رسول اللہ، آپ نے مجھے تکلیف دی، مجھے بدلہ دیجیے۔ آپ نے فوراً اپنے پیٹ سے کپڑا ہٹایا اور فرمایا: لو، بدلہ لے لو۔", "pl",
  "Soldiers in rows turning in surprise, one man in a cloak standing still on the right side facing a soft pure white light on the far left side, nobody inside the light, seen from behind.",
  "a man facing a white light, soldiers watching")
b("سواد آگے بڑھے اور آپ کے پیٹ کو چوم لیا۔ آپ نے پوچھا: سواد، یہ کیوں؟ کہا: یا رسول اللہ، جو سامنے ہے وہ آپ دیکھ رہے ہیں۔ میں چاہتا تھا کہ دنیا میں میرا آخری لمحہ یہ ہو کہ میری جلد آپ کی جلد کو چھو لے۔ آپ نے ان کے لیے دعا فرمائی۔", "a",
  "A single arrow lying on firm sand in soft golden morning light, a few drops of dew, very quiet and emotional, no people.",
  "an arrow on the sand in morning light")

# 8 UMAIR'S DATES
scene(chapter="جنت کی طرف")
b("آپ نے فرمایا: اٹھو اس جنت کی طرف جس کی چوڑائی آسمانوں اور زمین جتنی ہے۔", "a",
  "A wide sky at sunrise over the desert, golden light breaking through the clouds across the whole horizon, vast and hopeful, no people.",
  "golden light across a vast sky")
b("صحیح مسلم میں ہے کہ حضرت عمیر بن حمام کے ہاتھ میں چند کھجوریں تھیں۔ انہوں نے کہا: واہ واہ! میرے اور جنت کے بیچ بس اتنا فاصلہ ہے کہ یہ لوگ مجھے شہید کر دیں؟", "p",
  "A man in a cloak holding a few dates in his open palm, standing in a row of soldiers at sunrise, seen from behind over his shoulder.",
  "a man holding a few dates")
b("پھر کہا: اگر میں یہ کھجوریں کھانے تک زندہ رہا تو یہ بڑی لمبی زندگی ہو گی۔ انہوں نے کھجوریں پھینک دیں اور آگے بڑھ گئے، یہاں تک کہ شہید ہو گئے۔", "a",
  "A few dates scattered on the sand beside footprints running forward toward a dusty battlefield, morning light, no people.",
  "dates dropped on the sand beside footprints")

# 9 THE DUELS
scene(chapter="پہلا مقابلہ")
b("عرب کا طریقہ تھا کہ جنگ سے پہلے بہادر آمنے سامنے آتے۔ قریش کی طرف سے تین سردار نکلے: عتبہ، اس کا بھائی شیبہ، اور اس کا بیٹا ولید۔", "p",
  "Three armoured warriors in rich cloaks and helmets stepping forward from a huge army line into an open sandy space, swords drawn, seen from behind, dust and harsh morning light.",
  "three warriors stepping out of an army")
b("انصار کے تین نوجوان مقابلے کو نکلے، مگر عتبہ نے پکارا: ہمیں تم سے کوئی غرض نہیں۔ ہمارے برابر کے لوگ بھیجو، ہماری اپنی قوم سے۔", "p",
  "Three young men in cloaks stopping in the open sand, facing three armoured warriors far away, one warrior pointing back past them, seen from behind.",
  "three young men facing three warriors")
b("تو آپ نے فرمایا: اٹھو حمزہ، اٹھو علی، اٹھو عبیدہ۔ تینوں آپ کے اپنے خاندان سے تھے۔", "p",
  "Three warriors in cloaks and headwraps with shields walking forward together from a small army line into the open sand, seen from behind, determined, morning light.",
  "three warriors walking forward together")
b("حضرت حمزہ نے شیبہ کو گرا دیا، حضرت علی نے ولید کو۔ حضرت عبیدہ اور عتبہ نے ایک دوسرے پر وار کیا اور دونوں زخمی ہو گئے، تو حمزہ اور علی نے عتبہ کا کام تمام کیا اور عبیدہ کو اٹھا کر واپس لائے۔", "p",
  "Two warriors in cloaks carrying a wounded companion between them across the sand, his arms over their shoulders, dust in the air, seen from behind, no blood.",
  "two warriors carrying a wounded companion")
b("حضرت عبیدہ واپسی کے راستے میں شہید ہوئے۔ صحیح بخاری میں حضرت علی کہتے ہیں کہ یہ آیت انہی کے بارے میں اتری: یہ دو گروہ ہیں جنہوں نے اپنے رب کے بارے میں جھگڑا کیا۔", "a",
  "A simple sword and a plain round shield resting on the sand under a single acacia tree at sunset, quiet and solemn, no people.",
  "a sword and shield under an acacia tree")

# 10 THE BATTLE
scene(chapter="سورۃ القمر", quran="سَيُهْزَمُ الْجَمْعُ وَيُوَلُّونَ الدُّبُرَ")
b("آپ نے سائبان میں پھر دعا کی۔ پھر باہر نکلے تو یہ آیت پڑھ رہے تھے: عنقریب یہ لشکر شکست کھائے گا اور پیٹھ پھیر کر بھاگے گا۔", "card",
  "A dramatic sky over a desert battlefield, dark clouds breaking apart and bright light pouring through, lots of empty space in the centre for text, no people.")
b("آپ نے ایک مٹھی بھر کنکریاں اٹھائیں اور دشمن کی طرف پھینک کر فرمایا: چہرے بگڑ جائیں۔", "pl",
  "A desert battlefield: a soft pure white light at the far left, a cloud of fine dust and small pebbles flying from it toward a huge distant army on the right, wind, nobody inside the light.",
  "a cloud of dust flying toward a distant army")

scene(chapter="سورۃ الانفال", quran="وَمَا رَمَيْتَ إِذْ رَمَيْتَ وَلَٰكِنَّ اللَّهَ رَمَىٰ")
b("اللہ نے فرمایا: اور جب آپ نے پھینکا تو آپ نے نہیں پھینکا، بلکہ اللہ نے پھینکا۔ وہ گرد دشمن کی آنکھوں تک پہنچ گئی۔", "card",
  "A huge swirling wall of desert dust moving across a battlefield under a dark sky, lots of empty space in the centre for text, no people.")

scene(chapter="سورۃ الانفال", quran="إِذْ تَسْتَغِيثُونَ رَبَّكُمْ فَاسْتَجَابَ لَكُمْ أَنِّي مُمِدُّكُم بِأَلْفٍ مِّنَ الْمَلَائِكَةِ مُرْدِفِينَ")
b("اور اللہ نے وعدہ پورا کیا: جب تم اپنے رب سے فریاد کر رہے تھے تو اس نے تمہاری سن لی، کہ میں ایک ہزار فرشتوں سے تمہاری مدد کروں گا جو لگاتار آئیں گے۔", "card",
  "Bright rays of light falling from parted clouds onto a dusty desert battlefield far below, majestic, lots of empty space in the centre for text, no people, no figures in the sky.")
b("دونوں لشکر ٹکرا گئے۔ مسلمان کم تھے، مگر ان کے دل مضبوط تھے، قدم جمے ہوئے تھے، اور زبان پر ایک ہی پکار تھی: اَحد، اَحد، یعنی اللہ ایک ہے۔", "p",
  "Wide view of two armies clashing in a dusty desert valley, a small tight group with shields pushing forward against a much larger army, dust clouds, seen from far, no blood, no faces.",
  "a small army pushing against a large one")

# 11 ABU JAHL
scene(chapter="دو ننھے مجاہد")
b("صحیح بخاری میں حضرت عبدالرحمٰن بن عوف بتاتے ہیں: میں صف میں کھڑا تھا کہ دیکھا میرے دائیں بائیں دو کم عمر انصاری لڑکے ہیں۔", "p",
  "A grown man in a cloak standing in a battle line with two young teenage boys in cloaks on either side of him, all seen from behind, dusty morning light.",
  "a man between two young boys in a battle line")
b("ایک نے چپکے سے پوچھا: چچا، آپ ابو جہل کو پہچانتے ہیں؟ میں نے کہا: ہاں بھتیجے، تمہیں اس سے کیا کام؟ اس نے کہا: سنا ہے وہ رسول اللہ کو گالیاں دیتا ہے۔ اللہ کی قسم، اگر میں نے اسے دیکھ لیا تو جب تک ہم میں سے ایک مر نہ جائے، میں اس سے الگ نہیں ہوں گا۔", "p",
  "Close view from behind: a young boy in a cloak leaning up to whisper to a tall man in the battle line, the man bending down to listen, dust in the air.",
  "a boy whispering to a man")
b("دوسرے لڑکے نے بھی یہی بات کہی۔ پھر میں نے ابو جہل کو دیکھا اور اشارہ کر دیا۔ دونوں باز کی طرح جھپٹے۔ وہ دونوں معاذ بن عمرو اور معاذ بن عفراء تھے۔", "p",
  "Two young boys in cloaks running fast together across a dusty battlefield toward a distant rider in a red cloak surrounded by guards, seen from behind, dust trailing.",
  "two boys running toward a distant rider")
b("انہوں نے اسے گرا دیا۔ بعد میں حضرت عبداللہ بن مسعود نے اسے آخری سانسوں میں پایا اور اس کا کام تمام کیا۔ مکہ کا سب سے بڑا دشمن، جو مسلمانوں کو ستاتا تھا، دو بچوں کے ہاتھوں گرا۔", "a",
  "A rich red embroidered cloak and a fallen golden helmet lying in the dust of a battlefield, long shadows, no people, no blood.",
  "a red cloak and helmet in the dust")
b("صحیح بخاری میں ہے کہ دونوں لڑکے آپ کے پاس آئے، اور ہر ایک کہتا تھا: میں نے مارا۔ آپ نے پوچھا: تلواریں صاف کر لیں؟ کہا: نہیں۔ آپ نے دونوں تلواریں دیکھیں اور فرمایا: تم دونوں نے مارا ہے۔", "pl",
  "Two young boys in cloaks holding out two plain swords toward a soft pure white light on the far left side, nobody inside the light, a battlefield in the background, seen from behind, no blood.",
  "two boys holding out their swords")
b("ابنِ اسحاق لکھتے ہیں کہ اس لڑائی میں ابو جہل کے بیٹے عکرمہ نے حضرت معاذ بن عمرو کے کندھے پر وار کیا، اور ان کا بازو لٹک گیا۔ وہ سارا دن اسے گھسیٹتے ہوئے لڑتے رہے۔ جب تکلیف بڑھی تو اس پر پاؤں رکھا، اور اسے الگ کر کے پھر لڑتے رہے۔", "p",
  "A young warrior in a cloak with one arm wrapped tightly in cloth against his body, still holding a sword in the other hand on a dusty battlefield, seen from behind, no blood, determined.",
  "a young warrior with one arm wrapped, still fighting")
b("آپ نے ابو جہل کے بارے میں فرمایا: یہ اس امت کا فرعون تھا۔", "a",
  "A broken golden circlet and a torn red banner lying half-buried in the sand of a battlefield at dusk, no people.",
  "a broken circlet and torn banner in the sand")

# 12 BILAL AND UMAYYAH
scene(chapter="بلال اور امیہ")
b("اسی میدان میں امیہ بن خلف بھی تھا۔ یہ وہی آدمی تھا جو مکہ کی تپتی ریت پر حضرت بلال کو لٹا کر سینے پر بھاری پتھر رکھتا تھا۔", "a",
  "A large flat heavy stone lying on scorching white desert sand under a blazing sun, heat haze, harsh and painful mood, no people.",
  "a heavy stone on scorching sand")
b("صحیح بخاری میں حضرت عبدالرحمٰن بن عوف بتاتے ہیں کہ مکہ کے زمانے سے امیہ ان کا پرانا دوست تھا، اور انہوں نے اس سے وعدہ کیا تھا کہ ایک دوسرے کے لوگوں کی حفاظت کریں گے۔ جنگ ختم ہونے لگی تو امیہ نے ان سے پناہ مانگی، اور وہ اسے اور اس کے بیٹے کو لے کر ایک طرف چلنے لگے۔", "p",
  "A man in a cloak leading two men in rich torn cloaks away from a dusty battlefield toward the edge of the valley, seen from behind, late morning, tense.",
  "a man leading two men away from the battlefield")
b("حضرت بلال نے اسے دیکھا تو پکار اٹھے: کفر کا سردار امیہ بن خلف! اگر یہ بچ گیا تو میں نہ بچوں۔ اور اس دن امیہ بھی مارا گیا۔ اللہ نے بلال کو وہ دن دکھا دیا۔", "p",
  "A tall dark-skinned man in a cloak and headwrap standing firm on a battlefield, his arm stretched out pointing at a distant man in a rich cloak, dust, seen from behind.",
  "a tall man pointing across the battlefield")
b("حضرت عبدالرحمٰن نے بچانے کی بہت کوشش کی، یہاں تک کہ ان کا اپنا پاؤں زخمی ہو گیا۔ مگر بلال کی پکار پر انصار آ گئے۔ جس آدمی نے برسوں ایک غلام کو تپتی ریت پر تڑپایا تھا، آج اسی غلام کی آواز نے اس کا انجام لکھ دیا۔", "a",
  "Scorching white sand under a blazing sun turning into the cool shade of an evening battlefield, a single broken chain lying in the sand, no people.",
  "a broken chain lying in the sand")

# 13 VICTORY
scene(chapter="فتح")
b("دوپہر تک قریش کا لشکر بھاگ چکا تھا۔ صحیح بخاری میں حضرت براء بتاتے ہیں کہ ان کے ستر آدمی مارے گئے اور ستر قید ہوئے۔ مسلمانوں میں سے چودہ شہید ہوئے۔", "a",
  "A wide empty desert battlefield after battle at noon, abandoned tents, fallen banners and scattered shields in the dust, a few loose camels wandering, no people visible, no blood.",
  "an empty battlefield with fallen banners")
b("شہیدوں میں ایک نوجوان حارثہ بن سراقہ بھی تھے، جو حوض سے پانی پی رہے تھے کہ ایک تیر آ لگا۔ ان کی ماں آپ کے پاس آئیں اور کہا: یا رسول اللہ، آپ جانتے ہیں حارثہ مجھے کتنا پیارا تھا۔ اگر وہ جنت میں ہے تو میں صبر کروں گی۔", "p",
  "A woman fully covered in a dark cloak and veil, standing with bowed head at the doorway of a simple mud-brick house in Madinah, seen from behind, evening, grief.",
  "a covered mother at a doorway in grief")
b("صحیح بخاری میں ہے کہ آپ نے فرمایا: کیا تم سمجھتی ہو کہ جنت ایک ہی ہے؟ جنتیں بہت ہیں، اور وہ تو جنت الفردوس میں ہے۔", "a",
  "A breathtaking green garden with flowing streams, tall palm trees and soft golden light, seen from far, peaceful and heavenly, no people.",
  "a heavenly garden with streams")

scene(chapter="سورۃ آل عمران", quran="وَلَقَدْ نَصَرَكُمُ اللَّهُ بِبَدْرٍ وَأَنتُمْ أَذِلَّةٌ ۖ فَاتَّقُوا اللَّهَ لَعَلَّكُمْ تَشْكُرُونَ")
b("اللہ نے فرمایا: اور اللہ نے بدر میں تمہاری مدد کی، جبکہ تم کمزور تھے۔ تو اللہ سے ڈرو، تاکہ تم شکر گزار بنو۔", "card",
  "Calm golden afternoon light over a quiet desert valley with wells, the sky clear after a storm, lots of empty space in the centre for text, no people.")
b("آپ نے قریش کے سرداروں کو نام لے کر پکارا: کیا تم نے وہ سچ پایا جو تمہارے رب نے وعدہ کیا تھا؟ حضرت عمر نے کہا: یا رسول اللہ، آپ بے جان جسموں سے بات کر رہے ہیں؟ آپ نے فرمایا: جو میں کہہ رہا ہوں، تم ان سے زیادہ نہیں سن رہے۔ یہ صحیح بخاری میں ہے۔", "pl",
  "Evening at the edge of an old dry well in the desert: a man in a cloak on the right side, a soft pure white light on the far left side beside the well's stone rim, nobody inside the light, seen from behind.",
  "a man and a white light beside an old well")

scene(chapter="سورۃ الانفال", quran="يَسْأَلُونَكَ عَنِ الْأَنفَالِ ۖ قُلِ الْأَنفَالُ لِلَّهِ وَالرَّسُولِ ۖ فَاتَّقُوا اللَّهَ وَأَصْلِحُوا ذَاتَ بَيْنِكُمْ")
b("جنگ کے بعد مالِ غنیمت پر کچھ اختلاف ہوا کہ کس کا حق زیادہ ہے۔ تو سورۃ الانفال اتری: لوگ آپ سے غنیمت کے بارے میں پوچھتے ہیں۔ کہہ دیجیے: غنیمت اللہ اور رسول کی ہے۔ اللہ سے ڈرو اور آپس کے تعلقات درست رکھو۔", "card",
  "Piles of captured shields, saddles and sacks resting under a palm tree at a desert camp in calm evening light, lots of empty space in the centre for text, no people.")

# 14 THE CAPTIVES
scene(chapter="قیدیوں کے ساتھ سلوک")
b("پھر قیدیوں کا معاملہ آیا۔ آپ نے فرمایا: ان کے ساتھ بھلائی کرو۔ ابنِ اسحاق لکھتے ہیں کہ ایک قیدی ابو عزیز نے بتایا: انصار خود کھجوریں کھاتے، اور مجھے روٹی کھلاتے، کیونکہ آپ نے یہ حکم دیا تھا۔", "p",
  "Evening in a palm courtyard in Madinah: a man in a plain cloak handing a round loaf of bread to a seated captive in a rich torn cloak, the giver holding only a few dates himself, seen from behind.",
  "a man giving bread to a captive")
b("ابنِ اسحاق لکھتے ہیں کہ یہی ابو عزیز حضرت مصعب بن عمیر کا سگا بھائی تھا۔ مصعب نے اسے باندھنے والے انصاری سے کہا: اسے مضبوط باندھنا، اس کی ماں بہت مال دار ہے۔ ابو عزیز نے کہا: بھائی، یہ تمہاری وصیت ہے میرے بارے میں؟ مصعب نے کہا: آج یہ انصاری میرا بھائی ہے، تم نہیں۔", "p",
  "Evening at a desert camp: a man in a plain cloak standing firm and pointing at a captive in a rich torn cloak whose hands are tied, an Ansari man holding the rope, seen from behind.",
  "a man pointing at a tied captive")
b("قیدیوں میں آپ کے اپنے چچا حضرت عباس بھی تھے۔ رات کو ان کے کراہنے کی آواز آتی رہی تو آپ کو نیند نہ آئی۔ صحابہ نے ان کی رسی ڈھیلی کی، تب آپ سوئے۔ حق کے سامنے رشتہ نہیں دیکھا، مگر دل تو رحمت سے بھرا تھا۔", "l",
  "Night at a desert camp: a soft pure white light inside a small tent, glowing quietly, a few captives in cloaks sitting by a dying fire outside in the distance, starry sky.",
  "a white light in a tent at night, captives by a fire")
b("پھر مشورہ ہوا کہ قیدیوں کا کیا کیا جائے۔ صحیح مسلم میں ہے کہ حضرت ابوبکر نے کہا: فدیہ لے کر چھوڑ دیں، شاید یہ ایمان لے آئیں۔ حضرت عمر نے کہا: یہ کفر کے سردار ہیں، انہیں قتل کیا جائے۔ آپ نے حضرت ابوبکر کی رائے لی۔ اگلے دن آیت اتری کہ نبی کے لیے مناسب نہ تھا کہ قیدی رکھے جب تک زمین میں دشمن کی طاقت نہ توڑ دے۔", "pl",
  "Inside a simple tent at dawn: two men in cloaks seated on the right side, heads lowered, a soft pure white light on the far left side, nobody inside it, seen from behind, solemn mood.",
  "two men seated beside a white light at dawn")
b("ابو داؤد میں حضرت عائشہ بتاتی ہیں کہ مکہ والوں نے فدیے بھیجے۔ آپ کی بیٹی حضرت زینب نے اپنے شوہر ابو العاص کے فدیے میں ایک ہار بھیجا۔ یہ وہی ہار تھا جو حضرت خدیجہ نے شادی پر انہیں دیا تھا۔", "a",
  "Close-up of a simple old onyx bead necklace resting on a folded cloth on a palm mat, soft evening light, emotional, no people.",
  "an old bead necklace on a folded cloth")
b("ہار دیکھ کر آپ کا دل بھر آیا، خدیجہ یاد آ گئیں۔ آپ نے صحابہ سے فرمایا: اگر تم مناسب سمجھو تو اس کا قیدی چھوڑ دو اور اس کا ہار واپس کر دو۔ صحابہ نے فوراً مان لیا۔ ابو العاص اس وعدے پر چھوڑے گئے کہ زینب کو مدینہ آنے دیں گے۔", "l",
  "A soft pure white light beside a folded cloth holding an old bead necklace inside a simple tent, warm lamp light, tender mood.",
  "a white light beside an old necklace")
b("زیادہ تر قیدیوں نے فدیہ دے کر رہائی پائی۔ اور جن کے پاس مال نہیں تھا مگر لکھنا جانتے تھے، ان کا فدیہ یہ تھا کہ وہ مدینہ کے دس دس بچوں کو لکھنا پڑھنا سکھائیں۔", "p",
  "A shady palm courtyard: a man in a cloak seated on a mat teaching a small group of children who write on flat palm-leaf stalks and pieces of bone, seen from behind, warm light.",
  "a man teaching children to write")
b("سوچیے، جنگ کے فوراً بعد بھی علم کی اتنی قدر۔ یہ تھا اس نبی کا طریقہ جو رحمت بنا کر بھیجا گیا۔", "a",
  "Close-up of a flat palm-leaf stalk and a piece of bone with ink marks on a palm mat, a small clay inkpot and a reed pen, soft light, no people, no readable letters.",
  "a reed pen and writing on palm stalks")

# 14b THE NEWS
scene(chapter="مدینہ میں خبر")
b("آپ نے حضرت زید بن حارثہ اور حضرت عبداللہ بن رواحہ کو آگے بھیجا کہ مدینہ کو خوشخبری سنا دیں۔ ابنِ اسحاق لکھتے ہیں کہ جب خبر پہنچی تو لوگ حضرت رقیہ کو دفن کر کے مٹی برابر کر رہے تھے۔", "p",
  "Madinah at dusk: a small group of men in cloaks standing quietly around a fresh simple grave at the edge of the palm oasis, a rider arriving on a camel in the distance, seen from behind.",
  "men at a fresh grave as a rider arrives")
b("ایک طرف فتح کی خوشی، دوسری طرف بیٹی کی جدائی۔ حضرت عثمان نے اپنی بیوی کو کھویا، اور آپ نے اپنی بیٹی کو۔ پھر بھی زبان پر شکر تھا، شکایت نہیں۔", "a",
  "A single palm tree beside a fresh simple grave at sunset on the edge of Madinah, long shadow, quiet and sad, no people.",
  "a palm beside a fresh grave at sunset")

scene(chapter="مکہ میں ماتم")
b("مکہ میں سب سے پہلے حیسمان خزاعی خبر لے کر پہنچا۔ وہ مارے جانے والے سرداروں کے نام گنوانے لگا: عتبہ، شیبہ، ابو جہل، امیہ۔ لوگ یقین نہیں کر رہے تھے۔ صفوان بن امیہ نے کہا: یہ پاگل ہو گیا ہے، ذرا اس سے میرے بارے میں پوچھو۔ اس نے کہا: صفوان تو یہ بیٹھا ہے، میں نے اس کے باپ اور بھائی کو مرتے دیکھا ہے۔", "p",
  "The open square beside the Kaaba in old Mecca at evening: a dusty traveller in a torn cloak standing before a crowd of seated men in rich cloaks who are frozen in shock, bare mountains behind, seen from behind.",
  "a traveller bringing bad news to a shocked crowd")
b("ابو لہب جو خود بدر نہیں گیا تھا، اس صدمے سے سنبھل نہ سکا۔ ابنِ اسحاق لکھتے ہیں کہ ایک ہفتے کے اندر اسے ایک گندی بیماری لگی اور وہ مر گیا۔ گھر والے بھی بیماری کے ڈر سے اس کے پاس نہ جاتے تھے۔", "a",
  "A dark empty room in an old Mecca house at night with a single dying oil lamp, the door shut, heavy shadows, no people.",
  "a dark empty room with a dying lamp")
b("قریش نے حکم دیا کہ کوئی اپنے مقتولوں پر نہ روئے، تاکہ مسلمانوں کو ان کے غم کی خبر نہ ہو۔ مگر گھر گھر میں دبی دبی سسکیاں تھیں، اور دلوں میں ایک ہی بات: بدلہ۔", "a",
  "Old Mecca at night seen from a hill: dark mud-brick houses with dim lamps in a few windows, the Kaaba in the middle, bare mountains under a heavy dark sky, no people.",
  "Mecca at night with dim lamps")

# 15 LESSON
scene(chapter="ہمارے لیے سبق")
b("بدر ہمیں بتاتا ہے کہ فتح گنتی سے نہیں آتی۔ تین سو تیرہ ایک ہزار پر غالب آئے، کیونکہ ان کے دل اللہ پر بھروسے سے بھرے تھے، اور انہوں نے پوری تیاری بھی کی تھی۔", "a",
  "A single strong young palm tree standing firm against a sandstorm in the desert, its roots deep, dramatic sky, no people.",
  "a palm tree standing firm in a sandstorm")
b("اور یہ بھی کہ بڑا رہنما اپنے ساتھیوں سے مشورہ کرتا ہے، ان کی بات مانتا ہے، اور ایک عام سپاہی کو بھی اپنے سامنے بدلے کا حق دیتا ہے۔", "a",
  "Empty sand at sunset with a circle of footprints where people had sat together, long golden shadows, no people.",
  "a circle of footprints in the sand")
b("اور بدر یہ بھی سکھاتا ہے کہ جیت کے بعد بھی تکبر نہیں۔ قیدیوں کو روٹی کھلائی گئی، دشمن کی بیٹی کے ہار کی قدر کی گئی، اور فدیے میں بچوں کو علم سکھایا گیا۔ یہی وہ اخلاق تھا جس نے آگے چل کر دل جیتے۔", "a",
  "A clay lamp burning on a palm mat beside a round loaf of bread and a reed pen at dusk, warm gentle light, no people.",
  "a lamp beside bread and a reed pen")

# 16 OUTRO
scene()
b("اگلی قسط میں: بدر کی خبر مکہ پہنچی تو کیا ہوا، اور قریش نے بدلے کی قسم کیسے کھائی، جو آخرکار احد کے پہاڑ تک لے گئی۔", "a",
  "A large dark mountain range rising over a plain at dusk, storm clouds gathering above it, tense and dramatic, no people.",
  "a dark mountain at dusk with storm clouds")
b("اگر یہ ویڈیو آپ کو اچھی لگی تو لائک اور شیئر کریں، اور سیرت النبی کی اگلی قسط کے لیے Islami Waqiat کو Subscribe کریں۔", "a",
  f"At sunset, warm golden light: {KAABA}, low mud-brick houses around, bare brown mountains.",
  "the Kaaba at sunset")

TITLE = "غزوہ بدر کی پوری کہانی | سیرت النبی ﷺ قسط 21 | Islami Waqiat"
DESC = ("سیرت النبی ﷺ سیریز کی اکیسویں قسط: غزوہ بدر شروع سے آخر تک۔ ابو سفیان کا قافلہ کیسے بچا، ابو جہل کی ضد، "
        "مقداد اور سعد بن معاذ کے تاریخی الفاظ، حباب بن منذر کا مشورہ، بارش کی رات، سواد بن غزیہ کا واقعہ، عمیر بن حمام کی کھجوریں، "
        "پہلا مقابلہ، فرشتوں کی مدد، دو ننھے مجاہد اور ابو جہل، بلال اور امیہ، اور قیدیوں کے ساتھ سلوک۔\n\n"
        "حوالہ جات: قرآن مجید، سورۃ الانفال، آل عمران، القمر؛ صحیح بخاری؛ صحیح مسلم؛ مسند احمد؛ سیرت ابنِ ہشام (ابنِ اسحاق)۔\n\n"
        "Ghazwa e Badr, the full story of the Battle of Badr. Seerah series, episode 21.\n\n#GhazwaBadr #Seerah #IslamiWaqiat")
TAGS = ["ghazwa e badr", "battle of badr", "jang e badr", "seerah", "seerat un nabi", "islamic history", "313",
        "abu jahl", "hazrat bilal", "sad bin muadh", "miqdad", "islami waqiat", "urdu islamic story", "غزوہ بدر", "سیرت النبی", "بدر"]
EXTRA = {"yt_title": "313 بمقابلہ 1000! غزوہ بدر کی پوری کہانی | سیرت النبی ﷺ قسط 21",
         "thumb_text": "313 بمقابلہ 1000|غزوہ بدر",
         "short_title": "313 vs 1000: Badr!"}
write(21, TITLE, DESC, TAGS, "Ep21 Ghazwa-e-Badr", EXTRA)
