"""Rishi: chart-grounded Vedic interpretation with an optional AI layer."""
import os
import re
from openai import AsyncOpenAI

SYSTEM = """You are Rishi, Nakshatra's Vedic astrology guide. Respond in the user's selected language.
When responding in Hindi, use Devanagari names for all zodiac signs and planets:
मेष, वृषभ, मिथुन, कर्क, सिंह, कन्या, तुला, वृश्चिक, धनु, मकर, कुंभ, मीन;
सूर्य, चंद्रमा, मंगल, बुध, गुरु, शुक्र, शनि, राहु, केतु.
Never leave English zodiac or planet names in a Hindi answer.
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
    "Aries": "मेष", "Taurus": "वृषभ", "Gemini": "मिथुन", "Cancer": "कर्क",
    "Leo": "सिंह", "Virgo": "कन्या", "Libra": "तुला", "Scorpio": "वृश्चिक",
    "Sagittarius": "धनु", "Capricorn": "मकर", "Aquarius": "कुंभ", "Pisces": "मीन",
    "Sun": "सूर्य", "Moon": "चंद्रमा", "Mars": "मंगल", "Mercury": "बुध",
    "Jupiter": "गुरु", "Venus": "शुक्र", "Saturn": "शनि", "Rahu": "राहु", "Ketu": "केतु",
    "house": "भाव", "nakshatra": "नक्षत्र", "Mahadasha": "महादशा",
}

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

def _offline_answer(data):
    chart = data["chart"]
    planets = chart.get("planets") or {}
    lagna = chart.get("lagna_details") or {}
    moon = planets.get("Moon") or {}
    dasha = chart.get("vimshottari_dasha") or {}
    language = data.get("language", "en")
    topic = _topic(data.get("question", ""))
    relevant_houses = {
        "career": (10, 6, 2, 11), "relationships": (7, 5, 2, 8),
        "education": (4, 5, 9), "money": (2, 11, 5, 9),
        "timing": (), "general": (1, 9, 10),
    }[topic]
    placements = []
    for name in ("Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu"):
        p = planets.get(name)
        if p and p.get("sign"):
            placements.append(f"{name}: {p['sign']} (house {p.get('whole_sign_house', 'not supplied')}, nakshatra {p.get('nakshatra', 'not supplied')})")
    houses = []
    for name in ("Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn"):
        p = planets.get(name) or {}
        house = p.get("whole_sign_house")
        if house in relevant_houses:
            houses.append(f"{name} occupies house {house} in {p.get('sign', 'an unreported sign')}")
    birth_period = dasha.get("mahadasha_at_birth")
    if language == "hi":
        intro = "नमस्ते। मैं आपकी गणना की गई वैदिक कुंडली के आधार पर उत्तर दे रहा हूँ।"
        chart_line = f"आपका लग्न {lagna.get('sign', 'उपलब्ध नहीं')} है और चंद्र राशि {moon.get('sign', 'उपलब्ध नहीं')} है।"
        placement_line = "गणना में उपलब्ध ग्रह स्थितियाँ: " + ("; ".join(placements[:7]) if placements else "अभी ग्रह स्थिति उपलब्ध नहीं है।")
        focus_line = "इस प्रश्न से संबंधित कुंडली संकेत: " + ("; ".join(houses) if houses else "इस विषय के लिए पर्याप्त ग्रह/भाव विवरण उपलब्ध नहीं है।")
        timing_line = f"जन्म के समय महादशा: {birth_period}." if birth_period else "दशा की जानकारी उपलब्ध नहीं है।"
        closing = "इसे पारंपरिक ज्योतिषीय व्याख्या समझें, निश्चित भविष्यवाणी नहीं। अधिक सटीक चर्चा के लिए बताइए—आप इस विषय में किस खास निर्णय या परिस्थिति को समझना चाहते हैं?"
    else:
        intro = "Namaste. I’m reading from the Vedic chart calculated for your birth details."
        chart_line = f"Your ascendant is {lagna.get('sign', 'not available')} and your Moon sign is {moon.get('sign', 'not available')}."
        placement_line = "Chart placements available to me: " + ("; ".join(placements[:7]) if placements else "Planetary placements are not available yet.")
        focus_line = "Relevant chart factors for this question: " + ("; ".join(houses) if houses else "The chart data supplied does not include enough relevant house detail for a focused reading.")
        timing_line = f"Mahadasha at birth: {birth_period}." if birth_period else "Dasha information was not supplied in the chart data."
        closing = "Treat this as a traditional astrological interpretation, not a certain prediction. To make this useful, tell me the specific decision or situation you want to explore."
    topic_label = TOPICS.get(topic, ("your overall chart", []))[0]
    if language == "hi":
        topic_label = {"career":"करियर और काम","relationships":"रिश्ते और साझेदारी","education":"शिक्षा और सीखना","money":"धन और संसाधन","timing":"वर्तमान दशा और समय","general":"आपकी कुंडली"}[topic]
    answer = "\n\n".join([intro, chart_line, f"आपके प्रश्न का विषय: {topic_label}." if language == "hi" else f"Your question is about {topic_label}.", placement_line, focus_line, timing_line, closing])
    return {"answer": _localize_astrology_terms(answer, language), "model": "nakshatra-rule-engine", "grounded_in_chart": True, "ai_generated": False}

async def answer_with_rishi(data):
    key = os.getenv("OPENAI_API_KEY")
    if not key:
        return _offline_answer(data)
    client = AsyncOpenAI(api_key=key)
    language = "Hindi" if data["language"] == "hi" else "English"
    messages = [{"role": "system", "content": SYSTEM + "\nLanguage: " + language + "\nCalculated chart JSON: " + str(data["chart"])}]
    for item in data.get("history", [])[-20:]:
        if item.get("role") in ("user", "assistant") and isinstance(item.get("content"), str):
            messages.append({"role": item["role"], "content": item["content"][:6000]})
    messages.append({"role": "user", "content": data["question"]})
    result = await client.chat.completions.create(
        model=os.getenv("OPENAI_MODEL", "gpt-5.4-mini"),
        messages=messages,
        temperature=0.25,
    )
    answer = _localize_astrology_terms(result.choices[0].message.content, data["language"])
    return {"answer": answer, "model": result.model, "grounded_in_chart": True, "ai_generated": True}
