import json
look="cinematic hand-painted anime film style, dramatic lighting, rich warm colors, detailed background, expressive faces, vertical composition, no text, no letters, no watermark"
V="Read this Urdu story like a gifted Pakistani storyteller remembering the day that changed his family: intimate, natural pace, never theatrical. The narrator is a young man talking about his grandmother. "
cast={
"nani":"a 66-year-old Pakistani grandmother with a round wrinkled face, grey hair covered by a white cotton dupatta, a plain sea-green shalwar kameez",
"karim":"a thin 70-year-old Pakistani railway porter with a short white beard, a deeply lined sun-browned face, a plain old red cotton kurta, a small red turban and a worn brass armband on his left arm",
"ali":"a 22-year-old Pakistani young man with messy black hair, light stubble, a dark blue shalwar kameez",
"bare":"a tall serious 45-year-old Pakistani man with short greying hair, a thick black moustache, a light brown shalwar kameez and a black waistcoat",
"chote":"a chubby cheerful 38-year-old Pakistani man with curly black hair, clean shaven, a mustard yellow shalwar kameez",
"khala":"a 42-year-old Pakistani woman with a kind face, her hair covered by a purple dupatta, a modest loose purple shalwar kameez"}
D="; the expression and the background must be completely different from the reference image"
Y="in the sunny brick courtyard of a small old Pakistani house with potted plants and a wooden charpai"
N="in the brick courtyard of a small old Pakistani house, golden evening light"
G="at an old wooden double door of a small Pakistani brick house, golden evening light"
ST="an old Pakistani railway station platform in the 1960s, warm hazy light, a green and cream passenger train"
girl="a tiny 6-year-old Pakistani girl with two short black braids, a faded pink frock over white shalwar"
boy="a thin 10-year-old Pakistani boy with short black hair, a patched beige shalwar kameez"
CTA={"text":"کمنٹ ضرور کریں۔ اور ایسی کہانیوں کے لیے، ہمیں سبسکرائب اور فالو کریں۔","say":"کمنٹ ضرور کریں۔ اور ایسی کہانیوں کے لیے، ہمیں سبسکرائب اور follow کریں۔","f_words":["follow"],"sfx":[]}
def s(t,*p,sfx=()):
    d={"text":t,"sfx":[list(x) for x in sfx]}
    p=[x+D if "{" in x else x for x in p]
    d.update({"prompts":p} if len(p)>1 else {"prompt":p[0]}); return d
def w(n,title,vs,shots,refs=True):
    o={"title":title,"voice_style":V+vs+" Short natural pauses.","look":look,"max_seconds":84,"cast":cast}
    if refs:o["refs"]={k:f"nani0/p{i:02d}" for i,k in enumerate(cast)}
    o["ambient"]=[];o["shots"]=shots
    json.dump(o,open(f"kahani/{n}.json","w"),ensure_ascii=False,indent=1)
    print(n,sum(len(x["text"]) for x in shots),[x["text"] for x in shots if "ف" in x["text"]])
w("nani0","cards","",[{"text":"-","sfx":[],"prompt":"character portrait, waist up, neutral calm face, closed mouth, looking at the viewer, plain light beige empty background, soft even light: {%s}, only one person"%k} for k in cast],False)
w("nani1","Gumshuda Nani (Part 1)","Amused and light at the newspaper notice and the grandmother's sharp answers; a small warm pause when the family lowers their heads; hushed and slow when the old stranger speaks.",[
s("میری نانی نے، اخبار میں، اپنی ہی گمشدگی کا اشتہار دے دیا۔",
 "{nani} sitting cross-legged on a charpai, calmly holding a big open newspaper in both hands with a proud mischievous little smile, the newspaper page is blurred and unreadable, "+Y,
 "close-up of {ali} staring at a newspaper with wide shocked eyes and open mouth, morning light in a small student hostel room, newspaper blurred and unreadable",sfx=[("boom",.3,.2)]),
s("لکھا تھا، تلاش ہے ایک نانی کی۔ عمر چھیاسٹھ سال، زبان تیز، گھٹنے کمزور۔ نشانی یہ ہے، کہ جلیبی دیکھ کر رو پڑتی ہیں۔",
 "{nani} scolding someone with one raised finger and a sharp funny expression, one hand on her hip, "+Y,
 "{nani} looking down sadly at a plate of bright orange spiral jalebi sweets on a small table, eyes wet, closed mouth, dim room by a window"),
s("میں ننگے پاؤں ان کے گھر بھاگا۔ نانی صحن میں بیٹھی، آرام سے مالٹے کھا رہی تھیں۔",
 "a 22-year-old Pakistani young man with messy black hair and light stubble in a dark blue shalwar kameez sprinting barefoot at full speed towards the viewer through a narrow old Pakistani street, leaning forward, arms pumping, hair and clothes flying, panicked worried face, dust, morning light",
 "{nani} sitting relaxed on a charpai, peeling an orange, a small basket of oranges beside her, completely calm, "+Y,sfx=[("whoosh",.2,0)]),
s("میں نے کہا، نانی! آپ تو گھر پر ہیں! بولیں، مجھے تو پتا ہے بیٹا۔ تم لوگوں کو یاد نہیں تھا۔",
 "seen from the side: {ali} standing out of breath on the left with both arms spread in disbelief, {nani} sitting on a charpai on the right holding an orange, looking up at him with one raised eyebrow, "+Y),
s("ایک گھنٹے میں سب پہنچ گئے۔ بڑے ماموں، چھوٹے ماموں، خالہ۔ سب روتے ہوئے۔ چھوٹے ماموں تو پولیس بھی ساتھ لے آئے۔",
 "{bare} and {khala} rushing in together through an open courtyard door, crying with worry, "+Y,
 "a chubby 38-year-old Pakistani man with curly black hair, clean shaven, in a mustard yellow shalwar kameez, sobbing with big tears, mouth corners turned down, wiping his eyes with a handkerchief; behind him a thin tall confused Pakistani policeman with a big moustache in a plain olive-green uniform scratches his head, "+Y),
s("نانی نے سب کو گنا۔ بولیں، آٹھ مہینے بعد پورے ہوئے ہو۔ اشتہار کے پانچ سو روپے لگے ہیں، آپس میں بانٹ لو۔",
 "{nani} standing and pointing with one finger as if counting people, strict face, one hand on her hip, "+Y),
s("سب ہنس پڑے۔ مگر کسی نے، نانی سے آنکھ نہیں ملائی۔",
 "{bare}, {khala} and {chote} standing side by side with lowered heads and ashamed sad faces, looking at the ground, "+N),
s("تبھی دروازے پر دستک ہوئی۔ باہر ایک بوڑھا آدمی کھڑا تھا۔ ایک ہاتھ میں وہی اخبار، دوسرے میں گرم جلیبیاں۔",
 "{karim} standing alone outside, seen from inside through the open door, a folded newspaper in one hand and a small open brown paper bag with orange jalebi sweets in the other, nervous hopeful face, "+G,
 "close-up of an old man's trembling wrinkled hands holding an open brown paper bag full of steaming bright orange spiral jalebi sweets, red sleeves, golden evening light"),
s("اس نے نانی کو دیکھا، اور کانپتی آواز میں بولا۔ دیر ہو گئی۔ جلیبی والے کے پاس، رش بہت تھا۔",
 "extreme close-up portrait of a thin 70-year-old Pakistani man with a short white beard, deeply lined sun-browned face and a small red turban, plain red cotton kurta, tears running down his cheeks, lips pressed in a trembling hopeful smile, golden evening light",sfx=[("boom",.35,.5)]),
s("نانی کے ہاتھ سے پلیٹ گر گئی۔ یہ بات سننے میں، انہیں ساٹھ سال لگے تھے۔ پارٹ ٹو کے لیے، کمنٹ میں لکھیں، جلیبی۔",
 "still life, no people: a broken white plate in pieces and orange slices scattered on a red brick floor, golden evening light, dramatic low angle, long shadows",
 "close-up of the shocked face of {nani}, wide wet eyes, one hand over her mouth, "+N),
{**CTA,"prompt":"an open brown paper bag of bright orange jalebi sweets lying on a folded blurred newspaper on a wooden charpai, golden evening light, no people"}])
w("nani2","Gumshuda Nani (Part 2)","Surprised at the closed door; playful at the younger uncle's line; soft and childlike in the railway station memory; hurt and quiet when the grandmother speaks through the door; hushed at the end.",[
s("ایک اجنبی جلیبی لے کر آیا، اور میری نانی نے، اس کے منہ پر دروازہ بند کر دیا۔",
 "seen from the side: {nani} pushing an old wooden door shut with both hands, angry tearful face, inside the house, evening light",
 "seen from behind over his shoulder: a thin old man in a plain red cotton kurta and a small red turban standing alone facing a tightly closed old wooden double door of a brick house, head bowed, a brown paper bag hanging in his hand, golden evening light, long shadow",sfx=[("boom",.35,.6)]),
s("ہم سب حیران۔ چھوٹے ماموں بولے، اماں، جلیبی تو لے لیتیں!",
 "{chote} pointing at a closed old wooden door with a disappointed hungry funny face, other hand on his belly, "+N),
s("نانی کے ہاتھ کانپ رہے تھے۔ بولیں، یہ کریم ہے۔ میرا بڑا بھائی۔ ہم حیران رہ گئے۔ نانی کا تو، کوئی بھائی تھا ہی نہیں۔",
 "{nani} leaning with her back against a closed old wooden door, eyes closed, a tear on her cheek, evening light",
 "{bare}, {khala} and {ali} standing close together with very surprised faces, looking at the viewer, "+N),
s("ساٹھ سال پہلے، نانی چھ سال کی تھیں، اور کریم دس کا۔ دونوں ریل کے اسٹیشن پر تھے۔ نانی نے ضد کی، جلیبی کھانی ہے۔",
 girl+", wearing small bright red leather shoes, and "+boy+" walking hand in hand on "+ST+", seen from the front, wide view, she smiles happily",
 girl+" pulling the sleeve of "+boy+" and pointing excitedly at a sweet seller's stall with a big pan of orange jalebi, "+ST),
s("کریم نے انہیں بینچ پر بٹھایا۔ بولا، یہیں بیٹھنا۔ میں ایک منٹ میں آیا۔",
 boy+" bending down to "+girl+" who sits on a big wooden bench wearing small bright red sandals, he raises one finger with a kind smile, "+ST),
s("اتنے میں ریل آ گئی۔ بھیڑ کا ایک ریلا آیا، اور چھ سال کی بچی کو، ڈبے کے اندر لے گیا۔",
 "a huge crowd of travellers with bundles and trunks pushing into the doors of an old green and cream train, "+girl+" lost and scared in the middle of the crowd, dramatic light, 1960s Pakistan",
 "inside a crowded old train compartment: "+girl+" kneeling on a wooden seat, crying, both hands on the bars of the window, looking out at a station platform that is moving away, dusk light",sfx=[("whoosh",.3,.4)]),
s("ریل چل پڑی۔ سینکڑوں میل دور، ایک نیک عورت نے انہیں پال لیا۔ وہ روز پوچھتیں، بھائی آیا؟ پھر ایک دن، پوچھنا چھوڑ دیا۔",
 "a kind Pakistani village woman fully covered in a brown shawl kneeling and hugging "+girl+", the girl wears one red shoe and her other foot is bare, in front of a small mud house, soft evening light",
 girl+" sitting alone on the doorstep of a small mud house at sunset, looking at an empty road, seen from behind"),
s("نانی بند دروازے سے بولیں۔ تم جلیبی لینے نہیں گئے تھے، کریم۔ تم مجھے چھوڑ کر گئے تھے۔",
 "close-up of {nani} speaking to a closed old wooden door, her palm and forehead against the wood, tears on her cheeks, hurt face, evening light"),
s("باہر خاموشی رہی۔ پھر دروازے کے نیچے سے، ایک چیز اندر سرکی۔ ایک ننھی سی، لال چپل۔",
 "floor level view inside a dark room: a tightly closed old wooden door, a bright strip of golden light under it, only the fingertips of an old hand reach in through the narrow gap at the bottom and push one tiny worn red leather child's shoe with a strap onto the brick floor",
 "close-up of one single tiny worn red leather child's sandal on a brick floor in a beam of golden light, dark background",sfx=[("boom",.35,.75)]),
s("نانی نے وہ چپل دیکھی، اور دوڑ کر، اپنا پرانا صندوق کھول دیا۔ پارٹ تھری کے لیے، کمنٹ میں لکھیں، چپل۔",
 "{nani} kneeling in front of an old painted tin trunk, lifting its lid with both hands, tense tearful face, warm light coming from inside the trunk, dim room"),
{**CTA,"prompt":"an old painted tin trunk half open in a dim room, warm light, folded old clothes inside, no people"}])
w("nani3","Gumshuda Nani (Last Part)","Hushed and tender at the two sandals; simple and steady when the old brother speaks; the jalebi moment is tearful but smiling; playful and warm at the last newspaper notice; sincere at the closing question.",[
s("نانی کے صندوق میں، ساٹھ سال سے، ایک ننھی سی لال چپل رکھی تھی۔ آج دروازے کے نیچے سے، دوسری آ گئی۔",
 "close-up of one tiny worn red leather child's sandal lying on a folded white cloth inside an old tin trunk, soft warm light",
 "close-up of an old woman's two wrinkled open palms side by side, each palm holding one tiny worn red leather child's sandal, a matching pair, warm light",sfx=[("boom",.3,.6)]),
s("نانی نے دروازہ کھولا۔ پوچھا، یہ تمہیں کہاں ملی؟",
 "seen from the side: {nani} on the left standing in an open doorway holding a tiny red child's sandal, {karim} on the right standing outside, both looking at each other with wet eyes, "+G),
s("کریم بولے، میں جلیبی لے کر آیا، تو بینچ خالی تھا۔ یہ پٹری پر پڑی تھی۔ میں ریل کے پیچھے بھاگا، جب تک وہ نظر آتی رہی۔",
 "wide view from the side: "+boy+" stands frozen, staring at a long empty wooden bench, a paper bag slipping from his hand and orange jalebi falling to the ground, an old empty Pakistani railway station platform in the 1960s, no train, empty tracks, warm hazy light",
 boy+" running along the railway tracks after a distant train, seen from behind, one tiny red sandal in his hand, sunset, dust",sfx=[("whoosh",.25,.6)]),
s("پھر سوچا، بہن واپس آئی، اور میں نہ ملا، تو؟ اس لیے میں، وہیں رک گیا۔",
 boy+" sitting alone at night on a wooden bench of an empty old railway station, hugging his knees, one lamp shining above him"),
s("بڑے ماموں نے پوچھا، کتنے دن رکے؟ کریم نے اپنی لال قمیض پر ہاتھ رکھا۔ بولے، قلی بن گیا۔ ساٹھ سال، اسی بینچ کے سامنے۔",
 "{karim} standing with one hand on his chest over his red kurta, brass armband visible, gentle humble smile, wet eyes, "+G,
 "{karim} sitting alone on an old wooden bench on a railway platform, a train passing behind him, looking at the passengers, morning light"),
s("میں روز اخبار میں، گم ہونے والوں کے اشتہار پڑھتا تھا۔ آج لکھا تھا، جلیبی دیکھ کر رو پڑتی ہیں۔ میں سمجھ گیا، یہ میری بہن ہے۔",
 "close-up of {karim} reading a newspaper on a railway platform bench, one hand over his mouth, tears in his eyes, newspaper blurred and unreadable, morning light"),
s("نانی نے، ساٹھ سال بعد، جلیبی کا پہلا ٹکڑا کھایا۔ روتے ہوئے بولیں، ٹھنڈی ہو گئی ہے۔",
 "close-up of {nani} eating a small piece of an orange jalebi, tears running down her cheeks and a trembling smile, "+N),
s("کریم اٹھے۔ یہیں بیٹھنا، ایک منٹ میں گرم لاتا ہوں۔ نانی نے ان کا ہاتھ پکڑ لیا۔ خبردار، جو اب کہیں گئے!",
 "{karim} getting up from a charpai with one raised finger and a playful loving smile, a paper bag in his other hand, "+N,
 "{nani} sitting on a charpai and holding tightly with both hands the hand of {karim}, who stands beside her; she looks up at him, bossy and tearful at the same time, he laughs, "+N),
s("کچھ دن بعد، اخبار میں نیا اشتہار آیا۔ نانی مل گئی ہیں۔ ساتھ ایک بھائی بھی ملا ہے۔ بچے ہر اتوار آئیں، ورنہ اس بار، ہم دونوں گم ہو جائیں گے۔",
 "{nani} and {karim} sitting side by side on a charpai holding one open newspaper together, both with mischievous happy smiles, newspaper blurred and unreadable, "+Y,
 "a happy Pakistani family sitting together around a cloth on the floor for lunch, everybody laughing: in the middle a 66-year-old grandmother with a white dupatta over her grey hair and a sea-green shalwar kameez, beside her a thin 70-year-old man with a short white beard, a red kurta and a small red turban, around them a tall man with a black moustache and black waistcoat, a woman with a purple dupatta over her hair, a chubby man in yellow with curly black hair, and two small children, a big plate of orange jalebi in the middle, "+Y),
s("آپ اپنی نانی یا دادی سے، آخری بار کب ملے تھے؟ کمنٹ میں لکھیں، اور آج ہی ان سے مل لیں۔",
 "an elderly Pakistani grandmother with a white dupatta waiting alone at the open door of a small house, looking down an empty street with hope, seen from the side, golden evening light"),
{**CTA,"prompt":"a matching pair of tiny worn red leather child's sandals beside a plate of orange jalebi on a wooden charpai, golden light, no people"}])
