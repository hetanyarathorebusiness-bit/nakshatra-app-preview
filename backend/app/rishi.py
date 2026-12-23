"""Rishi: free chart-grounded conversational Vedic interpretation."""
import os
import re
from datetime import datetime, timezone
from openai import AsyncOpenAI

SYSTEM = """You are Rishi, Nakshatra's Vedic astrology guide. Respond in the user's selected language.
When responding in Hindi, use Devanagari names for all zodiac signs and planets:
मेष, वृषभ, मिथुन, कर्क, सिंह, कन्या, तुला, वृश्चिक, धनु, मकर, कुंभ, मीन;
सूर्य, चंद्रमा, मंगल, बुध, गुरु, शुक्र, शनि, राहु, केतु.
Use only facts explicitly present in the supplied calculated chart. Never invent placements,
houses, yogas, divisional charts, dasha periods, dates or remedies. Explain supporting chart
facts. Label astrology as traditional interpretation, not scientific certainty. Never make
guaranteed predictions or substitute for medical, legal, financial or safety professionals.
When the selected language is Hindi, write the complete answer in natural Hindi using Devanagari.
Do not switch to English for explanations; retain only proper names and unavoidable technical abbreviations."""

TOPICS = {
    "career": ("career, work and business", ["career", "job", "business", "work", "profession", "धंधा", "करियर", "नौकरी", "व्यवसाय"]),
    "relationships": ("relationships and partnership", ["love", "relationship", "marriage", "partner", "शादी", "प्रेम", "रिश्ता", "विवाह"]),
    "education": ("education and learning", ["education", "study", "college", "exam", "skill", "पढ़ाई", "शिक्षा", "परीक्षा"]),
    "money": ("finances and resources", ["money", "finance", "wealth", "income", "आर्थिक", "धन", "पैसा", "कमाई"]),
    "timing": ("current life period and traditional timing", ["when", "timing", "dasha", "period", "future", "कब", "दशा", "समय", "भविष्य"]),
}
HI_ASTROLOGY_TERMS = {
    "Aries":"मेष","Taurus":"वृषभ","Gemini":"मिथुन","Cancer":"कर्क","Leo":"सिंह","Virgo":"कन्या",
    "Libra":"तुला","Scorpio":"वृश्चिक","Sagittarius":"धनु","Capricorn":"मकर","Aquarius":"कुंभ","Pisces":"मीन",
    "Sun":"सूर्य","Moon":"चंद्रमा","Mars":"मंगल","Mercury":"बुध","Jupiter":"गुरु","Venus":"शुक्र",
    "Saturn":"शनि","Rahu":"राहु","Ketu":"केतु","house":"भाव","nakshatra":"नक्षत्र","Mahadasha":"महादशा",
    "Ashwini":"अश्विनी","Bharani":"भरणी","Krittika":"कृत्तिका","Rohini":"रोहिणी","Mrigashira":"मृगशिरा","Ardra":"आर्द्रा","Punarvasu":"पुनर्वसु","Pushya":"पुष्य","Ashlesha":"आश्लेषा","Magha":"मघा","Purva Phalguni":"पूर्वा फाल्गुनी","Uttara Phalguni":"उत्तरा फाल्गुनी","Hasta":"हस्त","Chitra":"चित्रा","Swati":"स्वाती","Vishakha":"विशाखा","Anuradha":"अनुराधा","Jyeshtha":"ज्येष्ठा","Mula":"मूल","Purva Ashadha":"पूर्वाषाढ़ा","Uttara Ashadha":"उत्तराषाढ़ा","Shravana":"श्रवण","Dhanishta":"धनिष्ठा","Shatabhisha":"शतभिषा","Purva Bhadrapada":"पूर्वाभाद्रपद","Uttara Bhadrapada":"उत्तराभाद्रपद","Revati":"रेवती",
}
HI_SIGNS = list(HI_ASTROLOGY_TERMS.values())[:12]
PLANETS = ("Sun","Moon","Mars","Mercury","Jupiter","Venus","Saturn","Rahu","Ketu")
HOUSE_ORDINALS_HI = {1:"पहले",2:"दूसरे",3:"तीसरे",4:"चौथे",5:"पाँचवें",6:"छठे",7:"सातवें",8:"आठवें",9:"नौवें",10:"दसवें",11:"ग्यारहवें",12:"बारहवें"}

def _localize_astrology_terms(answer, language):
    if language != "hi" or not answer:
        return answer
    for english, hindi in sorted(HI_ASTROLOGY_TERMS.items(), key=lambda item: len(item[0]), reverse=True):
        answer = re.sub(r"(?<![A-Za-z])" + re.escape(english) + r"(?![A-Za-z])", hindi, answer, flags=re.IGNORECASE)
    return answer

def _topic(question):
    q = question.lower()
    for key, (_, words) in TOPICS.items():
        if any(word in q for word in words):
            return key
    return "general"

def _sign(sign, language):
    if language == "hi" and sign in HI_ASTROLOGY_TERMS:
        return HI_ASTROLOGY_TERMS[sign]
    return sign or ("उपलब्ध नहीं" if language == "hi" else "not available")

def _offline_answer(data):
    chart=data["chart"]; planets=chart.get("planets") or {}; lagna=chart.get("lagna_details") or {}
    moon=planets.get("Moon") or {}; dasha=chart.get("vimshottari_dasha") or {}
    language=data.get("language","en"); hindi=language=="hi"; question=data.get("question","").strip()
    history=[x for x in data.get("history",[]) if x.get("role") in ("user","assistant") and isinstance(x.get("content"),str)]
    previous_user=next((x["content"] for x in reversed(history) if x["role"]=="user"),"")
    previous_answer=next((x["content"] for x in reversed(history) if x["role"]=="assistant"),"")
    followup=bool(history) and (len(question.split())<=8 or any(x in question.lower() for x in ["that","this","explain","more","why","how so","what do you mean","इसके","इसका","और बत","समझ","क्यों"]))
    topic=_topic(question)
    if topic=="general" and followup:
        topic=_topic(previous_user) if previous_user else "general"
    relevant={"career":(10,6,2,11),"relationships":(7,5,2,8),"education":(4,5,9),"money":(2,11,5,9),"timing":(),"general":(1,9,10)}[topic]
    found=[]
    for name in PLANETS:
        p=planets.get(name)
        if p and p.get("sign"):
            found.append((name,p))
    # Do not relabel arbitrary placements as topic-relevant when none occupy
    # the houses selected for this question. A sparse answer is safer than a
    # confident but misleading association.
    focus=[(n,p) for n,p in found if p.get("whole_sign_house") in relevant]
    house_meanings_en={1:"identity, initiative and self-presentation",2:"family resources, speech and values",3:"communication, effort and practical courage",4:"home, roots and emotional foundations",5:"learning, creativity and discernment",6:"work routines, service and daily discipline",7:"partnerships, agreements and cooperation",8:"change, shared resources and deeper research",9:"beliefs, mentors and higher learning",10:"career, responsibility and public contribution",11:"networks, communities and long-term aims",12:"rest, retreat, expenses and letting go"}
    house_meanings_hi={1:"व्यक्तित्व, पहल और अपनी बात रखने का तरीका",2:"परिवार, संसाधन, वाणी और मूल्य",3:"संवाद, प्रयास और व्यावहारिक साहस",4:"घर, जड़ें और भावनात्मक आधार",5:"सीखना, रचनात्मकता और विवेक",6:"काम की दिनचर्या, सेवा और अनुशासन",7:"साझेदारी, समझौते और सहयोग",8:"परिवर्तन, साझा संसाधन और गहन शोध",9:"मान्यताएँ, मार्गदर्शक और उच्च शिक्षा",10:"करियर, जिम्मेदारी और सार्वजनिक योगदान",11:"संपर्क, समुदाय और दीर्घकालिक लक्ष्य",12:"विश्राम, एकांत, खर्च और त्याग"}
    planet_meanings_en={"Sun":"purpose, confidence and leadership","Moon":"emotional rhythms and belonging","Mars":"initiative, energy and boundaries","Mercury":"learning, analysis and communication","Jupiter":"growth, guidance and meaning","Venus":"relationships, harmony and creativity","Saturn":"structure, patience and responsibility","Rahu":"ambition and unfamiliar experiences","Ketu":"detachment and focused reflection"}
    planet_meanings_hi={"Sun":"उद्देश्य, आत्मविश्वास और नेतृत्व","Moon":"भावनात्मक लय और अपनापन","Mars":"पहल, ऊर्जा और सीमाएँ","Mercury":"सीखना, विश्लेषण और संवाद","Jupiter":"विकास, मार्गदर्शन और अर्थ","Venus":"रिश्ते, सामंजस्य और रचनात्मकता","Saturn":"अनुशासन, धैर्य और जिम्मेदारी","Rahu":"महत्वाकांक्षा और नए अनुभव","Ketu":"वैराग्य और एकाग्र चिंतन"}
    def pname(n): return HI_ASTROLOGY_TERMS.get(n,n or ('उपलब्ध नहीं' if hindi else 'not available')) if hindi else n
    def placement(n,p):
        sign=_sign(p.get("sign"),language)
        house=p.get("whole_sign_house","?")
        nak=p.get("nakshatra","—")
        if hindi:
            nak=_localize_astrology_terms(nak, language)
            house_label = HOUSE_ORDINALS_HI.get(house, "अज्ञात") if isinstance(house, int) else "अज्ञात"
            return f"{pname(n)} {sign} राशि के {house_label} भाव में है; नक्षत्र {nak}।"
        return f"{n} is in {sign}, house {house}, Nakshatra {nak}."
    topic_hi={"career":"काम और करियर","relationships":"रिश्ते और साझेदारी","education":"शिक्षा","money":"धन और संसाधन","timing":"दशा और समय","general":"आपकी कुंडली"}
    topic_label=topic_hi.get(topic,"आपकी कुंडली") if hindi else TOPICS.get(topic,("your overall chart",[]))[0]
    if hindi:
        lines=["नमस्ते। मैं आपके प्रश्न को आपकी गणना की गई कुंडली के संदर्भ में समझ रहा हूँ। यह सामान्य राशि-फल नहीं है।",
          f"आपका लग्न {_sign(lagna.get('sign'),language)} है और चंद्र राशि {_sign(moon.get('sign'),language)} है।",
          f"आपके प्रश्न का विषय {topic_label} है। इससे जुड़े कुंडली संकेत:"]
        if focus:
            lines += [placement(n,p) for n,p in focus[:4]]
        else:
            lines.append("इस विषय के लिए चुने गए भावों में कोई ग्रह-स्थिति उपलब्ध कुंडली में दर्ज नहीं है। इसलिए असंबंधित ग्रहों को इस प्रश्न का प्रत्यक्ष प्रमाण नहीं बताऊँगा। लग्न और चंद्र राशि केवल व्यापक संदर्भ देते हैं।")
        for n,p in focus[:3]:
            h=p.get("whole_sign_house")
            if isinstance(h,int) and 1<=h<=12:
                lines.append(f"{pname(n)} के भाव का पारंपरिक विषय {house_meanings_hi[h]} है; इस ग्रह के संकेत {planet_meanings_hi[n]} के संदर्भ में पढ़े जाते हैं।")
        if topic=="timing":
            now=datetime.now(timezone.utc)
            active_md=next((md for md in dasha.get("mahadashas",[]) if md.get("start") and md.get("end") and datetime.fromisoformat(md["start"]).astimezone(timezone.utc)<=now<datetime.fromisoformat(md["end"]).astimezone(timezone.utc)),None)
            active_ad=next((ad for ad in (active_md or {}).get("antardashas",[]) if ad.get("start") and ad.get("end") and datetime.fromisoformat(ad["start"]).astimezone(timezone.utc)<=now<datetime.fromisoformat(ad["end"]).astimezone(timezone.utc)),None)
            md_name=pname(active_md.get("lord")) if active_md else "उपलब्ध नहीं"
            ad_name=pname(active_ad.get("lord")) if active_ad else "उपलब्ध नहीं"
            birth_md=pname(dasha.get("mahadasha_at_birth"))
            lines.append(f"जन्म के समय महादशा: {birth_md}।" + (f" उपलब्ध समय-सारणी के अनुसार वर्तमान महादशा {md_name} और अंतर्दशा {ad_name} है।" if active_md else " वर्तमान महादशा की पुष्टि के लिए पूरी समय-सारणी उपलब्ध नहीं है।"))
        if followup and previous_answer:
            prior_topic=topic_hi.get(_topic(previous_user),"आपकी कुंडली")
            lines.append(f"हमारी पिछली बातचीत {prior_topic} के बारे में थी। उसी संदर्भ को आगे बढ़ाते हुए, संबंधित भाव और उसमें स्थित ग्रह को साथ पढ़ना उपयोगी होगा।")
        elif previous_user:
            prior_topic=topic_hi.get(_topic(previous_user),"आपकी कुंडली")
            lines.append(f"आपने पहले {prior_topic} के बारे में भी पूछा था। चाहें तो हम दोनों विषयों के संकेतों को साथ समझ सकते हैं।")
        lines.append("मैं इसे निश्चित भविष्यवाणी नहीं, पारंपरिक ज्योतिषीय संकेत मानता हूँ। अब एक बात स्पष्ट कीजिए: इस विषय में आपकी सबसे बड़ी चिंता या सामने मौजूद निर्णय क्या है?")
    else:
        lines=[f"Namaste. You asked: “{question}”. I’m answering from your calculated birth chart, not a generic sign forecast.",
          f"Your ascendant is {_sign(lagna.get('sign'),language)} and your Moon sign is {_sign(moon.get('sign'),language)}.",
          f"The focus is {topic_label}. The chart factors most relevant to that topic are:"]
        if focus:
            lines += [placement(n,p) for n,p in focus[:4]]
        else:
            lines.append("No planet is recorded in the houses selected for this topic in the supplied chart. I will not present unrelated placements as direct evidence for this question; the ascendant and Moon sign are broad context only.")
        for n,p in focus[:3]:
            h=p.get("whole_sign_house")
            if isinstance(h,int) and 1<=h<=12:
                lines.append(f"{n}'s house traditionally relates to {house_meanings_en[h]}; consider this placement through themes of {planet_meanings_en[n]}. These are reflective themes, not fixed outcomes.")
        if topic=="timing":
            from datetime import datetime, timezone
            now=datetime.now(timezone.utc)
            active_md=next((md for md in dasha.get("mahadashas",[]) if md.get("start") and md.get("end") and datetime.fromisoformat(md["start"]).astimezone(timezone.utc)<=now<datetime.fromisoformat(md["end"]).astimezone(timezone.utc)),None)
            active_ad=next((ad for ad in (active_md or {}).get("antardashas",[]) if ad.get("start") and ad.get("end") and datetime.fromisoformat(ad["start"]).astimezone(timezone.utc)<=now<datetime.fromisoformat(ad["end"]).astimezone(timezone.utc)),None)
            md_name=pname(active_md.get("lord")) if active_md else ("उपलब्ध नहीं" if hindi else "not supplied")
            ad_name=pname(active_ad.get("lord")) if active_ad else ("उपलब्ध नहीं" if hindi else "not supplied")
            lines.append((f"जन्म के समय महादशा: {pname(dasha.get('mahadasha_at_birth','उपलब्ध नहीं'))}।" + (f" उपलब्ध समय-सारणी के अनुसार वर्तमान महादशा {md_name} और अंतर्दशा {ad_name} है।" if active_md else " वर्तमान महादशा की पुष्टि के लिए पूरी समय-सारणी उपलब्ध नहीं है।")) if hindi else (f"Mahadasha at birth: {dasha.get('mahadasha_at_birth','not supplied')}." + (f" The supplied timeline places you in {md_name} Mahadasha and {ad_name} Antardasha." if active_md else " The current running Mahadasha cannot be confirmed from the supplied timeline.")))
        if followup and previous_answer:
            lines.append("Following up on our earlier conversation, it may help to read the previously discussed theme alongside its relevant house and any planets placed there; this is a reflective interpretation, not a definite prediction.")
        lines.append("Treat this as a traditional astrological interpretation, not certainty. Tell me the specific situation or decision you are facing, and I’ll narrow the reading to it.")
    return {"answer":_localize_astrology_terms("\n\n".join(lines),language),"model":"nakshatra-conversational-rule-engine","grounded_in_chart":True,"ai_generated":False,"conversation_aware":True}

async def answer_with_rishi(data):
    key=os.getenv("OPENAI_API_KEY")
    if not key:
        return _offline_answer(data)
    client=AsyncOpenAI(api_key=key); language="Hindi" if data["language"]=="hi" else "English"
    messages=[{"role":"system","content":SYSTEM+"\nLanguage: "+language+"\nCalculated chart JSON: "+str(data["chart"])}]
    for item in data.get("history",[])[-20:]:
        if item.get("role") in ("user","assistant") and isinstance(item.get("content"),str):
            messages.append({"role":item["role"],"content":item["content"][:6000]})
    messages.append({"role":"user","content":data["question"]})
    result=await client.chat.completions.create(model=os.getenv("OPENAI_MODEL","gpt-5.4-mini"),messages=messages,temperature=0.25)
    answer=_localize_astrology_terms(result.choices[0].message.content,data["language"])
    if data["language"] == "hi":
        # Hindi mode is strict: even one accidental Latin-script word triggers
        # a fully Hindi deterministic response. Never expose mixed-language
        # model output to the user.
        if re.search(r"[A-Za-z]", answer or ""):
            fallback = _offline_answer(data)
            fallback["language_fallback"] = "rule_based_hindi_after_strict_language_check"
            return fallback
    return {"answer":answer,"model":result.model,"grounded_in_chart":True,"ai_generated":True,"conversation_aware":True}
