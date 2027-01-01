"""Us Din Facebook shorts as their OWN small story (Masab 1 Jan 2027: the cuts out of the long parts made no sense).
Each one: complete in 30-40 s, says who is who, every line makes you wait for the next, the card question is answered at the end.
Pictures come from the long parts, the voice is one new request. Writes kahani/fbn_NAME.json + kahani/pics/fbn_NAME/.
Then: kahani_ai.yml story=kahani/fbn_NAME.json send=no; main fb_cut.py usdin_new NAME."""
import json, os, shutil
H = os.path.dirname(os.path.abspath(__file__))
INSP = ("Tell this short Urdu story like a gifted Pakistani storyteller, straight to a friend: lively, natural and a little quick, every sentence making the listener want the next. "
        "The narrator is a police inspector. ")
GRAND = INSP.replace("a police inspector", "a young man talking about his grandmother")
END = " Very short pauses."
# centre of the question card (of 1920): under the face in the first picture, never on it
CARD_Y = {"qaid2": 420}
S = {
 "qaid1": (["بچی اپنے دادا کو", "جیل کیوں بھیجنا چاہتی ہے؟"], INSP + "Amused at first, then suddenly quiet; the girl's last question is soft and innocent." + END, [
  ("انسپکٹر صاحب، میرے دادا کو جیل میں ڈال دیں۔ مگر آج ہی۔", "qaid1/p00_0 qaid1/p00_1"),
  ("آٹھ سال کی بچی، تھانے میں، میرے سامنے کھڑی تھی۔ میں نے پوچھا، ان کا جرم کیا ہے؟", "qaid1/p01_1 qaid1/p02"),
  ("بولی، روز رات کو گلاب جامن چراتے ہیں۔ پورا تھانہ ہنس پڑا۔", "qaid1/p03_0 qaid1/p01_0"),
  ("مگر وہ نہیں ہنسی۔ اس نے اپنا گلک میری میز پر رکھ دیا۔ جیل میں پنکھا ہے نا؟ بِل میں دوں گی۔", "qaid1/p05 qaid1/p06"),
  ("میری ہنسی رک گئی۔ بیٹا، دادا سے اتنا پیار ہے، تو جیل کیوں؟", "qaid1/p07"),
  ("کیونکہ کل ابو، انہیں بوڑھے لوگوں والے گھر چھوڑ آئیں گے۔ وہاں سے کوئی واپس نہیں آتا۔", "qaid1/p08_0 qaid1/p08_1"),
  ("جیل سے تو، لوگ واپس آ جاتے ہیں نا؟", "qaid1/p09")]),
 "qaid2": (["بیٹا اپنے بوڑھے ابو کو", "گھر سے کیوں نکال رہا تھا؟"], INSP + "Surprised, then angry, then slowly shaken; the old father's letter at the end is read very softly." + END, [
  ("دادا نے اپنی ہی پوتی سے پوچھا، بیٹی، آپ کس کی بچی ہیں؟", "qaid2/p00"),
  ("میں انسپکٹر ہوں۔ بچی کی شکایت پر آیا تھا، کہ ابو، دادا کو گھر سے نکال رہے ہیں۔", "qaid1/p10_0 qaid2/p01_0"),
  ("میں نے اس کے ابو سے کہا، شرم نہیں آتی؟ اس نے چپ چاپ، دادا کے کمرے کا دروازہ کھول دیا۔", "qaid2/p03 qaid2/p04"),
  ("اندر ہر چیز پر کاغذ چپکا تھا۔ یہ دوا ہے، صبح کھا چکے ہو۔", "qaid2/p05_0 qaid2/p05_1"),
  ("وہ سب بھول جاتے ہیں۔ پچھلے مہینے، پوتی کو بھی بازار میں بھول آئے۔", "qaid2/p07_1 qaid2/p07_0"),
  ("میں نے کہا، تو انہیں سزا دے رہے ہو؟ اس نے ایک خط نکالا۔ لکھائی، دادا کی اپنی تھی۔", "qaid2/p06_1 qaid2/p08"),
  ("مجھے چھوڑ آؤ، بیٹا۔ اس سے پہلے، کہ میں بچی کو دوبارہ کھو دوں۔", "qaid2/p09 qaid2/p10_0")]),
 "qaid3": (["انسپکٹر نے بوڑھے استاد کو", "عمر قید کیوں سنائی؟"], INSP + "Serious and tense at first, mock-official while reading the sentence, then warm and smiling; the last order is bossy and funny." + END, [
  ("میں نے اپنے ہی بوڑھے استاد کو، عمر قید سنا دی۔", "qaid2/p11_0 qaid3/p02_0"),
  ("وہ سب بھول جاتے تھے۔ ہاتھ آگے کر کے بولے، جرم یاد نہیں آ رہا۔ مگر کیا ضرور ہوگا۔", "qaid3/p01 qaid3/p00"),
  ("اسی دن ان کا بیٹا، انہیں بوڑھے لوگوں والے گھر چھوڑنے جا رہا تھا۔", "qaid2/p06_1 qaid1/p08_0"),
  ("میں نے رجسٹر کھولا۔ جرم، گلاب جامن کی چوری۔ سزا، عمر قید!", "qaid3/p02_0 qaid1/p03_0"),
  ("ننھی پوتی رو پڑی۔ انکل، اتنی زیادہ؟ میں نے کہا، پوری سزا تو سنو۔", "qaid3/p03"),
  ("یہ قید، ان کے اپنے گھر میں ہوگی۔ اور ان کی جیلر ہوگی، ان کی پوتی۔", "qaid3/p04 qaid3/p12_1"),
  ("بیٹے نے روتے ہوئے، سوٹ کیس خالی کر دیا۔", "qaid3/p06"),
  ("اور جیلر نے پہلا حکم دیا۔ قیدی کو، گلاب جامن نہیں ملے گا!", "qaid3/p05_0 qaid3/p05_1")]),
 "nani1": (["نانی نے اپنی ہی گمشدگی", "کا اشتہار کیوں دیا؟"], GRAND + "Amused and light at the grandmother's sharp answers, then curious, then hushed at the end." + END, [
  ("میری نانی نے، اخبار میں، اپنی ہی گمشدگی کا اشتہار دے دیا۔", "nani1/p00_0 nani1/p00_1"),
  ("میں بھاگتا ہوا پہنچا، تو نانی صحن میں، مزے سے مالٹے کھا رہی تھیں۔", "nani1/p02_0 nani1/p02_1"),
  ("نانی، آپ تو گھر پر ہیں! بولیں، مجھے تو پتا ہے بیٹا۔ تم لوگوں کو یاد نہیں تھا۔", "nani1/p03 nani1/p01_0"),
  ("اتنے میں ان کے سب بچے، روتے ہوئے پہنچ گئے۔", "nani1/p04_0 nani1/p04_1"),
  ("نانی نے سب کو گنا۔ آٹھ مہینے بعد پورے ہوئے ہو! سب کے سر جھک گئے۔", "nani1/p05 nani1/p06"),
  ("تبھی دروازہ بجا۔ سب تو اندر تھے، پھر باہر کون تھا؟", "nani2/p02_1"),
  ("ایک بوڑھا، وہی اخبار لیے کھڑا تھا۔ اسے دیکھ کر، نانی کے ہاتھ سے پلیٹ گر گئی۔", "nani1/p07_0 nani1/p09_0 nani1/p09_1"),
  ("وہ ان کا بھائی تھا۔ جو ساٹھ سال پہلے، کھو گیا تھا۔", "nani1/p08")]),
 "nani2": (["نانی نے اپنے ہی بھائی پر", "دروازہ کیوں بند کیا؟"], GRAND + "Surprised at the closed door, soft in the childhood memory, hurt when the grandmother shouts, hushed at the end." + END, [
  ("ساٹھ سال بعد بھائی ملنے آیا، اور نانی نے، اس کے منہ پر دروازہ بند کر دیا۔", "nani2/p00_1 nani2/p00_0"),
  ("میں نے پوچھا، نانی، اس نے ایسا کیا کیا تھا؟ ان کے ہاتھ کانپنے لگے۔", "nani2/p02_1 nani2/p02_0"),
  ("بولیں، میں چھ سال کی تھی۔ ریل کے اسٹیشن پر ضد کی، کہ جلیبی کھانی ہے۔", "nani2/p03_0 nani2/p03_1"),
  ("بھائی نے بینچ پر بٹھایا۔ کہا، یہیں بیٹھنا، ایک منٹ میں آیا۔", "nani2/p04"),
  ("وہ نہیں آیا۔ ریل آ گئی۔ اور بھیڑ، مجھے ڈبے کے اندر لے گئی۔", "nani2/p05_0 nani2/p05_1"),
  ("نانی چلائیں، تم جلیبی لینے نہیں، مجھے چھوڑنے گئے تھے!", "nani2/p07"),
  ("باہر خاموشی چھا گئی۔ پھر دروازے کے نیچے سے، ایک ننھی سی لال چپل اندر آئی۔", "nani2/p08_0 nani2/p08_1"),
  ("یہ وہی چپل تھی، جو اس دن، نانی کے پاؤں سے گری تھی۔", "nani2/p09 nani3/p00_1")]),
 "nani3": (["قلی ساٹھ سال ایک ہی", "بینچ پر کیوں رکا رہا؟"], GRAND + "Curious and steady at first, tender at the small sandal, tearful but smiling at the jalebi, playful and warm in the last words." + END, [
  ("ایک قلی، ساٹھ سال تک، اسٹیشن کے ایک ہی بینچ پر بیٹھا رہا۔", "nani3/p04_1"),
  ("بچپن میں، وہ اپنی چھوٹی بہن کو، اسی بینچ پر بٹھا کر، جلیبی لینے گیا تھا۔", "nani2/p04 nani2/p03_1"),
  ("واپس آیا، تو بینچ خالی تھا۔ ریل جا رہی تھی، اور بہن کی ایک چپل، وہیں پڑی تھی۔", "nani3/p02_0 nani3/p02_1 nani2/p08_1"),
  ("لوگوں نے کہا، گھر جاؤ۔ بولا، بہن واپس آئی، اور میں نہ ملا، تو؟", "nani3/p03"),
  ("ساٹھ سال بعد، اخبار میں پڑھا۔ تلاش ہے ایک نانی کی، جو جلیبی دیکھ کر رو پڑتی ہے۔", "nani3/p05 nani1/p01_1"),
  ("وہ جلیبی لے کر پہنچا۔ وہ میری نانی تھیں۔ پہلا ٹکڑا کھایا، اور رو پڑیں۔", "nani1/p07_1 nani3/p06"),
  ("بولا، ایک منٹ میں اور لاتا ہوں۔ نانی نے ہاتھ پکڑ لیا۔ خبردار، جو اب کہیں گئے!", "nani3/p07_0 nani3/p07_1")]),
}
for n, (card, style, lines) in S.items():
    d = f"{H}/pics/fbn_{n}"; shutil.rmtree(d, ignore_errors=True); os.makedirs(d); shots = []
    for i, (t, ps) in enumerate(lines):
        assert "ف" not in t and "فرش" not in t, t
        ps = ps.split()
        for j, p in enumerate(ps):
            shutil.copy(f"{H}/pics/{p}.jpg", f"{d}/p{i:02d}{'' if len(ps) == 1 else f'_{j}'}.jpg")
        shots.append({"text": t, **({"prompt": ps[0]} if len(ps) == 1 else {"prompts": ps})})
    json.dump({"title": n + " (Facebook short)", "card": card, "card_y": CARD_Y.get(n, 1020), "voice_style": style, "look": "", "short": True, "one_take_only": True, "max_seconds": 38.5, "shots": shots},
              open(f"{H}/fbn_{n}.json", "w"), ensure_ascii=False, indent=1)
    print(n, sum(len(t) for t, _ in lines))
