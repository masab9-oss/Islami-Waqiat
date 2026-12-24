"""Writes joota.json: the lines (Roman Urdu for captions, Hindi script for the open voice model) and their pictures."""
import json, os
ADMI = "a lean 35-year-old traveller man with a short dark beard, brown skin, plain dusty olive-brown robe, sand-coloured cloth turban and simple brown leather shoes"
KUTTA = "a thin sandy-brown stray dog with floppy ears"
RIDER = "a tired 25-year-old Pakistani delivery rider with a light moustache, plain orange t-shirt, dark blue trousers, a plain orange helmet under his arm"
LARKA = "a 20-year-old Pakistani young man with short black hair, plain teal t-shirt and grey trousers"
cast = {"admi": ADMI, "kutta": KUTTA, "rider": RIDER, "larka": LARKA}
L = [
 # (roman, devanagari, [pictures], [sfx: name, volume, fraction])
 ("Jannat ki qeemat kya hai?", "जन्नत की क़ीमत क्या है?", ["a single worn brown leather shoe standing on a flat stone in a golden desert at sunrise, seen from low down, a warm beam of sun on it, nobody around"], [["boom", .35]]),
 ("Karoron rupay?", "करोड़ों रुपए?", ["an open wooden treasure chest full of gold coins in a dim old stone room"], []),
 ("Bara naam? Nahin.", "बड़ा नाम? नहीं.", ["an empty grand golden throne on a high stone platform in a big empty hall"], []),
 ("Ek aadmi ko Allah ne jannat di, aur uske haath mein tha bas ek joota.", "एक आदमी को अल्लाह ने जन्नत दी, और उसके हाथ में था बस एक जूता.", ["{admi}, close-up from the chest up, standing in a desert, looking down thoughtfully at one brown leather shoe that he holds in both hands", "close-up of two hands holding one worn brown leather shoe, water dripping from it, desert behind"], [["heartbeat", .2]]),
 ("Woh raaste mein tha, pyaas se bura haal.", "वो रास्ते में था, प्यास से बुरा हाल.", ["{admi} walking alone on a long empty desert path, exhausted, one hand on his throat, wide view", ], [["walk", .35], ["wind", .12]]),
 ("Ek kuan mila. Neeche utra, paani piya, aur bahar aa gaya.", "एक कुआँ मिला. नीचे उतरा, पानी पिया, और बाहर आ गया.", ["an old round stone well in the desert beside one small tree, wide view, nobody around", "{admi} at the bottom of an old stone well, kneeling at the water and drinking from his cupped hands, a beam of daylight from above"], [["plop", .35]]),
 ("Bahar ek kutta tha. Pyaas se geeli mitti chaat raha tha.", "बाहर एक कुत्ता था. प्यास से गीली मिट्टी चाट रहा था.", ["{kutta} beside an old stone well, very thirsty, head down, licking wet mud on the ground, desert", "close-up of the sad tired face of {kutta}, tongue out, panting"], [["wind", .15]]),
 ("Woh chala jaata, to kisne dekhna tha?", "वो चला जाता, तो किसने देखना था?", ["{admi} standing with his back half turned beside an old stone well, looking over his shoulder at {kutta}, long empty desert road ahead"], [["wind", .15]]),
 ("Par usne socha, isko bhi wahi pyaas lagi hai, jo mujhe lagi thi.", "पर उसने सोचा, इसको भी वही प्यास लगी है, जो मुझे लगी थी.", ["{admi} crouching down in the desert sand, eye to eye with {kutta}, his face full of mercy"], []),
 ("Woh dobara kuen mein utra. Joote mein paani bhara.", "वो दोबारा कुएँ में उतरा. जूते में पानी भरा.", ["{admi} climbing down inside an old round stone well, seen from above looking down", "close-up of a hand dipping one brown leather shoe into dark clear water at the bottom of a stone well, ripples"], [["plop", .4]]),
 ("Joota daanton mein pakra, aur upar charh aaya.", "जूता दाँतों में पकड़ा, और ऊपर चढ़ आया.", ["{admi} climbing up the inside stone wall of a well with both hands on the stones, holding a brown leather shoe by its edge between his teeth, water dripping, effort on his face, seen from above"], [["plop", .3]]),
 ("Kutte ne paani piya, aur Allah ne us aadmi ko bakhsh diya.", "कुत्ते ने पानी पिया, और अल्लाह ने उस आदमी को बख़्श दिया.", ["{kutta} happily drinking water from a brown leather shoe that {admi} holds out for it, both beside an old stone well, warm golden evening light", "wide golden sunrise over a peaceful desert with an old stone well, one brown leather shoe standing beside it, sky opening with soft clouds, nobody around"], [["win", .22]]),
 ("Ab yeh suno. Aaj, dopahar ke do baj rahe hain.", "अब ये सुनो. आज, दोपहर के दो बज रहे हैं.", ["a hot modern Pakistani city street at midday, strong sun, apartment buildings with balconies, one motorbike parked, no signs, no writing"], [["whoosh", .2]]),
 ("Tumhari ghanti bajti hai. Khana aa gaya.", "तुम्हारी घंटी बजती है. खाना आ गया.", ["{rider} standing at an open apartment door, sweating heavily, holding out a plain brown paper bag, sunny stairway behind him"], [["bell", .3]]),
 ("Tum packet lete ho, aur darwaza band.", "तुम पैकेट लेते हो, और दरवाज़ा बंद.", ["{larka} inside his cool apartment, holding a plain brown paper bag, pushing his front door closed with his other hand, not looking back"], [["door", .5]]),
 ("Bahar woh seerhiyon par baitha, apni khaali botal dekh raha hai.", "बाहर वो सीढ़ियों पर बैठा, अपनी ख़ाली बोतल देख रहा है.", ["{rider} sitting alone on the stairs of an apartment building, head low, looking at an empty clear plastic water bottle in his hand, hot sunlight through a window"], [["heartbeat", .2]]),
 ("Tumne kuch bura nahin kiya. Bas dekha nahin.", "तुमने कुछ बुरा नहीं किया. बस देखा नहीं.", ["{larka} sitting on a sofa in a cool living room, eating from a plate, eyes on his phone, a cold glass of water with ice on the table beside him"], []),
 ("Nabi ﷺ se poocha gaya, kya jaanwaron par bhi ajar hai?", "नबी सल्लल्लाहु अलैहि वसल्लम से पूछा गया, क्या जानवरों पर भी अज्र है?", ["birds, a cat and two goats drinking together at a small stone water basin under a date palm in an old desert town, morning, no people"], [["birds", .15]]),
 ("Aap ﷺ ne bataya, har jaandar ke saath bhalai mein ajar hai.", "आप सल्लल्लाहु अलैहि वसल्लम ने बताया, हर जानदार के साथ भलाई में अज्र है.", ["close-up of a clay bowl of clear water on a sunny stone wall, small sparrows drinking from it, green leaves, no people"], [["birds", .15]]),
 ("To socho. Agar ek kutte ko paani pilana itna bara hai, to ek insaan ko?", "तो सोचो. अगर एक कुत्ते को पानी पिलाना इतना बड़ा है, तो एक इंसान को?", ["{kutta} drinking water from a brown leather shoe on desert sand, close-up", "{larka} standing still in his kitchen, looking thoughtfully at a cold glass of water in his hand"], [["heartbeat", .2]]),
 ("Ghar mein thanda paani hai. Ek glass, das second.", "घर में ठंडा पानी है. एक गिलास, दस सेकंड.", ["close-up of cold water being poured from a jug into a clear glass on a kitchen counter, drops on the glass, sunlight"], [["pour", .4]]),
 ("Agli baar ghanti baje, to khana baad mein lena. Pehle paani dena.", "अगली बार घंटी बजे, तो खाना बाद में लेना. पहले पानी देना.", ["{larka} at his open apartment door offering a glass of cold water to {rider} with a warm smile", "{rider} drinking a glass of water in a sunny stairway, eyes closed, relieved"], [["bell", .25]]),
 ("Us aadmi ke paas bhi bas ek joota tha.", "उस आदमी के पास भी बस एक जूता था.", ["{admi} walking away into a golden sunset desert, one shoe on and carrying the other shoe in his hand, {kutta} walking beside him, seen from behind"], [["walk", .3]]),
 ("Ab batao. Jannat ki qeemat kya hai?", "अब बताओ. जन्नत की क़ीमत क्या है?", ["an old stone well at golden sunrise with one worn brown leather shoe on its edge, water dripping from it, calm desert, nobody around"], [["boom", .3]]),
]
REF = {**{i: "Sahih Bukhari 173, 2466" for i in range(3, 12)}, 17: "Sahih Bukhari 2466", 18: "Sahih Bukhari 2466"}
LOOK = ("warm 2D storybook cartoon illustration, clean dark outlines, simple friendly round faces with small dot eyes, soft painted light and shadow, "
        "rich warm colours, detailed cosy background, square composition, no text, no letters, no logo, no watermark")
shots = [{"text": r, "hi": h, "prompts": p, "sfx": s, **({"ref": REF[i]} if i in REF else {})} for i, (r, h, p, s) in enumerate(L)]
json.dump({"title": "Jannat ki qeemat?", "look": LOOK, "cast": cast, "shots": shots},
          open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "joota.json"), "w"), ensure_ascii=False, indent=1)
print(len(shots), sum(len(s["prompts"]) for s in shots), sum(len(s["text"].split()) for s in shots))
