import os
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))

import json
import os

TRANS_DIR = os.path.join(PROJECT_ROOT, ".cache", "transcripts")
with open(os.path.join(TRANS_DIR, "per_chunk_medium.json"), "r", encoding="utf-8") as f:
    CHUNKS = json.load(f)


def get_intervals(clip: str, indices: list[int]):
    rows = CHUNKS[clip]
    by_idx = {r["idx"]: r for r in rows}
    out = []
    for i in indices:
        r = by_idx[i]
        out.append({
            "idx": i,
            "start": r["start"],
            "end": r["end"],
            "dur": round(r["end"] - r["start"], 3),
        })
    return out


# Curated 22 Beats for "Cultures, Subcultures & Countercultures (Urdu)"
BEATS_SPEC = [
    {
        "beat_id": "B01",
        "section": "01 · Hook & Recap",
        "title": "Duniya Mein Kitne Cultures Hain?",
        "clip": "IMG_6799",
        "keep_indices": [2, 4, 5, 6, 8, 10, 11, 12, 13, 14],
        "dropped_notes": "Dropped #000-001 ('Action'), #003 ('Humne in cheezon par' false start), #007 & #009 stumbles.",
        "spoken_roman": "Duniya mein kitne cultures hain? Humne un cheezon par kaafi baat ki hai jo culture ko culture banati hain — jaise ke norms, symbols aur languages. Lekin humne waqai mein ye discuss nahi kiya ke aap in chhoti chhoti cheezon ko mila kar kaise kehte hain ke ye cheezein aapas mein juri hui hain aur ye cheezein aik doosre se alag — yaani kaunsi cheez Culture A hai aur kaunsi cheez Culture B.",
        "zoom_tier": "Tier 1 (1.00x Wide) -> Tier 2 (1.18x Punch on 'Culture A vs B')",
        "graphic_cue": "Opening Title Lockup (Remotion/HyperFrames): 'CULTURE & SUBCULTURES' + Keyword Badges: 'NORMS · SYMBOLS · LANGUAGES' + Split 'CULTURE A | CULTURE B'",
        "transition_out": "Cut",
        "sfx_cue": "Title Pop (-18 dBFS) at 00:02",
    },
    {
        "beat_id": "B02",
        "section": "01 · Hook & Recap",
        "title": "Culture Ke Rules & Background",
        "clip": "IMG_6799",
        "keep_indices": [15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 30, 31, 32],
        "dropped_notes": "Dropped #027-028 repeated take ('cultural patterns aur cultural change'), #029 ('Okay').",
        "spoken_roman": "Toh aakhir culture ke rules kya hain? Culture sirf nationality ya zubaan jo aap bolte hain us tak mehdood nahi. Aap aur koi doosra shakhs aik hi mulk mein reh sakte hain aur aik hi zubaan bol sakte hain, lekin phir bhi aisa ho sakta hai ke aap dono ke cultural backgrounds bilkul mukhtalif hon. Toh duniya mein cultures ki ikhtiyar shuda taadad nahi hai aur na hi kabhi hogi. Lekin is ka matlab ye nahi ke hum kisi culture ko recognize nahi kar sakte, ya cultural patterns aur cultural change ko samajh nahi sakte, ya ye nahi soch sakte ke mukhtalif cultures society ko chalane mein kis tarah apna hissa ada karte hain.",
        "zoom_tier": "Tier 2 (1.18x Medium) -> Tier 1 (1.00x Wide) on 'Duniya mein taadad nahi'",
        "graphic_cue": "Lower Third Topic Tag: 'BEYOND NATIONALITY & LANGUAGE' + Callout Pill: 'NO FIXED COUNT'",
        "transition_out": "Diagonal Stripe Wipe (0.45s)",
        "sfx_cue": "Whoosh (-16 dBFS) into Beat 03",
    },
    {
        "beat_id": "B03",
        "section": "02 · Social Class & Taste",
        "title": "Everyday Pakistani Cultural Contrasts",
        "clip": "IMG_6799",
        "keep_indices": [33, 34, 35, 37, 39, 40, 41, 43, 45, 46, 47],
        "dropped_notes": "Dropped #036 ('Jeeto Pakistan' false start), #038 ('sanjeeda' false start), #042, #044, #048 (alt sponsor joke).",
        "spoken_roman": "Kya aap apna farigh waqt kisi cricket match ko dekhne mein guzarte hain ya kisi art gallery mein painting exhibition dekhne mein? Kya aap Jeeto Pakistan dekhna pasand karte hain ya koi sanjeeda literary drama jaisa ke 'Jo Bichar Gaye'? Kya aap kapray Sunday Bazaar ya Anarkali se lena pasand karte hain ya kisi high-end designer brand jaise Sana Safinaz, Republic wagaira? (Yahan main ye bata doon ke unhon ne humein abhi sponsor nahi kiya!)",
        "zoom_tier": "Tier 2 (1.18x) alternating with Tier 3 (1.32x Punch on sponsor aside)",
        "graphic_cue": "3x Split Comparison Cards (HyperFrames): 'CRICKET vs ART GALLERY', 'JEETO PAKISTAN vs JO BICHAR GAYE', 'ANARKALI vs DESIGNER BRANDS' + Coral Aside Tag: 'NOT SPONSORED'",
        "transition_out": "Cut",
        "sfx_cue": "Soft Pop (-18 dBFS) on each contrast pair",
    },
    {
        "beat_id": "B04",
        "section": "02 · Social Class & Taste",
        "title": "Social Class Bridge",
        "clip": "IMG_6799",
        "keep_indices": [52, 53, 54, 55, 57, 58, 59],
        "dropped_notes": "Dropped #049-051 fragmented restarts, #056 ('Culture' false start), #060-061 end breath.",
        "spoken_roman": "Cultural patterns ke darmiyan farq karne ka bas aik hi maqsad hai, bas aik hi tareeqa hai — aur wo hai Social Class. Cultural patterns ke in tareeqon mein farq talaash karne ke ahem tareeqon mein se aik hai: Social Class.",
        "zoom_tier": "Tier 3 (1.32x Tight Keyword Punch on 'SOCIAL CLASS')",
        "graphic_cue": "Hero Concept Card (HyperFrames): 'SOCIAL CLASS' (Coral badge + Cyan underline accent)",
        "transition_out": "Cut (seamless bridge to IMG_6800)",
        "sfx_cue": "Impact Pop (-17 dBFS)",
    },
    {
        "beat_id": "B05",
        "section": "03 · High vs Low Culture",
        "title": "High Culture vs Low / Popular Culture",
        "clip": "IMG_6800",
        "keep_indices": [0, 1, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 18],
        "dropped_notes": "Dropped #002 ('terms' false start), #016-017 ('Doosri taraf High Culture' incomplete take).",
        "spoken_roman": "Kyunki haan, class culture par asar dalti hai aur culture class par. Toh culture ko dekhne ka aik tareeqa Low Culture aur High Culture hai. Main samajh raha hoon ke ye terms sunne mein zara ajeeb lagti hain — lekin main ye wazeh kar doon ke High Culture ka matlab qat'an ye behtar culture nahi hai, balkay ye aik aisa culture hai jo society ki elite follow karti hai. Haqeeqat mein jis ko Low Culture kaha jata hai, usay Popular Culture bhi kehte hain — cultural behaviors and ideas that are popular with most people in a society. Jabke High Culture un cultural patterns ko kehte hain jo society ki elite ko numaya karte hain.",
        "zoom_tier": "Tier 1 (1.00x) -> Tier 2 (1.18x on clarification) -> Tier 1 (1.00x)",
        "graphic_cue": "Two-Column Definition Card (HyperFrames): 'POPULAR / LOW CULTURE' (majority behaviors) vs 'HIGH CULTURE' (elite cultural patterns)",
        "transition_out": "Diagonal Stripe Wipe (0.45s)",
        "sfx_cue": "Whoosh (-16 dBFS) + Card Pop (-18 dBFS)",
    },
    {
        "beat_id": "B06",
        "section": "03 · High vs Low Culture",
        "title": "Lux Style Awards vs Lit Fest · Maula Jatt vs Joyland",
        "clip": "IMG_6800",
        "keep_indices": [20, 21, 23, 24, 25, 27, 29, 30, 31, 32, 34, 35, 39, 40, 41, 42],
        "dropped_notes": "Dropped #019 ('Aa'), #022 (repeat 'Viewer's Choice'), #026 ('Sochein film'), #028 ('kisi'), #033 (repeat 'bohat hi mukhtalif movies'), #036-038 (repeat & early Maula Jatt false start).",
        "spoken_roman": "Aap Low Culture aur High Culture ko aise samajh sakte hain jaise Lux Style Awards jismein hoti hai Viewer's Choice versus koi serious Literary Festival. Sochein ke film 'The Legend of Maula Jatt' kisi literary art festival mein artistic film hone ka award na jeet paati, lekin wo aik massive blockbuster thi aur awam ki pasandeeda film bhi — bohat hi mukhtalif cultures. Ab aap ye bhi dekh sakte hain ke mukhtalif tarah ke cultural patterns kis tarah aik saath kaam karte hain: Maula Jatt aur Joyland society ke different hisson ko engage karte hain, lekin phir bhi ye dono Pakistani media society ke culture ko represent karte hain.",
        "zoom_tier": "Tier 2 (1.18x) -> Tier 3 (1.32x on 'Maula Jatt vs Joyland')",
        "graphic_cue": "VS Split Cards: 'LUX STYLE AWARDS vs LITERARY FESTIVAL' & 'THE LEGEND OF MAULA JATT vs JOYLAND' (both represent Pakistani society)",
        "transition_out": "Diagonal Stripe Wipe (0.45s)",
        "sfx_cue": "Whoosh (-16 dBFS)",
    },
    {
        "beat_id": "B07",
        "section": "04 · Mainstream & Subcultures",
        "title": "Mainstream vs Subcultures: The 'Burger' Example",
        "clip": "IMG_6800",
        "keep_indices": [43, 45, 46, 47, 48, 49, 51, 52, 53, 54, 55, 56, 58, 59, 60, 62, 63, 65, 66, 67],
        "dropped_notes": "Dropped #044 ('Mainstream' false start), #050 ('Matlab wo patterns' false start), #057 ('aur western' false start), #061 & #064 duplicate takes.",
        "spoken_roman": "Yahan baat aati hai Mainstream Culture ki — un cultural patterns ko kehte hain jo society ke broad ideas ke saath mail khate hon. Aur kisi bhi society mein Subcultures bhi hote hain: cultural patterns that set apart a segment of a society's population. Misaal ke taur par 'Burgers' ko hi le lein: ye aik aisa cultural group hai jo umooman mainstream desi cheezon ko reject karta hai aur western aesthetics, mehengi coffee aur Angrezi bolne ko hi apna shi'aar samajhta hai. Aap ka branded gym gear, aap ki iced latte aur Netflix ki subscription — ye sab us material culture ka hissa hain jo aap ki aik khaas subculture mein membership ko zahir karte hain.",
        "zoom_tier": "Tier 1 (1.00x) -> Tier 2 (1.18x on definition) -> Tier 3 (1.32x punch on 'Gym Gear / Iced Latte / Netflix')",
        "graphic_cue": "Definition Card: 'MAINSTREAM vs SUBCULTURE' + Checklist Pop Badges: 'BRANDED GYM GEAR', 'ICED LATTE', 'NETFLIX' -> 'MATERIAL CULTURE'",
        "transition_out": "Cut",
        "sfx_cue": "3x Quick Soft Pops (-19 dBFS) on list items",
    },
    {
        "beat_id": "B08",
        "section": "04 · Mainstream & Subcultures",
        "title": "Who Decides What's Mainstream? (Power & Norms)",
        "clip": "IMG_6800",
        "keep_indices": [68, 69, 70, 71, 72, 73, 74, 75, 76, 77, 78, 79, 80],
        "dropped_notes": "Dropped #081 (inaudible mumble).",
        "spoken_roman": "Lekin ye kaun faisla karta hai ke mainstream kya hai aur subculture kya? I mean, ab toh burger lifestyle bhi kaafi mainstream ho chuka hai, zyada tar bare shehron mein ye aam hai. Aam taur par jin cultural groups ke paas sab se zyada taaqat hoti hai aur wo culture mein sab se zyada decision-making kar sakte hain, unhein Norm ya Standard kaha ja sakta hai, aur kam taaqat wale logon ko Subgroup.",
        "zoom_tier": "Tier 2 (1.18x) -> Tier 3 (1.32x on 'Norm / Standard vs Subgroup')",
        "graphic_cue": "Power Dynamic Graphic: 'POWER + DECISION MAKING -> NORM / STANDARD' vs 'SUBGROUP'",
        "transition_out": "Diagonal Stripe Wipe (0.45s)",
        "sfx_cue": "Whoosh (-16 dBFS)",
    },
    {
        "beat_id": "B09",
        "section": "05 · Pakistan & Melting Pot",
        "title": "Is Pakistan Really a Melting Pot?",
        "clip": "IMG_6800",
        "keep_indices": [82, 83, 84, 85, 86, 87, 89, 90, 91, 92, 93, 94, 95, 96],
        "dropped_notes": "Dropped #088 ('Lekin ye baat' false start before Melting Pot definition).",
        "spoken_roman": "Pakistan is ki aik achhi misaal hai, kyunki hamare haan different provinces aur itne cities hain. Pakistan ki misaal hum aik guldaste ki si de sakte hain — aik aisi jagah jahan bohat saare cultures mil kar aik combined culture banate hain — aur isay sociology ki zubaan mein Melting Pot kehte hain. Lekin ye baat kitni accurate hai? Aakhir kaar har subculture — wo Punjabi ho, Pathan ho, Pashto ho, Balochi ho, Saraiki ho, ya Urdu-speaking — unique hain, aur zaroori nahi ke wo ghul mil kar aik cohesive sa hi culture banayein.",
        "zoom_tier": "Tier 1 (1.00x) -> Tier 2 (1.18x on 'Melting Pot?')",
        "graphic_cue": "Concept Card: 'THE MELTING POT' + Regional Tag Cloud: 'PUNJABI · PASHTO · BALOCHI · SARAIKI · URDU'",
        "transition_out": "Cut",
        "sfx_cue": "Card Pop (-18 dBFS)",
    },
    {
        "beat_id": "B10",
        "section": "05 · Pakistan & Melting Pot",
        "title": "Privileged Culture & Minority Perspectives",
        "clip": "IMG_6800",
        "keep_indices": [98, 100, 103, 104, 105, 106, 108, 109, 110, 111, 112, 113, 114, 115],
        "dropped_notes": "Dropped #097 false start, #099/101/102/107 silence breaths.",
        "spoken_roman": "Aur is se bhi zyada ahem ye baat hai ke Pakistani society mein kuch cultures ko doosre cultures ki nisbat zyada ahmiyat di jati hai. Misaal ke taur par sab ko Eid ki chhutiyan milti hain kyunki ye aik Islami mulk hai — kyunki Islami culture ko Pakistani society mein aik privileged role haasil hai. Ye baat humein toh bohat achhi lagti hai lekin un logon ko shayad itni achhi na lage jo kisi minority ya different religious group se belong karte hain. Toh yaqeenan ye aik melting pot nahi ho sakta jismein aik flavor melt ho ke baqi tamaam flavors ko cover kar le.",
        "zoom_tier": "Tier 2 (1.18x) -> Tier 3 (1.32x on 'Privileged Role')",
        "graphic_cue": "Highlight Callout: 'PRIVILEGED CULTURAL ROLE' + Amber Emphasis Quote: 'One flavor covering all others ≠ Melting Pot'",
        "transition_out": "Diagonal Stripe Wipe (0.45s)",
        "sfx_cue": "Whoosh (-16 dBFS)",
    },
    {
        "beat_id": "B11",
        "section": "06 · Ethnocentrism & Relativism",
        "title": "Judging Cultures: Ethnocentrism",
        "clip": "IMG_6800",
        "keep_indices": [116, 117, 118, 121, 122, 124, 125, 129, 130, 131, 132, 134],
        "dropped_notes": "Dropped #119-120 mumbling, #123 stumble, #126-128 & #133 duplicate retakes.",
        "spoken_roman": "Aur ye humein le aata hai aik doosre topic ki taraf: ke aakhir hum doosre cultures ko kaise judge kar sakte hain? Insaan judgmental hote hain — bas hum hain! Aur hum tab zyada judgmental ho jate hain jab hum kisi ko aise tareeqe par act karte hue dekhte hain jo hamare nazdeek theek nahi. Ethnocentrism is the practice of judging another culture by the standards of one's own — matlab aik culture ko doosre culture ke mayaar par parakhna.",
        "zoom_tier": "Tier 1 (1.00x) -> Tier 3 (1.32x on 'Bas hum hain!') -> Tier 2 (1.18x)",
        "graphic_cue": "Key Term Definition Card (HyperFrames): 'ETHNOCENTRISM' — Judging another culture by your own culture's standards",
        "transition_out": "Cut",
        "sfx_cue": "Concept Card Pop (-18 dBFS)",
    },
    {
        "beat_id": "B12",
        "section": "06 · Ethnocentrism & Relativism",
        "title": "Eurocentrism & Afrocentrism",
        "clip": "IMG_6800",
        "keep_indices": [135, 136, 137, 138, 139, 140, 141, 142, 144, 145, 146, 147, 148, 149, 150, 151, 153, 154],
        "dropped_notes": "Dropped #143 stray vocal, #152 duplicate 'aik aur tareeqa', #155-158 BTS banter ('thoda ghatiya bolna padega', 'Clap cut hua').",
        "spoken_roman": "Haal hi mein aik research se pata chala hai ke Eurocentrism — yaani Europe ke culture ko zyada tarjeeh dene ki wajah se — history record karte hue doosre cultures ke logon ke lifestyle aur patterns ki study mutasir hui hai. Toh kya ho ke hum tamaam cultures ko aik mein pighlane ke bajaye har individual flavor ki importance ko samjhein? Is ka aik tareeqa ye hai ke research ko un cultures par focus kiya jaye jinhein tareekhi taur par kam ahmiyat mili hai — jaisa ke Afrocentrism, aik school of thought jo historical aur sociological studies ko African contributions par centered karta hai. Aik aur tareeqa bhi hai ke aap apna focus badhayein aur sab ko barabari par parkhein...",
        "zoom_tier": "Tier 2 (1.18x) -> Tier 1 (1.00x on 'Har individual flavor')",
        "graphic_cue": "Concept Badges: 'EUROCENTRISM' (Coral) vs 'AFROCENTRISM' (Lime Mint) + Lower Third: 'CENTERING UNDERREPRESENTED HISTORIES'",
        "transition_out": "Cut (seamless bridge to IMG_6801)",
        "sfx_cue": "Soft Pop (-18 dBFS)",
    },
    {
        "beat_id": "B13",
        "section": "06 · Ethnocentrism & Relativism",
        "title": "Multiculturalism & Cultural Relativism",
        "clip": "IMG_6801",
        "keep_indices": [1, 2, 3, 4, 5, 9, 11, 12, 13, 14, 15, 16, 17, 18, 22, 23, 24],
        "dropped_notes": "Dropped #000 false start, #006-008 & #010 stumbles, #019-021 first take (kept stronger #022-024 'melting pot nahi' take), #025-029 ('Mehdi darwaza band kar do').",
        "spoken_roman": "...Aik aur tareeqa ye bhi hai ke doosron ke culture ko aap apne culture ke lens ke bajaye unhi ke cultural standard par judge karein — aur isay kehte hain Multiculturalism ya Cultural Relativism. Multiculturalism is a perspective recognizing cultural diversity in a society and promoting equal standing for all cultural traditions. Matlab society ko aik jaisa culture samajhne ke bajaye ye nazariya cultural diversity ko manta hai. Toh is view se Pakistan aik melting pot nahi balkay aik multicultural society hai.",
        "zoom_tier": "Tier 2 (1.18x) -> Tier 3 (1.32x on 'Multicultural Society')",
        "graphic_cue": "Hero Concept Card (HyperFrames): 'MULTICULTURALISM / CULTURAL RELATIVISM' + Callout: 'PAKISTAN = MULTICULTURAL SOCIETY'",
        "transition_out": "Diagonal Stripe Wipe (0.45s)",
        "sfx_cue": "Whoosh (-16 dBFS) + Card Pop (-18 dBFS)",
    },
    {
        "beat_id": "B14",
        "section": "07 · Sociological Theories",
        "title": "Structural Functionalism vs Conflict Theory",
        "clip": "IMG_6801",
        "keep_indices": [30, 31, 32, 33, 34, 35, 38, 41, 42, 43, 44, 46, 47, 48, 49, 53, 54],
        "dropped_notes": "Dropped #036-037 duplicate take, #039-040 false starts ('Conflict theory...'), #045 false start, #050-052 repeat/breath.",
        "spoken_roman": "Phir bhi culture aur subcultures aapas mein kaise fit hote hain — agar hote bhi hain? Ye depend karta hai is baat par ke aap aik sociologist ke taur par kis school of thought se belong karte hain. Structural Functionalism perspective kehta hai ke cultures is liye bante hain taake society mein aik cohesiveness aur order ko create kar sakein — toh is nazariye ke tehat cultures ka milna julna aik bohat achhi cheez hai. Jabke Conflict Theorists society ke different cultures ke is interaction ko aik mukhtalif tareeqe se dekhte hain: jaise aik culture ko doosre culture pe tarjeeh dena kaise un logon ko disenfranchise kar sakta hai jo mainstream culture se hat kar hain. Individual cultures ki hosla afzai karna baghair phoot daale yaqeenan aik mushkil kaam hai — Pakistan mein ye kam az kam aik constant struggle hai. Sochein zubaan, soobay, firqon par hone wali behas.",
        "zoom_tier": "Tier 1 (1.00x) -> Tier 2 (1.18x Functionalism) -> Tier 3 (1.32x Conflict Theory)",
        "graphic_cue": "Dual Theory Card (HyperFrames): 'STRUCTURAL FUNCTIONALISM' (Cohesiveness & Order · Cyan) vs 'CONFLICT THEORY' (Power & Disenfranchisement · Coral)",
        "transition_out": "Diagonal Stripe Wipe (0.45s)",
        "sfx_cue": "Whoosh (-16 dBFS)",
    },
    {
        "beat_id": "B15",
        "section": "08 · Countercultures",
        "title": "Countercultures & Aurat March",
        "clip": "IMG_6801",
        "keep_indices": [56, 58, 59, 61, 62, 63, 64, 65, 66, 70, 71, 73, 80],
        "dropped_notes": "Dropped #055 & #060 false starts, #057/#067-069 breaths, #072 stutter, #074-079 ('aur kitni patriarchy' false starts).",
        "spoken_roman": "Lekin kabhi kabhi subgroups sirf mainstream culture se alag hi nahi hote, balkay wo kar rahe hote hain is ki active mukhalifat — jinhein kehte hain Countercultures. Countercultures push back on the mainstream culture as an attempt to change how a society functions. Aayein chalte hain Pakistan ki history ke aik ahem counterculture — Aurat March ki taraf. Haal hi ke kuch saalon mein Pakistan mein is counterculture ki aik nayi lehar aayi hai. 'Mera Jism Meri Marzi', 'Apna Khana Khud Garam Karo' jaise slogans society ke mainstream culture ko challenge kar rahe hain. Toh yahi countercultures aksar society mein social change laane mein bhi aik catalyst ka role play karte hain.",
        "zoom_tier": "Tier 2 (1.18x) -> Tier 3 (1.32x on 'Countercultures') -> Tier 1 (1.00x)",
        "graphic_cue": "Concept Card: 'COUNTERCULTURES' (Coral Accent) + Case Study Pill: 'AURAT MARCH' + Quote Cards: 'CATALYST FOR SOCIAL CHANGE'",
        "transition_out": "Diagonal Stripe Wipe (0.45s)",
        "sfx_cue": "Whoosh (-16 dBFS) + Card Pop (-18 dBFS)",
    },
    {
        "beat_id": "B16",
        "section": "09 · Cultural Lag & Change",
        "title": "Cultural Lag: Summer Vacations Example",
        "clip": "IMG_6801",
        "keep_indices": [81, 82, 83, 84, 95, 96, 97, 98, 99, 103, 104, 105, 106, 108, 109, 110, 111],
        "dropped_notes": "Dropped #085-094 ('Aap ne light change toh nahi ki thi?' interruption), #100-102 ('Band karo! Maine kaha band karo!' interruption), #107 ('Aaj' false start).",
        "spoken_roman": "Lekin culture waise bhi har waqt badalte rehte hain, khwah mainstream aur countercultures ka dabao ho ya na ho, aur culture ke mukhtalif hissay mukhtalif raftaar par badalte hain. Kabhi kabhi hamare haan hota hai Cultural Lag, jismein culture ke kuch hissay doosre hisson ki nisbat zyada tezi se tabdeel ho jate hain — education ke department ki misaal lein: Pakistan mein humein garmiyon ki chhutiyan milti hain. Ye us daur ki nishani hai jab hamara mulk aik poori tarah zarai mulk tha aur garmiyon mein kheton mein labour ki zaroorat hoti thi, jis ki wajah se ye chhutiyan design ki gayin. Aaj shehron mein rehne wale bachon ki wo zarai wajah nahi hai, balkay is ke ilawa aur koi wajah nahi hai ke hum hamesha se aisa karte aaye hain.",
        "zoom_tier": "Tier 2 (1.18x) -> Tier 3 (1.32x on 'Agrarian era -> Urban kids')",
        "graphic_cue": "Concept Card: 'CULTURAL LAG' + Timeline Badge: 'AGRARIAN ERA HARVEST -> MODERN SUMMER BREAK'",
        "transition_out": "Diagonal Stripe Wipe (0.45s)",
        "sfx_cue": "Whoosh (-16 dBFS)",
    },
    {
        "beat_id": "B17",
        "section": "09 · Cultural Lag & Change",
        "title": "Driver 1 & 2: Inventions & Discoveries",
        "clip": "IMG_6801",
        "keep_indices": [115, 117, 118, 119, 120, 121, 122, 124, 125, 126, 127, 129, 130, 131],
        "dropped_notes": "Dropped #112-114 ('cultural change hota' false starts), #116 ('Nayi ijaadaat' false start), #123 breath, #128 ('Log' false start).",
        "spoken_roman": "Toh cultural change hota kaise hai? Nayi ijaadaat jo saqafat ko badal deti hain! Jaisa ke mobile phone aur social media ke aane se pehle emojis jaisi koi cheez exist hi nahi karti thi — ab ye hamari communication ka aik major ingredient hai. Aur inventions ka sirf material hona hi zaroori nahi — ideas jaisa ke democracy, banking system bhi invent kiye ja sakte hain aur culture ko badal sakte hain. Log nayi cheezein discover bhi karte hain — jaisa ke jab duniya mein tamatar ya tomatoes discover hue toh unhon ne duniya ke khane ke culture ko poori tarah se badal diya. Sochein tamatar ke baghair chicken karahi!",
        "zoom_tier": "Tier 2 (1.18x) -> Tier 3 (1.32x on 'Chicken Karahi!')",
        "graphic_cue": "Numbered Drivers Card: '01 · INVENTIONS' (Emojis · Democracy · Banking) + '02 · DISCOVERIES' (Tomatoes -> Chicken Karahi)",
        "transition_out": "Cut",
        "sfx_cue": "Pop (-18 dBFS) on each numbered badge",
    },
    {
        "beat_id": "B18",
        "section": "09 · Cultural Lag & Change",
        "title": "Driver 3: Cultural Diffusion (Samosay, Cricket & Chai)",
        "clip": "IMG_6801",
        "keep_indices": [133, 136, 137, 138, 139, 140, 141, 142, 143, 144, 146, 147, 148, 149, 150, 151, 152, 154, 155],
        "dropped_notes": "Dropped #132, #134-135 false starts, #145 repeat 'chai', #153 stray sound.",
        "spoken_roman": "Cultural change ki teesri wajah Cultural Diffusion hai — matlab culture ki sifaat ka aik culture se doosre culture mein phailna. Taqreeban har wo cheez jise hum classic Pakistani culture samajhte hain, darasal kahin aur se udhaar li gayi hai aur transform ki gayi hai: Samosay jo ke Central Asia aur Middle East se aaye, Cricket Angrez chhor ke gaye, Chai China se aayi. Hamare qawaneen aur jamhooriyat ke ideas badi had tak Western philosophers aur British colonial system se mutasir hain, lekin unhein hamare Islami aur muashrati usoolon ke mutabiq dhala gaya hai — chahe hum material culture ki baat kar rahe hon ya symbolic culture ki.",
        "zoom_tier": "Tier 1 (1.00x) -> Tier 2 (1.18x) -> Tier 3 (1.32x on Samosay/Cricket/Chai rapid fire)",
        "graphic_cue": "Driver Badge: '03 · CULTURAL DIFFUSION' + Origin Pop Cards: 'SAMOSA (Central Asia/ME)', 'CRICKET (Britain)', 'CHAI (China)'",
        "transition_out": "Diagonal Stripe Wipe (0.45s)",
        "sfx_cue": "Whoosh (-16 dBFS) + 3x Soft Pops (-19 dBFS)",
    },
    {
        "beat_id": "B19",
        "section": "10 · Globalization & Synthesis",
        "title": "Symbolic Interactionism & Globalization",
        "clip": "IMG_6801",
        "keep_indices": [157, 158, 160, 161, 162, 163, 164, 165, 166, 167, 168, 169, 170],
        "dropped_notes": "Dropped #156 ('Hum'), #159 duplicate 'Symbolic Interactionists'.",
        "spoken_roman": "Hum culture ke zyada tar hisson ko poori duniya ke saath share karte hain, jaisa ke Symbolic Interactionists dekhte hain — un ka kehna hai ke poori society us shared reality aur shared culture ki wajah se hai jo hum khud create karte hain. Jaise jaise globalization badhti ja rahi hai, waise waise wo groups bhi badhte ja rahe hain jo aapas mein culture share karte hain — chahe wo burgers hon jo humein America se mile hain ya K-pop ho jo hamare liye Korea se aa raha hai. Technology badhne aur globalization ki wajah se cultures aapas mein overlap ho rahe hain.",
        "zoom_tier": "Tier 2 (1.18x) -> Tier 1 (1.00x)",
        "graphic_cue": "Concept Card: 'SYMBOLIC INTERACTIONISM' (Shared Reality) + Globalization Tags: 'BURGERS (US) · K-POP (KOREA)'",
        "transition_out": "Cut",
        "sfx_cue": "Card Pop (-18 dBFS)",
    },
    {
        "beat_id": "B20",
        "section": "10 · Globalization & Synthesis",
        "title": "The Final Verdict: Functionalism vs Conflict",
        "clip": "IMG_6801",
        "keep_indices": [171, 172, 173, 179, 182, 183, 184, 185, 186, 188, 189, 191, 192, 193, 194],
        "dropped_notes": "Dropped #174-178 ('Aakhri line' & noise), #180-181 ('shared reality' replaced by #182 'similarities'), #187 ('fauqiyat' replaced by #188 'ahmiyat'), #190 & #195-196 ('Aage aakhri hai').",
        "spoken_roman": "Aur jaise jaise duniya global hoti ja rahi hai, sociology ke do schools of thought — Structural Functionalism aur Conflict Theory — ke uthaye gaye sawalaat aur bhi ahem ho rahe hain. Kya Structural Functionalism theek hai, jo ye kehti hai ke similarities hone ki wajah se society mein cooperation badhta hai? Ya phir Conflict Theory theek hai, jo ye kehti hai ke culture humein taqseem karta hai aur society ke kuch logon ko doosre logon ki nisbat zyada ahmiyat deta hai? Aakhir mein dono hi apni jagah theek hain. Society ke andar sochne samajhne aur jeene ke tareeqe yaqeenan mukhtalif rahenge, lekin phir bhi culture wo fabric hai jo darasal poori society ko aapas mein jode rakhta hai.",
        "zoom_tier": "Tier 2 (1.18x) -> Tier 3 (1.32x on 'Culture wo fabric hai')",
        "graphic_cue": "Synthesis Banner: 'COOPERATION vs DIVISION -> CULTURE IS THE FABRIC THAT BINDS SOCIETY'",
        "transition_out": "Diagonal Stripe Wipe (0.45s)",
        "sfx_cue": "Whoosh (-16 dBFS)",
    },
    {
        "beat_id": "B21",
        "section": "11 · Recap & Outro",
        "title": "Episode Recap & Subscribe CTA",
        "clip": "IMG_6801",
        "keep_indices": [197, 198, 201, 203, 204, 205, 207, 208, 209, 210],
        "dropped_notes": "Dropped #199 breath, #200 & #202 & #206 false starts, #211-212 ('Thank you / Shukriya bhai' off-mic).",
        "spoken_roman": "Aaj humne culture ke mukhtalif aqsaam ke baare mein seekha aur humne baat ki Low Culture aur High Culture ki. Humne culture ko subcultures mein taqseem karne ke mukhtalif tareeqon ke baare mein dekha. Humne culture ko dekhne ke mukhtalif nazariyat — Ethnocentrism aur Multiculturalism — ki baat ki. Humne countercultures ke role ki baat ki aur ye explore kiya ke kaise cultural change aati hai. Aakhir mein humne Structural Functionalism aur Conflict Theory se dekha ke society ke liye culture ka kya matlab hai. Subscribe karna mat bhooliyega!",
        "zoom_tier": "Tier 1 (1.00x Wide) -> Tier 2 (1.18x on Subscribe CTA)",
        "graphic_cue": "Recap Checklist Card + End Card Lockup (HyperFrames/Remotion): Coral 'SOCIOLOGY' Ribbon + Navy Banner + 'SUBSCRIBE' Pill CTA",
        "transition_out": "Fade to End Card",
        "sfx_cue": "Outro Pop (-17 dBFS)",
    },
]


def main():
    beats_out = []
    cum_time = 0.0
    total_raw = 344.02 + 942.97 + 1219.00
    total_kept_speech = 0.0
    total_segments = 0

    for b in BEATS_SPEC:
        ivs = get_intervals(b["clip"], b["keep_indices"])
        # Merge adjacent intervals if gap <= 0.18s to avoid unnecessary micro-cuts
        merged = []
        for iv in ivs:
            if merged and iv["start"] - merged[-1]["end"] <= 0.18:
                merged[-1]["end"] = iv["end"]
                merged[-1]["dur"] = round(merged[-1]["end"] - merged[-1]["start"], 3)
                merged[-1]["indices"].append(iv["idx"])
            else:
                merged.append({
                    "start": iv["start"],
                    "end": iv["end"],
                    "dur": iv["dur"],
                    "indices": [iv["idx"]],
                })

        beat_dur = round(sum(m["dur"] for m in merged), 3)
        wipe_pad = 0.45 if "Diagonal Stripe Wipe" in b["transition_out"] else 0.0
        out_start = round(cum_time, 3)
        out_end = round(cum_time + beat_dur, 3)
        cum_time = round(out_end + wipe_pad, 3)
        total_kept_speech += beat_dur
        total_segments += len(merged)

        beats_out.append({
            **b,
            "merged_clips": merged,
            "cut_count": len(merged),
            "duration": beat_dur,
            "out_start": out_start,
            "out_end": out_end,
            "src_span": f"{merged[0]['start']:.2f}s -> {merged[-1]['end']:.2f}s",
        })

    edl = {
        "project": "Cultures_Subcultures_Countercultures",
        "title": "Cultures, Subcultures & Countercultures (Crash Course Sociology — Urdu)",
        "raw_total_sec": round(total_raw, 2),
        "edited_total_sec": round(cum_time, 2),
        "kept_speech_sec": round(total_kept_speech, 2),
        "total_cuts": total_segments,
        "target_spec": {
            "resolution": "1920x1080",
            "fps": 30,
            "audio_lufs": -14.0,
            "caption_mode": "Concept cards & keyword callouts only (Crash Course style)",
            "music": "None (clean A-roll + subtle SFX)",
        },
        "beats": beats_out,
    }

    out_path = os.path.join(PROJECT_ROOT, ".cache", "edl_cultures.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(edl, f, ensure_ascii=False, indent=2)

    print(f"EDL saved: {len(beats_out)} beats, {total_segments} clean clips")
    print(f"Raw duration: {total_raw:.1f}s ({total_raw/60:.2f}m) -> Edited: {cum_time:.1f}s ({cum_time/60:.2f}m)")
    for b in beats_out:
        print(f"  {b['beat_id']} [{b['out_start']:6.2f}->{b['out_end']:6.2f}] ({b['duration']:5.2f}s, {b['cut_count']:2d} cuts) | {b['clip']} | {b['title']}")


if __name__ == "__main__":
    main()
