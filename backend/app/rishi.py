"""Rishi: free chart-grounded conversational Vedic interpretation."""
import os
import re
from openai import AsyncOpenAI

SYSTEM = """You are Rishi, Nakshatra's Vedic astrology guide. Respond in the user's selected language.
When responding in Hindi, use Devanagari names for all zodiac signs and planets:
मेष, वृषभ, मिथुन, कर्क, सिंह, कन्या, तुला, वृश्चिक, धनु, मकर, कुंभ, मीन;
सूर्य, चंद्रमा, मंगल, बुध, गुरु, शुक्र, शनि, राहु, केतु.
Use only facts explicitly present in the supplied calculated chart. Never invent placements,
houses, yogas, divisional charts, dasha periods, dates or remedies. Explain supporting chart
facts. Label astrology as traditional interpretation, not scientific certainty. Never make
guaranteed predictions or substitute for medical, legal, financial or safety professionals."""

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
}
HI_SIGNS = list(HI_ASTROLOGY_TERMS.values())[:12]
PLANETS = ("Sun","Moon","Mars","Mercury","Jupiter","Venus","Saturn","Rahu","Ketu")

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
    focus=[(n,p) for n,p in found if p.get("whole_sign_house") in relevant]
    if not focus:
        focus=found[:3]
    def pname(n): return HI_ASTROLOGY_TERMS[n] if hindi else n
    def placement(n,p):
        sign=_sign(p.get("sign"),language)
        house=p.get("whole_sign_house","?")
        nak=p.get("nakshatra","—")
        if hindi: return f"{pname(n)} {sign} राशि के {house}वें भाव में है; नक्षत्र {nak}।"
        return f"{n} is in {sign}, house {house}, Nakshatra {nak}."
    topic_hi={"career":"काम और करियर","relationships":"रिश्ते और साझेदारी","education":"शिक्षा","money":"धन और संसाधन","timing":"दशा और समय","general":"आपकी कुंडली"}
    topic_label=topic_hi.get(topic,"आपकी कुंडली") if hindi else TOPICS.get(topic,("your overall chart",[]))[0]
    if hindi:
        lines=[f"नमस्ते। आपने पूछा: “{question}”। मैं आपकी गणना की गई कुंडली के आधार पर बात कर रहा हूँ।",
          f"आपका लग्न {_sign(lagna.get('sign'),language)} है और चंद्र राशि {_sign(moon.get('sign'),language)} है।",
          f"आपके प्रश्न का विषय {topic_label} है। इससे जुड़े कुंडली संकेत:"]
        lines += [placement(n,p) for n,p in focus[:4]]
        if topic=="timing":
            lines.append(f"जन्म के समय महादशा: {dasha.get('mahadasha_at_birth','उपलब्ध नहीं')}। वर्तमान दशा की पुष्टि के लिए वर्तमान तारीख के अनुसार पूरी दशा-सारणी आवश्यक है।")
        if followup and previous_answer:
            lines.append("आपके पिछले प्रश्न को आगे बढ़ाते हुए: पहले बताए गए संकेत का अर्थ यही है कि हमें संबंधित भाव और उसमें स्थित ग्रह को साथ पढ़ना चाहिए।")
        lines.append("मैं इसे निश्चित भविष्यवाणी नहीं, पारंपरिक ज्योतिषीय संकेत मानता हूँ। अब एक बात स्पष्ट कीजिए: इस विषय में आपकी सबसे बड़ी चिंता या सामने मौजूद निर्णय क्या है?")
    else:
        lines=[f"Namaste. You asked: “{question}”. I’m answering from your calculated birth chart, not a generic sign forecast.",
          f"Your ascendant is {_sign(lagna.get('sign'),language)} and your Moon sign is {_sign(moon.get('sign'),language)}.",
          f"The focus is {topic_label}. The chart factors most relevant to that topic are:"]
        lines += [placement(n,p) for n,p in focus[:4]]
        if topic=="timing":
            lines.append(f"Mahadasha at birth: {dasha.get('mahadasha_at_birth','not supplied')}. Confirming the current running period requires evaluating the full dasha timeline against today's date.")
        if followup and previous_answer:
            lines.append("Following up on our previous exchange: the earlier point should be read through the relevant house and the planet placed there, rather than as a stand-alone prediction.")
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
    return {"answer":answer,"model":result.model,"grounded_in_chart":True,"ai_generated":True,"conversation_aware":True}
