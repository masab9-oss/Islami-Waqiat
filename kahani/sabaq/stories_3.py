"""Short stories for 3 - 9 Jan 2027: 12 lines, 30-40 s, question first, answer at the end (Masab's Facebook rules, 29 Dec).
Sources read on sunnah.com 1 Jan 2027: billi Bukhari 3318; khajoor Muslim 2630; chor Bukhari 1421; oont Abu Dawud 2549 (sahih);
tehni Bukhari 652; chidiya Abu Dawud 2675 (sahih); gale Bukhari 5997.
The Prophet and his companions are never drawn: those lines show places, animals and things only. Voice = parts 00 and 10."""
from stories import OLD, write
B = "[ref=sona/p20_0] "
LARKA = "a clean-shaven 22-year-old Pakistani young man with short black hair, plain teal t-shirt and grey trousers"
NO = ", nobody around"
S = {}
def story(name, title, ref, refs, cast, L):
    S[name] = dict(title=title, ref=ref, refs=refs, fb="", cast={"larka": LARKA, **cast}, L=[(r, h, p if isinstance(p, list) else [p], []) for r, h, p in L])
CAT = "one thin small grey tabby cat"
story("billi", "Itni badi saza kyun?", "Sahih Bukhari 3318", [0, 1, 2, 6, 7, 8, 9, 10], {}, [
 ("Ek billi ki wajah se, ek aurat ko itni badi saza kyun mili?", "एक बिल्ली की वजह से, एक औरत को इतनी बड़ी सज़ा क्यों मिली?", f"{CAT} sitting alone on the floor of an old mud-brick room, looking straight at us with big sad eyes, one ray of light{NO}"),
 ("Yeh qissa Nabi ﷺ ne sunaya.", "ये क़िस्सा नबी सल्लल्लाहु अलैहि वसल्लम ने सुनाया.", f"a peaceful old desert town with date palms at sunrise, soft golden sky, wide view{NO}"),
 ("Us aurat ke paas ek billi thi.", "उस औरत के पास एक बिल्ली थी.", f"[ref=p00_0] the same grey tabby cat lying beside an old closed wooden door in a mud-brick house{NO}"),
 ("Ab zara apni gali dekho. Wahan bhi ek billi hai.", "अब ज़रा अपनी गली देखो. वहाँ भी एक बिल्ली है.", f"one thin orange cat sitting in a modern narrow Pakistani street with parked motorbikes at evening{NO}, no signs"),
 ("Raat ko bhooki aati hai.", "रात को भूखी आती है.", f"[ref=p03_0] the same thin orange cat looking up hungrily at the front door of a modern house at night, warm light under the door{NO}"),
 ("Aur tum darwaza band kar lete ho.", "और तुम दरवाज़ा बंद कर लेते हो.", B + "{larka} alone, closing the front door of his house at night, tired careless face, no other people, no animals"),
 ("Woh to phir bhi kahin aur chali jaati hai.", "वो तो फिर भी कहीं और चली जाती है.", f"[ref=p03_0] the same thin orange cat walking away along a quiet street at night under a street lamp, seen from behind{NO}"),
 ("Magar us aurat ki billi kahin ja nahin sakti thi. Use baandh diya gaya tha.", "मगर उस औरत की बिल्ली कहीं जा नहीं सकती थी. उसे बाँध दिया गया था.", f"[ref=p00_0] the same grey tabby cat tied by a loose thin rope to a wooden pole in a dim mud-brick room, looking sad{NO}"),
 ("Na use khana diya.", "ना उसे खाना दिया.", f"one empty clay bowl on the floor of a dim old mud-brick room, a thin ray of light{NO}, no animals"),
 ("Na chhoda, ke khud kuch dhoond le.", "ना छोड़ा, कि ख़ुद कुछ ढूँढ ले.", f"[ref=p00_0] the same grey tabby cat with a loose thin rope around it, looking towards a small bright window high on the wall of a dim room{NO}"),
 ("Bas isi par, woh aag mein gayi.", "बस इसी पर, वो आग में गई.", f"a loose thin rope lying on the dusty floor of an empty dark mud-brick room, a deep red glow through the small window{NO}, no animals"),
 ("Aaj ek pyaali paani bahar rakh do. Koi bezubaan intezaar mein hai.", "आज एक प्याली पानी बाहर रख दो. कोई बेज़ुबान इंतज़ार में है.", f"[ref=p03_0] the same orange cat happily drinking water from a clay bowl on a house doorstep in warm morning sun{NO}"),
])
DATE = "brown ripe dried date fruit"
MAA = "a poor woman seen only from behind, fully covered from head to feet in a long brown cloak"
story("khajoor", "Teesri khajoor kis ki?", "Sahih Muslim 2630", [0, 1, 2, 3, 4, 5, 8, 9, 10], {"maan": "a kind 50-year-old Pakistani mother, a loose plain green shalwar kameez, her hair fully covered by a large cream dupatta"}, [
 ("Teen khajoorein thin. Teesri kis ne khayi?", "तीन खजूरें थीं. तीसरी किस ने खाई?", f"exactly three {DATE}s in a small clay plate on an old wooden table, warm light{NO}"),
 ("Ek ghareeb maa, do betiyon ke saath, madad maangne aayi.", "एक ग़रीब माँ, दो बेटियों के साथ, मदद माँगने आई.", f"[ref=] {MAA}, walking through an old mud-brick lane between two little girls with long headscarves, all seen from behind, morning light"),
 ("Hazrat Aisha ne use teen khajoorein deen.", "हज़रत आइशा ने उसे तीन खजूरें दीं.", f"[ref=p00_0] the same small clay plate with exactly three {DATE}s, two in front and one behind, standing on a folded white cloth at the wooden doorstep of an old mud-brick house{NO}"),
 ("Us ne ek ek dono betiyon ko de di.", "उस ने एक एक दोनों बेटियों को दे दी.", f"close-up of two small child hands side by side, each open palm holding one {DATE}, warm light, only hands visible"),
 ("Teesri apne munh tak le gayi.", "तीसरी अपने मुँह तक ले गई.", f"close-up of one adult hand with a long brown sleeve holding up one single {DATE}, blurred old room behind, only the hand visible"),
 ("Magar betiyon ne, woh bhi maang li.", "मगर बेटियों ने, वो भी माँग ली.", f"[ref=p04_0] close-up of one adult hand with a long brown sleeve holding one single {DATE} between two fingers, and two small child hands reaching up to it from below, warm light, only hands visible"),
 ("Ab yeh suno. Tumhari maa ne bhi kaha tha na, mujhe bhook nahin?", "अब ये सुनो. तुम्हारी माँ ने भी कहा था ना, मुझे भूख नहीं?", "{maan} alone at a modern Pakistani dining table, pushing a plate of food away from herself towards us with a gentle smile"),
 ("Woh bhook nahin, apna pyaar chhupa rahi thi.", "वो भूख नहीं, अपना प्यार छुपा रही थी.", "{maan} alone in her kitchen in the evening, washing an empty pot, tired but smiling to herself"),
 ("Us maa ne bhi, khajoor ke do tukde kiye.", "उस माँ ने भी, खजूर के दो टुकड़े किए.", f"close-up of two adult hands with long brown sleeves splitting one {DATE} into two halves, warm light, only hands visible"),
 ("Aadhi ek ko, aadhi doosri ko.", "आधी एक को, आधी दूसरी को.", f"close-up of two small child hands side by side, each open palm holding one half of a {DATE}, golden light, only hands visible"),
 ("Nabi ﷺ ne farmaya, Allah ne isi par us ke liye jannat likh di.", "नबी सल्लल्लाहु अलैहि वसल्लम ने फ़रमाया, अल्लाह ने इसी पर उस के लिए जन्नत लिख दी.", f"a beautiful green garden with a clear river, flowers and tall date palms in soft golden light{NO}"),
 ("Aaj khane par, pehla niwala apni maa ko khilao.", "आज खाने पर, पहला निवाला अपनी माँ को खिलाओ.", "[ref=p06_0,sona/p20_0] {larka} sitting beside {maan} at a dining table and offering her a piece of bread with his hand, both smiling"),
])
story("chor", "Sadqa chor ko mil gaya", "Sahih Bukhari 1421", [0, 1, 2, 3, 4, 5, 7, 8, 9, 10], {
  "data": f"a 45-year-old man with a short black beard, {OLD}: dark blue robe, cream cloth turban",
  "ameer": f"a stout 55-year-old rich man with a grey beard, {OLD}: fine dark green robe, brown cloth turban",
  "faqeer": "a thin 60-year-old poor Pakistani man with a white beard, old grey shalwar kameez and a brown shawl"}, [
 ("Sadqa chor ko mil gaya. To kya zaya ho gaya?", "सदक़ा चोर को मिल गया. तो क्या ज़ाया हो गया?", f"a hand in a dark blue sleeve putting a small cloth coin pouch into another open hand in the dark, moonlight, only hands visible"),
 ("Ek aadmi ne raat ko, chupke se sadqa diya.", "एक आदमी ने रात को, चुपके से सदक़ा दिया.", "{data} walking alone through an old mud-brick lane at night, holding a small cloth pouch, moonlight"),
 ("Subah log bole, woh to chor tha!", "सुबह लोग बोले, वो तो चोर था!", "three surprised old-time townsmen with beards, turbans and long robes talking to each other in an old market lane in the morning"),
 ("Doosri raat phir diya. Woh ek badnaam aurat nikli.", "दूसरी रात फिर दिया. वो एक बदनाम औरत निकली.", f"a small cloth coin pouch lying on the doorstep of an old mud-brick house with a closed wooden door at night, moonlight{NO}"),
 ("Teesri raat phir. Is baar ek ameer aadmi tha.", "तीसरी रात फिर. इस बार एक अमीर आदमी था.", "[ref=] {ameer} alone at the door of a big old house at night, looking puzzled at a small cloth pouch in his open hand"),
 ("Us ne har baar kaha, ya Allah, tera shukr.", "उस ने हर बार कहा, या अल्लाह, तेरा शुक्र.", "[ref=p01_0] {data} alone on a flat mud-brick roof under the stars, both open palms raised before his chest in prayer, calm face"),
 ("Ab yeh suno. Tum dete dete ruk jaate ho. Pata nahin, sach mein ghareeb hai?", "अब ये सुनो. तुम देते देते रुक जाते हो. पता नहीं, सच में ग़रीब है?", B + "{larka} alone on a modern street, holding his brown wallet half open, doubtful face, no other people, no signs"),
 ("Phir us aadmi ko, jawab mila.", "फिर उस आदमी को, जवाब मिला.", "[ref=p01_0] {data} alone, sitting up on a simple mat in a dark old room, soft morning light falling on his amazed face"),
 ("Shayad chor, chori chhod de.", "शायद चोर, चोरी छोड़ दे.", f"an old bunch of iron keys and a crowbar thrown away on a dusty old lane beside a mud-brick wall, morning sun{NO}"),
 ("Shayad woh aurat, buraai se ruk jaye.", "शायद वो औरत, बुराई से रुक जाए.", f"an old wooden door half open with bright morning light pouring through it into a dark room{NO}"),
 ("Shayad ameer ko bhi, dena aa jaye.", "शायद अमीर को भी, देना आ जाए.", "[ref=p04_0] {ameer} alone, smiling and holding out a full basket of bread and dates in front of his house in the morning"),
 ("Kuch zaya nahin hua. Tumhara kaam dena hai. Aaj de do.", "कुछ ज़ाया नहीं हुआ. तुम्हारा काम देना है. आज दे दो.", "[ref=sona/p20_0] {larka} giving a warm meal box with both hands to {faqeer} on a modern street, both smiling"),
])
CAMEL = "one thin tired brown camel"
story("oont", "Oont kyun ro raha tha?", "Sunan Abu Dawud 2549", [0, 1, 2, 3, 4, 5, 8, 9, 10], {"gadhewala": "a 40-year-old Pakistani man with a black moustache, dusty brown shalwar kameez"}, [
 ("Ek oont ro raha tha. Kyun?", "एक ऊँट रो रहा था. क्यों?", f"close-up of the face of {CAMEL} with one big tear under its eye, green palm garden behind{NO}"),
 ("Nabi ﷺ ek baagh mein tashreef laaye.", "नबी सल्लल्लाहु अलैहि वसल्लम एक बाग़ में तशरीफ़ लाए.", f"the open wooden gate of an old walled garden full of date palms, golden morning light{NO}"),
 ("Oont ne Aap ko dekha, to us ke aansoo beh nikle.", "ऊँट ने आप को देखा, तो उस के आँसू बह निकले.", f"[ref=p00_0] the same thin brown camel standing under date palms in a walled garden, tears on its face{NO}"),
 ("Aap ne us ke sar par haath phera. Woh chup ho gaya.", "आप ने उस के सर पर हाथ फेरा. वो चुप हो गया.", f"[ref=p00_0] close-up of the same brown camel, calm now with half closed peaceful eyes, soft golden sunlight on its head{NO}, no hands"),
 ("Phir poocha, yeh oont kis ka hai?", "फिर पूछा, ये ऊँट किस का है?", f"[ref=p00_0] the same brown camel sitting on the ground in a garden, an old rope and a worn saddle lying beside it{NO}"),
 ("Ek naujawan bola, mera hai.", "एक नौजवान बोला, मेरा है.", f"fresh footprints of sandals on sandy ground leading to an old garden gate between date palms{NO}"),
 ("Ab yeh suno. Sadak par ek gadha hai. Bojh bhi, aur chhadi bhi.", "अब ये सुनो. सड़क पर एक गधा है. बोझ भी, और छड़ी भी.", "one small grey donkey pulling a wooden cart piled very high with bricks on a modern Pakistani road, head low, {gadhewala} sitting on the cart with a thin stick in his hand"),
 ("Dard use bhi hota hai. Bas hum dekhte nahin.", "दर्द उसे भी होता है. बस हम देखते नहीं.", f"close-up of the sad tired face of one small grey donkey in harness, dusty modern road behind{NO}"),
 ("Nabi ﷺ ne farmaya, kya tum Allah se nahin darte?", "नबी सल्लल्लाहु अलैहि वसल्लम ने फ़रमाया, क्या तुम अल्लाह से नहीं डरते?", f"a wide golden sky with sun rays over an old garden of date palms{NO}"),
 ("Is ne shikayat ki hai. Tum ise bhooka rakhte ho, aur thaka dete ho.", "इस ने शिकायत की है. तुम इसे भूखा रखते हो, और थका देते हो.", f"[ref=p00_0] the same thin brown camel with a very heavy load of sacks on its back, walking slowly in hot desert sun{NO}"),
 ("Woh bol nahin sakta tha. Phir bhi us ki sun li gayi.", "वो बोल नहीं सकता था. फिर भी उस की सुन ली गई.", f"[ref=p00_0] the same brown camel without any load, eating fresh green leaves in a palm garden, happy{NO}"),
 ("Aaj kisi jaanwar ko paani do, ya us ka bojh halka karo.", "आज किसी जानवर को पानी दो, या उस का बोझ हल्का करो.", "[ref=sona/p20_0] {larka} holding a bucket of water for one small grey donkey that drinks from it, modern village road, warm evening light"),
])
RAH = f"a 40-year-old man with a short black beard, {OLD}: rust-orange robe, cream cloth turban"
story("tehni", "Us ne raaste mein kya kiya?", "Sahih Bukhari 652", [0, 1, 2, 3, 4, 8, 9, 10], {"rahi": RAH}, [
 ("Us aadmi ne raaste mein kya kiya, ke use bakhsh diya gaya?", "उस आदमी ने रास्ते में क्या किया, कि उसे बख़्श दिया गया?", "[ref=p03_0] {rahi} walking alone on an old sandy dirt path between low green hills, morning light, no asphalt"),
 ("Woh bas ek raaste par ja raha tha.", "वो बस एक रास्ते पर जा रहा था.", "[ref=p00_0] {rahi} seen from behind, walking alone on a long sandy road with date palms"),
 ("Saamne kuch pada tha.", "सामने कुछ पड़ा था.", f"[ref=p10_0] a long empty sandy road between date palms, far ahead something small and dark lies across the road, too far to see what it is, morning haze{NO}"),
 ("Woh bhi bach kar nikal sakta tha.", "वो भी बच कर निकल सकता था.", "[ref=p00_0] {rahi} alone on a sandy road, looking at the side of the road, thinking"),
 ("Magar woh ruk gaya.", "मगर वो रुक गया.", "close-up of the feet of a man in old leather sandals and the hem of a rust-orange robe, standing still on a sandy road, only the feet visible"),
 ("Ab yeh suno. Tumhari gali mein kaanch pada hai.", "अब ये सुनो. तुम्हारी गली में काँच पड़ा है.", f"broken pieces of a green glass bottle on a modern narrow Pakistani street, sun glint on the glass{NO}, no labels"),
 ("Sab bach kar nikal jaate hain. Tum bhi.", "सब बच कर निकल जाते हैं. तुम भी.", B + "{larka} alone, walking past in a modern narrow street while looking at his phone, no other people, no signs"),
 ("Phir ek bachcha, nange paaon aata hai.", "फिर एक बच्चा, नंगे पाँव आता है.", "[ref=chidiya/p05_0] a happy smiling six-year-old Pakistani boy with black dot eyes, a small nose and a smiling mouth, blue shalwar kameez, running barefoot towards us in a narrow modern street with a red ball in his hands"),
 ("Us aadmi ke saamne, kaanton wali tehni thi.", "उस आदमी के सामने, काँटों वाली टहनी थी.", f"close-up of one dry tree branch with long sharp thorns lying across a sandy road{NO}"),
 ("Us ne uthayi, aur raaste se hata di. Bas.", "उस ने उठाई, और रास्ते से हटा दी. बस.", "[ref=p00_0] {rahi} bending down and dragging one dry thorny tree branch off a sandy road to the side"),
 ("Nabi ﷺ ne farmaya, Allah ne is ki qadr ki, aur use bakhsh diya.", "नबी सल्लल्लाहु अलैहि वसल्लम ने फ़रमाया, अल्लाह ने इस की क़द्र की, और उसे बख़्श दिया.", f"a clean open sandy road leading into soft golden sunrise light between date palms{NO}"),
 ("Aaj raaste se ek cheez hata do. Shayad wahi kaafi ho jaye.", "आज रास्ते से एक चीज़ हटा दो. शायद वही काफ़ी हो जाए.", B + "{larka} alone, crouching in a modern narrow street and carefully picking up pieces of broken green glass into a small bin, gentle face, no other people"),
])
BIRD = "one small red-brown sparrow-like bird"
story("chidiya", "Chidiya kya maang rahi thi?", "Sunan Abu Dawud 2675", [0, 1, 2, 3, 4, 7, 8, 9, 10], {"bachcha": "an eight-year-old Pakistani boy with short black hair, yellow t-shirt and brown shorts"}, [
 ("Ek chidiya bechain ho kar, par kyun phaila rahi thi?", "एक चिड़िया बेचैन हो कर, पर क्यों फैला रही थी?", f"{BIRD} low above sandy ground with both wings spread wide, worried, desert bushes behind{NO}"),
 ("Nabi ﷺ apne saathiyon ke saath safar mein the.", "नबी सल्लल्लाहु अलैहि वसल्लम अपने साथियों के साथ सफ़र में थे.", f"a resting place on a desert journey: saddles, water skins and a small camp fire under two trees, tied camels far behind{NO}"),
 ("Wahan ek chidiya aayi.", "वहाँ एक चिड़िया आई.", f"[ref=p00_0] the same small red-brown bird flying towards us over a desert camp with trees{NO}"),
 ("Kabhi idhar, kabhi udhar. Par phailati rahi.", "कभी इधर, कभी उधर. पर फैलाती रही.", f"[ref=p00_0] the same small red-brown bird flapping close to the ground beside a bush, wings wide open, dust{NO}"),
 ("Jaise kuch maang rahi ho.", "जैसे कुछ माँग रही हो.", f"[ref=p00_0] close-up of the same small red-brown bird on a stone, looking straight at us with worried eyes, beak open{NO}"),
 ("Ab yeh suno. Tum ne bhi kabhi ghonsle ko haath lagaya hai?", "अब ये सुनो. तुम ने भी कभी घोंसले को हाथ लगाया है?", "{bachcha} alone, standing on a low wall and reaching with one hand towards a bird nest in a green tree, curious face"),
 ("Tumhare liye khel tha. Us ke liye poora ghar.", "तुम्हारे लिए खेल था. उस के लिए पूरा घर.", f"close-up of a small bird nest with two light blue eggs on a green tree branch, sunlight{NO}"),
 ("Nabi ﷺ tashreef laaye, aur poocha.", "नबी सल्लल्लाहु अलैहि वसल्लम तशरीफ़ लाए, और पूछा.", f"soft golden sunlight falling through the leaves of a tree on an empty desert resting place{NO}"),
 ("Is ke bachche le kar, ise kis ne dukh diya?", "इस के बच्चे ले कर, इसे किस ने दुख दिया?", f"an empty small bird nest in a desert bush, one little feather beside it{NO}, no birds"),
 ("Us ke do chhote bachche, utha liye gaye the.", "उस के दो छोटे बच्चे, उठा लिए गए थे.", f"exactly two tiny baby birds with open beaks sitting on a folded piece of cloth on the ground{NO}"),
 ("Farmaya, is ke bachche ise wapas de do.", "फ़रमाया, इस के बच्चे इसे वापस दे दो.", f"[ref=p00_0] the same small red-brown mother bird in her nest in a bush, covering two tiny baby birds with her wings, warm light{NO}"),
 ("Maa to maa hai. Chidiya ho, ya insaan. Aaj kisi maa ka dil mat dukhana.", "माँ तो माँ है. चिड़िया हो, या इंसान. आज किसी माँ का दिल मत दुखाना.", ["[ref=khajoor/p06_0] a kind 50-year-old Pakistani mother in a loose green shalwar kameez, her hair fully covered by a large cream dupatta, alone on a house roof, smiling and putting grain on a wall for small birds"]),
])
ABBU = "a 55-year-old Pakistani father with a short grey beard, white shalwar kameez and a brown waistcoat"
story("gale", "Das bachche, ek bhi pyaar nahin", "Sahih Bukhari 5997", [0, 1, 2, 3, 8, 9], {"abbu": ABBU}, [
 ("Das bachche the. Kisi ek ko bhi kabhi nahin chooma. Jawab kya mila?", "दस बच्चे थे. किसी एक को भी कभी नहीं चूमा. जवाब क्या मिला?", f"ten pairs of small old leather child sandals in a neat row outside a wooden door of a mud-brick house{NO}"),
 ("Nabi ﷺ ne apne nawase Hazrat Hasan ko chooma.", "नबी सल्लल्लाहु अलैहि वसल्लम ने अपने नवासे हज़रत हसन को चूमा.", f"a small wooden toy horse on a simple palm-leaf mat in an old mud-brick room, soft warm window light{NO}"),
 ("Paas ek sardaar baithe the. Woh hairaan hue.", "पास एक सरदार बैठे थे. वो हैरान हुए.", f"a fine old leather cushion and a wooden walking staff on a palm-leaf mat in an old mud-brick room, warm light{NO}"),
 ("Bole, mere das bachche hain. Maine kisi ko nahin chooma.", "बोले, मेरे दस बच्चे हैं. मैंने किसी को नहीं चूमा.", f"many small simple sleeping mats in a row on the floor of an old mud-brick room, moonlight, empty{NO}"),
 ("Ab yeh suno. Tumhare Abbu ne tumhein, aakhri baar kab gale lagaya?", "अब ये सुनो. तुम्हारे अब्बू ने तुम्हें, आख़िरी बार कब गले लगाया?", "{abbu} alone on a sofa in a modern living room in the evening, looking quietly at an old closed photo album"),
 ("Ya tum ne unhein?", "या तुम ने उन्हें?", B + "{larka} alone in the doorway of a room, holding his phone, looking back over his shoulder, thoughtful, no other people"),
 ("Hum sochte hain, pyaar to pata hi hai.", "हम सोचते हैं, प्यार तो पता ही है.", "[ref=p04_0,sona/p20_0] {abbu} and {larka} sitting far apart on the two ends of one sofa, both silent, looking in different directions"),
 ("Phir kehte nahin. Aur saal guzar jaate hain.", "फिर कहते नहीं. और साल गुज़र जाते हैं.", f"an empty old armchair beside a window with falling autumn leaves outside, evening light{NO}"),
 ("Nabi ﷺ ne un ki taraf dekha, aur farmaya.", "नबी सल्लल्लाहु अलैहि वसल्लम ने उन की तरफ़ देखा, और फ़रमाया.", f"a peaceful old desert town with date palms at sunrise, soft golden sky, wide view{NO}"),
 ("Jo reham nahin karta, us par reham nahin kiya jaata.", "जो रहम नहीं करता, उस पर रहम नहीं किया जाता.", f"soft rain falling on dry cracked earth and one small green plant growing there, golden light{NO}"),
 ("Pyaar dil mein rakhne ki cheez nahin. Dikhane ki hai.", "प्यार दिल में रखने की चीज़ नहीं. दिखाने की है.", "close-up of a young hand resting on the older wrinkled hand of a father on a table, warm light, only hands visible"),
 ("Aaj ghar jao, aur kisi ek ko gale laga lo.", "आज घर जाओ, और किसी एक को गले लगा लो.", "[ref=p04_0,sona/p20_0] {larka} hugging {abbu} warmly in a modern living room, both smiling with closed eyes"),
])
if __name__ == "__main__": write(S)
