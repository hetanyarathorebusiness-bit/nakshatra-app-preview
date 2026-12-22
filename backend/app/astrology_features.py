"""Chart-grounded astrology features. Interpretations are traditional, not deterministic claims."""
from datetime import date
from .panchang import calculate_panchang

SIGNS = ["Aries","Taurus","Gemini","Cancer","Leo","Virgo","Libra","Scorpio","Sagittarius","Capricorn","Aquarius","Pisces"]
GUNA_MAX = {"varna":1,"vashya":2,"tara":3,"yoni":4,"graha_maitri":5,"gana":6,"bhakoot":7,"nadi":8}
NAK_LORDS = ["Ketu","Venus","Sun","Moon","Mars","Rahu","Jupiter","Saturn","Mercury"]
GANA = ["Deva","Manushya","Rakshasa","Manushya","Deva","Manushya","Deva","Rakshasa","Rakshasa","Rakshasa","Manushya","Deva","Deva","Rakshasa","Deva","Rakshasa","Deva","Rakshasa","Rakshasa","Manushya","Manushya","Deva","Rakshasa","Rakshasa","Manushya","Manushya","Deva"]
REMEDY_BY_PLANET = {
 "Sun":("Surya","Traditional practice: offer water to the rising Sun and keep a steady morning routine."),
 "Moon":("Chandra","Traditional practice: maintain regular sleep, spend quiet time with family, and practice a calming evening routine."),
 "Mars":("Mangal","Traditional practice: channel energy into disciplined exercise and selfless service."),
 "Mercury":("Budha","Traditional practice: study, journaling, truthful communication and helping students."),
 "Jupiter":("Guru","Traditional practice: devote time to learning, teaching, gratitude and charitable support for education."),
 "Venus":("Shukra","Traditional practice: cultivate respectful relationships, art, cleanliness and generosity."),
 "Saturn":("Shani","Traditional practice: practice patience, consistent work and service to elderly or disadvantaged people."),
 "Rahu":("Rahu","Traditional practice: reduce impulsive decisions, keep routines and seek clarity before major commitments."),
 "Ketu":("Ketu","Traditional practice: meditation, focused study and acts of quiet service.")
}

def horoscope(chart):
    planets=chart.get("planets",{})
    moon=planets.get("Moon",{})
    lagna=chart.get("lagna_details",{})
    dasha=chart.get("vimshottari_dasha",{})
    themes=[]
    for name in ("Sun","Moon","Jupiter","Saturn","Mercury","Venus","Mars"):
        p=planets.get(name,{})
        if p:
            themes.append({"planet":name,"sign":p.get("sign"),"house":p.get("whole_sign_house"),"nakshatra":p.get("nakshatra")})
    return {
      "title":"Your chart-based overview",
      "moon_sign":moon.get("sign"),"moon_nakshatra":moon.get("nakshatra"),
      "lagna":lagna.get("sign"),
      "themes":themes,
      "dasha_at_birth":dasha.get("mahadasha_at_birth"),
      "interpretation":"Traditional Vedic themes are offered as reflection, not certain predictions. House meanings depend on the stated whole-sign house convention. This summary does not calculate transits or a current running dasha.",
      "guidance":[
       "Use the chart as a reflective framework, not as a substitute for your own judgment.",
       "For timing questions, calculate and validate current planetary transits and running dasha before drawing conclusions.",
       "Turn any insight into a practical step you can evaluate in real life."
      ]
    }

def compatibility(chart_a, chart_b):
    a=chart_a.get("planets",{}).get("Moon",{})
    b=chart_b.get("planets",{}).get("Moon",{})
    na=int(a.get("nakshatra_index",0))-1
    nb=int(b.get("nakshatra_index",0))-1
    ra=int(a.get("sign_index",SIGNS.index(a.get("sign","Aries"))))
    rb=int(b.get("sign_index",SIGNS.index(b.get("sign","Aries"))))
    # This is a transparent preliminary scorecard, not a complete classical Ashtakoota engine.
    tara=((nb-na)%9 in (0,1,2,4,6,8)) + ((na-nb)%9 in (0,1,2,4,6,8))
    gana_a=GANA[na] if 0<=na<27 else "Unknown"
    gana_b=GANA[nb] if 0<=nb<27 else "Unknown"
    factors=[
      {"name":"Tara (star distance)","score":round(3*int(tara)/2,1),"maximum":3,"note":"Preliminary distance-based indicator."},
      {"name":"Gana (temperament)","score":6 if gana_a==gana_b else 3 if "Manushya" in (gana_a,gana_b) else 1,"maximum":6,"note":f"{gana_a} / {gana_b}; traditional category comparison."},
      {"name":"Moon-sign distance","score":7 if (rb-ra)%12 in (0,2,3,4,6,7,9,10) else 2,"maximum":7,"note":"Simplified sign-distance screen; not a full Bhakoot rule."}
    ]
    total=round(sum(x["score"] for x in factors),1)
    return {"method":"Preliminary compatibility indicators (not full Ashtakoota / 36-guna Milan)","score":total,"maximum":16,"factors":factors,
      "person_a":{"moon_sign":a.get("sign"),"nakshatra":a.get("nakshatra")},
      "person_b":{"moon_sign":b.get("sign"),"nakshatra":b.get("nakshatra")},
      "limitations":["No full Varna, Vashya, Yoni, Graha Maitri, Nadi or classical Bhakoot calculations yet.","Manglik analysis and cancellation rules are not included.","Compatibility is not a verdict on a relationship; communication, consent and shared values matter."]}

def remedies(chart):
    planets=chart.get("planets",{})
    # Select placements with traditionally challenging house emphasis as a conservative reflection prompt.
    candidates=[]
    for name in ("Sun","Moon","Mars","Mercury","Jupiter","Venus","Saturn","Rahu","Ketu"):
        p=planets.get(name,{})
        house=p.get("whole_sign_house")
        if house in (6,8,12):
            candidates.append((name,house))
    if not candidates:
        candidates=[("Saturn",None),("Moon",None)]
    out=[]
    for name,house in candidates[:4]:
        deity,practice=REMEDY_BY_PLANET[name]
        out.append({"planet":name,"traditional_association":deity,"house":house,"practice":practice})
    return {"items":out,"safety":"These are optional cultural or spiritual practices, not proven treatments or guaranteed ways to change outcomes. No gemstones, costly rituals, fasting, medication changes or financial decisions are prescribed.","basis":"Selected from chart placements in houses 6, 8 and 12 as reflection prompts only; this is not a complete shadbala, dosha or remedial-strength assessment."}
