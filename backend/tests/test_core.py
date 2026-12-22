from datetime import date, time
from app.vedic import build_chart
from app.reports import create_kundli_pdf
from pypdf import PdfReader
from io import BytesIO

SAMPLE={
 "name":"Preview User","birth_date":date(2000,1,1),"birth_time":time(12,0),
 "place":"Jaipur","latitude":26.9124,"longitude":75.7873,"timezone":"Asia/Kolkata"
}

def test_chart_has_expected_calculated_fields():
    chart=build_chart(SAMPLE)
    assert chart["system"]["ayanamsa"]=="Lahiri"
    assert len(chart["planets"])==9
    assert len(chart["houses"])==12
    assert chart["lagna_details"]["sign"] in ["Aries","Taurus","Gemini","Cancer","Leo","Virgo","Libra","Scorpio","Sagittarius","Capricorn","Aquarius","Pisces"]
    assert chart["planets"]["Moon"]["nakshatra"]\n    assert chart["lagna_navamsa"]["sign"]\n    assert chart["planets"]["Moon"]["navamsa"]["sign"]\n    assert chart["vimshottari_dasha"]["mahadasha_at_birth"]\n    assert chart["vimshottari_dasha"]["balance_at_birth_years"] > 0

def test_pdf_page_count_matches_requested_length():
    chart=build_chart(SAMPLE)
    payload={**SAMPLE,"chart":chart,"pages":15,"language":"en"}
    pdf=create_kundli_pdf(payload)
    reader=PdfReader(BytesIO(pdf))
    assert len(reader.pages)==15
