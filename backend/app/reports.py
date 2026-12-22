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
                pdfmetrics.registerFont(TTFont("NakshatraDevanagari", candidates[0]))
            return "NakshatraDevanagari"
        except Exception:
            pass
    return "Helvetica"

def create_kundli_pdf(data):
    pages=int(data["pages"]); chart=data["chart"]; hindi=data.get("language")=="hi"
    buf=BytesIO()
    doc=SimpleDocTemplate(buf,pagesize=A4,rightMargin=18*mm,leftMargin=18*mm,topMargin=17*mm,bottomMargin=18*mm,
      title="नक्षत्र व्यक्तिगत कुंडली" if hindi else "Nakshatra Personal Kundli")
    styles=getSampleStyleSheet(); font=_font_name()
    title=ParagraphStyle("NakTitle",parent=styles["Title"],fontName=font,textColor=colors.HexColor("#64243A"),fontSize=22,leading=29,alignment=TA_CENTER)
    heading=ParagraphStyle("NakHeading",parent=styles["Heading2"],fontName=font,textColor=colors.HexColor("#7A263F"),fontSize=13,leading=18,spaceAfter=8)
    body=ParagraphStyle("NakBody",parent=styles["BodyText"],fontName=font,fontSize=9,leading=14,spaceAfter=7)
    if hindi:
        cover_sub="व्यक्तिगत वैदिक ज्योतिष रिपोर्ट"; prepared="तैयार की गई"; birth="जन्म"; requested="रिपोर्ट के पृष्ठ"; method="निरयन राशि चक्र • लाहिड़ी अयनांश • स्विस एपhemeris • पूर्ण राशि भाव"
        disclaimer="यह पारंपरिक ज्योतिषीय व्याख्या है, वैज्ञानिक निश्चितता नहीं। यह चिकित्सा, कानूनी या वित्तीय सलाह नहीं है और भविष्य की घटनाओं की गारंटी नहीं देती।"
        asc_label="गणना किया गया लग्न"; moon_label="गणना किया गया चंद्रमा"; body_header="ग्रह"; sign_header="राशि"; nak_header="नक्षत्र"; house_header="भाव"; d9_header="नवांश"
        method_note="पद्धति टिप्पणी: व्याख्या केवल उपलब्ध गणना किए गए कुंडली तथ्यों पर आधारित है। जिन तकनीकों की गणना नहीं हुई, उन्हें मानकर नहीं चला गया है।"
        unavailable="गणना उपलब्ध नहीं"
    else:
        cover_sub="Personal Vedic Astrology Report"; prepared="Prepared for"; birth="Birth"; requested="Requested pages"; method="Sidereal zodiac • Lahiri ayanamsa • Swiss Ephemeris • Whole-sign houses"
        disclaimer="This is a traditional astrological interpretation, not scientific certainty. It is not medical, legal or financial advice and does not guarantee future events."
        asc_label="Calculated ascendant"; moon_label="Calculated Moon"; body_header="Body"; sign_header="Sign"; nak_header="Nakshatra"; house_header="House"; d9_header="D9"
        method_note="Method note: Interpretations use only supplied calculated chart facts. Techniques not calculated are not inferred."
        unavailable="Not calculated"
    birth_data=chart.get("birth",{})
    name=escape(str(data.get("name","")))
    place=escape(str(data.get("place",birth_data.get("place",""))))
    story=[Spacer(1,25*mm),Paragraph("नक्षत्र" if hindi else "NAKSHATRA",title),Paragraph(cover_sub,heading),Spacer(1,8*mm),
      Paragraph(f"{prepared}: {name}",body),
      Paragraph(f"{birth}: {data['birth_date']} • {data['birth_time']} • {place}",body),
      Paragraph(f"{requested}: {pages}",body),Paragraph(method,body),Spacer(1,15*mm),Paragraph(disclaimer,body),PageBreak()]
    planets=chart.get("planets",{}); generated=data.get("generated_pages",[])
    for page_no in range(2,pages+1):
        idx=page_no-2
        page=generated[idx] if idx<len(generated) else None
        page_title=escape(str(page.get("title","व्यक्तिगत कुंडली विश्लेषण" if hindi else "Personal chart interpretation") if page else ("सीमाएँ और उपलब्ध तथ्य" if hindi else "Limits and available facts")))
        content=str(page.get("content","") if page else (method_note))
        story.append(Paragraph(f"{page_no-1}. {page_title}",heading))
        if page_no==2:
            asc=chart.get("lagna_details",{})
            text=f"{asc_label}: {asc.get('sign',unavailable)} • {asc.get('degrees_in_sign','—')}° • {asc.get('nakshatra','—')}. नवांश: {chart.get('lagna_navamsa',{}).get('sign',unavailable)}." if hindi else f"{asc_label}: {asc.get('sign',unavailable)} at {asc.get('degrees_in_sign','—')}°; Nakshatra {asc.get('nakshatra','—')}; Navamsa {chart.get('lagna_navamsa',{}).get('sign',unavailable)}."
            story.append(Paragraph(escape(text),body))
        elif page_no==3:
            moon=planets.get("Moon",{})
            text=f"{moon_label}: {moon.get('sign',unavailable)} • {moon.get('nakshatra','—')} • पाद {moon.get('pada','—')}. जन्म के समय महादशा: {chart.get('vimshottari_dasha',{}).get('mahadasha_at_birth',unavailable)}।" if hindi else f"{moon_label}: {moon.get('sign',unavailable)} • {moon.get('nakshatra','—')} • pada {moon.get('pada','—')}. Mahadasha at birth: {chart.get('vimshottari_dasha',{}).get('mahadasha_at_birth',unavailable)}."
            story.append(Paragraph(escape(text),body))
        elif page_no==4:
            rows=[[body_header,sign_header,"अंश°" if hindi else "Longitude°",nak_header,house_header,d9_header]]
            for pname,p in planets.items():
                label={"Sun":"सूर्य","Moon":"चंद्रमा","Mars":"मंगल","Mercury":"बुध","Jupiter":"गुरु","Venus":"शुक्र","Saturn":"शनि","Rahu":"राहु","Ketu":"केतु"}.get(pname,pname) if hindi else pname
                rows.append([label,p.get("sign","—"),str(p.get("longitude","—")),p.get("nakshatra","—"),str(p.get("whole_sign_house","—")),(p.get("navamsa") or {}).get("sign","—")])
            table=Table(rows,repeatRows=1,colWidths=[20*mm,25*mm,25*mm,35*mm,17*mm,18*mm])
            table.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),colors.HexColor("#64243A")),("TEXTCOLOR",(0,0),(-1,0),colors.white),("GRID",(0,0),(-1,-1),.35,colors.HexColor("#DCCBBE")),("FONTSIZE",(0,0),(-1,-1),6.5),("FONTNAME",(0,0),(-1,-1),font),("PADDING",(0,0),(-1,-1),3)]))
            story.append(table)
        for paragraph in content.split("\n\n"):
            cleaned=escape(paragraph.strip()).replace("\n","<br/>")
            if cleaned: story.append(Paragraph(cleaned,body))
        if page_no%5==0: story.append(Paragraph(method_note,body))
        if page_no<pages: story.append(PageBreak())
    doc.build(story)
    return buf.getvalue()
