"""Free, deterministic, chart-personalised report narrative engine.

This deliberately uses only calculated chart facts. It does not pretend to be a
large language model and never invents uncalculated yogas or divisional charts.
"""
SIGNS_HI = ["मेष","वृषभ","मिथुन","कर्क","सिंह","कन्या","तुला","वृश्चिक","धनु","मकर","कुंभ","मीन"]
NAK_HI = ["अश्विनी","भरणी","कृत्तिका","रोहिणी","मृगशिरा","आर्द्रा","पुनर्वसु","पुष्य","आश्लेषा","मघा","पूर्वा फाल्गुनी","उत्तरा फाल्गुनी","हस्त","चित्रा","स्वाती","विशाखा","अनुराधा","ज्येष्ठा","मूल","पूर्वाषाढ़ा","उत्तराषाढ़ा","श्रवण","धनिष्ठा","शतभिषा","पूर्वाभाद्रपद","उत्तराभाद्रपद","रेवती"]
NAK_EN = ["Ashwini","Bharani","Krittika","Rohini","Mrigashira","Ardra","Punarvasu","Pushya","Ashlesha","Magha","Purva Phalguni","Uttara Phalguni","Hasta","Chitra","Swati","Vishakha","Anuradha","Jyeshtha","Mula","Purva Ashadha","Uttara Ashadha","Shravana","Dhanishta","Shatabhisha","Purva Bhadrapada","Uttara Bhadrapada","Revati"]
SIGN_EN = ["Aries","Taurus","Gemini","Cancer","Leo","Virgo","Libra","Scorpio","Sagittarius","Capricorn","Aquarius","Pisces"]
ANGLE_HI = ["मुख्य ग्रह स्थिति","नक्षत्र का संदर्भ","नवांश का संदर्भ","भाव का संदर्भ","संतुलित व्याख्या","दैनिक जीवन में उपयोग","संबंधों का संदर्भ","आत्मचिंतन"]
def _hi_digits(value):
    return str(value).translate(str.maketrans("0123456789","०१२३४५६७८९"))
def _hi_sign(value):
    return SIGNS_HI[SIGN_EN.index(value)] if value in SIGN_EN else (value or "उपलब्ध नहीं")
def _hi_nak(value, index=None):
    if index is not None and str(index).isdigit() and 1 <= int(index) <= 27:
        return NAK_HI[int(index)-1]
    return NAK_HI[NAK_EN.index(value)] if value in NAK_EN else (value or "उपलब्ध नहीं")
PLANETS_HI = {"Sun":"सूर्य","Moon":"चंद्रमा","Mars":"मंगल","Mercury":"बुध","Jupiter":"गुरु","Venus":"शुक्र","Saturn":"शनि","Rahu":"राहु","Ketu":"केतु"}
HOUSE_ORDINALS_HI = {1:"पहले",2:"दूसरे",3:"तीसरे",4:"चौथे",5:"पाँचवें",6:"छठे",7:"सातवें",8:"आठवें",9:"नौवें",10:"दसवें",11:"ग्यारहवें",12:"बारहवें"}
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
    nak = _hi_nak(p.get("nakshatra"), p.get("nakshatra_index")) if hindi else p.get("nakshatra","not calculated")
    nav = (p.get("navamsa") or {}).get("sign","not calculated")
    if hindi: nav = _hi_sign(nav)
    if not p:
        return f"{name}: placement not supplied." if not hindi else f"{name}: इस ग्रह की गणना उपलब्ध नहीं है।"
    if hindi:
        house = p.get("whole_sign_house")
        house_label = HOUSE_ORDINALS_HI.get(house, "अज्ञात")
        retrograde = "हाँ" if p.get("retrograde") is True else "नहीं" if p.get("retrograde") is False else "उपलब्ध नहीं"
        return f"{name} {sign or 'उपलब्ध नहीं'} राशि में, {house_label} भाव में है। नक्षत्र: {nak}; नवांश: {nav}; वक्री: {retrograde}।"
    return f"{name} is in {sign or 'an unreported sign'}, house {p.get('whole_sign_house','not supplied')}; Nakshatra {nak}; Navamsa {nav}; retrograde flag {p.get('retrograde','not supplied')}."

def _house_summary(chart, house_numbers, hindi=False):
    houses = {int(item.get("house")): item for item in chart.get("houses", []) if str(item.get("house", "")).isdigit()}
    planets = chart.get("planets") or {}
    parts = []
    for number in house_numbers:
        item = houses.get(number, {})
        sign = item.get("sign")
        if not sign:
            lagna_sign = (chart.get("lagna_details") or {}).get("sign")
            if lagna_sign in SIGN_EN:
                sign = SIGN_EN[(SIGN_EN.index(lagna_sign) + number - 1) % 12]
        if hindi:
            sign = _hi_sign(sign) if sign in SIGN_EN else "उपलब्ध नहीं"
            label = HOUSE_ORDINALS_HI.get(number, "अज्ञात")
            occupants = [PLANETS_HI.get(name, name) for name, placement in planets.items() if placement.get("whole_sign_house") == number]
            names = " और ".join(occupants) if occupants else "कोई गणना किया गया ग्रह दर्ज नहीं है"
            parts.append(f"{label} भाव: राशि {sign}; स्थित ग्रह: {names}।")
        else:
            sign = sign or "not calculated"
            occupants = [name for name, placement in planets.items() if placement.get("whole_sign_house") == number]
            names = ", ".join(occupants) if occupants else "no calculated planet recorded"
            parts.append(f"House {number}: {sign}; calculated occupants: {names}.")
    return " ".join(parts)

def _format_dasha_datetime(value, hindi=False):
    if not value:
        return "उपलब्ध नहीं" if hindi else "not available"
    raw = str(value)
    formatted = raw[:16].replace("T", " ")
    return (_hi_digits(formatted) if hindi else formatted) + (" स्थानीय समय" if hindi else " local time")


def _topic_context(chart, topic_key, hindi=False):
    planets = chart.get("planets") or {}
    dasha = chart.get("vimshottari_dasha") or {}
    system = chart.get("system") or {}
    if topic_key == "Chart foundations":
        if hindi:
            modes = {"Swiss Ephemeris files": "स्विस इफेमेरिस फ़ाइलें", "Moshier analytical fallback": "मोशियर विश्लेषणात्मक विकल्प", "Unidentified ephemeris mode": "अज्ञात गणना मोड"}
            mode_text = " और ".join(modes.get(mode, "अज्ञात गणना मोड") for mode in system.get("ephemeris_modes", [])) or "इस नमूने में दर्ज नहीं"
            return f"गणना का आधार: निरयन राशि चक्र, लाहिड़ी अयनांश और पूर्ण राशि भाव। ग्रह-गणना में दर्ज मोड: {mode_text}। राहु के लिए औसत चंद्र नोड और केतु के लिए राहु से ठीक 180° विपरीत स्थिति उपयोग की गई है।"
        mode_text = ", ".join(system.get("ephemeris_modes", [])) or "not recorded in this chart data"
        return f"Calculation basis: {system.get('zodiac', 'not reported')} zodiac, {system.get('ayanamsa', 'not reported')} ayanamsa and {system.get('house_system', 'not reported')}. Reported ephemeris modes: {mode_text}. Rahu uses the mean lunar node; Ketu is derived 180° opposite."
    if topic_key == "Ascendant":
        asc = chart.get("lagna_details") or {}
        nav = chart.get("lagna_navamsa") or {}
        if hindi:
            return f"लग्न का गणना किया गया स्थान: राशि {_hi_sign(asc.get('sign'))}, अंश {_hi_digits(asc.get('degrees_in_sign', '—'))}°, नक्षत्र {_hi_nak(asc.get('nakshatra'), asc.get('nakshatra_index'))}, पाद {_hi_digits(asc.get('pada', '—'))}; लग्न नवांश {_hi_sign(nav.get('sign'))}। {_house_summary(chart, [1], True)}"
        return f"Calculated ascendant: {asc.get('sign', 'not reported')} at {asc.get('degrees_in_sign', '—')}°, Nakshatra {asc.get('nakshatra', 'not reported')}, pada {asc.get('pada', '—')}; ascendant Navamsa {nav.get('sign', 'not reported')}. {_house_summary(chart, [1])}"
    if topic_key == "Moon and Nakshatra":
        moon = planets.get("Moon") or {}
        if hindi:
            return f"चंद्रमा की स्थिति: राशि {_hi_sign(moon.get('sign'))}, नक्षत्र {_hi_nak(moon.get('nakshatra'), moon.get('nakshatra_index'))}, पाद {_hi_digits(moon.get('pada', '—'))}, नवांश {_hi_sign((moon.get('navamsa') or {}).get('sign'))}। जन्म के समय महादशा: {PLANETS_HI.get(dasha.get('mahadasha_at_birth'), 'उपलब्ध नहीं')}।"
        return f"Moon placement: {moon.get('sign', 'not reported')}, Nakshatra {moon.get('nakshatra', 'not reported')}, pada {moon.get('pada', '—')}, Navamsa {(moon.get('navamsa') or {}).get('sign', 'not reported')}. Mahadasha at birth: {dasha.get('mahadasha_at_birth', 'not reported')}."
    if topic_key == "Sun":
        return _fact(chart, "Sun", hindi)
    if topic_key == "Planetary map":
        return ("ग्रह-स्थिति सारांश: " if hindi else "Planetary placement summary: ") + " ".join(_fact(chart, name, hindi) for name in PLANETS if name in planets)
    if topic_key == "House themes":
        return ("बारह भावों की गणना की गई राशि और ग्रह-स्थिति: " if hindi else "Calculated signs and occupants across all twelve houses: ") + _house_summary(chart, range(1, 13), hindi)
    if topic_key == "Rahu–Ketu":
        if hindi:
            return f"{_fact(chart, 'Rahu', True)} {_fact(chart, 'Ketu', True)} राहु औसत चंद्र नोड है और केतु इसकी ठीक विपरीत स्थिति से निकाला गया है।"
        return f"{_fact(chart, 'Rahu')} {_fact(chart, 'Ketu')} Rahu is the mean lunar node and Ketu is derived at the exact opposite longitude."
    if topic_key == "Career":
        return (_house_summary(chart, [10, 6, 11], hindi) + (" यह केवल भाव-राशि और स्थित ग्रहों का विवरण है; दशमेश, दृष्टि या करियर-योग की गणना शामिल नहीं है।" if hindi else " This lists house signs and occupants only; the 10th lord, aspects and career yogas are not calculated."))
    if topic_key == "Education":
        return (_house_summary(chart, [4, 5, 9], hindi) + (" यह शैक्षिक परिणाम की भविष्यवाणी नहीं है।" if hindi else " This is not a prediction of educational outcomes."))
    if topic_key == "Relationships":
        venus = _fact(chart, "Venus", hindi)
        return _house_summary(chart, [7, 2, 5], hindi) + (" शुक्र की स्थिति: " if hindi else " Venus placement: ") + venus
    if topic_key == "Resources":
        return _house_summary(chart, [2, 11, 8], hindi) + (" यह वित्तीय सलाह या धन-लाभ की गारंटी नहीं है।" if hindi else " This is not financial advice or a guarantee of financial gain.")
    if topic_key == "Family":
        return _house_summary(chart, [2, 4], hindi) + (" चंद्रमा की स्थिति: " if hindi else " Moon placement: ") + _fact(chart, "Moon", hindi)
    if topic_key == "Wellbeing":
        return _house_summary(chart, [1, 6, 12], hindi) + (" यह स्वास्थ्य-निदान या उपचार संबंधी सलाह नहीं है।" if hindi else " This is not a health diagnosis or treatment advice.")
    if topic_key == "Dasha":
        periods = dasha.get("mahadashas") or []
        try:
            balance_value = f"{float(dasha.get('balance_at_birth_years')):.2f}"
        except (TypeError, ValueError):
            balance_value = "—"
        if hindi:
            lord = PLANETS_HI.get(dasha.get("mahadasha_at_birth"), "उपलब्ध नहीं")
            balance = _hi_digits(balance_value)
            timeline = " ".join(f"{PLANETS_HI.get(item.get('lord'), 'उपलब्ध नहीं')}: {_format_dasha_datetime(item.get('start'), True)} से {_format_dasha_datetime(item.get('end'), True)}" for item in periods[:3])
            return f"जन्म के समय विंशोत्तरी महादशा: {lord}; शेष अवधि लगभग {balance} वर्ष। जन्म के बाद उपलब्ध महादशा क्रम: {timeline}। यह गणना जन्म-समय की चंद्र स्थिति पर आधारित है।"
        timeline = " ".join(f"{item.get('lord')}: {_format_dasha_datetime(item.get('start'))} to {_format_dasha_datetime(item.get('end'))}" for item in periods[:3])
        return f"Vimshottari Mahadasha at birth: {dasha.get('mahadasha_at_birth', 'not recorded in this chart data')}; remaining balance about {balance_value} years. First available periods: {timeline}. This sequence is derived from the Moon's birth longitude."
    if topic_key == "Methodology":
        if hindi:
            return f"गणना में लाहिड़ी अयनांश, पूर्ण राशि भाव और औसत चंद्र नोड का उपयोग है। नवांश और विंशोत्तरी दशा उपलब्ध गणना के अनुसार दिखाई जाती है। जो वर्ग-कुंडली, बल, योग या दृष्टि गणना उपलब्ध नहीं है, उसे इस रिपोर्ट में मानकर नहीं चला गया है।"
        return f"Calculations use Lahiri ayanamsa, whole-sign houses and the mean lunar node. Navamsa and Vimshottari periods are shown only where supplied by the calculation engine. Divisional charts, strengths, yogas and aspects not calculated by the engine are not inferred."
    return "विषय से जुड़े उपलब्ध गणना तथ्य नीचे दिए गए हैं।" if hindi else "The calculated facts relevant to this topic are listed below."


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
          "इस विषय पर आगे बढ़ने के लिए एक प्रश्न चुनें: कौन-सा तथ्य, संवाद या छोटा कदम आपकी समझ को अधिक स्पष्ट करेगा?"
        ]
    else:
        openings=[
          f"Additional planetary lens {page_no-1}: {planet_name}. Your calculated ascendant is {sign} and your Moon sign is {moon_sign}. {anchor}",
          f"Additional planetary lens {page_no-1}: this is based on your calculated chart rather than a generic sun-sign forecast. {anchor} Your ascendant is {sign}, with the Moon in {moon_sign}.",
          f"Additional planetary lens {page_no-1}: {planet_name} should be read in the context of the whole chart, not in isolation. {anchor} The chart also records {sign} rising and a {moon_sign} Moon."
        ]
        middle=[
          f"The lens for this page is {angle[0].lower()}: this section examines the calculated placement through its sign, house and available chart context. In traditional Jyotish, a house points to a life area in which a planet's themes may be considered. It does not prove a personality trait or guarantee an event.",
          "Use this placement as a prompt for reflection: which habits support this area, and where might patience, skill-building or clearer communication help? A chart can suggest themes; it cannot determine outcomes.",
          "A balanced reading considers sign, house and Nakshatra together. No uncalculated yoga, planetary aspect, strength score or additional divisional chart is assumed here."
        ]
        ending=[
          "A practical way to work with the theme is to choose one small, measurable action, review the result and adjust based on lived experience.",
          "Reflection question: which part of this life area is within your control, and what additional facts or professional advice would help you decide wisely?",
          "Carry one practical question forward: what evidence, conversation or small action would help you understand this theme more clearly?"
        ]
    # Add meaningful chart-grounded depth so every requested page is a real reading,
    # not a heading followed by a few lines and a large empty area.
    house_meanings_en = {
        1:"identity, vitality and the way you begin things", 2:"family resources, speech, values and savings",
        3:"initiative, communication, siblings and practical courage", 4:"home, roots, emotional security and foundations",
        5:"learning, creativity, discernment and self-expression", 6:"work routines, service, obstacles and daily discipline",
        7:"partnership, agreements and the way you meet other people", 8:"change, shared resources, research and deeper questions",
        9:"beliefs, mentors, higher learning and long journeys", 10:"career, responsibility, public contribution and reputation",
        11:"networks, communities, gains and long-term aims", 12:"rest, retreat, expenses, foreign links and letting go"
    }
    house_meanings_hi = {
        1:"व्यक्तित्व, ऊर्जा और नई शुरुआत", 2:"परिवार, वाणी, मूल्य और बचत",
        3:"पहल, संवाद, भाई-बहन और व्यावहारिक साहस", 4:"घर, जड़ें, भावनात्मक सुरक्षा और आधार",
        5:"सीखना, रचनात्मकता, विवेक और अभिव्यक्ति", 6:"काम की दिनचर्या, सेवा, चुनौतियाँ और अनुशासन",
        7:"साझेदारी, समझौते और दूसरों के साथ व्यवहार", 8:"परिवर्तन, साझा संसाधन, शोध और गहरे प्रश्न",
        9:"मान्यताएँ, मार्गदर्शक, उच्च शिक्षा और लंबी यात्राएँ", 10:"कर्म, जिम्मेदारी, सार्वजनिक योगदान और प्रतिष्ठा",
        11:"संपर्क, समुदाय, लाभ और दीर्घकालिक लक्ष्य", 12:"विश्राम, एकांत, खर्च, विदेश-संबंध और त्याग"
    }
    house_key = int(house) if str(house).isdigit() else None
    house_theme = (house_meanings_hi if hindi else house_meanings_en).get(house_key, "भाव का विवरण उपलब्ध नहीं" if hindi else "house theme not calculated")
    nak = _hi_nak(p.get("nakshatra"), p.get("nakshatra_index")) if hindi else p.get("nakshatra", "not calculated")
    nav = (p.get("navamsa") or {}).get("sign", "not calculated")
    if hindi: nav = _hi_sign(nav)
    sign_display = _hi_sign(p.get("sign")) if hindi else p.get("sign", "not reported")
    house_display = HOUSE_ORDINALS_HI.get(int(house), "अज्ञात") if hindi and str(house).isdigit() else (house if house is not None else ("अज्ञात" if hindi else "not reported"))
    retro = p.get("retrograde")
    planet_themes_en = {
        "Sun": "identity, confidence, responsibility and visible contribution",
        "Moon": "emotional rhythms, care, memory and everyday needs",
        "Mars": "initiative, effort, boundaries and the handling of conflict",
        "Mercury": "learning, analysis, speech, trade and practical decisions",
        "Jupiter": "learning, principles, guidance and the search for meaning",
        "Venus": "relationships, aesthetics, agreement and personal values",
        "Saturn": "commitment, limits, patience and long-term responsibility",
        "Rahu": "ambition, unfamiliar experience and areas needing discernment",
        "Ketu": "detachment, simplification, specialised focus and release"
    }
    planet_themes_hi = {
        "Sun": "आत्मबोध, आत्मविश्वास, जिम्मेदारी और सार्वजनिक योगदान",
        "Moon": "भावनात्मक लय, देखभाल, स्मृति और दैनिक आवश्यकताएँ",
        "Mars": "पहल, प्रयास, सीमाएँ और मतभेद सँभालने का तरीका",
        "Mercury": "सीखना, विश्लेषण, संवाद, व्यापार और व्यावहारिक निर्णय",
        "Jupiter": "अध्ययन, सिद्धांत, मार्गदर्शन और अर्थ की खोज",
        "Venus": "संबंध, सौंदर्यबोध, सहमति और व्यक्तिगत मूल्य",
        "Saturn": "प्रतिबद्धता, सीमाएँ, धैर्य और दीर्घकालिक जिम्मेदारी",
        "Rahu": "महत्त्वाकांक्षा, नए अनुभव और विवेक की आवश्यकता वाले क्षेत्र",
        "Ketu": "अनासक्ति, सरलीकरण, विशिष्ट एकाग्रता और छोड़ना"
    }
    planet_theme = (planet_themes_hi if hindi else planet_themes_en)[planet]
    retro_text = ("वक्री" if retro is True else "मार्गी" if retro is False else "स्थिति उपलब्ध नहीं") if hindi else ("retrograde" if retro is True else "direct" if retro is False else "not reported")
    if hindi:
        detail = [
          f"भाव और जीवन-क्षेत्र: {planet_name} {house_display} भाव में दर्ज है। इस भाव के पारंपरिक विषय हैं: {house_theme}। यह उस क्षेत्र को बताता है जहाँ इस ग्रह के संकेतों पर विचार किया जाता है; यह किसी घटना की निश्चित भविष्यवाणी नहीं है।",
          f"ग्रह का पारंपरिक कारकत्व: {planet_name} को परंपरागत रूप से {planet_theme} से जोड़ा जाता है। इसे आपके जीवन का निष्कर्ष न मानें। जाँचें कि इनमें से कौन-सा विषय आपके वास्तविक अनुभव, जिम्मेदारियों और चुनावों से मेल खाता है और कौन-सा नहीं।",
          f"आपकी गणना के विशिष्ट संकेत: राशि {sign_display}, नक्षत्र {nak}, नवांश {nav} और गति-स्थिति {retro_text} दर्ज है। राशि, नक्षत्र और नवांश अलग-अलग परतें हैं; उपलब्ध डेटा से आगे कोई दृष्टि, योग या बल-गणना नहीं जोड़ी गई है।",
          f"व्यावहारिक परीक्षण: इस ग्रह के विषय से जुड़ा एक वास्तविक उदाहरण लिखें, फिर उसके विपरीत उदाहरण भी दर्ज करें। दोनों को देखकर तय करें कि कौन-सी आदत या कौशल उपयोगी होगा। प्रतीकात्मक अर्थ को प्रत्यक्ष प्रमाण से अलग रखें।",
          f"आत्ममंथन: {planet_name} से जुड़े विषयों में आपके नियंत्रण में कौन-सा निर्णय है? किस बात की पुष्टि बातचीत, दस्तावेज़ या विशेषज्ञ की सलाह से हो सकती है? अगले सात दिनों में उठाया जा सकने वाला एक छोटा कदम चुनें।"
        ]
    else:
        detail = [
          f"House and life area: {planet_name} is recorded in house {house if house is not None else 'not reported'}. Its traditional subjects include {house_theme}. This identifies an area astrologers examine; it is not a prediction that an event will occur.",
          f"Traditional planetary significations: {planet_name} is traditionally associated with {planet_theme}. Do not treat that list as a verdict about your life. Check which themes match your actual experience, responsibilities and choices, and which do not.",
          f"Your calculated markers: sign {sign_display}, Nakshatra {nak}, Navamsa {nav}, and motion status {retro_text}. These are separate interpretive layers; no aspect, yoga or strength calculation absent from the supplied chart has been added.",
          f"Practical test: write down one real example connected with this planet's themes, then record a counterexample. Use both to decide which habit or skill would help. Keep symbolic interpretation separate from observable evidence.",
          f"Reflection: which decision connected with {planet_name}'s themes is within your control? What could be checked through a conversation, records or qualified advice? Choose one small action you can take over the next seven days."
        ]
    # Give each interpretive lens its own practical task, not just a changed heading.
    lens_notes_en = {
        "Core placement": "Placement check: compare the recorded sign, house and retrograde flag before drawing a conclusion. If a fact is missing, keep the interpretation provisional.",
        "Nakshatra lens": f"Nakshatra check: the supplied lunar-mansion label is {nak}. Treat its traditional symbolism as a secondary layer; do not let it override the calculated sign or house.",
        "Navamsa lens": f"Navamsa check: the supplied D9 sign is {nav}. Compare it with the main-chart placement; this report does not calculate a full set of divisional-chart strengths.",
        "House context": f"House check: the recorded whole-sign house is {house if house is not None else 'not supplied'}. Consider its topics alongside the sign and actual occupants.",
        "Balanced expression": "Balance check: the same placement can have constructive and cautionary traditional readings. Look for observable evidence before accepting either.",
        "Daily application": "Practical exercise: choose one small behaviour connected with this theme, measure it for seven days, and review what actually changed.",
        "Relationships": "Conversation prompt: ask a trusted person for a concrete example of how this theme appears in day-to-day communication, then compare it with your experience.",
        "Reflection": "Journal prompt: write one supporting fact, one counterexample and one unanswered question. Keep symbolism separate from what you can verify."
    }
    lens_notes_hi = {
        "Core placement": "स्थिति की जाँच: निष्कर्ष से पहले दर्ज राशि, भाव और वक्री स्थिति की तुलना करें। कोई तथ्य अनुपलब्ध हो तो व्याख्या को अस्थायी मानें।",
        "Nakshatra lens": f"नक्षत्र की जाँच: उपलब्ध जन्म-नक्षत्र {nak} है। इसके पारंपरिक प्रतीकात्मक अर्थ को सहायक संदर्भ मानें; इसे गणना की गई राशि या भाव से ऊपर न रखें।",
        "Navamsa lens": f"नवांश की जाँच: उपलब्ध डी-९ राशि {nav} है। इसकी तुलना मुख्य कुंडली की स्थिति से करें; इस रिपोर्ट में सभी वर्ग-कुंडलियों के बल की गणना नहीं है।",
        "House context": f"भाव की जाँच: दर्ज पूर्ण राशि भाव {house_display} है। ग्रह को अलग पढ़ने के बजाय भाव के विषय, राशि और अन्य स्थित ग्रहों को साथ देखें।",
        "Balanced expression": "संतुलन की जाँच: एक ही स्थिति के सहायक और सावधानी वाले दोनों पारंपरिक अर्थ हो सकते हैं। निष्कर्ष से पहले अपने जीवन के प्रत्यक्ष उदाहरण देखें।",
        "Daily application": "व्यावहारिक अभ्यास: इस विषय से जुड़ा एक छोटा व्यवहार चुनें, सात दिनों तक उसकी प्रगति मापें और वास्तविक बदलाव की समीक्षा करें।",
        "Relationships": "संवाद का प्रश्न: किसी भरोसेमंद व्यक्ति से पूछें कि यह विषय रोज़मर्रा के संवाद में किस ठोस उदाहरण से दिखाई देता है। इसकी तुलना अपने अनुभव से करें।",
        "Reflection": "आत्ममंथन का प्रश्न: एक सहायक तथ्य, एक विपरीत उदाहरण और एक अनुत्तरित प्रश्न लिखें। प्रतीकात्मक व्याख्या को सत्यापित तथ्यों से अलग रखें।"
    }
    lens_note = (lens_notes_hi if hindi else lens_notes_en).get(angle[0], "")
    topic_context = _topic_context(chart, topic[0], hindi)
    return "\n\n".join([topic_context, openings[variant%3], middle[(variant+page_no)%3], *detail, lens_note, ending[(variant+2)%3]])

async def generate_report_pages(data):
    """Generate distinct, chart-grounded pages locally; no API key or network call."""
    chart=data["chart"]; total=max(0,int(data["pages"])-1); result=[]
    hindi=data.get("language")=="hi"
    for offset in range(total):
        page_no=offset+2
        planet=PLANETS[offset % len(PLANETS)]
        topic=TOPICS[offset % len(TOPICS)]
        angle=ANGLES[offset % len(ANGLES)]
        variant=(offset // (len(PLANETS)*len(ANGLES))) % 3
        pname=PLANETS_HI[planet] if hindi else planet
        title=(f"{topic[1]} — {ANGLE_HI[ANGLES.index(angle)]} ({_hi_digits(page_no-1)})" if hindi else f"{topic[2]} — {angle[0]} ({page_no-1})")
        content=_page_text(data,page_no,topic,planet,angle,variant)
        result.append({"page":page_no,"topic_key":topic[0],"title":title,"content":content})
    return result
