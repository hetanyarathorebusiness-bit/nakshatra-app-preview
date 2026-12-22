"""A4 Kundli PDF renderer with explicit calculated-fact disclosures."""
from io import BytesIO
import glob
import os
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, Table, TableStyle
from xml.sax.saxutils import escape

def _font_name():
    candidates = glob.glob("/usr/share/fonts/truetype/noto/*Devanagari*Regular*.ttf") + glob.glob("/usr/share/fonts/truetype/noto/NotoSansDevanagari-Regular.ttf")
    if candidates:
        try:
            if "NakshatraDevanagari" not in pdfmetrics.getRegisteredFontNames():
                pdfmetrics.registerFont(TTFont("NakshatraDevanagari", candidates[0], shapable=True))
            return "NakshatraDevanagari"
        except Exception:
            pass
    return "Helvetica"

PLANETS_HI = {"Sun":"सूर्य","Moon":"चंद्रमा","Mars":"मंगल","Mercury":"बुध","Jupiter":"गुरु","Venus":"शुक्र","Saturn":"शनि","Rahu":"राहु","Ketu":"केतु"}

def _hi_digits(value):
    return str(value).translate(str.maketrans("0123456789","०१२३४५६७८९"))

def _mixed_markup(value, devanagari_font):
    """Keep Latin names, times and place names visible in Hindi PDFs."""
    escaped = escape(str(value))
    formatted = []
    current = []
    current_is_devanagari = None
    for character in escaped:
        is_devanagari = 0x0900 <= ord(character) <= 0x097F
        if current and is_devanagari != current_is_devanagari:
            selected_font = devanagari_font if current_is_devanagari else "Helvetica"
            formatted.append(f'<font name="{selected_font}">{"".join(current)}</font>')
            current = []
        current_is_devanagari = is_devanagari
        current.append(character)
    if current:
        selected_font = devanagari_font if current_is_devanagari else "Helvetica"
        formatted.append(f'<font name="{selected_font}">{"".join(current)}</font>')
    return "".join(formatted)

def _hi_sign(value):
    signs=["Aries","Taurus","Gemini","Cancer","Leo","Virgo","Libra","Scorpio","Sagittarius","Capricorn","Aquarius","Pisces"]
    hindi=["मेष","वृषभ","मिथुन","कर्क","सिंह","कन्या","तुला","वृश्चिक","धनु","मकर","कुंभ","मीन"]
    return hindi[signs.index(value)] if value in signs else value

def _hi_nak(value):
    names=["Ashwini","Bharani","Krittika","Rohini","Mrigashira","Ardra","Punarvasu","Pushya","Ashlesha","Magha","Purva Phalguni","Uttara Phalguni","Hasta","Chitra","Swati","Vishakha","Anuradha","Jyeshtha","Mula","Purva Ashadha","Uttara Ashadha","Shravana","Dhanishta","Shatabhisha","Purva Bhadrapada","Uttara Bhadrapada","Revati"]
    hindi=["अश्विनी","भरणी","कृत्तिका","रोहिणी","मृगशिरा","आर्द्रा","पुनर्वसु","पुष्य","आश्लेषा","मघा","पूर्वा फाल्गुनी","उत्तरा फाल्गुनी","हस्त","चित्रा","स्वाती","विशाखा","अनुराधा","ज्येष्ठा","मूल","पूर्वाषाढ़ा","उत्तराषाढ़ा","श्रवण","धनिष्ठा","शतभिषा","पूर्वाभाद्रपद","उत्तराभाद्रपद","रेवती"]
    return hindi[names.index(value)] if value in names else value

def _method_label(chart, hindi=False):
    system = chart.get("system") or {}
    modes = set(system.get("ephemeris_modes") or [])
    if modes == {"Swiss Ephemeris files", "Moshier analytical fallback"}:
        mode_en = "Swiss Ephemeris files + Moshier analytical fallback"
        mode_hi = "स्विस इफेमेरिस फ़ाइलें + मोशियर विश्लेषणात्मक विकल्प"
    elif modes == {"Swiss Ephemeris files"}:
        mode_en = "Swiss Ephemeris files"
        mode_hi = "स्विस इफेमेरिस फ़ाइलें"
    elif modes == {"Moshier analytical fallback"}:
        mode_en = "Moshier analytical fallback"
        mode_hi = "मोशियर विश्लेषणात्मक विकल्प"
    elif modes:
        mode_en = ", ".join(sorted(modes))
        mode_hi = "मिश्रित ग्रह-गणना मोड"
    else:
        mode_en = "ephemeris mode not recorded"
        mode_hi = "ग्रह-गणना मोड दर्ज नहीं"
    if hindi:
        return f"निरयन राशि चक्र • लाहिड़ी अयनांश • {mode_hi} • पूर्ण राशि भाव"
    zodiac = str(system.get("zodiac", "sidereal")).title()
    ayanamsa = str(system.get("ayanamsa", "Lahiri"))
    houses = str(system.get("house_system", "Whole-sign houses"))
    return f"{zodiac} zodiac • {ayanamsa} ayanamsa • {mode_en} • {houses}"


def create_kundli_pdf(data):
    pages=int(data["pages"]); chart=data["chart"]; hindi=data.get("language")=="hi"
    buf=BytesIO()
    doc=SimpleDocTemplate(buf,pagesize=A4,rightMargin=18*mm,leftMargin=18*mm,topMargin=17*mm,bottomMargin=18*mm,
      title="नक्षत्र व्यक्तिगत कुंडली" if hindi else "Nakshatra Personal Kundli")
    styles=getSampleStyleSheet(); font=_font_name() if hindi else "Helvetica"
    title=ParagraphStyle("NakTitle",parent=styles["Title"],fontName=font,textColor=colors.HexColor("#64243A"),fontSize=22,leading=29,alignment=TA_CENTER)
    heading=ParagraphStyle("NakHeading",parent=styles["Heading2"],fontName=font,textColor=colors.HexColor("#7A263F"),fontSize=13,leading=18,spaceAfter=8)
    body=ParagraphStyle("NakBody",parent=styles["BodyText"],fontName=font,fontSize=9,leading=14,spaceAfter=7)
    if hindi:
        cover_sub="व्यक्तिगत वैदिक ज्योतिष रिपोर्ट"; prepared="तैयार की गई"; birth="जन्म"; requested="रिपोर्ट के पृष्ठ"; method="निरयन राशि चक्र | लाहिड़ी अयनांश | स्विस इफेमेरिस | पूर्ण राशि भाव"
        disclaimer="यह पारंपरिक ज्योतिषीय व्याख्या है, वैज्ञानिक निश्चितता नहीं। यह चिकित्सा, कानूनी या वित्तीय सलाह नहीं है और भविष्य की घटनाओं की गारंटी नहीं देती।"
        asc_label="गणना किया गया लग्न"; moon_label="गणना किया गया चंद्रमा"; body_header="ग्रह"; sign_header="राशि"; nak_header="नक्षत्र"; house_header="भाव"; d9_header="नवांश"
        method_note="पद्धति टिप्पणी: व्याख्या केवल उपलब्ध गणना किए गए कुंडली तथ्यों पर आधारित है। जिन तकनीकों की गणना नहीं हुई, उन्हें मानकर नहीं चला गया है।"
        unavailable="गणना उपलब्ध नहीं"
        method=_method_label(chart, True)
    else:
        cover_sub="Personal Vedic Astrology Report"; prepared="Prepared for"; birth="Birth"; requested="Requested pages"; method=_method_label(chart, False)
        disclaimer="This is a traditional astrological interpretation, not scientific certainty. It is not medical, legal or financial advice and does not guarantee future events."
        asc_label="Calculated ascendant"; moon_label="Calculated Moon"; body_header="Body"; sign_header="Sign"; nak_header="Nakshatra"; house_header="House"; d9_header="D9"
        method_note="Method note: Interpretations use only supplied calculated chart facts. Techniques not calculated are not inferred."
        unavailable="Not calculated"
    birth_data=chart.get("birth",{})
    name=_mixed_markup(data.get("name",""),font) if hindi else escape(str(data.get("name","")))
    place=_mixed_markup(data.get("place",birth_data.get("place","")),font) if hindi else escape(str(data.get("place",birth_data.get("place",""))))
    birth_time=_mixed_markup(_hi_digits(str(data["birth_time"]).replace("AM","पूर्वाह्न").replace("PM","अपराह्न")),font) if hindi else escape(str(data["birth_time"]))
    story=[Spacer(1,25*mm),Paragraph("नक्षत्र" if hindi else "NAKSHATRA",title),Paragraph(cover_sub,heading),Spacer(1,8*mm),
      Paragraph(f"{prepared}: {name}",body),
      Paragraph(f"{birth}: {(_hi_digits(str(data['birth_date'])[8:10]+'/'+str(data['birth_date'])[5:7]+'/'+str(data['birth_date'])[:4]) if hindi and len(str(data['birth_date']))>=10 else escape(str(data['birth_date'])))} • {birth_time} • {place}",body),
      Paragraph(f"{requested}: {_hi_digits(pages) if hindi else pages}",body),Paragraph(method,body),Spacer(1,15*mm),Paragraph(disclaimer,body),PageBreak()]
    planets=chart.get("planets",{}); generated=data.get("generated_pages",[])
    for page_no in range(2,pages+1):
        idx=page_no-2
        page=generated[idx] if idx<len(generated) else None
        page_title=escape(str(page.get("title","व्यक्तिगत कुंडली विश्लेषण" if hindi else "Personal chart interpretation") if page else ("सीमाएँ और उपलब्ध तथ्य" if hindi else "Limits and available facts")))
        content=str(page.get("content","") if page else (method_note))
        story.append(Paragraph(f"{_hi_digits(page_no-1) if hindi else page_no-1}. {page_title}",heading))
        if page and page.get("topic_key") == "Ascendant":
            asc=chart.get("lagna_details",{})
            text=f"{asc_label}: {_hi_sign(asc.get('sign',unavailable))} • {_hi_digits(asc.get('degrees_in_sign','—'))}° • {_hi_nak(asc.get('nakshatra','—'))}. नवांश: {_hi_sign(chart.get('lagna_navamsa',{}).get('sign',unavailable))}." if hindi else f"{asc_label}: {asc.get('sign',unavailable)} at {asc.get('degrees_in_sign','—')}°; Nakshatra {asc.get('nakshatra','—')}; Navamsa {chart.get('lagna_navamsa',{}).get('sign',unavailable)}."
            story.append(Paragraph(escape(text),body))
        elif page and page.get("topic_key") == "Moon and Nakshatra":
            moon=planets.get("Moon",{})
            text=f"{moon_label}: {_hi_sign(moon.get('sign',unavailable))} • {_hi_nak(moon.get('nakshatra','—'))} • पाद {_hi_digits(moon.get('pada','—'))}. जन्म के समय महादशा: {PLANETS_HI.get(chart.get('vimshottari_dasha',{}).get('mahadasha_at_birth'),unavailable)}।" if hindi else f"{moon_label}: {moon.get('sign',unavailable)} • {moon.get('nakshatra','—')} • pada {moon.get('pada','—')}. Mahadasha at birth: {chart.get('vimshottari_dasha',{}).get('mahadasha_at_birth',unavailable)}."
            story.append(Paragraph(escape(text),body))
        elif page and page.get("topic_key") == "Planetary map":
            rows=[[body_header,sign_header,"अंश°" if hindi else "Longitude°",nak_header,house_header,d9_header]]
            for pname,p in planets.items():
                label={"Sun":"सूर्य","Moon":"चंद्रमा","Mars":"मंगल","Mercury":"बुध","Jupiter":"गुरु","Venus":"शुक्र","Saturn":"शनि","Rahu":"राहु","Ketu":"केतु"}.get(pname,pname) if hindi else pname
                rows.append([label,_hi_sign(p.get("sign","—")) if hindi else p.get("sign","—"),_hi_digits(p.get("longitude","—")) if hindi else str(p.get("longitude","—")),_hi_nak(p.get("nakshatra","—")) if hindi else p.get("nakshatra","—"),_hi_digits(p.get("whole_sign_house","—")) if hindi else str(p.get("whole_sign_house","—")),_hi_sign((p.get("navamsa") or {}).get("sign","—")) if hindi else (p.get("navamsa") or {}).get("sign","—")])
            table=Table(rows,repeatRows=1,colWidths=[20*mm,25*mm,25*mm,35*mm,17*mm,18*mm])
            table.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),colors.HexColor("#64243A")),("TEXTCOLOR",(0,0),(-1,0),colors.white),("GRID",(0,0),(-1,-1),.35,colors.HexColor("#DCCBBE")),("FONTSIZE",(0,0),(-1,-1),6.5),("FONTNAME",(0,0),(-1,-1),font),("PADDING",(0,0),(-1,-1),3)]))
            story.append(table)
        for paragraph in content.split("\n\n"):
            cleaned=escape(paragraph.strip()).replace("\n","<br/>")
            if cleaned: story.append(Paragraph(cleaned,body))
        if page_no%5==0: story.append(Paragraph(method_note,body))
        if page_no<pages: story.append(PageBreak())
    def footer(canvas, document):
        canvas.saveState()
        canvas.setFont(font, 8)
        page_label = "पृष्ठ " if hindi else "Page "
        page_number = _hi_digits(document.page) if hindi else str(document.page)
        canvas.setFillColor(colors.HexColor("#806D68"))
        canvas.drawCentredString(A4[0] / 2, 9 * mm, page_label + page_number)
        canvas.restoreState()
    doc.build(story, onFirstPage=footer, onLaterPages=footer)
    return buf.getvalue()
