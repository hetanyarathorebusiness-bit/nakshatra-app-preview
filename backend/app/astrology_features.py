"""Traditional Ashtakoota matching and chart-based guidance.

The selected scoring tables follow the Muhurta Chintamani / Bharatiya Jyotish
variant documented in the source notes. Regional traditions differ; scores
are cultural indicators, not a relationship verdict.
"""
from datetime import datetime, timezone
import swisseph as swe

SIGNS = ["Aries","Taurus","Gemini","Cancer","Leo","Virgo","Libra","Scorpio","Sagittarius","Capricorn","Aquarius","Pisces"]
HOUSE_ORDINALS_HI = {1:"पहले",2:"दूसरे",3:"तीसरे",4:"चौथे",5:"पाँचवें",6:"छठे",7:"सातवें",8:"आठवें",9:"नौवें",10:"दसवें",11:"ग्यारहवें",12:"बारहवें"}
SIGN_LORDS = ["Mars","Venus","Mercury","Moon","Sun","Mercury","Venus","Mars","Jupiter","Saturn","Saturn","Jupiter"]
VARNA = ["Kshatriya","Vaishya","Shudra","Brahmin","Kshatriya","Vaishya","Shudra","Brahmin","Kshatriya","Vaishya","Shudra","Brahmin"]
VARNA_RANK = {"Shudra":0,"Vaishya":1,"Kshatriya":2,"Brahmin":3}
VASHYA = ["Chatushpada","Chatushpada","Dvipada","Jalachara","Chatushpada","Dvipada","Dvipada","Keeta","Chatushpada","Jalachara","Jalachara","Jalachara"]
VASHYA_TABLE = {
 "Dvipada":{"Dvipada":2,"Chatushpada":0.5,"Jalachara":0.5,"Keeta":1},
 "Chatushpada":{"Dvipada":0.5,"Chatushpada":2,"Jalachara":2,"Keeta":2},
 "Jalachara":{"Dvipada":0.5,"Chatushpada":2,"Jalachara":2,"Keeta":2},
 "Keeta":{"Dvipada":1,"Chatushpada":2,"Jalachara":2,"Keeta":2}
}
NAK_GANA = [
 "Deva","Manushya","Rakshasa","Manushya","Deva","Manushya","Deva","Deva","Rakshasa",
 "Rakshasa","Manushya","Manushya","Deva","Rakshasa","Deva","Rakshasa","Deva","Rakshasa",
 "Rakshasa","Manushya","Manushya","Deva","Rakshasa","Rakshasa","Manushya","Manushya","Deva"
]
GANA_TABLE = {
 "Deva":{"Deva":6,"Manushya":5,"Rakshasa":1},
 "Manushya":{"Deva":6,"Manushya":6,"Rakshasa":0},
 "Rakshasa":{"Deva":0,"Manushya":0,"Rakshasa":6}
}
NAK_YONI = [
 "Horse","Elephant","Sheep","Serpent","Serpent","Dog","Cat","Sheep","Cat",
 "Rat","Rat","Cow","Buffalo","Tiger","Buffalo","Tiger","Deer","Deer",
 "Dog","Monkey","Mongoose","Monkey","Lion","Horse","Lion","Cow","Elephant"
]
YONI_ORDER = ["Horse","Elephant","Sheep","Serpent","Dog","Cat","Rat","Cow","Buffalo","Tiger","Deer","Monkey","Mongoose","Lion"]
YONI_MATRIX = [
[4,2,3,2,2,3,3,3,0,1,3,2,2,1],
[2,4,3,2,2,3,3,3,3,2,2,2,2,0],
[3,3,4,3,2,3,1,3,3,1,3,0,3,1],
[2,2,3,4,2,2,1,1,2,2,2,2,0,2],
[2,2,2,2,4,1,1,2,2,1,0,2,2,1],
[2,2,3,2,1,4,0,2,2,1,2,2,2,2],
[2,2,2,1,1,0,4,2,2,2,2,2,2,1],
[3,2,3,1,2,2,2,4,3,0,3,2,3,1],
[0,3,3,2,2,2,2,3,4,1,2,2,2,3],
[1,2,1,2,1,1,2,0,1,4,2,1,2,2],
[3,2,3,2,0,2,2,3,2,1,4,2,2,2],
[2,3,0,2,2,2,2,2,2,1,2,4,2,3],
[2,2,3,0,2,2,2,3,2,2,2,2,4,2],
[1,0,1,2,1,2,1,1,3,2,2,2,2,4]
]
# Correct traditional Nadi group sequence, explicitly enumerated by star.
NADI = [
 "Adi","Madhya","Antya","Antya","Madhya","Adi","Adi","Madhya","Antya",
 "Antya","Madhya","Adi","Adi","Madhya","Antya","Antya","Madhya","Adi",
 "Adi","Madhya","Antya","Antya","Madhya","Adi","Adi","Madhya","Antya"
]
FRIEND = {
 "Sun":{"Moon","Mars","Jupiter"},"Moon":{"Sun","Mercury"},"Mars":{"Sun","Moon","Jupiter"},
 "Mercury":{"Sun","Venus"},"Jupiter":{"Sun","Moon","Mars"},"Venus":{"Mercury","Saturn"},
 "Saturn":{"Mercury","Venus"}
}
ENEMY = {
 "Sun":{"Venus","Saturn"},"Moon":set(),"Mars":{"Mercury"},"Mercury":{"Moon"},
 "Jupiter":{"Mercury","Venus"},"Venus":{"Sun","Moon"},"Saturn":{"Sun","Moon","Mars"}
}
REMEDY_BY_PLANET = {
 "Sun":("Surya","Offer water to the rising Sun if this is part of your tradition; build a steady morning routine."),
 "Moon":("Chandra","Keep regular sleep, spend quiet time with family, and practice a calming evening routine."),
 "Mars":("Mangal","Channel energy into disciplined exercise and selfless service."),
 "Mercury":("Budha","Study, journal, communicate truthfully and help students."),
 "Jupiter":("Guru","Devote time to learning, teaching, gratitude and charitable support for education."),
 "Venus":("Shukra","Cultivate respectful relationships, art, cleanliness and generosity."),
 "Saturn":("Shani","Practice patience, consistent work and service to elderly or disadvantaged people."),
 "Rahu":("Rahu","Reduce impulsive decisions, keep routines and seek clarity before major commitments."),
 "Ketu":("Ketu","Practice meditation, focused study and quiet service.")
}

def _nak_index(p):
    return int(p.get("nakshatra_index") or 0) - 1

def _sign_index(p):
    if p.get("sign_index") is not None: return int(p["sign_index"]) % 12
    sign=p.get("sign")
    if sign not in SIGNS: raise ValueError("Moon sign is missing from the chart.")
    return SIGNS.index(sign)

def _tara(from_nak, to_nak):
    count=((to_nak-from_nak)%27)+1
    remainder=count%9 or 9
    return 0 if remainder in (3,5,7) else 1.5

def _graha_maitri(a,b):
    if a==b: return 5
    a_friend=b in FRIEND.get(a,set()); a_enemy=b in ENEMY.get(a,set())
    b_friend=a in FRIEND.get(b,set()); b_enemy=a in ENEMY.get(b,set())
    if a_friend and b_friend: return 5
    if (a_friend and not b_friend and not b_enemy) or (b_friend and not a_friend and not a_enemy): return 4
    if not a_friend and not a_enemy and not b_friend and not b_enemy: return 3
    if (a_friend and b_enemy) or (b_friend and a_enemy): return 1
    if (not a_friend and not a_enemy and b_enemy) or (not b_friend and not b_enemy and a_enemy): return 0.5
    return 0

def _manglik(chart):
    p=chart.get("planets",{})
    mars=p.get("Mars",{})
    house=mars.get("whole_sign_house")
    moon_house=None
    moon=p.get("Moon",{})
    if moon.get("sign") in SIGNS and mars.get("sign") in SIGNS:
        moon_house=((SIGNS.index(mars["sign"])-SIGNS.index(moon["sign"]))%12)+1
    venus_house=None
    venus=p.get("Venus",{})
    if venus.get("sign") in SIGNS and mars.get("sign") in SIGNS:
        venus_house=((SIGNS.index(mars["sign"])-SIGNS.index(venus["sign"]))%12)+1
    sensitive={1,2,4,7,8,12}
    return {"from_lagna":house in sensitive if house is not None else None,
            "from_moon":moon_house in sensitive if moon_house is not None else None,
            "from_venus":venus_house in sensitive if venus_house is not None else None,
            "mars_house_from_lagna":house,
            "note":"A basic Kuja/Manglik placement screen only. Regional rules, aspects, sign dignity and cancellation conditions are not calculated."}

def horoscope(chart):
    planets=chart.get("planets",{})
    moon=planets.get("Moon",{})
    lagna=chart.get("lagna_details",{})
    dasha=chart.get("vimshottari_dasha",{})
    themes=[]
    for name in ("Sun","Moon","Jupiter","Saturn","Mercury","Venus","Mars","Rahu","Ketu"):
        p=planets.get(name,{})
        if p:
            themes.append({"planet":name,"sign":p.get("sign"),"house":p.get("whole_sign_house"),"nakshatra":p.get("nakshatra"),"retrograde":p.get("retrograde",False)})
    now=datetime.now(timezone.utc)
    dasha=chart.get("vimshottari_dasha",{})
    active_md=None
    active_ad=None
    for md in dasha.get("mahadashas",[]):
        try:
            md_start=datetime.fromisoformat(md["start"]).astimezone(timezone.utc)
            md_end=datetime.fromisoformat(md["end"]).astimezone(timezone.utc)
        except (KeyError,ValueError,TypeError):
            continue
        if md_start <= now < md_end:
            active_md=md
            for ad in md.get("antardashas",[]):
                try:
                    ad_start=datetime.fromisoformat(ad["start"]).astimezone(timezone.utc)
                    ad_end=datetime.fromisoformat(ad["end"]).astimezone(timezone.utc)
                except (KeyError,ValueError,TypeError):
                    continue
                if ad_start <= now < ad_end:
                    active_ad=ad
                    break
            break
    swe.set_sid_mode(swe.SIDM_LAHIRI)
    jd=swe.julday(now.year,now.month,now.day,now.hour+now.minute/60+now.second/3600)
    body_ids={"Sun":swe.SUN,"Moon":swe.MOON,"Mars":swe.MARS,"Mercury":swe.MERCURY,"Jupiter":swe.JUPITER,"Venus":swe.VENUS,"Saturn":swe.SATURN,"Rahu":swe.MEAN_NODE}
    transits={}
    for body,body_id in body_ids.items():
        position=swe.calc_ut(jd,body_id,swe.FLG_SWIEPH|swe.FLG_SIDEREAL|swe.FLG_SPEED)[0]
        transit_sign=int((position[0]%360)//30)
        natal_lagna=lagna.get("sign")
        natal_moon=moon.get("sign")
        transits[body]={"sign":SIGNS[transit_sign],"longitude":round(position[0]%360,5),"retrograde":position[3]<0,
          "house_from_lagna":((transit_sign-SIGNS.index(natal_lagna))%12)+1 if natal_lagna in SIGNS else None,
          "house_from_moon":((transit_sign-SIGNS.index(natal_moon))%12)+1 if natal_moon in SIGNS else None}
    if "Rahu" in transits:
        transits["Ketu"]={**transits["Rahu"],"longitude":round((transits["Rahu"]["longitude"]+180)%360,5),"sign":SIGNS[int(((transits["Rahu"]["longitude"]+180)%360)//30)]}
    house_topics={1:"identity and initiative",2:"resources, speech and values",3:"communication and effort",4:"home and emotional foundations",5:"learning and creativity",6:"work routines and service",7:"partnerships and agreements",8:"change and shared responsibilities",9:"beliefs and higher learning",10:"career and public responsibility",11:"networks and long-term goals",12:"rest, retreat and expenses"}
    house_topics_hi={1:"व्यक्तित्व और पहल",2:"संसाधन, वाणी और मूल्य",3:"संवाद और प्रयास",4:"घर और भावनात्मक आधार",5:"सीखना और रचनात्मकता",6:"काम की दिनचर्या और सेवा",7:"साझेदारी और समझौते",8:"परिवर्तन और साझा जिम्मेदारियाँ",9:"मान्यताएँ और उच्च शिक्षा",10:"करियर और सार्वजनिक जिम्मेदारी",11:"संपर्क और दीर्घकालिक लक्ष्य",12:"विश्राम, एकांत और खर्च"}
    planet_topics={"Sun":"purpose, confidence and leadership","Moon":"emotional rhythms and belonging","Mars":"initiative, energy and assertiveness","Mercury":"learning and communication","Jupiter":"growth, guidance and meaning","Venus":"relationships, harmony and creativity","Saturn":"structure, patience and responsibility","Rahu":"ambition and unfamiliar experiences","Ketu":"detachment and focused reflection"}
    planet_topics_hi={"Sun":"उद्देश्य, आत्मविश्वास और नेतृत्व","Moon":"भावनात्मक लय और अपनापन","Mars":"पहल, ऊर्जा और साहसपूर्ण व्यवहार","Mercury":"सीखना और संवाद","Jupiter":"विकास, मार्गदर्शन और अर्थ","Venus":"रिश्ते, सामंजस्य और रचनात्मकता","Saturn":"अनुशासन, धैर्य और जिम्मेदारी","Rahu":"महत्वाकांक्षा और नए अनुभव","Ketu":"वैराग्य और एकाग्र चिंतन"}
    transit_interpretations=[]
    for name, transit in transits.items():
        house=transit.get("house_from_lagna")
        if house is None: continue
        focus=house_topics.get(house,"a life area")
        theme=planet_topics.get(name,"a planetary theme")
        transit_interpretations.append({"planet":name,"house_from_lagna":house,"focus":focus,"focus_hi":{1:"व्यक्तित्व",2:"परिवार और संसाधन",3:"संवाद और प्रयास",4:"घर और भावनात्मक आधार",5:"सीखना और रचनात्मकता",6:"काम और दिनचर्या",7:"साझेदारी",8:"परिवर्तन और साझा संसाधन",9:"मान्यताएँ और उच्च शिक्षा",10:"करियर और जिम्मेदारी",11:"संपर्क और लक्ष्य",12:"विश्राम और खर्च"}.get(house,"जीवन का क्षेत्र"),"theme":theme,
          "explanation":f"Traditional transit reading: {name} moving through house {house} brings attention to {focus}, viewed through themes of {theme}. This is a symbolic lens, not an event prediction.",
          "explanation_hi":f"पारंपरिक गोचर-पठन में {_hi_term(name)} का {HOUSE_ORDINALS_HI.get(house, 'अज्ञात')} भाव से गुजरना {house_topics_hi.get(house, 'जीवन के एक क्षेत्र')} पर ध्यान दिलाता है। इसे {planet_topics_hi.get(name, 'ग्रह के पारंपरिक संकेत')} के संदर्भ में देखा जाता है। यह प्रतीकात्मक संदर्भ है, घटना की भविष्यवाणी नहीं।"})
    return {
      "title":"Your chart-based overview",
      "moon_sign":moon.get("sign"),"moon_nakshatra":moon.get("nakshatra"),
      "lagna":lagna.get("sign"),"themes":themes,
      "dasha_at_birth":dasha.get("mahadasha_at_birth"),
      "running_dasha":{"mahadasha":active_md.get("lord") if active_md else None,"antardasha":active_ad.get("lord") if active_ad else None,"mahadasha_end":active_md.get("end") if active_md else None,"antardasha_end":active_ad.get("end") if active_ad else None},
      "current_transits":transits,"transit_interpretations":transit_interpretations,"transit_as_of_utc":now.isoformat(),
      "interpretation":"Traditional Vedic themes are offered as reflection, not certain predictions. Transits are current sidereal geocentric sign placements; this summary does not yet calculate transit aspects, gochara rules, or event-specific timing.","interpretation_hi":"पारंपरिक वैदिक संकेत आत्मचिंतन के लिए हैं, निश्चित भविष्यवाणी नहीं। गोचर वर्तमान निरयन ग्रह-स्थितियों पर आधारित हैं; इसमें अभी ग्रह-दृष्टि, विस्तृत गोचर नियम या किसी घटना का निश्चित समय शामिल नहीं है।",
      "guidance":["Use the chart as a reflective framework, not as a substitute for your own judgment.","Timing forecasts require a validated running dasha and transit calculation.","Turn any insight into a practical step you can evaluate in real life."]
    }

def _hi_term(value):
    terms={"Sun":"सूर्य","Moon":"चंद्रमा","Mars":"मंगल","Mercury":"बुध","Jupiter":"गुरु","Venus":"शुक्र","Saturn":"शनि","Rahu":"राहु","Ketu":"केतु",
      "Aries":"मेष","Taurus":"वृषभ","Gemini":"मिथुन","Cancer":"कर्क","Leo":"सिंह","Virgo":"कन्या","Libra":"तुला","Scorpio":"वृश्चिक","Sagittarius":"धनु","Capricorn":"मकर","Aquarius":"कुंभ","Pisces":"मीन",
      "Kshatriya":"क्षत्रिय","Vaishya":"वैश्य","Shudra":"शूद्र","Brahmin":"ब्राह्मण","Chatushpada":"चतुष्पद","Dvipada":"द्विपद","Jalachara":"जलचर","Keeta":"कीट",
      "Horse":"घोड़ा","Elephant":"हाथी","Sheep":"भेड़","Serpent":"सर्प","Dog":"कुत्ता","Cat":"बिल्ली","Rat":"चूहा","Cow":"गाय","Buffalo":"भैंस","Tiger":"बाघ","Deer":"हिरण","Monkey":"बंदर","Mongoose":"नेवला","Lion":"सिंह",
      "Deva":"देव","Manushya":"मनुष्य","Rakshasa":"राक्षस","Adi":"आदि","Madhya":"मध्य","Antya":"अंत्य"}
    return terms.get(value,value)

def compatibility(chart_a, chart_b, person_a_role="groom"):
    a=chart_a.get("planets",{}).get("Moon",{})
    b=chart_b.get("planets",{}).get("Moon",{})
    na,nb=_nak_index(a),_nak_index(b)
    ra,rb=_sign_index(a),_sign_index(b)
    if not (0<=na<27 and 0<=nb<27): raise ValueError("Both charts need a valid Moon nakshatra index.")
    # Ashtakoota tables are directional in the traditional groom/bride presentation.
    groom_nak,bride_nak=(na,nb) if person_a_role=="groom" else (nb,na)
    groom_sign,bride_sign=(ra,rb) if person_a_role=="groom" else (rb,ra)
    groom_lord,bride_lord=SIGN_LORDS[groom_sign],SIGN_LORDS[bride_sign]
    groom_varna,bride_varna=VARNA[groom_sign],VARNA[bride_sign]
    varna_score=1 if VARNA_RANK[groom_varna]>=VARNA_RANK[bride_varna] else 0
    vashya_score=VASHYA_TABLE[VASHYA[bride_sign]][VASHYA[groom_sign]]
    tara_score=round(_tara(bride_nak,groom_nak)+_tara(groom_nak,bride_nak),1)
    yoni_a,yoni_b=NAK_YONI[groom_nak],NAK_YONI[bride_nak]
    yoni_score=YONI_MATRIX[YONI_ORDER.index(yoni_b)][YONI_ORDER.index(yoni_a)]
    maitri_score=_graha_maitri(bride_lord,groom_lord)
    gana_a,gana_b=NAK_GANA[groom_nak],NAK_GANA[bride_nak]
    gana_score=GANA_TABLE[gana_b][gana_a]
    distance=(groom_sign-bride_sign)%12
    bhakoot_score=0 if distance in (1,4,5,7,8,11) else 7
    nadi_a,nadi_b=NADI[groom_nak],NADI[bride_nak]
    nadi_score=0 if nadi_a==nadi_b else 8
    factors=[
      {"name":"Varna","score":varna_score,"maximum":1,"details":f"{groom_varna} / {bride_varna}","details_hi":f"{_hi_term(groom_varna)} / {_hi_term(bride_varna)}","meaning":"Traditional sign-based Varna comparison. It is a cultural scoring convention, not a measure of a person's worth, education or social status.","meaning_hi":"परंपरागत राशि-आधारित वर्ण तुलना। यह सांस्कृतिक गणना-पद्धति है, किसी व्यक्ति के मूल्य, शिक्षा या सामाजिक स्थिति का माप नहीं।","meaning_hi":"राशि-आधारित पारंपरिक वर्ण तुलना। यह सांस्कृतिक गणना-पद्धति है, किसी व्यक्ति के मूल्य, शिक्षा या सामाजिक स्थिति का माप नहीं।"},
      {"name":"Vashya","score":vashya_score,"maximum":2,"details":f"{VASHYA[groom_sign]} / {VASHYA[bride_sign]}","details_hi":f"{_hi_term(VASHYA[groom_sign])} / {_hi_term(VASHYA[bride_sign])}","meaning":"Traditional sign-category comparison associated with mutual influence and cooperation. The category tables vary by lineage.","meaning_hi":"आपसी प्रभाव और सहयोग से जुड़ी पारंपरिक राशि-वर्ग तुलना। वर्गों की तालिकाएँ परंपरा के अनुसार बदल सकती हैं।","meaning_hi":"आपसी प्रभाव और सहयोग से जुड़ी पारंपरिक राशि-वर्ग तुलना। इसकी श्रेणियाँ अलग-अलग परंपराओं में बदल सकती हैं।"},
      {"name":"Tara (Dina)","score":tara_score,"maximum":3,"details":"Two-way birth-star distance.","details_hi":"दोनों दिशाओं में जन्म नक्षत्रों की दूरी","meaning":"Compares the counted distance between the two birth Nakshatras in both directions under a nine-part cycle.","meaning_hi":"दोनों जन्म नक्षत्रों के बीच की दूरी को नौ-भागीय चक्र में दोनों दिशाओं से देखता है।","meaning_hi":"नौ भागों के चक्र के अनुसार दोनों जन्म नक्षत्रों के बीच की दूरी को दोनों दिशाओं में देखता है।"},
      {"name":"Yoni","score":yoni_score,"maximum":4,"details":f"{yoni_a} / {yoni_b}","details_hi":f"{_hi_term(yoni_a)} / {_hi_term(yoni_b)}","meaning":"A symbolic animal-category comparison traditionally associated with temperament and intimacy; it is not a literal compatibility test.","meaning_hi":"स्वभाव और निकटता से जोड़ी जाने वाली प्रतीकात्मक पशु-वर्ग तुलना; यह वास्तविक अनुकूलता की वैज्ञानिक जाँच नहीं है।","meaning_hi":"स्वभाव और निकटता से जुड़ी प्रतीकात्मक पशु-श्रेणी तुलना; यह वास्तविक संबंधों की सीधी परीक्षा नहीं है।"},
      {"name":"Graha Maitri","score":maitri_score,"maximum":5,"details":f"{groom_lord} / {bride_lord}","details_hi":f"{_hi_term(groom_lord)} / {_hi_term(bride_lord)}","meaning":"Compares the traditional relationship between the lords of the two Moon signs.","meaning_hi":"दोनों चंद्र राशियों के स्वामियों के पारंपरिक पारस्परिक संबंध की तुलना करता है।","meaning_hi":"दोनों चंद्र राशियों के स्वामियों के पारंपरिक मैत्री-संबंध की तुलना।"},
      {"name":"Gana","score":gana_score,"maximum":6,"details":f"{gana_a} / {gana_b}","details_hi":f"{_hi_term(gana_a)} / {_hi_term(gana_b)}","meaning":"Compares the Deva, Manushya and Rakshasa Nakshatra groupings in one selected traditional table.","meaning_hi":"चुनी गई पारंपरिक तालिका में देव, मनुष्य और राक्षस नक्षत्र-वर्गों की तुलना करता है।","meaning_hi":"चुनी गई पारंपरिक तालिका के अनुसार देव, मनुष्य और राक्षस नक्षत्र-गणों की तुलना।"},
      {"name":"Bhakoot","score":bhakoot_score,"maximum":7,"details":f"{SIGNS[bride_sign]} / {SIGNS[groom_sign]}","details_hi":f"{_hi_term(SIGNS[bride_sign])} / {_hi_term(SIGNS[groom_sign])}","meaning":"Uses the relative distance between the two Moon signs. Traditional cancellation rules can alter how a zero score is interpreted.","meaning_hi":"दोनों चंद्र राशियों के बीच की सापेक्ष दूरी देखता है। पारंपरिक अपवाद नियम शून्य अंक की व्याख्या बदल सकते हैं।","meaning_hi":"दोनों चंद्र राशियों के बीच की दूरी पर आधारित है। पारंपरिक अपवाद नियम शून्य अंक की व्याख्या बदल सकते हैं।"},
      {"name":"Nadi","score":nadi_score,"maximum":8,"details":f"{nadi_a} / {nadi_b}","details_hi":f"{_hi_term(nadi_a)} / {_hi_term(nadi_b)}","meaning":"Compares the Adi, Madhya and Antya Nakshatra groupings. Regional exception rules require a fuller review.","meaning_hi":"आदि, मध्य और अंत्य नक्षत्र-वर्गों की तुलना करता है। क्षेत्रीय अपवादों की अलग से जाँच आवश्यक है।","meaning_hi":"आदि, मध्य और अंत्य नक्षत्र समूहों की तुलना। क्षेत्रीय अपवादों के लिए विस्तृत समीक्षा आवश्यक है।"}
    ]
    total=round(sum(x["score"] for x in factors),1)
    same_sign=ra==rb; same_nak=na==nb
    same_pada=a.get("pada")==b.get("pada")
    rasi_lords_mutual = groom_lord == bride_lord or (
        groom_lord in FRIEND.get(bride_lord, set())
        and bride_lord in FRIEND.get(groom_lord, set())
    )
    groom_moon = a if person_a_role == "groom" else b
    bride_moon = b if person_a_role == "groom" else a
    groom_navamsa = groom_moon.get("navamsa", {}).get("sign")
    bride_navamsa = bride_moon.get("navamsa", {}).get("sign")
    navamsa_lords_mutual = False
    if groom_navamsa in SIGNS and bride_navamsa in SIGNS:
        groom_navamsa_lord = SIGN_LORDS[SIGNS.index(groom_navamsa)]
        bride_navamsa_lord = SIGN_LORDS[SIGNS.index(bride_navamsa)]
        navamsa_lords_mutual = groom_navamsa_lord == bride_navamsa_lord or (
            groom_navamsa_lord in FRIEND.get(bride_navamsa_lord, set())
            and bride_navamsa_lord in FRIEND.get(groom_navamsa_lord, set())
        )
    bhakoot_cancel = bhakoot_score == 0 and rasi_lords_mutual and nadi_score > 0
    same_sign_different_nak = same_sign and not same_nak
    same_nak_different_sign = same_nak and not same_sign
    same_nak_same_sign_different_pada = same_nak and same_sign and not same_pada
    nadi_cancel = nadi_score == 0 and (
        same_sign_different_nak or same_nak_different_sign or same_nak_same_sign_different_pada
    )
    # Muhurta Chintamani also lists Gana exceptions for the same-sign /
    # different-star, same-star / different-sign, and same-star / same-sign /
    # different-pada cases, or when both Rasi and Navamsa lords are mutual friends.
    gana_cancel = gana_score < 6 and (
        same_sign_different_nak or same_nak_different_sign
        or same_nak_same_sign_different_pada
        or (rasi_lords_mutual and navamsa_lords_mutual)
    )
    exceptions=[]
    if bhakoot_cancel: exceptions.append("A traditional Bhakoot exception may apply because the sign lords are identical or mutual friends and Nadi is not the same. Verify with the chosen lineage.")
    if nadi_cancel: exceptions.append("A traditional Nadi exception may apply based on sign, nakshatra or pada difference. Verify with the chosen lineage.")
    if gana_cancel: exceptions.append("A traditional Gana exception may apply based on matching sign/star conditions or friendly Rasi and Navamsa lords. It does not change the numeric score; verify with the chosen lineage.")
    if not exceptions: exceptions.append("No listed Bhakoot, Nadi or Gana exception was identified by this selected rule set.")
    manglik_a,manglik_b=_manglik(chart_a),_manglik(chart_b)
    return {
      "method":"Ashtakoota / 36-guna Milan — Muhurta Chintamani table variant",
      "orientation":{"person_a_role":person_a_role,"person_b_role":"bride" if person_a_role=="groom" else "groom","note":"Varna and Gana are directional in this traditional presentation. Swap roles to see the alternate orientation."},
      "score":total,"maximum":36,"factors":factors,
      "person_a":{"moon_sign":a.get("sign"),"nakshatra":a.get("nakshatra"),"pada":a.get("pada")},
      "person_b":{"moon_sign":b.get("sign"),"nakshatra":b.get("nakshatra"),"pada":b.get("pada")},
      "dosha_indicators":{"bhakoot":bhakoot_score==0,"nadi":nadi_score==0,"gana":gana_score<6,"gana_cancelled":gana_cancel,"manglik_person_a":manglik_a,"manglik_person_b":manglik_b},
      "traditional_exceptions":exceptions,
      "limitations":["Published traditions use differing Vashya/Yoni/Gana tables; this result declares one table variant rather than pretending all schools agree.","Mangal dosha here is only a basic Mars-house screen; cancellation, aspects and full chart synthesis are not included.","A guna score is not a verdict on a relationship. Communication, consent, values and lived compatibility matter."],
      "limitations_hi":["वश्य, योनि और गण की तालिकाएँ अलग-अलग परंपराओं में भिन्न हो सकती हैं; यहाँ एक घोषित तालिका-पद्धति अपनाई गई है।","यहाँ मंगल दोष केवल मंगल के भाव की प्रारंभिक जाँच है; दोष-भंग, दृष्टि और संपूर्ण कुंडली का संयुक्त विश्लेषण शामिल नहीं है।","गुण-अंक किसी रिश्ते का अंतिम निर्णय नहीं हैं। संवाद, सहमति, मूल्य और वास्तविक अनुकूलता महत्वपूर्ण हैं।"],
      "traditional_exceptions_hi":[("भकूट के लिए पारंपरिक अपवाद लागू हो सकता है; चुनी गई परंपरा के अनुसार पुष्टि करें।" if bhakoot_cancel else "चुने गए नियमों में भकूट अपवाद की पहचान नहीं हुई।"),("नाड़ी के लिए पारंपरिक अपवाद लागू हो सकता है; चुनी गई परंपरा के अनुसार पुष्टि करें।" if nadi_cancel else "चुने गए नियमों में नाड़ी अपवाद की पहचान नहीं हुई।"),("गण के लिए पारंपरिक अपवाद लागू हो सकता है; इससे कुल गुण-अंक नहीं बदलते। चुनी गई परंपरा के अनुसार पुष्टि करें।" if gana_cancel else "चुने गए नियमों में गण अपवाद की पहचान नहीं हुई।")]
    }

PRACTICE_HI = {
    "Sun":"यदि आपकी परंपरा में उचित हो तो उगते सूर्य को जल अर्पित करें; नियमित सुबह की दिनचर्या बनाएँ।",
    "Moon":"नियमित नींद रखें, परिवार के साथ शांत समय बिताएँ और शाम को मन शांत करने वाली दिनचर्या अपनाएँ।",
    "Mars":"अनुशासित व्यायाम और निःस्वार्थ सेवा के माध्यम से अपनी ऊर्जा का सकारात्मक उपयोग करें।",
    "Mercury":"अध्ययन करें, लिखकर विचार स्पष्ट करें, सच बोलें और विद्यार्थियों की सहायता करें।",
    "Jupiter":"सीखने, सिखाने, कृतज्ञता और शिक्षा-सहायता के लिए समय निकालें।",
    "Venus":"सम्मानजनक रिश्तों, कला, स्वच्छता और उदारता को जीवन में स्थान दें।",
    "Saturn":"धैर्य, नियमित कर्म और बुजुर्गों या वंचित लोगों की सेवा का अभ्यास करें।",
    "Rahu":"जल्दबाजी में निर्णय कम करें, नियमित दिनचर्या रखें और बड़े फैसलों से पहले स्पष्टता प्राप्त करें।",
    "Ketu":"ध्यान, एकाग्र अध्ययन और शांत सेवा का अभ्यास करें।"
}

def remedies(chart):
    planets=chart.get("planets",{})
    candidates=[]
    for name in ("Sun","Moon","Mars","Mercury","Jupiter","Venus","Saturn","Rahu","Ketu"):
        p=planets.get(name,{})
        if p.get("whole_sign_house") in (6,8,12): candidates.append((name,p.get("whole_sign_house")))
    fallback_used = not candidates
    if fallback_used: candidates=[("Saturn",None),("Moon",None)]
    out=[]
    options_en_by_planet = {
        "Sun": [
            ("Daily habit", "Set a steady morning routine and write down the three most important tasks for the day."),
            ("Weekly review", "Review your goals and responsibilities once a week; adjust them to fit your actual capacity."),
            ("Service", "Offer practical help to a student or share a useful skill without expecting anything in return."),
            ("Reflection", "When taking the lead, practise listening carefully and sharing credit with others."),
        ],
        "Moon": [
            ("Daily habit", "Keep sleep and meal times as regular as your circumstances allow."),
            ("Weekly check-in", "Make time for a calm conversation with a trusted friend or family member."),
            ("Breathwork", "If comfortable, spend five minutes noticing a slow, natural breath; stop if it feels uncomfortable."),
            ("Reflection", "Name the feeling you are experiencing before deciding how to respond."),
        ],
        "Mars": [
            ("Safe movement", "Choose regular physical activity that is appropriate for your health and ability."),
            ("Weekly practice", "Complete one postponed task through steady effort rather than rushing."),
            ("Service", "Help with a practical household or community task."),
            ("Pause before reacting", "Take a short pause before responding when frustrated or angry."),
        ],
        "Mercury": [
            ("Daily study", "Read about one useful topic and write down the main points in your own words."),
            ("Weekly learning", "Offer a student a little free help with a subject you understand."),
            ("Clear communication", "State important requests clearly and respectfully, and check that they were understood."),
            ("Information check", "Verify a message or claim before forwarding it to someone else."),
        ],
        "Jupiter": [
            ("Daily learning", "Set aside a little time for study, curiosity or a skill you want to develop."),
            ("Weekly teaching", "Share something useful you have learned with someone who wants to learn it."),
            ("Education service", "Support a learning activity, book exchange or library effort if practical."),
            ("Thoughtful advice", "Understand another person's circumstances before offering guidance."),
        ],
        "Venus": [
            ("Space and care", "Keep one part of your living or working space clean and pleasant."),
            ("Creative practice", "Make time for music, art or another creative activity you enjoy."),
            ("Relationships", "Prioritise respect, consent and clear communication in close relationships."),
            ("Spending reflection", "Review discretionary spending and choose what is genuinely useful to you."),
        ],
        "Saturn": [
            ("Consistent routine", "Choose one small task and complete it regularly at a realistic pace."),
            ("Weekly responsibility", "List pending responsibilities and finish them one at a time."),
            ("Practical service", "Offer respectful, practical help to an older person or someone who requests support."),
            ("Progress review", "Measure consistency and learning, not only speed or immediate results."),
        ],
        "Rahu": [
            ("Daily priorities", "Write down the few tasks that matter most before starting the day."),
            ("Decision check", "Before a major decision, compare the facts, risks and available alternatives."),
            ("Digital boundaries", "Set a reasonable limit for unnecessary scrolling or impulse purchases."),
            ("Fact-checking", "Avoid decisions driven by rumours, fear or pressure; verify important claims first."),
        ],
        "Ketu": [
            ("Quiet practice", "If it suits you, spend a few minutes in silence, meditation or focused study."),
            ("Weekly service", "Complete one helpful task without needing public recognition."),
            ("Simplify commitments", "Review possessions and commitments, and let go of what is no longer useful."),
            ("Stay connected", "If you feel withdrawn, consider reaching out to someone you trust."),
        ],
    }
    for name,house in candidates[:4]:
        deity,practice=REMEDY_BY_PLANET[name]
        options_by_planet = {
          "Sun":[("दैनिक आदत","सुबह निश्चित समय पर उठें और दिन के तीन मुख्य कार्य लिखें।"),("साप्ताहिक अभ्यास","रविवार को अपने लक्ष्य और जिम्मेदारियों की समीक्षा करें।"),("सेवा","किसी विद्यार्थी को पढ़ाई में मदद दें या ज्ञान साझा करें।"),("आत्मचिंतन","नेतृत्व करते समय सुनने और श्रेय बाँटने का अभ्यास करें।")],
          "Moon":[("दैनिक आदत","नींद और भोजन का नियमित समय रखें।"),("साप्ताहिक अभ्यास","परिवार या किसी भरोसेमंद व्यक्ति के साथ शांत बातचीत करें।"),("श्वास अभ्यास","पाँच मिनट धीमी, सहज श्वास पर ध्यान दें।"),("आत्मचिंतन","भावनात्मक प्रतिक्रिया से पहले अपनी भावना का नाम पहचानें।")],
          "Mars":[("दैनिक आदत","नियमित, सुरक्षित शारीरिक गतिविधि करें।"),("साप्ताहिक अभ्यास","किसी अधूरे काम को अनुशासन से पूरा करें।"),("सेवा","किसी सामुदायिक या घरेलू काम में हाथ बँटाएँ।"),("आत्मचिंतन","गुस्से में उत्तर देने से पहले थोड़ा विराम लें।")],
          "Mercury":[("दैनिक आदत","कुछ नया पढ़ें और मुख्य बातें लिखें।"),("साप्ताहिक अभ्यास","किसी विद्यार्थी को निःशुल्क पढ़ाई में मदद दें।"),("संवाद","महत्वपूर्ण बातों को स्पष्ट और विनम्र भाषा में कहें।"),("आत्मचिंतन","बिना जाँचे संदेश या जानकारी आगे न भेजें।")],
          "Jupiter":[("दैनिक आदत","हर दिन कुछ समय अध्ययन और सीखने को दें।"),("साप्ताहिक अभ्यास","किसी उपयोगी विषय का ज्ञान साझा करें।"),("सेवा","शिक्षा या पुस्तकालय से जुड़े कार्य में सहयोग दें।"),("आत्मचिंतन","सलाह देने से पहले सामने वाले की परिस्थिति समझें।")],
          "Venus":[("दैनिक आदत","अपने रहने और काम करने के स्थान को स्वच्छ रखें।"),("साप्ताहिक अभ्यास","संगीत, कला या रचनात्मक गतिविधि के लिए समय निकालें।"),("संबंध","रिश्तों में सम्मान, सहमति और स्पष्ट संवाद को प्राथमिकता दें।"),("आत्मचिंतन","दिखावे के खर्च के बजाय उपयोगी बजट बनाएँ।")],
          "Saturn":[("दैनिक आदत","छोटे काम समय पर और निरंतर करें।"),("साप्ताहिक अभ्यास","लंबित जिम्मेदारियों की सूची बनाकर एक-एक पूरा करें।"),("सेवा","बुजुर्गों या जरूरतमंदों की गरिमा बनाए रखते हुए मदद करें।"),("आत्मचिंतन","धीमी प्रगति को असफलता न मानें; नियमितता देखें।")],
          "Rahu":[("दैनिक आदत","दिन के कामों की प्राथमिकता लिखें।"),("साप्ताहिक अभ्यास","बड़े निर्णय से पहले तथ्य और विकल्प जाँचें।"),("डिजिटल संयम","अनावश्यक स्क्रॉलिंग और जल्दबाजी में खरीदारी सीमित करें।"),("आत्मचिंतन","अफवाह, भय या लालच पर आधारित निर्णय से बचें।")],
          "Ketu":[("दैनिक आदत","कुछ मिनट मौन, ध्यान या एकाग्र अध्ययन करें।"),("साप्ताहिक अभ्यास","किसी काम को बिना प्रशंसा की अपेक्षा के पूरा करें।"),("सरलीकरण","अनावश्यक वस्तुओं और प्रतिबद्धताओं की समीक्षा करें।"),("आत्मचिंतन","अलगाव महसूस हो तो भरोसेमंद व्यक्ति से संवाद करें।")]
        }
        options=options_by_planet.get(name,[])
        out.append({"planet":name,"traditional_association":deity,"house":house,"practice":practice,"practice_hi":PRACTICE_HI[name],"options":[{"title":t,"detail":d} for t,d in options_en_by_planet.get(name,[])],"options_hi":[{"title":t,"detail":d} for t,d in options]})
    return {"items":out,
      "safety":"These are optional cultural and reflective practices, not proven treatments or guaranteed remedies. No costly gemstones, rituals, fasting, medication changes or financial decisions are prescribed.",
      "safety_hi":"ये वैकल्पिक सांस्कृतिक और आत्मचिंतन संबंधी अभ्यास हैं; इन्हें प्रमाणित उपचार न मानें। इनके परिणाम की गारंटी नहीं है। महंगे रत्न, अनुष्ठान, उपवास या दवा में बदलाव सुझाए नहीं जाते।",
      "basis":("No planets were found in houses 6, 8 or 12, so the listed items are general low-risk reflective practices rather than chart-specific remedies." if fallback_used else "Suggestions are linked only to available placements in houses 6, 8 and 12. This is not a full Shadbala, dosha or remedy-strength assessment."),
      "basis_hi":("कुंडली में छठे, आठवें या बारहवें भाव में कोई ग्रह नहीं मिला; इसलिए ये सामान्य, कम जोखिम वाले आत्मचिंतन अभ्यास हैं, कुंडली-विशिष्ट उपाय नहीं।" if fallback_used else "ये संकेत केवल उपलब्ध कुंडली में छठे, आठवें और बारहवें भाव की ग्रह-स्थितियों से जुड़े हैं; यह पूर्ण षड्बल, दोष या उपाय-क्षमता का आकलन नहीं है।")}
