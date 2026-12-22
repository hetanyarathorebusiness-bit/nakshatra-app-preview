"""Structured PDF renderer. Does not pad pages with repeated filler."""
from io import BytesIO
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet,ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,PageBreak,Table,TableStyle\nfrom xml.sax.saxutils import escape

CHAPTERS=[
("Birth details and calculation method","Birth data, timezone, coordinates, sidereal zodiac, ayanamsa and calculation version."),
("Ascendant and chart overview","Ascendant sign, degree and whole-sign house framework."),
("Moon sign and birth Nakshatra","Moon placement, lunar mansion and pada from the calculated chart."),
("Sun and planetary placements","Calculated planetary signs, degrees, nakshatras and retrograde flags."),
("The twelve houses","House-by-house sign and planetary occupancy overview."),
("Rahu and Ketu axis","Calculated lunar-node placements and traditional interpretive themes."),
("Career and vocation","Reflective traditional themes; no guaranteed career outcome."),
("Education and learning","Reflective themes related to learning and skills."),
("Relationships and partnership","Traditional relationship themes, not deterministic predictions."),
("Resources and finances","Traditional themes, not investment advice."),
("Family and home","Traditional themes associated with family and domestic life."),
("Wellbeing and routines","Non-medical reflection only; no diagnosis or health prediction."),
("Strengths and areas for reflection","Balanced synthesis of available placements."),
("Glossary and limitations","Terminology, missing calculations and methodology.")
]

def create_kundli_pdf(data):
    pages=data["pages"]
    chart=data["chart"]
    buf=BytesIO()
    doc=SimpleDocTemplate(buf,pagesize=A4,rightMargin=18*mm,leftMargin=18*mm,topMargin=17*mm,bottomMargin=18*mm,title="Nakshatra Personal Kundli")
    styles=getSampleStyleSheet()
    title=ParagraphStyle("NakTitle",parent=styles["Title"],textColor=colors.HexColor("#64243A"),fontSize=22,leading=27,alignment=TA_CENTER)
    heading=ParagraphStyle("NakHeading",parent=styles["Heading2"],textColor=colors.HexColor("#7A263F"),fontSize=13,leading=17,spaceAfter=8)
    body=ParagraphStyle("NakBody",parent=styles["BodyText"],fontSize=9,leading=13,spaceAfter=7)
    story=[Spacer(1,30*mm),Paragraph("NAKSHATRA",title),Paragraph("Personal Vedic Astrology Report",heading),Spacer(1,8*mm),
      Paragraph("Prepared for: "+data["name"],body),
      Paragraph(f"Birth: {data['birth_date']} • {data['birth_time']} • {data['place']}",body),
      Paragraph(f"Requested format: {pages} pages",body),
      Paragraph("Sidereal zodiac • Lahiri ayanamsa • Swiss Ephemeris • Whole-sign houses",body),
      Spacer(1,18*mm),Paragraph("This is a traditional astrology interpretation, not scientific, medical, legal or financial advice. It does not guarantee future events.",body),PageBreak()]
    planets=chart.get("planets",{})
    generated = data.get("generated_pages", [])
    for page_no in range(2,pages+1):
        page_index=page_no-2
        if page_index < len(generated):
            page=generated[page_index]
            page_title=escape(str(page.get("title","Personal chart reading")))
            content=str(page.get("content",""))
        else:
            chapter_index=((page_no-2)*len(CHAPTERS))//max(1,pages-1)
            chapter,summary=CHAPTERS[min(chapter_index,len(CHAPTERS)-1)]
            page_title=escape(chapter)
            content=summary+" This is a structural preview page; chart-specific AI narrative has not been supplied to the renderer."
        story.append(Paragraph(f"{page_no-1}. {page_title}",heading))
        if page_no==2:
            asc=chart.get("lagna_details",{})
            story.append(Paragraph(escape(f"Calculated ascendant: {asc.get('sign','Not available')} at {asc.get('degrees_in_sign','—')} degrees; Nakshatra {asc.get('nakshatra','—')}. Navamsa: {chart.get('lagna_navamsa',{}).get('sign','not calculated')}."),body))
        elif page_no==3:
            moon=planets.get("Moon",{})
            story.append(Paragraph(escape(f"Calculated Moon: {moon.get('sign','Not calculated')} • {moon.get('nakshatra','—')} • pada {moon.get('pada','—')}. Vimshottari Mahadasha at birth: {chart.get('vimshottari_dasha',{}).get('mahadasha_at_birth','not calculated')}."),body))
        elif page_no==4:
            rows=[["Body","Sign","Longitude°","Nakshatra","House","D9"]]
            for name,p in planets.items():
                rows.append([name,p.get("sign","—"),str(p.get("longitude","—")),p.get("nakshatra","—"),str(p.get("whole_sign_house","—")),p.get("navamsa",{}).get("sign","—")])
            table=Table(rows,repeatRows=1,colWidths=[20*mm,25*mm,25*mm,35*mm,17*mm,18*mm])
            table.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),colors.HexColor("#64243A")),("TEXTCOLOR",(0,0),(-1,0),colors.white),("GRID",(0,0),(-1,-1),.35,colors.HexColor("#DCCBBE")),("FONTSIZE",(0,0),(-1,-1),6.5),("PADDING",(0,0),(-1,-1),3)]))
            story.append(table)
        for paragraph in content.split("\\n\\n"):
            cleaned=escape(paragraph.strip()).replace("\\n","<br/>")
            if cleaned:
                story.append(Paragraph(cleaned,body))
        if page_no%5==0:
            story.append(Paragraph("Method note: Interpretations are based only on the supplied chart facts. Uncalculated techniques are not inferred.",body))
        if page_no<pages:
            story.append(PageBreak())
    doc.build(story)
    return buf.getvalue()
