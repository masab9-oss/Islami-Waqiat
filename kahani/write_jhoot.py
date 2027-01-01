"""Baap ka aakhri jhoot (Masab's own script, 1 Jan 2027). Writes jhoot0.json (portraits) and jhoot1-4.json."""
import json
look = ("modern hand-drawn anime film still, clean dark ink outlines, cel shading, detailed painterly background, warm golden lamplight, strong rim light, "
        "soft shadows, rich colours, expressive faces, vertical composition, no text, no letters, no watermark")
AL = "a 30-year-old Pakistani man with short curly black hair, a thin black moustache, no beard, and a navy blue waistcoat over a white collared shirt"
AB = "a thin 66-year-old Pakistani father with sunken cheeks, bushy white eyebrows, a long white beard, a small white knitted cap, a beige shalwar kameez and an old faded rust-orange wool shawl over his shoulders"
BA = "a 8-year-old Pakistani boy with short curly black hair, a round face, big eyes and a navy blue school sweater over a white collared shirt"
YA = "a 40-year-old Pakistani father with a short black beard, bushy black eyebrows, a small white knitted cap, a beige shalwar kameez and a rust-orange wool shawl over his shoulders"
PA = "a 55-year-old Pakistani man with a thick grey moustache, a bald head and a plain olive green shalwar kameez"
cast = {"ali": AL, "abu": AB, "bacha": BA, "young": YA, "parosi": PA}
D = "; the expression, pose and background must be completely different from the reference image"
V0 = "Read this Urdu family story like a gifted Pakistani drama narrator: intimate, slow, soft and emotional, natural pace, never theatrical, the same voice and pace from start to end. "
N = "still life, no people: "
W = "in a grand hotel wedding hall at night, crystal chandeliers, marigold and white flower garlands, warm golden lights, blurred well-dressed guests far behind"
C = "in a quiet marble corridor of a grand hotel at night, golden wall lamps"
R = "in a bright modern bedroom in the morning, soft sunlight through white curtains"
K = "in a narrow old Pakistani street in the morning, old brick houses, a small worn green wooden door"
H = "in a quiet hospital room at evening, pale green wall, white bed, a drip stand, soft lamp light"
O = "on a cold foggy night street outside an old school hostel building with lit windows, one yellow street lamp"
BED = "lying in a white hospital bed under a white blanket, head on a white pillow"
def s(t, *p, sfx=(), f=()):
    p = [x + D if "{" in x else x for x in p]
    d = {"text": t, "sfx": [list(x) for x in sfx]}
    if f: d["f_words"] = list(f)
    d.update({"prompts": p} if len(p) > 1 else {"prompt": p[0]})
    return d
def w(n, title, shots, refs=True, voice="", limit=100):
    o = {"title": title, "voice_style": V0 + voice + " Short natural pauses.", "look": look, "max_seconds": limit, "quiet": True, "cast": cast, "ambient": [], "shots": shots}
    if refs: o["refs"] = {k: f"jhoot0/p{i:02d}" for i, k in enumerate(cast)}
    json.dump(o, open(f"kahani/{n}.json", "w"), ensure_ascii=False, indent=1)
    print(n, sum(len(x["text"]) for x in shots), len(shots), sum(len(x.get("prompts", [1])) for x in shots))
w("jhoot0", "cards", [{"text": "-", "sfx": [], "prompt": "character portrait, waist up, neutral calm face, closed mouth, looking at the viewer, plain light beige empty background, soft even light: {%s}, only one person" % k} for k in cast], False)

w("jhoot1", "Baap ka aakhri jhoot (Qist 1)", [
 s("جس باپ نے ساری زندگی، بیٹے کا سر جھکنے نہیں دیا۔ آج اسی بیٹے نے، باپ کو سب کے سامنے شرمندہ کر دیا!",
   "close-up of " + AB + ", deeply hurt and ashamed, eyes lowered, tears in his eyes, lips pressed together, " + W,
   "two people: on the right " + AL + ", furious, pointing away with one arm; on the left " + AB + ", head bowed in shame, " + W, sfx=[("boom", .3, .2)]),
 s("شہر کے سب سے بڑے ہوٹل میں، علی کی شادی تھی۔ قیمتی کپڑے، روشنیاں، اور سینکڑوں مہمان۔",
   AL + ", a flower garland around his neck, laughing proudly with an open smile, standing with two blurred friends in suits, " + W),
 s("تبھی دروازے پر، ایک بوڑھا آدمی آ کر رکا۔ پرانی شال، گھسے ہوئے جوتے۔ وہ علی کا باپ تھا۔",
   "full-body view of " + AB + ", worn old brown sandals, standing small and alone in a huge golden doorway, shy hopeful smile, " + W),
 s("علی کا رنگ اڑ گیا۔ وہ جلدی سے، انہیں ایک کونے میں لے گیا۔",
   "close-up of " + AL + ", a flower garland around his neck, shocked embarrassed face, wide eyes, glancing sideways, " + W),
 s("ابو! کتنی بار کہا ہے، میرے دوستوں کے سامنے، ایسے کپڑوں میں مت آیا کریں!",
   "close-up of " + AL + ", a flower garland around his neck, angry, eyebrows drawn down, mouth open scolding in a low voice, " + C),
 s("باپ نے نظریں جھکا لیں۔ پھر مسکرا کر بولا، بیٹا، بس تمہیں خوش دیکھنے آیا تھا۔",
   "tight close-up of the face of " + AB + ", a small brave loving smile while his eyes are wet, " + C),
 s("اچانک انہیں، زور کی کھانسی آئی۔ علی نے پوچھا، آپ دوائی نہیں لے رہے؟",
   AB + ", bent forward coughing hard into his closed hand, eyes squeezed shut, in pain, one hand on the wall, " + C),
 s("لے رہا ہوں بیٹا۔ میں بالکل ٹھیک ہوں۔",
   "close-up of " + AB + ", forcing a smile, pale tired face, one hand raised to say it is nothing, " + C),
 s("تو پھر واپس چلے جائیں۔ یہاں آپ کی ضرورت نہیں!",
   "two people: " + AL + ", a flower garland around his neck, cold angry face, turning his back with crossed arms; behind him " + AB + ", stunned, heartbroken, wet eyes, " + C),
 s("باپ نے جیب سے، ایک چھوٹا سا لفافہ نکالا، اور میز پر رکھ دیا۔ یہ تمہارے لیے ہے۔ لیکن اسے آج نہیں، کل کھولنا۔",
   "extreme close-up of an old man's wrinkled trembling hand with a rust-orange shawl sleeve placing a small cream envelope with blank front on a marble table, golden light",
   "{abu} looking up with pleading loving eyes, one hand resting on a small cream envelope with blank front on a marble table, " + C),
 s("علی نے لفافہ ایک کونے میں ڈالا، اور مہمانوں میں لوٹ گیا۔ باپ دروازے سے، اسے دیکھتا رہا۔",
   "split depth view: in the dark foreground the back of " + AB + ", seen from behind, standing in a dark doorway; in the bright wedding hall in front of him, facing the viewer, " + AL + ", a marigold garland around his neck, laughing with blurred guests, " + W),
 s("پھر وہ اکیلا، ٹھنڈی رات میں چل پڑا۔ آج باپ نے، بیٹے سے ایک جھوٹ بولا تھا۔",
   AB + ", walking alone with a bent back down a dark cold foggy street at night, holding his shawl tight, crying silently, the glowing hotel far behind him"),
 s("اور اس جھوٹ کا ثبوت، اسی لفافے میں بند تھا! کل، یہ لفافہ کھلے گا۔",
   N + "one small cream envelope with blank front lying forgotten on a marble table among fallen rose petals, one beam of light, deep shadows, mysterious", sfx=[("boom", .3, .3)]),
], voice="The son's lines are angry but not shouted, the father's lines are weak, warm and loving. Quiet suspense in the last two lines.")

w("jhoot2", "Baap ka aakhri jhoot (Qist 2)", [
 s("شادی کے اگلے دن، بیٹے نے باپ کا لفافہ کھولا۔ اور اندر سے، وہ سچ نکلا، جو بیس سال سے چھپا تھا!",
   "close-up of " + AL + ", shocked, wide eyes, mouth slightly open, holding an open small cream envelope, " + R,
   N + "a small open cream envelope with blank front on a white bed sheet, the plain white blank back of an old photograph sticking out of it, bright morning sunlight, no lamp, mysterious"),
 s("سب سے پہلے، ایک پرانی تصویر نکلی۔ ننھا علی، اسپتال کے بستر کے پاس کھڑا تھا۔ اور بستر پر، اس کا باپ لیٹا تھا۔",
   "an old faded photograph with white border: " + BA + ", standing sadly beside a hospital bed, holding the hand of " + YA + ", who lies in the bed under a white blanket, warm sepia light"),
 s("علی کو یاد آیا۔ تب ابو نے کہا تھا، معمولی بخار ہے بیٹا۔ میں بالکل ٹھیک ہوں۔",
   "a memory scene: close-up of " + YA + ", sick and pale in a white hospital bed, smiling gently to hide his pain, soft sepia light",
   "{ali} sitting on the edge of a bed, looking down at a small old photograph that he holds, only the plain white blank back of the photograph is visible to the viewer, thoughtful, worried, " + R),
 s("مگر ساتھ میں، اسپتال کی ایک رسید تھی۔ اس پر لکھا تھا، مریض نے علاج، ادھورا چھوڑ دیا۔",
   N + "an old yellowed folded paper slip with faint blurred unreadable lines lying alone on a white bed sheet, no photograph, bright morning sunlight, no lamp"),
 s("ادھورا؟ لیکن کیوں؟ اسی تاریخ کی، ایک دوسری رسید بھی تھی۔ علی کے اسکول کی فیس!",
   "extreme close-up of a young man's two hands in white shirt sleeves holding two old yellowed paper slips with faint blurred unreadable lines side by side, morning light",
   "tight close-up of the face of " + AL + ", sudden realisation, wide wet eyes, trembling lips, " + R),
 s("باپ نے اپنا علاج چھوڑ کر، بیٹے کی پڑھائی خریدی تھی۔",
   "a memory scene: " + YA + ", pale and weak, one hand on his aching chest, putting folded light-blue currency notes with blurred ornamental pattern on a school office counter, rainy window, sad warm light"),
 s("علی کی آنکھیں بھر آئیں۔ سب سے نیچے، ایک خط تھا۔",
   "close-up of " + AL + ", crying, tears on both cheeks, unfolding a cream paper letter, " + R),
 s("بیٹا، میں ہمیشہ تم سے کہتا تھا، کہ رات کو میں، کام کے لیے شہر سے باہر جاتا ہوں۔ لیکن سچ یہ ہے، کہ...",
   "a memory scene: {abu} writing a letter at a small wooden table by the light of one old lamp, tearful, in a poor small room at night",
   "a memory scene: " + YA + ", walking away alone into a dark foggy night, seen from behind, one street lamp"),
 s("بس! آگے کچھ نہیں تھا۔ خط کا اگلا صفحہ، غائب تھا۔",
   AL + ", desperately turning an empty cream envelope upside down, panicked face, wet eyes, papers on the bed, " + R),
 s("علی بھاگتا ہوا، باپ کے گھر پہنچا۔ دروازے پر، تالا لگا تھا۔",
   AL + ", running fast towards the viewer, desperate frightened face, out of breath, bright early morning daylight, pale blue sky, no lamps, " + K,
   N + "an old iron padlock hanging on a small worn green wooden door of a poor old brick house, morning light, lonely mood"),
 s("پڑوسی نے اسے دیکھا، اور نظریں جھکا لیں۔ تمہارے ابو تو، رات سے اسپتال میں ہیں۔ شادی سے لوٹتے ہوئے، راستے میں گر گئے تھے۔",
   "two people in front of a small worn green wooden door: " + PA + ", sad, eyes lowered, speaking; facing him " + AL + ", terrified, one hand on his head, " + K,
   "a memory scene at night: an old man's flat round white crocheted Muslim prayer cap (kufi, no brim, no pompom) and a rust-orange wool shawl lying on a wet empty street under one yellow street lamp, fog, no people"),
 s("اور بیٹا، ایک بات ہے، جو انہوں نے تم سے، ساری زندگی چھپائی!",
   "close-up of " + PA + ", serious sad eyes looking straight at the viewer, speaking quietly, " + K),
 s("وہ ہر رات، آخر کہاں جاتے تھے؟ اگلی قسط میں، باپ خود بتائے گا!",
   N + "an empty dark foggy street at night with one yellow street lamp and one empty wooden bench under it, mysterious", sfx=[("boom", .3, .3)]),
], voice="The letter is read tenderly in the father's weak voice, the neighbour's lines are low and sad. Keep a steady flowing pace, every pause shorter than half a second. Quiet suspense in the last two lines.")

w("jhoot3", "Baap ka aakhri jhoot (Qist 3)", [
 s("ایک باپ، ہر رات بیٹے سے جھوٹ بول کر جاتا تھا۔ وہ کہاں جاتا تھا؟ سچ سن کر، بیٹا ٹوٹ گیا!",
   YA + ", in full view from behind, walking away alone, beige shalwar kameez visible under the shawl, " + O,
   "tight close-up of the face of " + AL + ", sobbing, big tears on both cheeks, eyebrows raised in pain, " + H),
 s("علی بھاگتا ہوا، اسپتال پہنچا۔ باپ آکسیجن لگائے، خاموش لیٹا تھا۔",
   "close-up of " + AB + ", without shawl, a clear oxygen mask over his nose and mouth, eyes closed, " + BED + ", " + H),
 s("علی نے ان کا ہاتھ پکڑ لیا۔ وہ ہاتھ، برف کی طرح ٹھنڈا تھا۔ ابو! آپ نے مجھ سے کیا چھپایا؟",
   "extreme close-up of a young man's two hands in white shirt sleeves gently wrapped around the thin wrinkled hand of an old man whose sleeve is beige, on a white hospital blanket, three hands only, soft lamp light",
   "two people: " + AB + ", a clear oxygen mask on his face, eyes closed, " + BED + "; beside the bed " + AL + ", leaning over him, crying, mouth open, pleading, " + H),
 s("باپ نے مشکل سے، آنکھیں کھولیں۔ بیٹا، جب تمہاری ماں کا انتقال ہوا، تم بہت چھوٹے تھے۔",
   "tight close-up of the face of " + AB + ", without shawl, weak half-open wet eyes, a clear oxygen mask lowered to his chin, speaking softly, " + BED + ", " + H,
   "a memory scene: " + YA + ", sitting on the floor hugging " + BA + ", both crying, a poor small room with one lamp"),
 s("میں نے تمہیں، اچھے اسکول کے ہاسٹل میں بھیج دیا۔ تم روز پوچھتے تھے، ابو، رات کو آپ کہاں ہوتے ہیں؟",
   "a memory scene: " + BA + ", with a school bag, standing at the big gate of an old school hostel, looking back with sad wet eyes, evening light",
   "a memory scene: close-up of " + BA + ", holding an old telephone receiver to his ear, sad questioning face, a dim hostel corridor at night"),
 s("میں کہتا تھا، کام سے، شہر سے باہر۔ لیکن بیٹا، میں کہیں نہیں جاتا تھا۔",
   "a memory scene: " + YA + ", speaking into an old public telephone receiver, smiling with wet eyes, foggy night street, one yellow lamp"),
 s("میں ہر رات، تمہارے ہاسٹل کے باہر، بیٹھا رہتا تھا۔",
   "a memory scene: " + YA + ", sitting alone on a wooden bench, looking up with loving eyes at one lit window of an old school hostel, " + O),
 s("سردی ہو، یا بارش۔ جب تک تمہارے کمرے کی بتی، بجھ نہ جاتی، میں گھر نہیں جاتا تھا۔",
   "a memory scene: " + YA + ", soaked, sitting on a bench in heavy rain at night, shivering, shawl pulled tight, still looking up at a lit window, " + O,
   "a memory scene seen from outside at night: one warm lit hostel window with " + BA + ", sitting inside at a desk with books, dark wet brick wall around the window"),
 s("مجھے ڈر تھا، کہ تم ماں کے بغیر، خود کو اکیلا نہ سمجھو۔",
   "tight close-up of the face of " + AB + ", without shawl, a tear running down to his white beard, a loving weak smile, " + BED + ", " + H),
 s("یہی بات، خط کے دوسرے صفحے پر لکھی تھی۔ مگر اسے دینے کی، ہمت نہیں ہوئی۔",
   N + "one folded cream paper page with faint blurred unreadable lines lying alone on a white hospital blanket, nothing else, soft lamp light"),
 s("علی پھوٹ پھوٹ کر رو پڑا۔ ابو! میں تو سمجھتا رہا، آپ کو میری یاد ہی نہیں آتی!",
   AL + ", sobbing hard, forehead pressed on the edge of a white hospital bed, shoulders shaking, " + H),
 s("باپ نے، اس کے سر پر ہاتھ رکھا۔ بیٹا، ایک جھوٹ اور ہے۔ میرا، آخری جھوٹ۔",
   "close-up: " + AL + ", kneeling, his cheek resting on the edge of a white hospital bed, eyes closed, crying with tears on his cheek; one thin wrinkled old hand with a beige sleeve reaches in from the right side of the bed and rests lovingly on his curly black hair; only one face in the picture, the owner of the old hand is outside the frame, " + H),
 s("پھر کانپتے ہاتھ سے، تکیے کے نیچے سے، ایک کاغذ نکالا۔ اس پر کیا لکھا تھا؟ آخری قسط میں، سب سے بڑا سچ!",
   "extreme close-up of an old man's thin wrinkled hand pulling a folded yellowed official paper with blank back from under a white pillow, deep shadows, one beam of lamp light, mysterious", sfx=[("boom", .3, .3)]),
], voice="The father speaks weakly, slowly and with deep love, the son's lines break with tears. Every word is clear and complete. Keep a steady flowing pace, every pause shorter than half a second. Quiet suspense in the last two lines.")

w("jhoot4", "Baap ka aakhri jhoot (Aakhri Qist)", [
 s("باپ کا آخری جھوٹ، صرف تین لفظوں کا تھا۔ میں ٹھیک ہوں! اور اس جھوٹ کی قیمت، بہت بڑی تھی۔",
   "tight close-up of the face of " + AB + ", a gentle smile hiding pain, tears in his eyes, soft golden light, dark background",
   "tight close-up of the face of " + AL + ", shocked wet eyes, looking down at a yellowed paper in his hands, " + H),
 s("علی نے کاغذ کھولا۔ وہ ایک مکان کے کاغذات تھے۔ اور مالک کی جگہ، علی کا نام لکھا تھا!",
   "extreme close-up of a young man's two hands in white shirt sleeves holding open yellowed official house papers with faint blurred unreadable lines and a small brass key on top, no stamp, no seal, soft lamp light"),
 s("باپ نے کہا، بیٹا، یہ گھر میں نے، تمہارے لیے خریدا ہے۔ آخری قسط، تمہاری شادی والے دن ادا کی۔",
   "close-up of " + AB + ", without shawl, " + BED + ", weak but proud loving smile, speaking, " + H,
   "wide view of a beautiful modest two-storey Pakistani brick family house with a flat roof, a balcony, big windows and a green front door, a little garden with jasmine flowers, golden sunrise light, no people"),
 s("لیکن ابو، اتنے پیسے، کہاں سے آئے؟",
   "close-up of " + AL + ", confused and afraid of the answer, wet eyes, leaning forward, " + H),
 s("باپ چپ رہا۔ پھر بولا، ڈاکٹر نے جو دوائیاں لکھی تھیں۔ وہ میں نے، کبھی خریدی ہی نہیں۔",
   AB + ", without shawl, " + BED + ", looking away towards the window, one tear on his cheek, " + H,
   "a memory scene: " + AB + ", standing outside a brightly lit medicine shop at night, looking at a small paper slip, then turning away, sad, folded light-blue currency notes held tight in his other hand"),
 s("علی کو کل کی رات یاد آئی۔ اس نے پوچھا تھا، دوائی نہیں لے رہے؟ اور باپ نے کہا تھا، میں بالکل ٹھیک ہوں۔",
   "a memory scene: close-up of " + AB + ", in a golden hotel corridor, a small closed-mouth forced smile, sad tired eyes, in pain, one hand on his chest",
   "tight close-up of the face of " + AL + ", horrified realisation, one hand over his mouth, tears streaming, " + H),
 s("ابو! آپ نے میرے لیے، اتنا سب کچھ کیا۔ اور میں نے، آپ ہی کو، اپنی خوشی سے نکال دیا!",
   AL + ", sobbing with regret, holding an old man's hand to his own forehead, kneeling beside a white hospital bed, " + H),
 s("باپ مسکرایا۔ بیٹا، باپ ناراض ہو بھی جائے، تو اولاد کی خوشی سے، کبھی ناراض نہیں ہوتا۔",
   "tight close-up of the face of " + AB + ", without shawl, a warm forgiving smile with tears in his eyes, " + BED + ", " + H),
 s("بس ایک وعدہ کرو۔ اپنے بچوں سے، اپنی محبت کھل کر کہنا۔ انہیں کبھی، میری طرح، کوئی لفافہ نہ چھوڑنا۔",
   "two people: " + AB + ", without shawl, " + BED + ", speaking softly and holding hands with " + AL + ", who sits beside the bed crying and nodding, " + H,
   N + "a small open cream envelope with blank front, and a flat round white crocheted Muslim prayer cap (kufi, no brim, no pompom) on a hospital bedside table, no photograph, soft lamp light"),
 s("علی نے باپ کے ہاتھ چومے، اور انہیں سینے سے لگا لیا۔ باپ نے، آخری بار، اس کے سر پر ہاتھ رکھا۔",
   "close-up of a tearful hug between father and son, both with closed eyes and tears on their cheeks: " + AL + ", and " + AB + ", without shawl, his thin hand on his son's curly hair, " + H),
 s("آج علی، اسی گھر میں رہتا ہے۔ اور ہر رات، اپنے بیٹے کو گلے لگا کر کہتا ہے، مجھے تم سے بہت محبت ہے۔",
   "a warm scene at night: " + AL + ", sitting on a child's bed and hugging his laughing little 4-year-old son with curly black hair and yellow pyjamas, a cosy room with one golden lamp, an old rust-orange wool shawl hanging on the wall behind them"),
 s("کچھ رشتوں کی قدر، ہمیں تب آتی ہے، جب وقت، ہاتھ سے نکل چکا ہوتا ہے۔",
   N + "an empty wooden chair on the veranda of a small brick house with an old faded rust-orange wool shawl and a flat round white crocheted Muslim prayer cap (kufi, no brim, no pompom) resting on it, golden sunset, peaceful and sad"),
 s("اپنے والدین کی قدر، ان کی زندگی میں کریں۔ ابھی، انہیں ایک کال کریں۔ اور بتائیں، آپ کو اپنے ابو کی، کون سی بات سب سے پیاری لگتی ہے؟",
   "seen completely from behind, no faces visible: an old father with a small white knitted cap and a rust-orange shawl and his little son in a navy blue school sweater walking hand in hand on a path towards a big golden sunset"),
], voice="The father speaks weakly, slowly and with deep love, the son's lines break with tears, the ending is warm and reflective.", limit=105)
