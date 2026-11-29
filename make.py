#!/usr/bin/env python3
"""Islami Waqiat: make one vertical Urdu story video (YouTube Shorts / Reels / TikTok).

No Gemini, no image websites. The stories are written below, each with its source
(Quran / Sahih hadith). Voice: free Microsoft Urdu voice (edge-tts). Pictures are
drawn by this script (night sky, mosque, desert, sea, mountains): no people, ever.

Output in ./out:  video.mp4  +  meta.json (title, description, tags for upload)
Run:  python make.py            (next story)
      python make.py 5          (story number 5, for testing)
"""
import asyncio
import json
import math
import os
import random
import re
import subprocess
import sys

try:
    from PIL import Image, ImageDraw, ImageFilter, ImageFont
except ImportError:
    if subprocess.run([sys.executable, "-m", "pip", "install", "--quiet", "pillow"]).returncode:
        subprocess.run([sys.executable, "-m", "pip", "install", "--quiet", "--break-system-packages", "pillow"],
                       check=True)
    from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
USED = os.path.join(HERE, "used.json")
VOICE = "ur-PK-AsadNeural"
W, H = 1080, 1920
URDU_FONT = "Noto Naskh Arabic"

# ---------------------------------------------------------------- stories
# Each: title (Urdu), source, script (Urdu narration, about 45-60 seconds), en (English title)
STORIES = [
    {"en": "Prophet Yusuf (AS): the reward of patience", "source": "Quran, Surah Yusuf (12)",
     "title": "حضرت یوسف علیہ السلام: صبر کا انعام",
     "script": "حضرت یوسف علیہ السلام نے بچپن میں خواب دیکھا کہ گیارہ ستارے، سورج اور چاند انہیں سجدہ کر رہے ہیں۔ ان کے بھائیوں نے حسد میں انہیں ایک کنویں میں ڈال دیا۔ ایک قافلے نے انہیں نکالا اور مصر میں بیچ دیا۔ وہاں عزیزِ مصر کی بیوی نے انہیں گناہ کی طرف بلایا، مگر انہوں نے اللہ کی پناہ مانگی، اور بے گناہ ہو کر بھی قید قبول کر لی۔ قید میں انہوں نے خوابوں کی تعبیر بتائی۔ پھر بادشاہ کے خواب کی تعبیر بتائی، تو انہیں ملک کے خزانوں کا نگران بنا دیا گیا۔ قحط کے دنوں میں وہی بھائی غلہ لینے آئے، اور حضرت یوسف علیہ السلام نے انہیں معاف کر دیا۔ سبق یہ ہے کہ صبر اور پاک دامنی کا انجام ہمیشہ اچھا ہوتا ہے۔ حوالہ: قرآن مجید، سورۃ یوسف۔"},
    {"en": "The People of the Cave", "source": "Quran, Al-Kahf 18:9-26",
     "title": "اصحابِ کہف: غار والے نوجوان",
     "script": "سورۃ الکہف میں کچھ نوجوانوں کا ذکر ہے جو ایک اللہ پر ایمان لائے، جبکہ ان کی قوم بتوں کی پوجا کرتی تھی۔ اپنا ایمان بچانے کے لیے انہوں نے ایک غار میں پناہ لی اور دعا کی: اے ہمارے رب، ہمیں اپنی رحمت عطا فرما۔ اللہ تعالیٰ نے انہیں گہری نیند سلا دیا، اور ان کا کتا غار کے دہانے پر بازو پھیلائے بیٹھا رہا۔ وہ تین سو نو سال تک سوتے رہے۔ جب جاگے تو سمجھے کہ ایک دن یا اس سے بھی کم سوئے ہیں۔ انہوں نے اپنے ایک ساتھی کو چاندی کا سکہ دے کر شہر کھانا لینے بھیجا۔ یوں اللہ نے لوگوں کو دکھا دیا کہ اس کا وعدہ سچا ہے۔ سبق یہ ہے کہ جو اللہ کے لیے سب کچھ چھوڑ دے، اللہ اس کی حفاظت فرماتا ہے۔ حوالہ: سورۃ الکہف، آیات نو سے چھبیس۔"},
    {"en": "Prophet Musa (AS) and Khidr", "source": "Quran, Al-Kahf 18:60-82",
     "title": "حضرت موسیٰ علیہ السلام اور حضرت خضر",
     "script": "حضرت موسیٰ علیہ السلام اللہ کے ایک خاص بندے سے علم سیکھنے نکلے، جنہیں حضرت خضر کہا جاتا ہے۔ شرط یہ تھی کہ وہ کسی بات پر سوال نہیں کریں گے۔ پہلے حضرت خضر نے ایک کشتی میں سوراخ کر دیا۔ پھر ایک لڑکے کو قتل کر دیا۔ پھر ایک بستی میں، جہاں کسی نے انہیں کھانا تک نہ دیا، ایک گرتی ہوئی دیوار مفت میں سیدھی کر دی۔ ہر بار حضرت موسیٰ علیہ السلام نے سوال کیا۔ آخر میں راز بتایا گیا۔ کشتی کو عیب دار کیا تاکہ ظالم بادشاہ اسے چھین نہ لے۔ لڑکا بڑا ہو کر اپنے مومن والدین کو سرکشی اور کفر میں مبتلا کرتا۔ اور دیوار کے نیچے دو یتیموں کا خزانہ تھا، جن کا باپ نیک آدمی تھا۔ سبق یہ ہے کہ اللہ کے ہر فیصلے میں حکمت ہوتی ہے، چاہے ہمیں فوراً سمجھ نہ آئے۔ حوالہ: سورۃ الکہف، آیات ساٹھ سے بیاسی۔"},
    {"en": "Prophet Yunus (AS) in the whale", "source": "Quran, As-Saffat 37:139-148; Al-Anbiya 21:87-88",
     "title": "حضرت یونس علیہ السلام اور مچھلی",
     "script": "حضرت یونس علیہ السلام اپنی قوم سے ناراض ہو کر چلے گئے اور ایک بھری ہوئی کشتی میں سوار ہوئے۔ قرعہ ڈالا گیا تو ان کا نام نکلا، اور انہیں سمندر میں ڈال دیا گیا۔ ایک بڑی مچھلی نے انہیں نگل لیا۔ اندھیروں میں انہوں نے اللہ کو پکارا: لا الٰہ الا انت، سبحانک، انی کنت من الظالمین۔ یعنی تیرے سوا کوئی معبود نہیں، تو پاک ہے، بے شک میں ہی قصوروار تھا۔ اللہ نے ان کی دعا قبول فرمائی اور انہیں غم سے نجات دی۔ مچھلی نے انہیں ایک چٹیل کنارے پر ڈال دیا، جہاں اللہ نے ان پر ایک بیل اگا دی۔ پھر انہیں ایک لاکھ یا اس سے زیادہ لوگوں کی طرف بھیجا گیا، اور وہ سب ایمان لے آئے۔ سبق یہ ہے کہ سچی توبہ ہر اندھیرے سے نکال دیتی ہے۔ حوالہ: سورۃ الصافات اور سورۃ الانبیاء۔"},
    {"en": "Prophet Ibrahim (AS) and the fire", "source": "Quran, Al-Anbiya 21:51-70",
     "title": "حضرت ابراہیم علیہ السلام اور آگ",
     "script": "حضرت ابراہیم علیہ السلام کی قوم بتوں کی پوجا کرتی تھی۔ آپ نے بہت سمجھایا، مگر قوم نہ مانی۔ ایک دن جب لوگ باہر گئے تو آپ نے سارے بت توڑ دیے، سوائے سب سے بڑے بت کے۔ لوگ واپس آئے تو پوچھا: یہ کس نے کیا؟ آپ نے فرمایا: اسی بڑے سے پوچھ لو، اگر یہ بولتے ہیں۔ وہ شرمندہ ہوئے، کیونکہ جانتے تھے کہ بت بول نہیں سکتے۔ پھر بھی انہوں نے فیصلہ کیا کہ ابراہیم کو آگ میں جلا دو۔ مگر اللہ تعالیٰ نے حکم دیا: اے آگ، ابراہیم پر ٹھنڈی اور سلامتی والی بن جا۔ اور آگ انہیں کوئی نقصان نہ پہنچا سکی۔ سبق یہ ہے کہ جو اللہ پر بھروسا کرے، اللہ اسے کبھی اکیلا نہیں چھوڑتا۔ حوالہ: سورۃ الانبیاء، آیات اکیاون سے ستر۔"},
    {"en": "The People of the Elephant", "source": "Quran, Surah Al-Fil (105)",
     "title": "اصحابِ فیل: ہاتھی والوں کا انجام",
     "script": "قرآن مجید کی سورۃ الفیل ایک لشکر کا ذکر کرتی ہے جو ہاتھیوں کے ساتھ خانہ کعبہ کو ڈھانے آیا تھا۔ مفسرین کے مطابق یہ یمن کے حاکم ابرہہ کا لشکر تھا۔ اہلِ مکہ کے پاس اس کا مقابلہ کرنے کی طاقت نہ تھی۔ مگر اللہ تعالیٰ نے اپنے گھر کی خود حفاظت فرمائی۔ اس نے پرندوں کے جھنڈ کے جھنڈ بھیجے، جو ان پر پکی ہوئی مٹی کے کنکر برساتے تھے۔ یوں وہ طاقتور لشکر کھائے ہوئے بھوسے کی طرح ہو کر رہ گیا۔ مشہور روایات کے مطابق اسی سال رسول اللہ صلی اللہ علیہ وسلم کی ولادت ہوئی۔ سبق یہ ہے کہ اللہ کی طاقت کے سامنے کوئی لشکر کچھ نہیں۔ حوالہ: قرآن مجید، سورۃ الفیل۔"},
    {"en": "Prophet Sulaiman (AS) and the ant", "source": "Quran, An-Naml 27:16-19",
     "title": "حضرت سلیمان علیہ السلام اور چیونٹی",
     "script": "حضرت سلیمان علیہ السلام کو اللہ نے بڑی بادشاہت دی تھی۔ ان کے لشکر میں انسان، جن اور پرندے شامل تھے، اور انہیں پرندوں کی بولی بھی سکھائی گئی تھی۔ ایک دن ان کا لشکر چیونٹیوں کی ایک وادی سے گزرا۔ ایک چیونٹی نے کہا: اے چیونٹیو، اپنے گھروں میں چلی جاؤ، کہیں سلیمان اور ان کا لشکر تمہیں بے خبری میں کچل نہ دیں۔ حضرت سلیمان علیہ السلام اس کی بات سن کر مسکرا دیے۔ اتنی طاقت کے باوجود انہوں نے غرور نہیں کیا، بلکہ دعا کی: اے میرے رب، مجھے توفیق دے کہ میں تیری نعمتوں کا شکر ادا کروں، اور ایسے نیک عمل کروں جو تجھے پسند ہوں۔ سبق یہ ہے کہ طاقت ملے تو شکر اور عاجزی بڑھنی چاہیے۔ حوالہ: سورۃ النمل، آیات سولہ سے انیس۔"},
    {"en": "Prophet Sulaiman (AS) and the Queen of Sheba", "source": "Quran, An-Naml 27:20-44",
     "title": "حضرت سلیمان علیہ السلام اور ملکہ سبا",
     "script": "ایک دن حضرت سلیمان علیہ السلام نے دیکھا کہ ہُدہُد پرندہ غائب ہے۔ وہ واپس آیا اور بتایا کہ سبا میں ایک ملکہ حکومت کرتی ہے، اور وہ اور اس کی قوم اللہ کو چھوڑ کر سورج کو سجدہ کرتے ہیں۔ حضرت سلیمان علیہ السلام نے خط بھیجا، جو بسم اللہ الرحمن الرحیم سے شروع ہوتا تھا، اور انہیں اللہ کی فرمانبرداری کی دعوت دی۔ ملکہ نے تحفے بھیجے، مگر آپ نے فرمایا کہ اللہ نے مجھے جو دیا ہے، وہ اس سے بہتر ہے۔ پھر جس کے پاس کتاب کا علم تھا، وہ پلک جھپکنے سے پہلے ملکہ کا تخت لے آیا۔ آخرکار ملکہ نے کہا: میں سلیمان کے ساتھ اللہ رب العالمین کی فرمانبردار ہوئی۔ سبق یہ ہے کہ حق کی دعوت حکمت سے دی جائے تو دل بدل جاتے ہیں۔ حوالہ: سورۃ النمل، آیات بیس سے چوالیس۔"},
    {"en": "The end of Qarun", "source": "Quran, Al-Qasas 28:76-82",
     "title": "قارون کا انجام",
     "script": "قارون حضرت موسیٰ علیہ السلام کی قوم کا ایک شخص تھا۔ اللہ نے اسے اتنے خزانے دیے تھے کہ ان کی کنجیاں اٹھانا بھی ایک طاقتور جماعت کے لیے بھاری تھا۔ قوم کے نیک لوگوں نے سمجھایا: اترا مت، اور اللہ کے دیے ہوئے مال سے آخرت کا گھر تلاش کر۔ مگر اس نے کہا: یہ سب تو مجھے اپنے علم کی وجہ سے ملا ہے۔ ایک دن وہ بڑی شان سے نکلا، تو دنیا کے طلب گار کہنے لگے: کاش ہمیں بھی یہ سب ملتا۔ علم والوں نے کہا: اللہ کا ثواب اس سے کہیں بہتر ہے۔ پھر اللہ نے قارون کو اس کے گھر سمیت زمین میں دھنسا دیا۔ تب وہی لوگ کہنے لگے: اگر اللہ ہم پر احسان نہ کرتا تو ہمیں بھی دھنسا دیتا۔ سبق یہ ہے کہ مال اللہ کی امانت ہے، غرور کا سامان نہیں۔ حوالہ: سورۃ القصص، آیات چھہتر سے بیاسی۔"},
    {"en": "Luqman's advice to his son", "source": "Quran, Luqman 31:12-19",
     "title": "حضرت لقمان کی بیٹے کو نصیحتیں",
     "script": "قرآن مجید میں حضرت لقمان کی اپنے بیٹے کو کی گئی نصیحتیں بیان ہوئی ہیں۔ انہوں نے فرمایا: بیٹا، اللہ کے ساتھ کسی کو شریک نہ کرنا، بے شک شرک بہت بڑا ظلم ہے۔ اللہ نے ساتھ ہی والدین کے ساتھ بھلائی کا حکم دیا، کہ ماں نے کمزوری پر کمزوری سہہ کر بچے کو اٹھایا۔ لقمان نے کہا: اگر کوئی چیز رائی کے دانے کے برابر بھی ہو، کسی چٹان میں یا آسمانوں اور زمین میں، اللہ اسے لے آئے گا۔ نماز قائم کرو، نیکی کا حکم دو، برائی سے روکو، اور مصیبت پر صبر کرو۔ لوگوں سے منہ پھیر کر بات نہ کرو، زمین پر اکڑ کر نہ چلو، اپنی چال میں میانہ روی رکھو، اور اپنی آواز پست رکھو۔ سبق یہ ہے کہ ایمان کے ساتھ اچھے اخلاق ہی کامیابی ہیں۔ حوالہ: سورۃ لقمان، آیات بارہ سے انیس۔"},
    {"en": "Three men trapped in a cave", "source": "Sahih al-Bukhari 2272",
     "title": "غار میں پھنسے تین آدمی",
     "script": "رسول اللہ صلی اللہ علیہ وسلم نے پچھلی امتوں کے تین آدمیوں کا واقعہ سنایا۔ وہ سفر میں تھے اور رات گزارنے کے لیے ایک غار میں ٹھہرے۔ اچانک ایک بڑی چٹان نے غار کا منہ بند کر دیا۔ انہوں نے کہا: اپنے سب سے خالص نیک عمل کے واسطے سے اللہ سے دعا کرو۔ پہلے نے کہا: میں اپنے بوڑھے والدین کو سب سے پہلے دودھ پلاتا تھا، اور ایک رات ان کے جاگنے کے انتظار میں صبح تک برتن لیے کھڑا رہا۔ دوسرے نے کہا: میں نے اللہ کے ڈر سے ایک گناہ چھوڑ دیا، حالانکہ مجھے پوری قدرت حاصل تھی۔ تیسرے نے کہا: میں نے ایک مزدور کی اجرت کو بڑھایا، اور جب وہ آیا تو سارا مال اسے دے دیا۔ ہر دعا پر چٹان تھوڑی سرکتی گئی، یہاں تک کہ وہ باہر نکل آئے۔ سبق یہ ہے کہ خلوص سے کیا گیا نیک عمل مشکل میں کام آتا ہے۔ حوالہ: صحیح بخاری، حدیث نمبر دو ہزار دو سو بہتر۔"},
    {"en": "The man who gave water to a thirsty dog", "source": "Sahih al-Bukhari 2363",
     "title": "پیاسے کتے کو پانی پلانے والا آدمی",
     "script": "رسول اللہ صلی اللہ علیہ وسلم نے فرمایا: ایک آدمی راستے میں جا رہا تھا کہ اسے سخت پیاس لگی۔ اسے ایک کنواں ملا، وہ اس میں اترا اور پانی پیا۔ باہر نکلا تو دیکھا کہ ایک کتا پیاس کی شدت سے ہانپ رہا ہے اور گیلی مٹی چاٹ رہا ہے۔ اس نے سوچا: اس کتے کو بھی ویسی ہی پیاس لگی ہے جیسی مجھے لگی تھی۔ وہ دوبارہ کنویں میں اترا، اپنے چمڑے کے موزے میں پانی بھرا، اسے منہ سے پکڑ کر اوپر چڑھا، اور کتے کو پانی پلایا۔ اللہ نے اس کا یہ عمل قبول کیا اور اسے بخش دیا۔ صحابہ نے پوچھا: یا رسول اللہ، کیا جانوروں پر بھی ہمیں اجر ملتا ہے؟ آپ نے فرمایا: ہر جاندار پر رحم کرنے میں اجر ہے۔ سبق یہ ہے کہ کوئی نیکی چھوٹی نہیں ہوتی۔ حوالہ: صحیح بخاری، حدیث نمبر دو ہزار تین سو تریسٹھ۔"},
    {"en": "The cave of Thawr: Allah is with us", "source": "Quran, At-Tawbah 9:40; Sahih al-Bukhari 3653",
     "title": "غارِ ثور: اللہ ہمارے ساتھ ہے",
     "script": "ہجرت کے سفر میں رسول اللہ صلی اللہ علیہ وسلم اور حضرت ابوبکر صدیق رضی اللہ عنہ ایک غار میں چھپے ہوئے تھے۔ قریش کے لوگ انہیں ڈھونڈتے ہوئے غار کے دہانے تک پہنچ گئے۔ حضرت ابوبکر رضی اللہ عنہ نے عرض کیا: یا رسول اللہ، اگر ان میں سے کوئی اپنے قدموں کی طرف دیکھ لے تو ہمیں دیکھ لے گا۔ آپ صلی اللہ علیہ وسلم نے فرمایا: اے ابوبکر، ان دو کے بارے میں تمہارا کیا خیال ہے جن کا تیسرا اللہ ہے؟ قرآن مجید نے بھی اس لمحے کو یاد کیا: جب وہ اپنے ساتھی سے کہہ رہے تھے، غم نہ کرو، بے شک اللہ ہمارے ساتھ ہے۔ اور دشمن انہیں دیکھ نہ سکے۔ سبق یہ ہے کہ اللہ پر پکا بھروسا ہر خوف کو ختم کر دیتا ہے۔ حوالہ: سورۃ التوبہ، آیت چالیس، اور صحیح بخاری۔"},
    {"en": "The owners of the garden", "source": "Quran, Al-Qalam 68:17-33",
     "title": "باغ والوں کا قصہ",
     "script": "سورۃ القلم میں ایک باغ والوں کا ذکر ہے۔ انہوں نے قسم کھائی کہ صبح سویرے پھل توڑ لیں گے، تاکہ کوئی غریب وہاں نہ آ سکے، اور انہوں نے ان شاء اللہ بھی نہ کہا۔ رات کو جب وہ سو رہے تھے، اللہ کی طرف سے ایک آفت باغ پر آئی، اور باغ ایسا ہو گیا جیسے کٹی ہوئی کھیتی۔ صبح وہ چپکے چپکے باتیں کرتے نکلے کہ آج کوئی مسکین اندر نہ آنے پائے۔ باغ دیکھا تو کہنے لگے: ہم راستہ بھول گئے ہیں۔ پھر سمجھ گئے: نہیں، بلکہ ہم محروم ہو گئے۔ ان میں سے بہتر شخص نے کہا: کیا میں نے نہیں کہا تھا کہ تم اللہ کی تسبیح کیوں نہیں کرتے؟ پھر سب نے مان لیا کہ ہم ہی ظالم تھے، اور اپنے رب سے امید لگائی۔ سبق یہ ہے کہ غریبوں کا حق روکنے سے برکت چلی جاتی ہے۔ حوالہ: سورۃ القلم، آیات سترہ سے تینتیس۔"},
    {"en": "The man with two gardens", "source": "Quran, Al-Kahf 18:32-44",
     "title": "دو باغوں والا مغرور آدمی",
     "script": "سورۃ الکہف میں دو آدمیوں کی مثال ہے۔ ایک کو اللہ نے انگوروں کے دو باغ دیے، جن کے گرد کھجور کے درخت تھے، بیچ میں کھیتی تھی، اور ان کے درمیان نہر بہتی تھی۔ اس نے اپنے ساتھی سے فخر سے کہا: میں تجھ سے زیادہ مالدار ہوں اور میرے پاس زیادہ لوگ ہیں۔ پھر باغ میں جا کر بولا: میں نہیں سمجھتا کہ یہ کبھی برباد ہوگا، اور نہ قیامت آنے والی ہے۔ اس کے ایمان والے ساتھی نے کہا: تم نے باغ میں داخل ہوتے ہوئے ماشاء اللہ، لا قوۃ الا باللہ کیوں نہ کہا؟ پھر اس کے پھل تباہ کر دیے گئے، اور وہ ہاتھ ملتا رہ گیا اور کہنے لگا: کاش میں نے اپنے رب کے ساتھ کسی کو شریک نہ کیا ہوتا۔ سبق یہ ہے کہ ہر نعمت پر اللہ کو یاد رکھیں۔ حوالہ: سورۃ الکہف، آیات بتیس سے چوالیس۔"},
    {"en": "Prophet Musa (AS) and the parting of the sea", "source": "Quran, Ash-Shu'ara 26:52-67",
     "title": "حضرت موسیٰ علیہ السلام اور سمندر",
     "script": "حضرت موسیٰ علیہ السلام اللہ کے حکم سے بنی اسرائیل کو لے کر رات کو نکلے، اور فرعون اپنا لشکر لے کر پیچھے آیا۔ جب دونوں گروہ آمنے سامنے ہوئے، تو حضرت موسیٰ علیہ السلام کے ساتھیوں نے کہا: ہم تو پکڑے گئے۔ آپ نے پورے یقین سے فرمایا: ہرگز نہیں، میرا رب میرے ساتھ ہے، وہ مجھے راستہ دکھائے گا۔ اللہ نے وحی کی کہ اپنا عصا سمندر پر مارو۔ سمندر پھٹ گیا، اور ہر حصہ ایک بڑے پہاڑ کی طرح کھڑا ہو گیا۔ حضرت موسیٰ علیہ السلام اور ان کے ساتھی بحفاظت پار ہو گئے، اور فرعون اپنے لشکر سمیت غرق ہو گیا۔ سبق یہ ہے کہ جب سارے راستے بند لگیں، تب بھی اللہ پر یقین راستہ کھول دیتا ہے۔ حوالہ: سورۃ الشعراء، آیات باون سے سڑسٹھ۔"},
    {"en": "Prophet Nuh (AS) and the ark", "source": "Quran, Hud 11:25-48; Al-Ankabut 29:14",
     "title": "حضرت نوح علیہ السلام کی کشتی",
     "script": "حضرت نوح علیہ السلام اپنی قوم میں ساڑھے نو سو سال رہے اور انہیں اللہ کی طرف بلاتے رہے، مگر تھوڑے سے لوگوں کے سوا کوئی ایمان نہ لایا۔ اللہ کے حکم سے انہوں نے ایک کشتی بنانی شروع کی۔ قوم کے سردار پاس سے گزرتے تو ان کا مذاق اڑاتے۔ پھر اللہ کا حکم آ گیا اور طوفان شروع ہو گیا۔ ایمان والے کشتی میں سوار ہو گئے۔ حضرت نوح علیہ السلام نے اپنے بیٹے کو پکارا: بیٹا، ہمارے ساتھ سوار ہو جاؤ۔ اس نے کہا: میں پہاڑ پر چڑھ کر بچ جاؤں گا۔ آپ نے فرمایا: آج اللہ کے حکم سے کوئی بچانے والا نہیں۔ اور ایک لہر دونوں کے بیچ آ گئی۔ آخرکار کشتی جودی پہاڑ پر جا ٹھہری۔ سبق یہ ہے کہ نجات نسب سے نہیں، ایمان سے ملتی ہے۔ حوالہ: سورۃ ہود اور سورۃ العنکبوت۔"},
    {"en": "Maryam (AS) and the birth of Isa (AS)", "source": "Quran, Maryam 19:16-33",
     "title": "حضرت مریم علیہا السلام اور حضرت عیسیٰ علیہ السلام",
     "script": "حضرت مریم علیہا السلام ایک پاکیزہ اور عبادت گزار خاتون تھیں۔ ایک دن اللہ کا فرشتہ انسانی صورت میں ان کے پاس آیا اور خوشخبری دی کہ اللہ تمہیں ایک پاکیزہ بیٹا عطا کرے گا۔ انہوں نے حیرت سے کہا: میرے ہاں بیٹا کیسے ہوگا، جبکہ کسی مرد نے مجھے چھوا تک نہیں؟ فرشتے نے کہا: یہ تیرے رب کے لیے آسان ہے۔ جب ولادت کا وقت آیا تو وہ کھجور کے ایک تنے کے پاس تھیں۔ آواز آئی: غم نہ کرو، تمہارے نیچے اللہ نے چشمہ جاری کیا ہے، اور کھجور کا تنا ہلاؤ، تم پر تازہ کھجوریں گریں گی۔ پھر جب وہ بچے کو لے کر قوم کے پاس آئیں اور لوگوں نے باتیں بنائیں، تو انہوں نے بچے کی طرف اشارہ کیا۔ ننھے حضرت عیسیٰ علیہ السلام بولے: میں اللہ کا بندہ ہوں۔ سبق یہ ہے کہ اللہ پاک دامن بندوں کی خود حفاظت فرماتا ہے۔ حوالہ: سورۃ مریم، آیات سولہ سے تینتیس۔"},
    {"en": "Allah's joy at repentance: the lost camel", "source": "Sahih Muslim 2747",
     "title": "توبہ پر اللہ کی خوشی",
     "script": "رسول اللہ صلی اللہ علیہ وسلم نے فرمایا: اللہ اپنے بندے کی توبہ پر اس آدمی سے بھی زیادہ خوش ہوتا ہے۔ ایک آدمی صحرا میں اپنی اونٹنی پر سفر کر رہا تھا، اور اسی پر اس کا کھانا اور پانی لدا تھا۔ اونٹنی بھاگ گئی۔ اس نے بہت ڈھونڈا، یہاں تک کہ مایوس ہو کر ایک درخت کے سائے میں لیٹ گیا۔ اچانک دیکھا کہ اونٹنی سامان سمیت اس کے پاس کھڑی ہے۔ اس نے اس کی مہار پکڑی، اور خوشی کی شدت میں کہہ بیٹھا: اے اللہ، تو میرا بندہ اور میں تیرا رب۔ خوشی کی شدت سے اس کی زبان پھسل گئی۔ سبق یہ ہے کہ گناہ کتنا بھی بڑا ہو، توبہ کرنے والے کے لیے اللہ کا دروازہ ہمیشہ کھلا ہے۔ حوالہ: صحیح مسلم، حدیث نمبر دو ہزار سات سو سینتالیس۔"},
    {"en": "The man who killed a hundred people", "source": "Sahih Muslim 2766",
     "title": "سو قتل کرنے والے کی توبہ",
     "script": "رسول اللہ صلی اللہ علیہ وسلم نے پچھلی قوموں کے ایک آدمی کا واقعہ سنایا جس نے ننانوے قتل کیے تھے۔ اس نے پوچھا: زمین پر سب سے بڑا عالم کون ہے؟ اسے ایک راہب کا پتا بتایا گیا۔ اس نے پوچھا: کیا میری توبہ ہو سکتی ہے؟ راہب نے کہا: نہیں۔ اس نے اسے بھی قتل کر کے سو پورے کر دیے۔ پھر وہ ایک عالم کے پاس گیا، جس نے کہا: ہاں، تمہارے اور توبہ کے درمیان کون رکاوٹ بن سکتا ہے؟ فلاں بستی میں جاؤ، وہاں نیک لوگ اللہ کی عبادت کرتے ہیں، اور اپنی بستی واپس نہ جانا۔ وہ چل پڑا، مگر راستے میں اس کی موت آ گئی۔ رحمت اور عذاب کے فرشتوں میں اختلاف ہوا۔ زمین ناپی گئی تو وہ نیک بستی کے زیادہ قریب نکلا، اور اسے بخش دیا گیا۔ سبق یہ ہے کہ سچی توبہ کے لیے کبھی دیر نہیں ہوتی۔ حوالہ: صحیح مسلم، حدیث نمبر دو ہزار سات سو چھیاسٹھ۔"},
    {"en": "The two sons of Adam (AS)", "source": "Quran, Al-Ma'idah 5:27-31",
     "title": "حضرت آدم علیہ السلام کے دو بیٹے",
     "script": "قرآن مجید حضرت آدم علیہ السلام کے دو بیٹوں کا واقعہ بیان کرتا ہے۔ دونوں نے اللہ کے لیے قربانی پیش کی۔ ایک کی قربانی قبول ہوئی اور دوسرے کی نہ ہوئی۔ جس کی قربانی قبول نہ ہوئی، اس نے حسد میں کہا: میں تجھے قتل کر دوں گا۔ نیک بھائی نے جواب دیا: اللہ تو پرہیزگاروں سے ہی قبول کرتا ہے۔ اگر تو مجھے قتل کرنے کے لیے ہاتھ بڑھائے گا، تب بھی میں تجھے قتل کرنے کے لیے ہاتھ نہیں بڑھاؤں گا، میں اللہ رب العالمین سے ڈرتا ہوں۔ مگر حسد غالب آ گیا اور اس نے اپنے بھائی کو قتل کر دیا۔ پھر اللہ نے ایک کوا بھیجا جو زمین کریدنے لگا، تاکہ اسے دکھائے کہ بھائی کی لاش کیسے چھپائے۔ وہ پچھتا کر بولا: افسوس، میں اس کوے جیسا بھی نہ ہو سکا۔ سبق یہ ہے کہ حسد انسان کو تباہی تک لے جاتا ہے۔ حوالہ: سورۃ المائدہ، آیات ستائیس سے اکتیس۔"},
    {"en": "Prophet Ibrahim (AS) and his son's sacrifice", "source": "Quran, As-Saffat 37:102-107",
     "title": "حضرت ابراہیم علیہ السلام کی قربانی",
     "script": "حضرت ابراہیم علیہ السلام نے خواب دیکھا کہ وہ اپنے بیٹے کو اللہ کی راہ میں ذبح کر رہے ہیں۔ انہوں نے بیٹے سے کہا: بیٹا، میں نے خواب میں دیکھا ہے کہ تمہیں ذبح کر رہا ہوں، بتاؤ تمہاری کیا رائے ہے؟ بیٹے نے جواب دیا: ابا جان، آپ کو جو حکم دیا گیا ہے وہ کر گزریے، ان شاء اللہ آپ مجھے صبر کرنے والوں میں پائیں گے۔ جب دونوں نے اللہ کا حکم مان لیا، اور ابراہیم علیہ السلام نے بیٹے کو ماتھے کے بل لٹا دیا، تو اللہ نے پکارا: اے ابراہیم، تم نے خواب سچ کر دکھایا۔ اور اللہ نے ایک عظیم قربانی کے بدلے بیٹے کو بچا لیا۔ اکثر علماء کے مطابق یہ بیٹے حضرت اسماعیل علیہ السلام تھے۔ سبق یہ ہے کہ اللہ کا حکم ہر چیز سے مقدم ہے۔ حوالہ: سورۃ الصافات، آیات ایک سو دو سے ایک سو سات۔"},
]


# ---------------------------------------------------------------- pick a story
def pick(force: int | None) -> int:
    if force is not None:
        return (force - 1) % len(STORIES)
    used = json.load(open(USED)) if os.path.exists(USED) else []
    left = [i for i in range(len(STORIES)) if i not in used]
    if not left:  # all done: start a new round
        used, left = [], list(range(len(STORIES)))
    i = random.choice(left)
    json.dump(used + [i], open(USED, "w"))
    return i


# ---------------------------------------------------------------- voice
async def _tts(text: str, path: str) -> None:
    import edge_tts
    await edge_tts.Communicate(text, VOICE, rate="-4%").save(path)


def voice(text: str, path: str) -> None:
    from gemini_tts import speak
    if speak(text, path):
        return
    for attempt in range(4):
        try:
            asyncio.run(_tts(text, path))
            if os.path.getsize(path) > 10000:
                return
        except Exception as e:  # noqa: BLE001
            print("voice failed, retrying:", e)
        import time
        time.sleep(15 * (attempt + 1))
    raise SystemExit("could not make the voice")


def duration(path: str) -> float:
    out = subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                   "-of", "csv=p=0", path])
    return float(out.decode().strip())


# ---------------------------------------------------------------- subtitles (ASS)
def chunks(script: str) -> list[str]:
    """Split into short lines: at sentence ends, then at commas if still long."""
    parts = [p.strip() for p in re.split(r"(?<=[۔؟!])\s+", script) if p.strip()]
    out = []
    for p in parts:
        words = p.split()
        if len(words) <= 9:
            out.append(p)
            continue
        cur = []
        for w in words:
            cur.append(w)
            if (w.endswith("،") and len(cur) >= 4) or len(cur) >= 8:
                out.append(" ".join(cur))
                cur = []
        if cur:
            if len(cur) <= 2 and out:
                out[-1] += " " + " ".join(cur)
            else:
                out.append(" ".join(cur))
    return out


def ts(t: float) -> str:
    h, rem = divmod(t, 3600)
    m, s = divmod(rem, 60)
    return f"{int(h)}:{int(m):02d}:{s:05.2f}"


def write_ass(title: str, script: str, total: float, path: str) -> None:
    lines = chunks(script)
    weights = [len(x.replace(" ", "")) + 6 for x in lines]  # +6 for the small pause after each
    scale = (total - 0.4) / sum(weights)
    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Sub,{URDU_FONT},78,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,1,0,0,0,100,100,0,0,1,5,2,5,70,70,0,1
Style: Title,{URDU_FONT},88,&H0045C8F5,&H0045C8F5,&H00000000,&H96000000,1,0,0,0,100,100,0,0,1,4,2,8,60,60,250,1
Style: Hook,{URDU_FONT},112,&H0045C8F5,&H0045C8F5,&H00000000,&HC8000000,1,0,0,0,100,100,0,0,1,7,3,5,60,60,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
Dialogue: 2,{ts(0)},{ts(2.6)},Hook,,0,0,0,,{{\\fad(0,250)\\t(0,350,\\fscx112\\fscy112)}}{title}
Dialogue: 0,{ts(2.6)},{ts(total)},Title,,0,0,0,,{{\\fad(250,0)}}{title}
"""
    t = 0.2
    rows = []
    for line, w in zip(lines, weights):
        d = w * scale
        rows.append(f"Dialogue: 1,{ts(t)},{ts(t + d)},Sub,,0,0,0,,{{\\fad(120,80)}}{line}")
        t += d
    with open(path, "w", encoding="utf-8") as f:
        f.write(head + "\n".join(rows) + "\n")


# ---------------------------------------------------------------- pictures (drawn, never people)
PALETTES = [
    ((8, 14, 38), (32, 46, 92), (255, 214, 120)),    # deep night blue, gold
    ((20, 8, 32), (88, 40, 90), (255, 190, 120)),    # purple dusk
    ((6, 26, 30), (20, 80, 78), (230, 220, 160)),    # teal night
    ((40, 14, 6), (170, 80, 30), (255, 220, 150)),   # desert sunset
    ((4, 10, 20), (30, 40, 60), (220, 230, 255)),    # moonlit grey-blue
]


def gradient(top, bottom, h=H):
    g = Image.new("RGB", (1, h))
    for y in range(h):
        f = y / (h - 1)
        g.putpixel((0, y), tuple(int(top[i] * (1 - f) + bottom[i] * f) for i in range(3)))
    return g.resize((W, h))


def stars(img, rng, n=220, max_y=0.65):
    d = ImageDraw.Draw(img)
    for _ in range(n):
        x, y = rng.randrange(W), rng.randrange(int(H * max_y))
        r = rng.choice([1, 1, 1, 2, 2, 3])
        b = rng.randrange(150, 255)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(b, b, min(255, b + 20)))


def crescent(img, cx, cy, r, color, sky):
    glow = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse([cx - r * 2.2, cy - r * 2.2, cx + r * 2.2, cy + r * 2.2], fill=color + (55,))
    img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(r)))
    mask = Image.new("L", img.size, 0)
    md = ImageDraw.Draw(mask)
    md.ellipse([cx - r, cy - r, cx + r, cy + r], fill=255)
    off = int(r * 0.45)
    md.ellipse([cx - r + off, cy - r - off // 3, cx + r + off, cy + r - off // 3], fill=0)
    img.paste(Image.new("RGBA", img.size, color + (255,)), (0, 0), mask)


def mosque(d, base_y, cx, s, color):
    """Simple mosque silhouette: big dome, two small domes, two minarets."""
    def dome(x, y, w, h):
        d.ellipse([x - w, y - h * 2, x + w, y], fill=color)
        d.rectangle([x - w, y - h, x + w, y + 4], fill=color)
        d.polygon([(x - 6 * s, y - h * 2 + 6), (x, y - h * 2 - 40 * s), (x + 6 * s, y - h * 2 + 6)], fill=color)
    d.rectangle([cx - 330 * s, base_y - 230 * s, cx + 330 * s, base_y], fill=color)
    dome(cx, base_y - 220 * s, 170 * s, 120 * s)
    dome(cx - 230 * s, base_y - 220 * s, 75 * s, 55 * s)
    dome(cx + 230 * s, base_y - 220 * s, 75 * s, 55 * s)
    for mx in (cx - 400 * s, cx + 400 * s):
        d.rectangle([mx - 24 * s, base_y - 640 * s, mx + 24 * s, base_y], fill=color)
        d.rectangle([mx - 38 * s, base_y - 480 * s, mx + 38 * s, base_y - 455 * s], fill=color)
        d.polygon([(mx - 30 * s, base_y - 638 * s), (mx, base_y - 740 * s), (mx + 30 * s, base_y - 638 * s)], fill=color)
    for ax in range(-2, 3):  # arches (windows) lit
        x = cx + ax * 110 * s
        d.rounded_rectangle([x - 28 * s, base_y - 170 * s, x + 28 * s, base_y - 40 * s], radius=int(28 * s),
                            fill=(255, 205, 120))


def dunes(d, rng, top_y, colors):
    for k, col in enumerate(colors):
        y0 = top_y + k * 160
        pts = [(0, H)]
        ph, amp, per = rng.uniform(0, 6.28), rng.randrange(40, 110), rng.uniform(0.002, 0.005)
        for x in range(0, W + 20, 20):
            pts.append((x, y0 + amp * math.sin(x * per + ph)))
        pts.append((W, H))
        d.polygon(pts, fill=col)


def scene(kind: str, rng: random.Random, pal) -> Image.Image:
    sky_top, sky_bot, light = pal
    img = gradient(sky_top, sky_bot).convert("RGBA")
    if kind in ("mosque", "night", "dunes"):
        stars(img, rng)
        crescent(img, rng.randrange(260, 820), rng.randrange(260, 520), rng.randrange(55, 85), light, sky_top)
    d = ImageDraw.Draw(img)
    dark = tuple(max(0, c // 3) for c in sky_top)
    if kind == "mosque":
        dunes(d, rng, int(H * 0.78), [tuple(int(c * 0.7) for c in sky_bot), dark])
        mosque(d, int(H * 0.80), W // 2, rng.uniform(0.85, 1.05), dark)
    elif kind == "dunes":
        sand = [(150, 95, 55), (115, 70, 40), (75, 45, 25)] if sky_top[0] > 30 else \
               [tuple(int(c * 0.9) for c in sky_bot), tuple(int(c * 0.6) for c in sky_bot), dark]
        dunes(d, rng, int(H * 0.62), sand)
    elif kind == "sea":
        stars(img, rng, 120, 0.5)
        d = ImageDraw.Draw(img)
        hy = int(H * 0.58)
        d.rectangle([0, hy, W, H], fill=tuple(int(c * 0.55) for c in sky_bot))
        cx, cy, r = W // 2, hy - 160, 120
        glow = Image.new("RGBA", img.size, (0, 0, 0, 0))
        ImageDraw.Draw(glow).ellipse([cx - r * 2, cy - r * 2, cx + r * 2, cy + r * 2], fill=light + (70,))
        img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(90)))
        d = ImageDraw.Draw(img)
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=light)
        for i in range(40):  # light on the water
            y = hy + 20 + i * 22
            w = int(160 - i * 2.5 + rng.randrange(-30, 30))
            d.line([(cx - w, y), (cx + w, y)], fill=light + (int(200 - i * 4),), width=4)
    elif kind == "mountains":
        stars(img, rng, 160, 0.45)
        crescent(img, rng.randrange(260, 820), 330, 70, light, sky_top)
        d = ImageDraw.Draw(img)
        for k, f in enumerate((0.75, 0.5, 0.28)):
            col = tuple(int(c * f) for c in sky_bot)
            base = int(H * (0.55 + k * 0.1))
            pts, x = [(0, H)], 0
            while x <= W:
                pts.append((x, base - rng.randrange(80, 380)))
                x += rng.randrange(120, 260)
            pts += [(W, base - 150), (W, H)]
            d.polygon(pts, fill=col)
    # vignette + grain-free soft finish
    vig = Image.new("L", (W, H), 0)
    ImageDraw.Draw(vig).ellipse([-W * 0.3, -H * 0.15, W * 1.3, H * 1.15], fill=255)
    vig = vig.filter(ImageFilter.GaussianBlur(220))
    black = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    black.putalpha(Image.eval(vig, lambda v: int((255 - v) * 0.75)))
    img.alpha_composite(black)
    # dark band where subtitles go
    band = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(band).rectangle([0, int(H * 0.40), W, int(H * 0.60)], fill=(0, 0, 0, 110))
    img.alpha_composite(band.filter(ImageFilter.GaussianBlur(60)))
    # channel name at the bottom
    try:
        f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 40)
    except OSError:
        f = ImageFont.load_default()
    ImageDraw.Draw(img).text((W / 2, H - 150), "ISLAMI WAQIAT", font=f, fill=(235, 220, 180, 230), anchor="mm")
    return img.convert("RGB")


# ---------------------------------------------------------------- background sounds (no music)
# Made by ffmpeg from noise, so there is nothing to download and no copyright:
# soft wind or sea waves under the voice, and a gentle "whoosh" when the picture changes.
def ambience(kinds: list[str], total: float, per: float, path: str) -> None:
    T = f"{total + 1:.2f}"
    if "sea" in kinds:
        bed = (f"anoisesrc=color=pink:amplitude=0.6:d={T},lowpass=f=900,highpass=f=60,"
               "volume='0.25+0.75*pow(abs(sin(PI*t/6.5)),3)':eval=frame")
    else:
        bed = (f"anoisesrc=color=brown:amplitude=0.7:d={T},lowpass=f=450,highpass=f=70,"
               "volume='0.55+0.45*sin(2*PI*t/9)':eval=frame")
    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", bed]
    cuts = [per * n for n in range(1, len(kinds))]
    for _ in cuts:
        cmd += ["-f", "lavfi", "-i", "anoisesrc=color=white:amplitude=0.8:d=1.1"]
    filt = f"[0:a]afade=t=in:d=1.5,afade=t=out:st={total - 1.5:.2f}:d=1.5,volume=0.22[bed];"
    labels = "[bed]"
    for n, t in enumerate(cuts, 1):
        ms = max(0, int((t - 0.55) * 1000))
        filt += (f"[{n}:a]bandpass=f=1400:width_type=o:w=2,afade=t=in:d=0.45,afade=t=out:st=0.45:d=0.65,"
                 f"volume=0.2,adelay={ms}|{ms}[w{n}];")
        labels += f"[w{n}]"
    filt += f"{labels}amix=inputs={len(cuts) + 1}:normalize=0,aformat=channel_layouts=stereo[a]"
    cmd += ["-filter_complex", filt, "-map", "[a]", "-t", T, "-ar", "44100", path]
    subprocess.run(cmd, check=True)


# ---------------------------------------------------------------- video
# ---------------------------------------------------------------- real nature clips (Pixabay, free)
# Only nature / places / animals: never a prophet or companion. Story-specific first, then general.
GENERAL_TERMS = ["desert dunes", "desert sunset", "night sky stars", "mountains clouds", "sand dunes wind",
                 "milky way", "sunrise desert", "clouds timelapse", "palm trees desert", "moon night sky"]
STORY_TERMS = {
    "Prophet Yusuf (AS): the reward of patience": ["stars night", "moon", "wheat field", "well water", "egypt desert"],
    "The People of the Cave": ["cave", "cave entrance", "night sky stars", "sunlight cave"],
    "Prophet Musa (AS) and Khidr": ["boat sea", "ocean", "old stone wall", "sea shore"],
    "Prophet Yunus (AS) in the whale": ["stormy sea", "underwater", "ocean night", "whale"],
    "Prophet Ibrahim (AS) and the fire": ["fire flames", "embers", "fire night", "desert sunset"],
    "The People of the Elephant": ["birds flock sky", "sandstorm", "elephant", "desert sunset"],
    "Prophet Sulaiman (AS) and the ant": ["ants", "ant macro", "valley", "birds flying"],
    "Prophet Sulaiman (AS) and the Queen of Sheba": ["hoopoe", "sunrise", "birds flying", "desert sunset"],
    "The end of Qarun": ["gold coins", "treasure", "sandstorm", "desert sunset"],
    "Luqman's advice to his son": ["sunrise", "mountains", "seeds", "rock"],
    "Three men trapped in a cave": ["cave", "rock", "night sky stars", "cave light"],
    "The man who gave water to a thirsty dog": ["dog drinking water", "water well", "desert heat", "water drops"],
    "The cave of Thawr: Allah is with us": ["cave", "desert mountains", "night sky stars", "spider web"],
    "The owners of the garden": ["fruit garden", "orchard", "storm night", "burnt field"],
    "The man with two gardens": ["vineyard", "date palm", "river", "garden"],
    "Prophet Musa (AS) and the parting of the sea": ["stormy sea", "ocean waves", "sea night", "big waves"],
    "Prophet Nuh (AS) and the ark": ["stormy sea", "rain storm", "mountains clouds", "flood water"],
    "Maryam (AS) and the birth of Isa (AS)": ["date palm", "water spring", "desert sunrise", "palm tree"],
    "Allah's joy at repentance: the lost camel": ["camel desert", "desert tree", "desert sunset", "sand dunes"],
    "The man who killed a hundred people": ["desert road", "sunrise", "night sky stars", "road journey"],
    "The two sons of Adam (AS)": ["crow", "raven", "soil", "sunset"],
    "Prophet Ibrahim (AS) and his son's sacrifice": ["ram sheep", "mountains", "sunrise", "rocky hills"],
}
PIXABAY = "https://pixabay.com/api/videos/"


# clips with these tags are skipped: no people, no modern city things in a story from long ago
BAD_TAGS = {"people", "person", "man", "woman", "men", "women", "girl", "boy", "child", "children", "kid",
            "crowd", "human", "face", "portrait", "city", "town", "building", "buildings", "architecture",
            "street", "road", "car", "cars", "traffic", "urban", "skyscraper", "bridge", "harbor", "port",
            "airplane", "train", "tourist", "tourism", "couple", "family", "model", "fashion",
            "church", "temple", "statue", "cross", "christmas", "music", "dance", "party", "beach umbrella"}


def pixabay_clips(story: dict, n: int, min_len: float) -> list[str]:
    key = os.environ.get("PIXABAY_KEY", "").strip()
    if not key:
        print("PIXABAY_KEY not set: using drawn pictures")
        return []
    import urllib.parse
    import urllib.request
    terms = STORY_TERMS.get(story["en"], [])[:]
    random.shuffle(terms)
    extra = GENERAL_TERMS[:]
    random.shuffle(extra)
    terms += extra
    files, used = [], set()
    for term in terms:
        if len(files) >= n:
            break
        try:
            q = urllib.parse.urlencode({"key": key, "q": term, "safesearch": "true", "per_page": 20})
            req = urllib.request.Request(f"{PIXABAY}?{q}", headers={"User-Agent": "IslamiWaqiat/1.0"})
            hits = json.loads(urllib.request.urlopen(req, timeout=30).read()).get("hits", [])
            hits = [h for h in hits if h.get("id") not in used and h.get("duration", 0) >= 3
                    and not (BAD_TAGS & {t.strip().lower() for t in h.get("tags", "").split(",")})]
            random.shuffle(hits)
            for h in hits[:3]:
                v = h.get("videos", {})
                src = (v.get("medium") or {}).get("url") or (v.get("small") or {}).get("url")
                if not src:
                    continue
                fn = os.path.join(OUT, f"clip{len(files)}.mp4")
                data = urllib.request.urlopen(urllib.request.Request(src, headers={"User-Agent": "IslamiWaqiat/1.0"}),
                                              timeout=90).read()
                if len(data) < 50000:
                    continue
                open(fn, "wb").write(data)
                used.add(h["id"])
                files.append(fn)
                print(f"clip {len(files)}: '{term}' (Pixabay {h['id']})")
                break
        except Exception as e:  # noqa: BLE001
            print("pixabay failed for", term, type(e).__name__)
    return files


LOOK = "eq=saturation=0.9:brightness=-0.05:contrast=1.05,vignette=PI/5"


def segment_from_clip(src: str, per: float, out: str, n: int = 1) -> None:
    fade_in = "" if n == 0 else "fade=t=in:st=0:d=0.35,"   # no black first frame
    vf = (f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps=30,setsar=1,{LOOK},"
          f"{fade_in}fade=t=out:st={per - 0.35:.2f}:d=0.35")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-stream_loop", "-1", "-i", src, "-t", f"{per:.2f}",
                    "-vf", vf, "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
                    "-pix_fmt", "yuv420p", out], check=True)


def segment_from_picture(img: str, per: float, n: int, out: str) -> None:
    frames = int(per * 30) + 1
    z = "min(1+0.0004*on,1.12)" if n % 2 == 0 else "max(1.12-0.0004*on,1)"
    vf = (f"scale=1188:2112,zoompan=z='{z}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={frames}:s={W}x{H}:fps=30,"
          f"setsar=1,fade=t=in:st=0:d=0.35,fade=t=out:st={per - 0.35:.2f}:d=0.35")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", img, "-t", f"{per:.2f}", "-vf", vf, "-an",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", out], check=True)


def make_video(story: dict, idx: int) -> str:
    os.makedirs(OUT, exist_ok=True)
    audio = os.path.join(OUT, "voice.mp3")
    voice(story["script"], audio)
    total = duration(audio) + 0.8
    ass = os.path.join(OUT, "subs.ass")
    write_ass(story["title"], story["script"], total, ass)

    rng = random.Random(idx * 7919 + random.randrange(10000))
    pal = rng.choice(PALETTES)
    n_seg = max(6, min(10, int(total // 6)))          # a new picture about every 6 seconds
    per = total / n_seg
    clips = pixabay_clips(story, n_seg, per)
    kinds = ["mosque", "dunes", "mountains", "night"]
    segs = []
    for n in range(n_seg):
        seg = os.path.join(OUT, f"seg{n}.mp4")
        if n < len(clips):
            try:
                segment_from_clip(clips[n], per, seg, n)
                segs.append(seg)
                continue
            except subprocess.CalledProcessError:
                print("clip failed, using a drawn picture")
        p = os.path.join(OUT, f"scene{n}.jpg")
        scene(kinds[n % len(kinds)] if n else "mosque", rng, pal).save(p, quality=92)
        segment_from_picture(p, per, n, seg)
        segs.append(seg)

    bg = os.path.join(OUT, "ambience.wav")
    try:                                              # real human humming, soft wind if it fails
        from hum_bed import hum_bed
        hum_bed(total, bg)
    except Exception as e:  # noqa: BLE001
        print("humming failed, using soft wind:", e)
        ambience(["dunes"] * n_seg, total, per, bg)
    cmd = ["ffmpeg", "-y", "-v", "error"]
    for seg in segs:
        cmd += ["-i", seg]
    from logo import make_logo
    logo = make_logo("islami", os.path.join(OUT, "logo.png"))
    cmd += ["-i", audio, "-i", bg, "-i", logo]
    k = len(segs)
    filt = ("".join(f"[{i}:v]" for i in range(k)) + f"concat=n={k}:v=1:a=0[bgv];[bgv]ass={ass}[sv];"
            f"[{k + 2}:v]format=rgba[lg];[sv][lg]overlay=40:140[v];")
    filt += (f"[{k}:a]aformat=channel_layouts=stereo,apad[vo];"
             f"[vo][{k + 1}:a]amix=inputs=2:duration=longest:normalize=0[aout]")
    video = os.path.join(OUT, "video.mp4")
    cmd += ["-filter_complex", filt, "-map", "[v]", "-map", "[aout]",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "160k", "-t", f"{total:.2f}", "-movflags", "+faststart", video]
    subprocess.run(cmd, check=True)
    for f in os.listdir(OUT):                          # keep the downloaded artifact small
        if f.startswith(("clip", "seg")):
            os.remove(os.path.join(OUT, f))
    return video


def meta(story: dict) -> dict:
    title = f"{story['title']} | {story['en']}"
    desc = (f"{story['title']}\n\n{story['script']}\n\n"
            f"{story['en']}\nSource: {story['source']}\n\n"
            "Background nasheed: \"Alhamdulillah (Vocal Only)\" by Jawad Syed (CC BY 3.0)\n\n#IslamiWaqiat #IslamicStories #Urdu #Shorts")
    tags = ["Islamic stories", "Islami waqiat", "Urdu", "Quran stories", "Hadith", "Shorts", "اسلامی واقعات"]
    return {"title": title[:95], "description": desc, "tags": tags, "source": story["source"]}


if __name__ == "__main__":
    force = int(sys.argv[1]) if len(sys.argv) > 1 else None
    i = pick(force)
    s = STORIES[i]
    print(f"Story {i + 1}/{len(STORIES)}: {s['en']}  ({s['source']})")
    path = make_video(s, i)
    with open(os.path.join(OUT, "meta.json"), "w", encoding="utf-8") as f:
        json.dump(meta(s), f, ensure_ascii=False, indent=2)
    print("Video ready:", path, f"{duration(path):.1f}s")
