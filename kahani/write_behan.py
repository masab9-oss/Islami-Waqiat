"""Woh behan jo ghar chhor gayi (Masab's own script, 1 Jan 2027). Writes behan0.json (portraits) and behan1-5.json."""
import json
look = ("modern hand-drawn anime film still, clean dark ink outlines, cel shading, detailed painterly background, warm golden lamplight, strong rim light, "
        "soft shadows, rich colours, expressive faces, vertical composition, no text, no letters, no watermark")
cast = {
 "ayesha": "a 24-year-old Pakistani woman with a gentle oval face, large brown eyes, a mustard yellow dupatta covering her hair and a plain modest long-sleeved dark teal shalwar kameez",
 "ahmad": "a 32-year-old Pakistani man with short wavy black hair, a short trimmed black beard, thick eyebrows and a plain long deep red maroon kurta (not purple) with a small band collar",
 "hassan": "a 11-year-old Pakistani boy with straight black hair falling on his forehead, a round face and a plain green sweater over a white collared shirt",
 "ammi": "a 56-year-old Pakistani mother with a soft lined face, a white dupatta covering her grey hair and a plain modest long-sleeved light purple shalwar kameez",
 "abbu": "a 62-year-old Pakistani father with thin grey hair, a short grey beard, a tired kind face and a plain light grey shalwar kameez",
 "hina": "a 28-year-old Pakistani woman with a slim face, a pink dupatta covering her hair and a plain modest long-sleeved cream shalwar kameez"}
D = "; the expression, pose and background must be completely different from the reference image"
V0 = "Read this Urdu family story like a gifted Pakistani drama narrator: intimate, slow, soft and emotional, natural pace, never theatrical, the same voice and pace from start to end. "
NEXT = "کہانی ابھی ختم نہیں ہوئی۔ اگلی قسط میں، ایک نیا راز کھلے گا!"
N = "still life, no people: "
R = "in a small simple bedroom at night, one warm table lamp, blue painted wall, wooden bed, lattice window with moonlight"
L = "in the courtyard-side living room of a modest old Pakistani home at night, blue painted wall, wooden sofa, hanging brass lamp"
G = "at the open wooden front door of an old brick house at night, a lantern on the wall, dark street outside"
S = "on an old brick railway station platform at night, hanging yellow lamps, light mist, a train in the background"
H = "in a quiet clean hospital room, pale green wall, white bed, a drip stand, soft lamp light"
T = "around a low dining cloth full of food in a warm home, blue painted wall, hanging brass lamp"
AH = "a 32-year-old Pakistani man with short wavy black hair, a short trimmed black beard, thick eyebrows and a plain long deep red maroon kurta (not purple) with a small band collar"
AY = "a 24-year-old Pakistani woman with a gentle oval face, large brown eyes, a mustard yellow dupatta covering her hair and a plain modest long-sleeved dark teal shalwar kameez"
HA = "a 11-year-old Pakistani boy with straight black hair falling on his forehead, a round face and a plain green sweater over a white collared shirt"
AM = "a 56-year-old Pakistani mother with a soft lined face, a white dupatta covering her grey hair and a plain modest long-sleeved light purple shalwar kameez"
def s(t, *p, sfx=(), f=()):
    p = [x + D if "{" in x else x for x in p]
    d = {"text": t, "sfx": [list(x) for x in sfx]}
    if f: d["f_words"] = list(f)
    d.update({"prompts": p} if len(p) > 1 else {"prompt": p[0]})
    return d
def w(n, title, shots, refs=True, voice="", limit=92):
    o = {"title": title, "voice_style": V0 + voice + " Short natural pauses.", "look": look, "max_seconds": limit, "quiet": True, "cast": cast, "ambient": [], "shots": shots}
    if refs: o["refs"] = {k: f"behan0/p{i:02d}" for i, k in enumerate(cast)}
    json.dump(o, open(f"kahani/{n}.json", "w"), ensure_ascii=False, indent=1)
    print(n, sum(len(x["text"]) for x in shots), len(shots), sum(len(x.get("prompts", [1])) for x in shots))
w("behan0", "cards", [{"text": "-", "sfx": [], "prompt": "character portrait, waist up, neutral calm face, closed mouth, looking at the viewer, plain light beige empty background, soft even light: {%s}, only one person" % k} for k in cast], False)

w("behan1", "Woh behan jo ghar chhor gayi (Qist 1)", [
 s("وہ لڑکی گھر سے، ایک بیگ لے کر نکلی تھی۔ لیکن جاتے جاتے، پورے خاندان کی خوشیاں ساتھ لے گئی!",
   AY + ", crying, big tears running down both cheeks, eyebrows raised in pain, walking towards the viewer down a dark empty old street at night with one small brown travel bag in her hand, waist-up view, a lit doorway far behind her",
   N + "an open wooden front door of an old brick house at night, warm light falling out onto an empty dark street, lonely mood", sfx=[("boom", .3, .2)]),
 s("رات کے بارہ بج رہے تھے۔ عائشہ خاموشی سے، اپنا سامان باندھ رہی تھی۔ آنکھوں میں آنسو تھے۔",
   "{ayesha} sitting on a bed folding clothes into a small brown travel bag, head bent, tears in her eyes, " + R),
 s("ماں کمرے میں آئی۔ عائشہ! بیٹا، اتنی رات کو کہاں جا رہی ہو؟",
   AM + ", standing in a bedroom doorway, shocked wide worried eyes, mouth open asking a question, one hand on the door frame, the other on her heart, " + R),
 s("امی، اب اس گھر میں، میرے لیے کوئی جگہ نہیں رہی۔",
   "tight close-up of the face of " + AY + ", crying silently, looking aside with red wet eyes, " + R),
 s("اتنے میں بڑا بھائی احمد آ گیا۔ جانا ہے تو چلی جاؤ! لیکن دوبارہ، اس گھر میں قدم مت رکھنا!",
   "close-up of " + AH + ", furious, eyebrows drawn down, mouth open shouting, one arm pointing to the side towards the door, " + L,
   "two people: on the left " + AH + ", arms crossed, furious glare; on the right " + AY + ", head lowered, eyes looking down, crying silently, holding a small brown travel bag, " + L, f=[]),
 s("عائشہ کچھ نہ بولی۔ بس چپ چاپ، دروازے تک پہنچ گئی۔",
   "{ayesha} seen from behind walking slowly towards an open front door with a small brown travel bag in her hand, " + L),
 s("چھوٹا بھائی حسان بھاگتا ہوا آیا، اور اس کا ہاتھ پکڑ لیا۔ آپی! مجھے چھوڑ کر مت جائیں!",
   "{hassan} crying and holding the hand of {ayesha} with both of his hands, looking up at her, pleading, " + G,
   "close-up of a sister and her little brother hugging tightly, both crying with closed eyes and tears on their cheeks: " + AY + ", kneeling, and " + HA + ", " + G),
 s("پھر وہ دروازے سے نکل گئی۔ ماں وہیں زمین پر بیٹھ کر، رونے لگی۔",
   "{ammi} sitting on the floor beside an open front door, crying into the edge of her white dupatta, " + G),
 s("احمد بولا، اس نے اپنی مرضی سے گھر چھوڑا ہے۔",
   "{ahmad} standing with his back half turned, arms crossed, cold stern face looking away, " + L),
 s("تبھی حسان ایک خط لے کر آیا۔ بھائی! آپی نے کہا تھا، یہ آپ کو تب دوں، جب وہ چلی جائیں۔",
   HA + ", crying, red wet eyes, tears on his cheeks, trembling lips, holding out a folded cream paper letter towards the viewer, " + L),
 s("احمد نے خط کھولا۔ پہلی سطر پڑھتے ہی، اس کے ہاتھ کانپنے لگے۔",
   "extreme close-up of a young man's two hands in maroon sleeves holding an open cream letter with faint blurred unreadable lines, warm lamp light, tense mood",
   "{ahmad} looking down at an open cream letter in his hands, shocked wide eyes, " + L),
 s("لکھا تھا۔ بھائی، آپ کو لگتا ہے، میں نے آپ کا گھر توڑا ہے۔ لیکن سچ یہ ہے، کہ میں آپ کا گھر بچانے کے لیے، آپ سے دور جا رہی ہوں!",
   "close-up of {ayesha} looking back over her shoulder on a dark street at night, tears in her eyes, a faint brave sad smile, moonlight",
   N + "one open cream paper letter with faint blurred unreadable lines lying on a wooden floor in a beam of warm lamp light, one tear drop on the paper, deep shadows"),
 s(NEXT, N + "an empty wooden chair beside a window at night with a mustard yellow dupatta left hanging on its back, cool blue moonlight, deep shadows, mysterious", sfx=[("boom", .3, .3)]),
], voice="The mother's line is worried, the elder brother's line is angry but not shouted, the little brother's line is a tearful plea, the letter is read tenderly. Quiet suspense in the last two lines.")

w("behan2", "Woh behan jo ghar chhor gayi (Qist 2)", [
 s("احمد اپنی بہن کو، گھر کا دشمن سمجھتا تھا۔ لیکن اس خط نے بتایا، کہ غلطی اصل میں کس کی تھی!",
   "close-up of " + AH + ", eyes full of tears, stunned, lit by one lamp from the side, an open cream letter in front of him, " + L,
   N + "an open cream paper letter with faint blurred unreadable lines on a wooden table beside a small brass lamp, dark room, mysterious"),
 s("خط میں لکھا تھا۔ بھائی، جب ابو بیمار تھے، تو میں نے آپ سے، ایک بات چھپائی تھی۔",
   "{ahmad} sitting on a wooden sofa reading an open cream letter, frowning, confused, {hassan} standing beside him, " + L),
 s("اس دن عائشہ، اسپتال میں ابو کے پاس بیٹھی تھی۔",
   "a memory scene: {ayesha} sitting on a chair beside a hospital bed, holding the hand of {abbu} who lies under a white blanket, " + H),
 s("ابو بولے، بیٹا، احمد کو میری بیماری کا مت بتانا۔ اس کے سر پر، پہلے ہی بہت قرض ہے۔",
   "close-up of {abbu} lying on a white pillow in a hospital bed, weak gentle face, speaking softly, " + H,
   "tight close-up of the face of " + AY + ", listening with trembling lips and eyes full of tears, " + H),
 s("عائشہ نے اپنی پڑھائی چھوڑ دی، اور کام شروع کر دیا۔",
   N + "a closed stack of thick books tied with a string on a shelf, a student bag hanging unused beside it, dusty warm light",
   "{ayesha} sitting at a sewing machine in a small workshop late at night, tired but determined face, pieces of cloth around her, one bright lamp"),
 s("اپنی ہر تنخواہ سے، وہ چپ چاپ گھر کا خرچہ چلاتی رہی۔",
   "{ayesha} quietly putting a few folded light-blue currency notes with blurred ornamental pattern into an old metal kitchen tin, soft smile, a simple kitchen at night"),
 s("مگر احمد نے، ایک دن اس کے پاس پیسے دیکھ لیے۔ اسے لگا، عائشہ گھر سے پیسے چھپا رہی ہے۔",
   "two people in a simple kitchen at night: in the foreground " + AY + ", startled, wide frightened eyes, turning around and holding an old metal tin with folded light-blue currency notes in it; behind her in the doorway stands " + AH + ", glaring at her with angry drawn-down eyebrows, arms crossed",
   "close-up of " + AH + ", suspicious narrowed eyes, clenched jaw, half of his face in shadow, a simple kitchen at night"),
 s("اس نے کچھ پوچھا ہی نہیں۔ بس الزام لگا دیا۔ اور عائشہ، چپ رہی۔",
   "tight close-up of the face of " + AY + ", looking down in silence, hurt, one tear running down her cheek, a simple kitchen at night"),
 s("احمد کی آنکھوں سے آنسو بہنے لگے۔ آخر میں لکھا تھا، بھائی، میں نے اپنی پڑھائی چھوڑ دی، تاکہ آپ کا خواب نہ ٹوٹے۔",
   "tight close-up of the face of " + AH + ", crying with regret, big tears on both cheeks, eyebrows raised in pain, " + L,
   "a warm memory scene: {ayesha} standing in front of an old wooden shelf, gently closing a thick book and smiling sadly, soft golden light"),
 s("اس نے عائشہ کو کال ملائی۔ نمبر بند تھا!",
   "close-up of " + AH + ", holding a mobile phone to his ear, panicked wide wet eyes, mouth open, eyebrows raised in fear, " + L),
 s("اچانک حسان بولا، بھائی! آپی کی ٹرین، بس نکلنے ہی والی ہے!",
   "tight close-up of the face of " + HA + ", panicked wide wet eyes, mouth open calling out, " + L),
 s(NEXT, N + "an old station clock hanging above an empty railway platform at night, its face blank and softly blurred, light mist, yellow lamps, a red tail light of a train far away, mysterious"),
], voice="The letter is read tenderly like the sister speaking, the sick father's line is weak and loving, the little brother's line is urgent. Quiet suspense in the last two lines.")

w("behan3", "Woh behan jo ghar chhor gayi (Qist 3)", [
 s("بھائی اپنی بہن کو روکنے اسٹیشن پہنچا۔ مگر وہاں اس نے جو سنا، اس کے قدموں تلے سے زمین نکل گئی!",
   AH + ", running fast towards the viewer through mist, desperate frightened face, mouth open, out of breath, arms swinging, motion, " + S,
   "close-up of " + AH + ", stunned wide eyes, mouth slightly open, a blurred train moving behind him, " + S),
 s("احمد اور حسان، بھاگتے ہوئے اسٹیشن پہنچے۔ احمد ہر طرف، عائشہ کو ڈھونڈ رہا تھا۔",
   "full-body view of two people running side by side, both with desperate worried faces and open mouths: " + AH + ", and " + HA + ", " + S,
   "side view of " + AH + ", searching in a crowd of blurred different travellers, head turned to the side, worried wide eyes, one hand raised to his forehead, calling out, " + S),
 s("پھر ایک بینچ پر، وہ اکیلی بیٹھی نظر آئی۔ عائشہ!",
   "wide shot from far away: " + AY + ", sitting all alone on a long wooden bench, head lowered, eyes looking down, sad, a small brown travel bag beside her, nobody else on the platform, " + S),
 s("عائشہ نے مڑ کر دیکھا۔",
   "close-up of {ayesha} turning her head and looking back, surprised wet eyes, " + S),
 s("احمد رو رہا تھا۔ مجھے معاف کر دو بہن! میں تمہیں سمجھ نہیں سکا۔",
   "tight close-up of the face of " + AH + ", sobbing with regret, tears on both cheeks, " + S, f=["معاف"]),
 s("عائشہ بولی، بھائی، کچھ رشتوں میں، معافی سے زیادہ، وقت پر یقین کرنا ضروری ہوتا ہے۔",
   "tight close-up of the face of " + AY + ", calm sad dignified look, tears in her eyes, speaking softly, " + S, f=["معافی"]),
 s("احمد نے ہاتھ جوڑ دیے۔ گھر واپس چلو۔ امی تمہارے بغیر، بالکل خاموش ہو گئی ہیں۔",
   "side view of a brother and sister facing each other: " + AH + ", crying, both palms pressed together, pleading, head bowed; in front of him " + AY + ", crying, looking at him, holding a small brown travel bag, " + S,
   "side view of " + AM + ", sitting alone beside a window at night, staring out at the empty street with red wet eyes, heartbroken, one tear on her cheek, a cup of tea untouched beside her, " + L),
 s("حسان نے بھی، اس کا بیگ پکڑ لیا۔ آپی! پلیز، گھر چلیں نا۔",
   "close-up of " + HA + ", hugging a small brown travel bag to his chest with both arms, crying and pleading, big tears on his cheeks, eyebrows raised, mouth open, " + S),
 s("عائشہ رونے لگی۔ پھر آہستہ سے بولی، بھائی، میں واپس نہیں جا سکتی۔",
   "tight close-up of the face of " + AY + ", crying, one hand over her mouth, eyes closed, " + S),
 s("میں نے امی سے، ایک وعدہ کیا ہے۔ اور وہ وعدہ، آپ کی زندگی بدل دے گا!",
   "{ayesha} taking an old yellowed envelope with blank front out of a small brown travel bag, serious face, " + S,
   "close-up of " + AH + ", confused and frightened, staring, train light sweeping across his face, " + S),
 s(NEXT, N + "one old yellowed envelope with blank front lying on a wooden bench on an empty railway platform at night, yellow lamp light, mist, deep shadows, mysterious"),
], voice="The elder brother's apology breaks with tears, the sister is calm, hurt and dignified, the little brother pleads. Quiet suspense in the last two lines.")

w("behan4", "Woh behan jo ghar chhor gayi (Qist 4)", [
 s("ماں نے بیٹی سے، ایک وعدہ لیا تھا۔ جس کی حقیقت جان کر، بیٹا ٹوٹ گیا!",
   "{ammi} holding both hands of {ayesha}, looking into her eyes, serious and tearful, " + R,
   AH + ", sitting on the ground, broken, crying hard with eyes squeezed shut, both hands gripping his hair, head bowed, " + S),
 s("عائشہ نے احمد کو، ایک پرانا خط دیا۔ اس پر، ماں کی لکھائی تھی۔",
   "{ayesha} handing an old yellowed envelope with blank front to {ahmad}, both with tearful serious faces, " + S),
 s("میرے بیٹے احمد! اگر کبھی تمہیں لگے، کہ تمہاری بہن، تم سے دور ہو رہی ہے۔ تو اسے روکنے سے پہلے، اس کی قربانی کو سمجھنا۔",
   "close-up of " + AH + ", eyes lowered reading an old yellowed letter that he holds with both hands, tears running down his cheeks, trembling lips, eyebrows raised in pain, " + S,
   "a memory scene: {ammi} writing a letter at a small table by lamp light, tears in her eyes, " + R),
 s("احمد کی آنکھوں سے، آنسو گرنے لگے۔ کون سی قربانی، عائشہ؟",
   "tight close-up of the face of " + AH + ", tears running down, looking up with a questioning desperate look, " + S),
 s("عائشہ بولی، امی چاہتی تھیں، کہ میں پڑھوں، اپنی زندگی بناؤں۔ لیکن میں نے آپ سب کے لیے، اپنے خواب چھوڑ دیے۔",
   "{ayesha} sitting on a wooden bench, speaking softly and looking into the distance, " + S,
   "a warm memory scene: {ayesha} walking happily with books in her arms in a sunny college garden, bright morning light"),
 s("لیکن تم نے پڑھائی چھوڑی کیوں؟ ابو کا علاج تو، کب کا ختم ہو چکا تھا!",
   "{ahmad} leaning forward and asking a question with a confused tearful face, {ayesha} looking down, " + S),
 s("عائشہ کچھ دیر چپ رہی۔ پھر بولی، آپ کی شادی کے لیے، جو قرض لیا گیا تھا۔ وہ میں نے ادا کیا ہے!",
   "tight close-up of the face of " + AY + ", looking straight at the viewer, one tear running down, quiet strength, " + S,
   "a memory scene of a simple wedding: a 32-year-old Pakistani groom with short wavy black hair, a short trimmed black beard, a cream sherwani and a cream turban smiling beside a shy bride with a red dupatta covering her hair and a modest long-sleeved red bridal dress, warm yellow lights and marigold garlands", sfx=[("boom", .3, .3)]),
 s("قرض والے، ہمارا گھر لینے آ رہے تھے۔ امی نے قسم دی تھی، کہ آپ کو کبھی پتہ نہ چلے۔",
   "a memory scene seen from behind two stern middle-aged men in grey waistcoats, one holding a paper file, who stand in front of a house door; facing them in the doorway is " + AM + ", frightened, pleading with both palms pressed together, tears in her eyes, old brick house, evening light",
   "a memory scene: {ammi} with a finger on her lips, tearful, asking someone to keep a secret, " + R),
 s("بس آخری قسط باقی تھی۔ اسی لیے میں، دوسرے شہر کام کرنے جا رہی تھی۔",
   N + "a small bundle of old payment slips with faint blurred unreadable lines tied with a red thread, beside one train ticket with blurred lines, on a wooden bench under a yellow lamp"),
 s("احمد کو وہ رات یاد آئی۔ جس بہن نے اس کا گھر بچایا، اسی کو اس نے، گھر سے نکال دیا تھا!",
   "{ahmad} kneeling on a railway platform with lowered head, one hand over his eyes, crying, " + S),
 s("کیا عائشہ گھر واپس آئے گی؟ آخری قسط میں، سب سے بڑا جواب ملے گا!",
   N + "a train standing at an old station platform at night with one open door glowing warmly, a small brown travel bag standing alone on the platform in front of it, mist, mysterious"),
], voice="The mother's letter is soft and loving, the sister's confession is quiet and strong, the brother's voice breaks. Quiet suspense in the last two lines.")

w("behan5", "Woh behan jo ghar chhor gayi (Aakhri Qist)", [
 s("جس بہن کو سب بوجھ سمجھتے تھے، وہی پورے گھر کی، سب سے بڑی طاقت نکلی!",
   "{ayesha} standing tall on a railway platform, wind moving her mustard yellow dupatta, calm strong face with wet eyes, golden light behind her, " + S),
 s("احمد نے کہا، تم نے اتنی بڑی قربانی دی، اور مجھے بتایا تک نہیں؟",
   "over-the-shoulder view: " + AH + ", crying, eyebrows raised, both open hands held out, asking a question to his sister whose mustard yellow dupatta is seen from behind in the foreground, " + S),
 s("عائشہ بولی، بھائی، گھر والوں کے لیے کچھ کرنا، قربانی نہیں ہوتا۔",
   "tight close-up of the face of " + AY + ", a soft loving smile with tears in her eyes, " + S),
 s("احمد نے اسے گلے لگا لیا۔ حسان بھی، دونوں سے لپٹ گیا۔",
   "close-up of a tearful family hug, all three crying with closed eyes and tears on their cheeks: " + AH + ", his arms protectively around his sister's shoulders; " + AY + ", her forehead resting on his shoulder; and " + HA + ", hugging both of them from the side, " + S),
 s("آخری قسط اب میں دوں گا۔ اور تم، اپنی پڑھائی پوری کرو گی۔",
   "two people walking side by side out of an old railway station at the first light of dawn, looking at each other and smiling warmly with wet eyes: " + AH + ", carrying a small brown travel bag, and " + AY,
   N + "a stack of thick books with the string untied, a pen and a fresh notebook beside them on a wooden desk, bright morning sunlight, hopeful"),
 s("صبح ہوتے ہی، تینوں گھر پہنچے۔ ماں دروازے پر کھڑی تھی۔",
   AM + ", standing at the open wooden front door of an old brick house at golden sunrise, crying with joy, mouth open in a surprised happy smile, tears on her cheeks, both hands on her heart",
   "three siblings walking home on an old street at golden sunrise, holding hands, all smiling happily with open smiles: in the middle " + HA + ", on his left " + AY + ", on his right " + AH),
 s("عائشہ ماں کو دیکھتے ہی رو پڑی۔ ماں نے گلے لگا کر کہا، بیٹی، گھر دیواروں سے نہیں، اپنوں سے بنتا ہے۔",
   "close-up of a mother and daughter hugging each other tightly, cheek to cheek, both crying with closed eyes and happy tears: " + AM + ", and " + AY + ", at the front door of an old brick house, golden sunrise light",
   "tight close-up of the face of " + AM + ", crying happily with a loving smile, golden sunrise light"),
 s("اس رات سب نے، ایک ساتھ کھانا کھایا۔ احمد نے، سب سے پہلے، عائشہ کی پلیٹ میں کھانا ڈالا۔",
   "two people sitting side by side: " + AH + ", smiling lovingly and putting rice with a big spoon onto a plate; next to him " + AY + ", smiling happily at him with shining eyes, " + T,
   "three people sitting side by side, all laughing out loud with open mouths and happy squeezed eyes: " + AM + "; " + HA + "; and " + cast["hina"] + ", plates of rice and roti in front of them, " + T),
 s("اب کہیں نہیں جاؤ گی نا؟ عائشہ مسکرائی۔ اب کہیں نہیں، بھائی۔",
   "tight close-up of the face of " + AY + ", a wide happy smile with shining eyes, " + T),
 s("کبھی کبھی ہم، اپنوں کو سمجھنے میں اتنی دیر کر دیتے ہیں، کہ وہ ہم سے دور جانے لگتے ہیں۔ بچپن کے یہ ساتھی، بار بار نہیں ملتے۔",
   "a warm memory scene: a 12-year-old Pakistani boy with short wavy black hair in a maroon kurta carrying his laughing little 4-year-old sister in a yellow frock on his back in a sunny old courtyard",
   N + "an old photograph with white border on a wooden shelf, in it a 12-year-old boy with short wavy black hair and his little 4-year-old sister with two short braids and a yellow frock laugh together, a small vase of jasmine beside it, golden light"),
 s("یہ ویڈیو ابھی، اپنے بھائی یا بہن کو بھیجیں۔ اور بتائیں، آپ اپنی بہن کے لیے، کیا کر سکتے ہیں؟",
   "seen completely from behind, no faces visible: a man with short wavy black hair in a deep red maroon kurta and his sister with a mustard yellow dupatta over her head and a dark teal dress sit side by side on a doorstep with tea glasses, looking at a big golden sunset over old rooftops, peaceful"),
], voice="The sister is soft and loving, the elder brother is tearful and then warm, the mother's line is full of love, the ending is warm and hopeful.", limit=100)
