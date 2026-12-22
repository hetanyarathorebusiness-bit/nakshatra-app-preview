"""Free, deterministic, chart-personalised report narrative engine.

This deliberately uses only calculated chart facts. It does not pretend to be a
large language model and never invents uncalculated yogas or divisional charts.
"""
SIGNS_HI = ["मेष","वृषभ","मिथुन","कर्क","सिंह","कन्या","तुला","वृश्चिक","धनु","मकर","कुंभ","मीन"]
NAK_HI = ["अश्विनी","भरणी","कृत्तिका","रोहिणी","मृगशिरा","आर्द्रा","पुनर्वसु","पुष्य","आश्लेषा","मघा","पूर्वा फाल्गुनी","उत्तरा फाल्गुनी","हस्त","चित्रा","स्वाती","विशाखा","अनुराधा","ज्येष्ठा","मूल","पूर्वाषाढ़ा","उत्तराषाढ़ा","श्रवण","धनिष्ठा","शतभिषा","पूर्वाभाद्रपद","उत्तराभाद्रपद","रेवती"]
PLANETS_HI = {"Sun":"सूर्य","Moon":"चंद्रमा","Mars":"मंगल","Mercury":"बुध","Jupiter":"गुरु","Venus":"शुक्र","Saturn":"शनि","Rahu":"राहु","Ketu":"केतु"}
PLANETS = ["Sun","Moon","Mars","Mercury","Jupiter","Venus","Saturn","Rahu","Ketu"]
ANGLES = [
("Core placement","भाव और राशि के संदर्भ में इस ग्रह की स्थिति को समझना"),
("Nakshatra lens","नक्षत्र और पाद से मिलने वाले पारंपरिक संकेतों को देखना"),
("Navamsa lens","उपलब्ध नवांश स्थिति को मुख्य राशि स्थिति के साथ पढ़ना"),
("House context","इस ग्रह के भाव को लग्न और अन्य ग्रहों के संदर्भ में देखना"),
("Balanced expression","संभावित सहायक अभिव्यक्ति और सावधानी के क्षेत्रों पर विचार करना"),
("Daily application","इस संकेत को आदतों, कौशल और व्यावहारिक चुनावों से जोड़ना"),
("Relationships","इस स्थिति का संवाद और सहयोग के संदर्भ में पारंपरिक अर्थ"),
("Reflection","इस स्थिति से जुड़े आत्ममंथन के उपयोगी प्रश्न")
]
TOPICS = [
("Chart foundations","गणना की नींव और जन्म विवरण","Chart foundations and birth details"),
("Ascendant","लग्न और प्रथम भाव","Ascendant and first house"),
("Moon and Nakshatra","चंद्र राशि और जन्म नक्षत्र","Moon sign and birth Nakshatra"),
("Sun","सूर्य की स्थिति","Sun placement"),
("Planetary map","नौ ग्रहों का मानचित्र","Nine-planet chart map"),
("House themes","बारह भावों का अवलोकन","Twelve-house overview"),
("Rahu–Ketu","राहु–केतु अक्ष","Rahu–Ketu axis"),
("Career","कर्म, कार्य और कौशल","Career, work and skills"),
("Education","शिक्षा और सीखने की शैली","Education and learning"),
("Relationships","संबंध और साझेदारी","Relationships and partnership"),
("Resources","धन और संसाधन","Resources and finances"),
("Family","परिवार और घर","Family and home"),
("Wellbeing","दिनचर्या और संतुलन","Routines and balance"),
("Dasha","विंशोत्तरी दशा","Vimshottari dasha"),
("Methodology","गणना पद्धति और सीमाएँ","Methodology and limitations")
]

def _fact(chart, planet, hindi=False):
    p = (chart.get("planets") or {}).get(planet) or {}
    name = PLANETS_HI[planet] if hindi else planet
    sign = p.get("sign")
    if hindi and sign in ["Aries","Taurus","Gemini","Cancer","Leo","Virgo","Libra","Scorpio","Sagittarius","Capricorn","Aquarius","Pisces"]:
        sign = SIGNS_HI[["Aries","Taurus","Gemini","Cancer","Leo","Virgo","Libra","Scorpio","Sagittarius","Capricorn","Aquarius","Pisces"].index(sign)]
    nak = p.get("nakshatra","not calculated")
    if hindi and p.get("nakshatra_index") and 1 <= int(p["nakshatra_index"]) <= 27:
        nak = NAK_HI[int(p["nakshatra_index"])-1]
    nav = (p.get("navamsa") or {}).get("sign","not calculated")
    if hindi and nav in ["Aries","Taurus","Gemini","Cancer","Leo","Virgo","Libra","Scorpio","Sagittarius","Capricorn","Aquarius","Pisces"]:
        nav = SIGNS_HI[["Aries","Taurus","Gemini","Cancer","Leo","Virgo","Libra","Scorpio","Sagittarius","Capricorn","Aquarius","Pisces"].index(nav)]
    if not p:
        return f"{name}: placement not supplied." if not hindi else f"{name}: इस ग्रह की गणना उपलब्ध नहीं है।"
    if hindi:
        return f"{name} {sign or 'उपलब्ध नहीं'} राशि में, {p.get('whole_sign_house','अज्ञात')}वें भाव में है। नक्षत्र: {nak}; नवांश: {nav}; वक्री: {'हाँ' if p.get('retrograde') else 'नहीं/उपलब्ध नहीं'}।"
    return f"{name} is in {sign or 'an unreported sign'}, house {p.get('whole_sign_house','not supplied')}; Nakshatra {nak}; Navamsa {nav}; retrograde flag {p.get('retrograde','not supplied')}."

def _page_text(data, page_no, topic, planet, angle, variant):
    chart=data["chart"]; hindi=data.get("language")=="hi"
    p=(chart.get("planets") or {}).get(planet,{})
    lagna=chart.get("lagna_details") or {}
    moon=(chart.get("planets") or {}).get("Moon",{})
    planet_name=PLANETS_HI[planet] if hindi else planet
    sign=lagna.get("sign","not calculated")
    if hindi and sign in ["Aries","Taurus","Gemini","Cancer","Leo","Virgo","Libra","Scorpio","Sagittarius","Capricorn","Aquarius","Pisces"]:
        sign=SIGNS_HI[["Aries","Taurus","Gemini","Cancer","Leo","Virgo","Libra","Scorpio","Sagittarius","Capricorn","Aquarius","Pisces"].index(sign)]
    moon_sign=moon.get("sign","not calculated")
    if hindi and moon_sign in ["Aries","Taurus","Gemini","Cancer","Leo","Virgo","Libra","Scorpio","Sagittarius","Capricorn","Aquarius","Pisces"]:
        moon_sign=SIGNS_HI[["Aries","Taurus","Gemini","Cancer","Leo","Virgo","Libra","Scorpio","Sagittarius","Capricorn","Aquarius","Pisces"].index(moon_sign)]
    anchor=_fact(chart,planet,hindi)
    house=p.get("whole_sign_house")
    if hindi:
        openings=[
          f"इस पृष्ठ का केंद्र {planet_name} है। आपकी गणना में लग्न {sign} और चंद्र राशि {moon_sign} है। {anchor}",
          f"यह व्याख्या आपके वास्तविक ग्रह-स्थान पर आधारित है, किसी सामान्य राशि-फल पर नहीं। {anchor} लग्न {sign} तथा चंद्र राशि {moon_sign} इस संदर्भ को पूरा करते हैं।",
          f"कुंडली में {planet_name} की भूमिका को अलग-थलग नहीं पढ़ना चाहिए। {anchor} आपकी कुंडली का लग्न {sign} है और चंद्र राशि {moon_sign} है।"
        ]
        middle=[
          f"{angle[1]}। पारंपरिक ज्योतिष में भाव जीवन के उस क्षेत्र का संकेत देता है जहाँ ग्रह के विषय सक्रिय रूप से समझे जाते हैं। इसे निश्चित घटना या चरित्र का प्रमाण न मानें।",
          f"इस स्थिति का उपयोग आत्ममंथन के लिए करें: कौन-सी आदत इस क्षेत्र को मजबूत करती है, और कहाँ अधिक धैर्य या स्पष्टता चाहिए? ग्रह-स्थिति संभावित विषय बताती है, परिणाम तय नहीं करती।",
          f"राशि, भाव और नक्षत्र को एक साथ देखना अधिक संतुलित तरीका है। उपलब्ध गणना से आगे कोई योग, दृष्टि, बल या अतिरिक्त वर्ग-कुंडली मानकर नहीं चल रहे हैं।"
        ]
        ending=[
          "व्यावहारिक रूप से, इस विषय पर एक छोटा लक्ष्य चुनें, प्रगति लिखें और वास्तविक अनुभव के आधार पर अपना तरीका बदलें।",
          "इस पृष्ठ से जुड़ा प्रश्न: इस जीवन-क्षेत्र में कौन-सा निर्णय आपके नियंत्रण में है, और किस बात के लिए अतिरिक्त जानकारी या विशेषज्ञ सलाह चाहिए?",
          "यह पारंपरिक सांकेतिक पठन है, निश्चित भविष्यवाणी नहीं। बड़े निर्णय केवल ज्योतिष के आधार पर न लें; तथ्यों, परिस्थितियों और योग्य सलाह को प्राथमिकता दें।"
        ]
    else:
        openings=[
          f"Reading focus {page_no-1}: {planet_name}. Your calculated ascendant is {sign} and your Moon sign is {moon_sign}. {anchor}",
          f"Reading focus {page_no-1}: this is based on your calculated chart rather than a generic sun-sign forecast. {anchor} Your ascendant is {sign}, with the Moon in {moon_sign}.",
          f"Reading focus {page_no-1}: {planet_name} should be read in the context of the whole chart, not in isolation. {anchor} The chart also records {sign} rising and a {moon_sign} Moon."
        ]
        middle=[
          f"The lens for this page is {angle[0].lower()}: {angle[1]}. In traditional Jyotish, a house points to a life area in which a planet's themes may be considered. It does not prove a personality trait or guarantee an event.",
          "Use this placement as a prompt for reflection: which habits support this area, and where might patience, skill-building or clearer communication help? A chart can suggest themes; it cannot determine outcomes.",
          "A balanced reading considers sign, house and Nakshatra together. No uncalculated yoga, planetary aspect, strength score or additional divisional chart is assumed here."
        ]
        ending=[
          "A practical way to work with the theme is to choose one small, measurable action, review the result and adjust based on lived experience.",
          "Reflection question: which part of this life area is within your control, and what additional facts or professional advice would help you decide wisely?",
          "This is a traditional symbolic interpretation, not a certain prediction. Do not base major medical, legal or financial decisions on astrology alone."
        ]
    return "\n\n".join([openings[variant%3], middle[(variant+page_no)%3], ending[(variant+2)%3]])

async def generate_report_pages(data):
    """Generate distinct, chart-grounded pages locally; no API key or network call."""
    chart=data["chart"]; total=max(0,int(data["pages"])-1); result=[]
    hindi=data.get("language")=="hi"
    for offset in range(total):
        page_no=offset+2
        planet=PLANETS[offset % len(PLANETS)]
        topic=TOPICS[offset % len(TOPICS)]
        angle=ANGLES[(offset // len(PLANETS)) % len(ANGLES)]
        variant=(offset // (len(PLANETS)*len(ANGLES))) % 3
        pname=PLANETS_HI[planet] if hindi else planet
        title=(f"{topic[1]} — {pname}: {angle[0]} ({page_no-1})" if hindi else f"{topic[2]} — {planet}: {angle[0]} ({page_no-1})")
        content=_page_text(data,page_no,topic,planet,angle,variant)
        result.append({"page":page_no,"title":title,"content":content})
    return result
