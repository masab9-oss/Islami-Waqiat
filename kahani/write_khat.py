"""Abu ka aakhri khat (Masab's own script, 30 Dec 2026). Writes khat0.json (portraits) and khat1.json (episode 1)."""
import json
look = ("modern hand-drawn anime film still, clean dark ink outlines, cel shading, detailed painterly background, warm golden lamplight, strong rim light, "
        "soft shadows, rich colours, expressive faces, vertical composition, no text, no letters, no watermark")
cast = {
 "hamid": "a gentle 68-year-old Pakistani father with neat short white hair, a short white beard, thin round glasses, a cream shalwar kameez and a brown knitted sleeveless vest",
 "ali": "a 36-year-old Pakistani man with short neat black hair, a short trimmed black beard, a light blue office shirt with rolled-up sleeves and dark grey trousers",
 "sara": "a 32-year-old Pakistani woman with a kind oval face, a dusty rose dupatta covering her hair and a plain modest long-sleeved dusty rose shalwar kameez",
 "zain": "a 10-year-old Pakistani boy with messy short black hair, big brown eyes, a navy blue sweater over a white collared shirt and grey trousers",
 "maryam": "a 20-year-old Pakistani woman with a soft round face, a white dupatta covering her hair and a plain modest long-sleeved pale green shalwar kameez",
 "ammi": "a 45-year-old Pakistani mother with a warm motherly face, a maroon shawl covering her hair and a plain modest long-sleeved cream shalwar kameez"}
D = "; the expression, pose and background must be completely different from the reference image"
R = "in the dining room of a modest Pakistani family home, wooden dining table, turquoise wall, framed pattern tiles, hanging brass lamp"
B = "in his small old bedroom at night, one warm table lamp, dark wooden wardrobe, turquoise wall, moonlight through a lattice window"
V = ("Read this Urdu family story like a gifted Pakistani drama narrator: intimate, slow, soft and emotional, natural pace, never theatrical. "
     "The father's lines are gentle and tired, the son's line is quick and distracted. Hushed when the diary falls, quiet suspense in the last two lines. Short natural pauses.")
def s(t, *p, sfx=(), f=()):
    p = [x + D if "{" in x else x for x in p]
    d = {"text": t, "sfx": [list(x) for x in sfx]}
    if f: d["f_words"] = list(f)
    d.update({"prompts": p} if len(p) > 1 else {"prompt": p[0]})
    return d
def w(n, title, shots, refs, voice=None, limit=88):
    o = {"title": title, "voice_style": voice or V, "look": look, "max_seconds": limit, "quiet": True, "cast": cast, "ambient": [], "shots": shots}
    if refs: o["refs"] = {k: f"khat0/p{i:02d}" for i, k in enumerate(cast)}
    json.dump(o, open(f"kahani/{n}.json", "w"), ensure_ascii=False, indent=1)
    print(n, sum(len(x["text"]) for x in shots), len(shots))
w("khat0", "cards", [{"text": "-", "sfx": [], "prompt": "character portrait, waist up, neutral calm face, closed mouth, looking at the viewer, plain light beige empty background, soft even light: {%s}, only one person" % k} for k in cast], False)
w("khat1", "Abu ka aakhri khat (Qist 1)", [
 s("ایک باپ نے اپنے بیٹے سے، صرف دس منٹ مانگے تھے۔ مگر بیٹے کے پاس، وہ دس منٹ بھی نہیں تھے!",
   "wide shot: {hamid} sitting all alone at a dining table laid with food for two, looking sadly at the empty wooden chair opposite him, " + R + ", night",
   "close-up of {ali} walking away through a dark hallway, his face lit blue by the mobile phone in his hand, not looking up; far behind him through an open doorway {hamid} sits alone at a dining table under a warm hanging lamp", sfx=[("boom", .3, .2)], f=["صرف"]),
 s("حامد صاحب کھانے کی میز پر بیٹھے تھے۔ بولے، علی بیٹا، آج میرے ساتھ کھانا کھا لو۔ بہت دن ہو گئے، تمہارے ساتھ بیٹھے ہوئے۔",
   "{hamid} sitting at a dining table with plates of roti and curry, looking up with a hopeful warm smile, one hand inviting someone to the empty chair beside him, " + R,
   "close-up of {hamid} speaking softly with hopeful wet eyes, " + R),
 s("علی موبائل دیکھتے ہوئے بولا، ابو! پلیز، ابھی بہت کام ہے۔ کل بیٹھتے ہیں۔",
   "{ali} standing beside the dining table with a laptop bag on his shoulder, staring down at the mobile phone in one hand, impatient, other hand raised to say not now, " + R),
 s("حامد صاحب مسکرائے۔ کوئی بات نہیں بیٹا، کل سہی۔",
   "tight close-up of the face of {hamid}, seated at the dining table, a gentle forgiving smile with raised cheeks but wet sad eyes looking down, " + R,
   "still life, no people: one empty wooden chair at a dining table, an untouched plate of food and a full glass of water in front of it, warm hanging lamp above, dark room, turquoise wall, lonely mood"),
 s("رات کو انہوں نے اپنی پرانی الماری کھولی۔ وہاں ایک ڈائری تھی، کچھ تصویریں، اور ایک بند لفافہ۔",
   "seen from the side: {hamid} opening the doors of an old dark wooden wardrobe, " + B,
   "still life, no people: on a shelf inside an old wooden wardrobe lie a worn brown leather diary, a few old faded photographs face down and one sealed cream paper envelope with blank front, warm lamp light", f=["لفافہ"]),
 s("ایک تصویر میں، ننھا علی، ان کے کندھوں پر بیٹھا تھا۔",
   "close-up of an old man's wrinkled hands holding one old faded photograph with white border; in the photograph a young black-haired bearded Pakistani father laughs with his happy little 4-year-old son sitting on his shoulders, warm lamp light"),
 s("وہ آہستہ سے بولے، وقت بھی کتنا بدل جاتا ہے۔ کبھی یہ بچہ میرے بغیر نہیں سوتا تھا۔ اور آج میرے لیے، اس کے پاس وقت نہیں۔",
   "{hamid} sitting on the edge of his bed looking down at a small old photograph in his hands, tears in his eyes, " + B,
   "a warm memory scene: a young black-haired bearded Pakistani father in a cream shalwar kameez sitting on a bed, his little 4-year-old son in blue pyjamas sleeping peacefully against his arm, soft golden light, old bedroom"),
 s("پھر ڈائری کھول کر لکھا، آج سے میں اپنے بچوں کے لیے، کچھ چھوڑ کر جاؤں گا۔ مگر دولت نہیں۔",
   "{hamid} sitting at a small wooden desk writing with a fountain pen in an open brown leather diary, thoughtful determined face, the pages are blurred and unreadable, " + B),
 s("اچانک، ان کی طبیعت خراب ہوئی، اور ڈائری ہاتھ سے گر گئی۔",
   "{hamid} leaning on a small wooden desk with one hand pressed on his chest, eyes tightly closed in discomfort, dramatic side light, " + B,
   "still life, no people: an open brown leather diary falling onto a dark wooden floor beside a fountain pen, loose pages in the air, motion, one beam of lamp light, dramatic low angle", sfx=[("boom", .35, .6)]),
 s("آخری ورق پر لکھا تھا۔ جب میں نہیں رہوں گا، تب انہیں میری بات سمجھ آئے گی۔",
   "extreme close-up, no people: the last page of an open old diary lying on a dark wooden floor, faint soft blurred unreadable ink lines, round glasses lying beside it, one narrow beam of warm light, deep shadows"),
 s("لیکن حامد صاحب نے اپنی ڈائری میں، ایسا کیا لکھا تھا، جس نے پورے خاندان کی زندگی بدل دینی تھی؟",
   "seen from behind: {ali} standing in a dark hallway in front of a half-open wooden bedroom door, warm light coming out through the gap, he hesitates, suspense",
   "still life, no people: one sealed cream paper envelope with blank front standing on a wooden desk beside a closed brown leather diary, moonlight, deep shadows, mysterious"),
 s("کہانی ابھی ختم نہیں ہوئی۔ اگلی قسط میں، ایک نیا راز کھلے گا!",
   "still life, no people: one empty wooden chair at the end of a wooden dining table in a dark room, cool blue moonlight from a window falls on the chair, no lamp anywhere, turquoise wall, deep shadows, mysterious lonely mood", sfx=[("boom", .3, .3)]),
], True)

V0 = "Read this Urdu family story like a gifted Pakistani drama narrator: intimate, slow, soft and emotional, natural pace, never theatrical, the same voice and pace from start to end. "
NEXT = "کہانی ابھی ختم نہیں ہوئی۔ اگلی قسط میں، ایک نیا راز کھلے گا!"
H = "in a quiet clean hospital room, pale green wall, white bed, a drip stand, soft lamp light"
BD = "in a small old bedroom in soft morning light, dark wooden wardrobe, turquoise wall, lattice window"
L = "in the modest family living room, old brown sofa, turquoise wall, warm lamp light, evening"
O = "in the courtyard of an old brick orphanage building with arches and a big tree, late afternoon light"
N = "still life, no people: "
w("khat2", "Abu ka aakhri khat (Qist 2)", [
 s("حامد صاحب کے کمرے سے ایک ایسا خط ملا، جسے پڑھ کر ان کا بیٹا، پہلی بار بچوں کی طرح رو پڑا!",
   "tight close-up of the face of a 36-year-old Pakistani man with short neat black hair, a short trimmed black beard and a light blue office shirt, sobbing like a child, eyes squeezed shut, big tears streaming down both cheeks, pressing a crumpled letter to his chest, " + L,
   N + "a sealed cream paper envelope with blank front inside an old dark wooden wardrobe, one beam of warm light, mysterious"),
 s("صبح علی کام پر جانے کے لیے تیار ہو رہا تھا۔ زین نے پوچھا، ابو! دادا جان کہاں ہیں؟ علی بولا، بیٹا، شاید سو رہے ہیں۔",
   "{ali} hurriedly putting on his wristwatch in a bright morning hallway while {zain} stands beside him looking up and asking a question",
   "{zain} walking alone down a hallway towards a half-open wooden bedroom door, seen from behind, morning light"),
 s("زین کمرے میں گیا، اور گھبرا کر واپس آیا۔ ابو! دادا جان اٹھ نہیں رہے!",
   "{zain} standing in a bedroom doorway, frightened wide eyes, calling out for help, morning light"),
 s("حامد صاحب کو اسپتال لے جایا گیا۔ ڈاکٹر نے کہا، حالت نازک ہے۔",
   "{hamid} lying asleep with closed eyes in a hospital bed, covered by a white blanket, " + H,
   "a 60-year-old bald clean-shaven Pakistani doctor with grey eyebrows, square glasses, a white coat and a green tie speaking seriously to {ali} in a hospital corridor, worried faces, two clearly different men"),
 s("علی نے پہلی بار، اپنے والد کا ہاتھ مضبوطی سے پکڑا۔ ابو! آپ کو کچھ نہیں ہوگا۔ میں آپ کے ساتھ ہوں۔",
   "{ali} sitting beside a hospital bed holding the hand of {hamid} who lies asleep under a white blanket, " + H,
   "extreme close-up of exactly two hands on a white hospital blanket: the smooth strong hand of a young man in a light blue shirt sleeve clasping from above the thin wrinkled hand of an old man in a cream sleeve, warm light"),
 s("گھر آ کر سارہ کو الماری سے، ایک لفافہ ملا۔ لکھا تھا، میرے بچوں کے نام۔ میرے جانے کے بعد کھولنا۔",
   "{sara} standing at an open old wooden wardrobe, holding a sealed cream envelope with blank front, surprised, " + BD,
   "close-up of {sara} looking down at a cream envelope in her hands, tears in her eyes, " + BD, f=["لفافہ"]),
 s("سارہ نے کانپتے ہاتھوں سے خط کھولا۔ میرے بچو! میں نے پوری زندگی تمہیں خوش رکھنے میں گزار دی۔ مگر ایک بات، تمہیں کبھی نہیں بتائی۔",
   "{sara} sitting on a sofa reading an open letter aloud, {ali} standing behind her listening, " + L,
   "{hamid} writing a letter at a small wooden desk with a fountain pen, thoughtful, unreadable blurred page, " + B),
 s("تمہاری ماں کے انتقال کے بعد، میں نے ایک وعدہ نبھایا۔ اور اس کے لیے، اپنی آخری خوشی بھی قربان کر دی۔",
   "{hamid} sitting alone on the edge of his bed holding a small framed photograph of a woman in a maroon shawl, sad gentle face, " + B),
 s("علی نے حیران ہو کر پوچھا، کون سا وعدہ؟ سارہ نے ورق پلٹا۔ مگر خط کا اگلا ورق، غائب تھا!",
   "{ali} leaning forward, shocked, asking a question, " + L,
   "close-up of {sara} holding up an empty cream envelope and looking inside it, shocked wide eyes, " + L),
 s(NEXT, N + "an empty open cream envelope on a wooden table beside a closed brown leather diary, cool blue moonlight, deep shadows, mysterious"),
], True, V0 + "The boy's line is frightened, the doctor's line is serious, the letter is read tenderly like the old father speaking. Quiet suspense in the last two lines. Short natural pauses.")
w("khat3", "Abu ka aakhri khat (Qist 3)", [
 s("ماں کے مرنے کے بعد، باپ نے ایک وعدہ نبھایا۔ مگر اس وعدے کی قیمت، وہ اکیلے ادا کرتے رہے!",
   "{hamid} walking alone on an empty old street at dusk with a small cloth bag in his hand, seen from the front, tired gentle face, long shadows",
   "a small wooden photo frame standing on a wooden table beside an old brown leather diary, warm lamp light, dark room; the framed photograph shows {ammi} smiling; nobody else in the room"),
 s("علی اور سارہ پرانی تصویریں دیکھ رہے تھے۔ ایک تصویر میں، ان کی ماں کی گود میں، ایک ننھی سی بچی تھی۔",
   "{ali} and {sara} sitting on the floor beside an old open box, looking at old photographs together, " + L,
   "an old faded photograph with white border lying on a wooden table; in the photograph {ammi} smiles and holds a little toddler girl in a yellow frock in her arms"),
 s("سارہ بولی، علی بھائی، یہ بچی کون ہے؟ علی نے کہا، مجھے تو نہیں معلوم۔",
   "{sara} with a puzzled raised eyebrow turning to {ali}, who shrugs with both palms up and shakes his head, an open old box on the floor, nothing in their hands, " + L),
 s("پھر ڈائری میں لکھا ملا، تمہاری ماں چاہتی تھی، کہ ہماری بیٹی، کبھی خود کو اکیلا محسوس نہ کرے۔",
   "{ali} reading an open brown leather diary with blurred unreadable pages by lamp light, frowning with surprise, " + L, f=[]),
 s("سارہ حیران رہ گئی۔ لیکن ہم تو، دو ہی بہن بھائی ہیں!",
   "tight close-up of {sara}, shocked wide eyes, one hand near her mouth, " + L),
 s("پرانے کاغذوں میں، علی کو ایک نام ملا۔ مریم۔ اور پتہ تھا، ایک پرانے یتیم خانے کا۔",
   "{ali} searching through piles of old papers at a desk at night, holding up one old paper with blurred unreadable lines, lamp light", 
   "wide shot, no people: an old brick orphanage building with arches, an iron gate and a big tree, golden late afternoon light, no signboard"),
 s("علی اسی وقت وہاں پہنچا۔ ایک نوجوان لڑکی سامنے آئی۔ کیا تم مریم ہو؟ جی، لیکن آپ کون ہیں؟",
   "{ali} standing and talking to {maryam} at a respectful distance, " + O,
   "close-up of {maryam}, curious and a little shy, " + O),
 s("علی نے اپنی ماں کی تصویر دکھائی۔ مریم دیکھتے ہی رونے لگی۔ بولی، آپ کی والدہ، ہر سال مجھ سے ملنے آتی تھیں۔",
   "tight close-up of {maryam} crying, tears running down her cheeks, pressing a small card to her chest with both hands so that only its blank white back is visible, " + O,
   "a warm memory scene: {ammi} kneeling and giving a small wrapped gift to a happy 6-year-old girl in a yellow frock with two short braids, " + O),
 s("پھر آنسو پونچھ کر کہا۔ لیکن آپ کے والد نے، مجھے ایک بات بتائی تھی۔ جو شاید، آپ کو کبھی معلوم نہیں ہونی چاہیے تھی!",
   "{maryam} wiping her tears with the edge of her white dupatta, serious face, " + O,
   "extreme close-up of the face of a 36-year-old Pakistani man with short neat black hair, a short trimmed black beard and a light blue office shirt, stunned, wide eyes, mouth slightly open, raised eyebrows, orange evening light on one side of his face, " + O),
 s(NEXT, N + "one folded old cream paper letter lying on an old wooden bench under a big tree at dusk, cool blue light, one dry leaf beside it, deep shadows, mysterious"),
], True, V0 + "The sister is astonished, the young woman is shy and then tearful. Quiet suspense in the last two lines. Short natural pauses.")
w("khat4", "Abu ka aakhri khat (Qist 4)", [
 s("جس باپ کو بچے بوجھ سمجھ رہے تھے، اسی باپ نے ان کے لیے، اپنی سب سے بڑی خوشی چھوڑ دی تھی!",
   "{hamid} sitting alone on a wooden bench at dusk, gently smiling to himself with wet eyes, long shadows",
   N + "an old metal savings box, open and empty, on a wooden table beside a folded white cotton cloth, warm lamp light"),
 s("مریم نے بتایا، میں آپ کی ماں کی سگی بیٹی نہیں۔ لیکن انہوں نے مجھے، ہمیشہ اپنی بیٹی سمجھا۔",
   "{maryam} sitting on a sofa speaking softly, {sara} beside her listening closely, " + L),
 s("سارہ نے پوچھا، پھر ہمارے ابو نے تمہارا خیال کیوں رکھا؟ مریم بولی، آپ کی ماں نے آخری دنوں میں، ان سے وعدہ لیا تھا، کہ وہ مجھے کبھی تنہا نہیں چھوڑیں گے۔",
   "close-up of {sara} asking a question with confused wet eyes, " + L,
   "a memory scene: {ammi} resting against pillows in bed, weak gentle smile, talking to {hamid} who sits on a chair beside the bed, warm lamp light, old bedroom"),
 s("پھر اس نے، ماں کا ایک پرانا خط نکالا۔ حامد! میرے بعد بچوں کو یہ احساس مت ہونے دینا، کہ محبت صرف خون کے رشتوں میں ہوتی ہے۔",
   "close-up of {maryam} opening an old yellowed letter with blurred unreadable lines, " + L,
   "a memory scene: {ammi} writing a letter by lamp light at a small table, tender face, night", f=["صرف"]),
 s("اور اسی کے ساتھ تھا، ابو کے خط کا گمشدہ ورق۔ حج کے لیے جوڑے ہوئے سارے پیسے، میں نے مریم کی پڑھائی پر لگا دیے۔",
   "{ali} taking a folded cream paper from the hand of {maryam}, both serious, " + L,
   "{hamid} at a desk putting money from an old metal savings box into a blank envelope, soft smile, " + B),
 s("علی کو یاد آیا، اس نے کتنی بار، ابو کی کال نہیں اٹھائی۔",
   "a memory scene: {hamid} sitting alone in a dark room holding a simple old mobile phone to his ear, waiting hopefully, " + B),
 s("وہ روتے ہوئے بولا، ہم اپنے بچوں کے کل کے پیچھے بھاگتے رہے۔ اور اپنے باپ کا حال پوچھنا، بھول گئے۔",
   "tight close-up of {ali} crying, head lowered, one hand covering his eyes, " + L),
 s("سب اسپتال پہنچے۔ ابو! ہم سب آپ کے پاس ہیں۔ آپ اکیلے نہیں ہیں۔",
   "wide shot with three adults in a hospital room: on the left {ali} kneeling beside the bed and holding the hand of {hamid}, who lies asleep under a white blanket; behind the bed stands {sara} with tearful eyes, " + H),
 s("حامد صاحب نے، دھیرے سے آنکھیں کھولیں۔ مجھے خوشی ہے، کہ تم سب مل گئے۔ مگر ایک بات، ابھی باقی ہے۔",
   "close-up of {hamid} lying in a hospital bed under a white blanket, eyes just opened, weak loving smile, " + H),
 s("انہوں نے زین کو دیکھا۔ بیٹا، میرے کمرے میں، تمہارے لیے ایک تحفہ رکھا ہے۔",
   "{zain} leaning close to the hospital bed of {hamid}, who speaks softly to him and touches his cheek, " + H, f=["تحفہ"]),
 s(NEXT, N + "a small closed carved wooden box on an old wooden desk in a dark room, cool blue moonlight, a thin warm glow around the edges of its lid, mysterious"),
], True, V0 + "The young woman's lines are tender, the mother's letter is soft, the son's line breaks with regret, the father's lines are weak and loving. Quiet suspense in the last two lines. Short natural pauses.")
w("khat5", "Abu ka aakhri khat (Aakhri Qist)", [
 s("دادا نے پوتے کے لیے جو تحفہ چھوڑا تھا، اس کی قیمت کروڑوں میں نہیں، زندگی بھر کی خوشیوں میں تھی!",
   "{zain} opening a small carved wooden box on an old desk, warm golden glow on his amazed face, " + B, f=["تحفہ"]),
 s("لکڑی کے ڈبے میں پانچ لفافے تھے۔ علی، سارہ، مریم، زین، اور حامد۔",
   N + "a small open carved wooden box holding five cream paper envelopes with blank fronts, seen from above, warm lamp light", f=["لفافے"]),
 s("زین کے خط میں لکھا تھا۔ والدین کو اس وقت ہی وقت مت دینا، جب انہیں تمہاری ضرورت ہو۔ اس وقت بھی دینا، جب انہیں بس تمہارا ساتھ چاہیے ہو۔",
   "{zain} sitting on the edge of a bed reading a letter with blurred unreadable lines, touched, wet eyes, " + B,
   "a happy memory scene: a gentle 68-year-old Pakistani father with neat short flat white hair, a short white beard, thin round glasses, a long cream kurta with a small band collar and buttons, and over it an open unbuttoned dark brown sleeveless waistcoat (not a pullover, no V-neck), flat cel-shaded 2D anime and a 10-year-old Pakistani boy with messy short black hair, big brown eyes and a navy blue sweater over a white collared shirt, both laughing out loud with open smiling mouths and eyes closed from laughter, sitting together on a garden bench, golden sunset light"),
 s("مگر حامد والا، خالی تھا۔ زین نے کچھ لکھا، اور اس میں رکھ دیا۔",
   "{zain} sitting at a small wooden desk writing on a small piece of paper with a pencil, concentrated, a cream envelope beside him, " + B),
 s("علی نے ابو کا ہاتھ چوما۔ ابو! مجھے معاف کر دیں۔ میں کامیاب بیٹا تو بن گیا، مگر اچھا بیٹا بننا بھول گیا۔",
   "{ali} kissing the hand of {hamid}, who sits up in a hospital bed under a white blanket, " + H,
   "tight close-up of the face of a 36-year-old Pakistani man with short neat black hair, a short trimmed black beard and a light blue office shirt, crying with regret, wet red eyes, tears on both cheeks, eyebrows raised in pleading, lips trembling, " + H, f=["معاف"]),
 s("حامد صاحب مسکرائے۔ بیٹا، باپ کی خوشی اولاد کی کامیابی میں نہیں، اولاد کی محبت میں ہوتی ہے۔",
   "tight close-up of the face of a gentle 68-year-old Pakistani father with neat short flat white hair, a short white beard, thin round glasses, a long cream kurta with a small band collar and buttons, and over it an open unbuttoned dark brown sleeveless waistcoat (not a pullover, no V-neck), flat cel-shaded 2D anime, a wide loving smile with raised cheeks, shining wet eyes, a white pillow behind him, " + H),
 s("پھر زین نے وہ لفافہ دیا۔ لکھا تھا، دادا جان، روز کے دس منٹ، آپ کے!",
   "{zain} proudly handing a cream envelope with blank front to {hamid}, who sits up in a hospital bed, " + H,
   "close-up of {hamid} holding a small piece of paper to his chest, laughing and crying at the same time, " + H, f=["لفافہ"]),
 s("اور وہ خالی کرسی، اب خالی نہیں تھی۔ پورا گھر، ایک ساتھ کھانے کی میز پر تھا۔",
   "{hamid} sitting happily at the head of a dining table full of food, {ali} on one side and {zain} on the other, all laughing, " + R,
   "{sara} and {maryam} sitting side by side at a dining table, laughing warmly and passing a plate of roti, " + R),
 s("زین دادا کے گلے لگ گیا۔ دادا جان! اب ہم روز، آپ کے ساتھ کھانا کھائیں گے۔",
   "{zain} hugging {hamid} tightly, {hamid} with closed eyes and happy tears, " + R),
 s("زندگی میں سب کچھ دوبارہ مل سکتا ہے۔ مگر اپنوں کے ساتھ گزارا ہوا وقت، کبھی واپس نہیں آتا۔",
   N + "a warm dining table after a family dinner, several empty plates and tea cups, an old photograph and a brown leather diary, golden lamp light, peaceful"),
 s("والدین ساتھ ہیں، تو آج ہی ان کے پاس بیٹھیں۔ اور بتائیں، آپ کو اپنے والدین کی کون سی بات، سب سے زیادہ یاد آتی ہے؟",
   "{hamid} and {ali} sitting side by side on a doorstep at sunset drinking tea, seen from behind, peaceful golden light"),
], True, V0 + "The boy is bright and loving, the son's apology is broken and sincere, the father's answer is full of love, the ending is warm and hopeful. Short natural pauses.", 100)
