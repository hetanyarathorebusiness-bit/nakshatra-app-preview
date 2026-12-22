from datetime import date, time
from io import BytesIO

from pypdf import PdfReader
import pytest

import swisseph as swe

from app.vedic import build_chart, _birth_local_datetime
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
    assert chart["system"]["validation_status"] == "partial_independent_reference_check"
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


def test_mars_position_matches_independent_jpl_horizons_fixture():
    # JPL Horizons published apparent geocentric ecliptic coordinates for Mars
    # at JD 2457686.5 TT (2016-10-25 00:00 TT), quantities 2 and 31.
    # Source: Swiss Ephemeris Appendix C, section 8.3.5, which reproduces the
    # NASA JPL Horizons fixture and documents the reference-frame difference.
    jd_tt = 2457686.5
    jd_ut = jd_tt
    for _ in range(4):
        jd_ut = jd_tt - swe.deltat(jd_ut)
    position, _flags = swe.calc_ut(jd_ut, swe.MARS, swe.FLG_SWIEPH | swe.FLG_SPEED)
    assert abs(position[0] - 288.9700709) < 0.001
    assert abs(position[1] - (-2.0525054)) < 0.001


def test_birth_timezone_rejects_nonexistent_daylight_saving_time():
    with pytest.raises(ValueError, match="does not exist"):
        _birth_local_datetime(date(2024, 3, 10), time(2, 30), "America/New_York")


def test_birth_timezone_rejects_ambiguous_daylight_saving_time():
    with pytest.raises(ValueError, match="ambiguous"):
        _birth_local_datetime(date(2024, 11, 3), time(1, 30), "America/New_York")


def test_birth_timezone_preserves_unambiguous_local_wall_time():
    local = _birth_local_datetime(date(2024, 11, 3), time(3, 30), "America/New_York")
    assert local.isoformat() == "2024-11-03T03:30:00-05:00"
