from datetime import date, time
from io import BytesIO

from pypdf import PdfReader
import pytest

from app.vedic import build_chart
from app.reports import create_kundli_pdf

SAMPLE = {
    "name": "Preview User",
    "birth_date": date(2000, 1, 1),
    "birth_time": time(12, 0),
    "place": "Jaipur",
    "latitude": 26.9124,
    "longitude": 75.7873,
    "timezone": "Asia/Kolkata",
}

def test_chart_has_calculated_vedic_fields():
    chart = build_chart(SAMPLE)
    assert chart["system"]["ayanamsa"] == "Lahiri"
    assert len(chart["planets"]) == 9
    assert len(chart["houses"]) == 12
    assert chart["lagna_details"]["sign"] in ["Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo", "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces"]
    assert chart["planets"]["Moon"]["nakshatra"]
    assert chart["lagna_navamsa"]["sign"]
    assert chart["planets"]["Moon"]["navamsa"]["sign"]
    assert chart["vimshottari_dasha"]["mahadasha_at_birth"]
    assert chart["vimshottari_dasha"]["balance_at_birth_years"] > 0

@pytest.mark.parametrize("page_count", [15, 50, 100, 200])
def test_pdf_page_count_matches_requested_length(page_count):
    chart = build_chart(SAMPLE)
    payload = {**SAMPLE, "chart": chart, "pages": page_count, "language": "en"}
    pdf = create_kundli_pdf(payload)
    reader = PdfReader(BytesIO(pdf))
    assert len(reader.pages) == page_count
    assert len(pdf) > 1000

def test_pdf_renderer_accepts_generated_page_narratives():
    chart = build_chart(SAMPLE)
    generated = [{"page": i + 2, "title": f"Chapter {i + 1}", "content": " ".join(["A chart-grounded interpretive paragraph."] * 18)} for i in range(14)]
    payload = {**SAMPLE, "chart": chart, "pages": 15, "language": "en", "generated_pages": generated}
    reader = PdfReader(BytesIO(create_kundli_pdf(payload)))
    assert len(reader.pages) == 15
