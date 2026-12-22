from datetime import date, time, datetime
from zoneinfo import ZoneInfo
import asyncio
import re
import math
from io import BytesIO

from pypdf import PdfReader
import pytest

import swisseph as swe

from app.vedic import build_chart, _birth_local_datetime, detail, navamsa
from app.dasha import vimshottari, NAK_SIZE, LORDS
from app.reports import create_kundli_pdf
from app.report_ai import generate_report_pages, _fact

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
    modes_by_body = chart["system"]["ephemeris_mode_by_body"]
    assert set(modes_by_body) == set(chart["planets"])
    assert modes_by_body["Ketu"] == "Derived from mean Rahu node"
    assert all(mode in {"Swiss Ephemeris files", "Moshier analytical fallback", "Unidentified ephemeris mode"} for name, mode in modes_by_body.items() if name != "Ketu")
    assert chart["system"]["ephemeris_modes"] == sorted(set(mode for name, mode in modes_by_body.items() if name != "Ketu"))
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
    # Source: Swiss Ephemeris Appendix C, section 8.3.5. The default Swiss
    # Ephemeris frame (IAU 2000/2006) differs from Horizons' IAU 1976/1980
    # apparent frame by about 46–49 mas in longitude and up to 41 mas in
    # latitude for this epoch. 0.00002 degrees (~72 mas) allows that documented
    # frame offset plus compressed-ephemeris precision without a loose 0.72"
    # tolerance. This is a tropical reference fixture, not a sidereal-chart test.
    jd_tt = 2457686.5
    jd_ut = jd_tt
    for _ in range(4):
        jd_ut = jd_tt - swe.deltat(jd_ut)
    position, used_flags = swe.calc_ut(jd_ut, swe.MARS, swe.FLG_SWIEPH | swe.FLG_SPEED)
    assert used_flags & (swe.FLG_SWIEPH | swe.FLG_MOSEPH)
    # The CI/Render container currently has no external Swiss .se1 files, so
    # PySwisseph falls back to Moshier (observed longitude delta ~0.0000433°).
    # Keep the tighter threshold for Swiss files and a measured, explicit one
    # for the Moshier fallback rather than hiding both behind a loose tolerance.
    tolerance = 0.00002 if used_flags & swe.FLG_SWIEPH else 0.00005
    assert abs(position[0] - 288.9700709) < tolerance
    assert abs(position[1] - (-2.0525054)) < tolerance



def test_venus_position_matches_astronomical_almanac_reference():
    # Swiss Ephemeris Appendix D, printed Astronomical Almanac example:
    # 17 Apr 2016 12:01:07.997 TT (JD 2457496.000787), Venus apparent
    # geocentric RA 00h55m53.8912s, Dec +04d23m25.333s.
    jd_tt = 2457496.000787
    jd_ut = jd_tt
    for _ in range(4):
        jd_ut = jd_tt - swe.deltat(jd_ut)
    position, used_flags = swe.calc_ut(
        jd_ut, swe.VENUS,
        swe.FLG_SWIEPH | swe.FLG_EQUATORIAL | swe.FLG_SPEED
    )
    assert used_flags & (swe.FLG_SWIEPH | swe.FLG_MOSEPH)
    expected_ra_deg = 13.97454625
    expected_dec_deg = 4.39037014
    # 0.001 degree = 3.6 arcsec; intentionally wider than the JPL-file
    # agreement because this CI image currently uses the Moshier fallback.
    assert abs(position[0] - expected_ra_deg) < 0.001
    assert abs(position[1] - expected_dec_deg) < 0.001


def test_jupiter_position_matches_independent_jpl_horizons_fixture():
    # Swiss Ephemeris Appendix C, JPL Horizons observer-table output:
    # geocentric apparent Jupiter position at 2016-10-25 00:00 TT.
    # Horizons reports 189.7497503 / +1.1132116 degrees. The published
    # comparison is for Jupiter's center of body; Swiss Ephemeris' ordinary
    # Jupiter calculation is the system barycenter, differing by only about
    # 0.02 arcsec for this example. CI uses the Moshier fallback, whose
    # observed difference is about 0.118 arcsec in longitude and 0.030 arcsec
    # in latitude. Keep explicit mode-aware tolerances below 0.2 arcsec.
    jd_tt = 2457686.5
    jd_ut = jd_tt
    for _ in range(4):
        jd_ut = jd_tt - swe.deltat(jd_ut)
    position, used_flags = swe.calc_ut(
        jd_ut, swe.JUPITER, swe.FLG_SWIEPH | swe.FLG_SPEED
    )
    assert used_flags & (swe.FLG_SWIEPH | swe.FLG_MOSEPH)
    tolerance = 0.00002 if used_flags & swe.FLG_SWIEPH else 0.00005
    assert abs(position[0] - 189.7497503) < tolerance
    assert abs(position[1] - 1.1132116) < tolerance


def test_mars_position_matches_published_jpl_reference_at_1800_epoch():
    # Swiss Ephemeris Appendix C, JPL Horizons apparent geocentric ecliptic
    # position for Mars at 25 Oct 1800 00:00 TT (JD 2378793.5).
    # This adds a second epoch but is a coarse Moshier-era regression guard;
    # it is not a claim of modern sub-arcsecond accuracy in 1800.
    jd_tt = 2378793.5
    jd_ut = jd_tt
    for _ in range(4):
        jd_ut = jd_tt - swe.deltat(jd_ut)
    position, used_flags = swe.calc_ut(
        jd_ut, swe.MARS, swe.FLG_SWIEPH | swe.FLG_SPEED
    )
    assert used_flags & (swe.FLG_SWIEPH | swe.FLG_MOSEPH)
    tolerance = 0.00002 if used_flags & swe.FLG_SWIEPH else 0.01
    assert abs(position[0] - 51.5928231) < tolerance
    assert abs(position[1] - (-0.9812193)) < tolerance


def test_birth_timezone_rejects_nonexistent_daylight_saving_time():
    with pytest.raises(ValueError, match="does not exist"):
        _birth_local_datetime(date(2024, 3, 10), time(2, 30), "America/New_York")


def test_birth_timezone_rejects_ambiguous_daylight_saving_time():
    with pytest.raises(ValueError, match="ambiguous"):
        _birth_local_datetime(date(2024, 11, 3), time(1, 30), "America/New_York")


def test_birth_timezone_preserves_unambiguous_local_wall_time():
    local = _birth_local_datetime(date(2024, 11, 3), time(3, 30), "America/New_York")
    assert local.isoformat() == "2024-11-03T03:30:00-05:00"


@pytest.mark.parametrize(
    "birth_date,birth_time,place,latitude,longitude,timezone",
    [
        (date(2026, 12, 22), time(10, 21), "Ajmer", 26.4499, 74.6399, "Asia/Kolkata"),
        (date(2024, 3, 10), time(3, 30), "New York", 40.7128, -74.0060, "America/New_York"),
        (date(2024, 10, 6), time(3, 30), "Sydney", -33.8688, 151.2093, "Australia/Sydney"),
    ],
)
def test_chart_timezone_and_planetary_invariants_across_locations(
    birth_date, birth_time, place, latitude, longitude, timezone
):
    data = {
        **SAMPLE,
        "birth_date": birth_date,
        "birth_time": birth_time,
        "place": place,
        "latitude": latitude,
        "longitude": longitude,
        "timezone": timezone,
    }
    chart = build_chart(data)
    assert chart["birth"]["timezone"] == timezone
    assert chart["birth"]["local_datetime"].endswith(
        _birth_local_datetime(birth_date, birth_time, timezone).strftime("%z")[:3]
        + ":" + _birth_local_datetime(birth_date, birth_time, timezone).strftime("%z")[3:]
    )
    asc_sign = chart["lagna_details"]["sign"]
    sign_order = ["Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo", "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces"]
    asc_index = sign_order.index(asc_sign)
    assert [h["sign"] for h in chart["houses"]] == [sign_order[(asc_index + i) % 12] for i in range(12)]
    for name, planet in chart["planets"].items():
        assert 0 <= planet["longitude"] < 360
        assert 1 <= planet["nakshatra_index"] <= 27
        assert 1 <= planet["pada"] <= 4
        assert 1 <= planet["whole_sign_house"] <= 12
    rahu = chart["planets"]["Rahu"]["longitude"]
    ketu = chart["planets"]["Ketu"]["longitude"]
    assert abs(((ketu - rahu) % 360) - 180) < 0.00001


def test_chart_calculation_is_reproducible_for_identical_input():
    first = build_chart(SAMPLE)
    second = build_chart(SAMPLE)
    assert first["lagna_details"] == second["lagna_details"]
    assert first["planets"] == second["planets"]
    assert first["houses"] == second["houses"]


def test_hindi_report_narratives_and_pdf_use_hindi_text():
    chart = build_chart(SAMPLE)
    payload = {**SAMPLE, "chart": chart, "pages": 15, "language": "hi"}
    generated = asyncio.run(generate_report_pages(payload))
    assert len(generated) == 14
    all_narrative = " ".join(page["title"] + " " + page["content"] for page in generated)
    assert "कुंडली" in all_narrative or "ग्रह" in all_narrative
    assert not re.search(r"\b[A-Za-z]{3,}\b", all_narrative)
    pdf = create_kundli_pdf({**payload, "generated_pages": generated})
    extracted = " ".join(page.extract_text() or "" for page in PdfReader(BytesIO(pdf)).pages)
    assert "नक्षत्र" in extracted or "कुंडली" in extracted
    assert "Reading focus" not in extracted


def test_hindi_report_uses_natural_house_ordinal_and_false_retrograde():
    chart = {
        "planets": {
            "Sun": {
                "sign": "Aries",
                "whole_sign_house": 1,
                "nakshatra": "Ashwini",
                "navamsa": {"sign": "Leo"},
                "retrograde": False,
            }
        }
    }
    fact = _fact(chart, "Sun", hindi=True)
    assert "पहले भाव" in fact
    assert "वक्री: नहीं।" in fact
    assert "नहीं/उपलब्ध नहीं" not in fact



def test_nakshatra_and_pada_boundaries_are_assigned_consistently():
    nak_size = 360 / 27
    pada_size = nak_size / 4
    just_before = detail(nak_size - 1e-7)
    at_boundary = detail(nak_size)
    assert just_before["nakshatra"] == "Ashwini"
    assert just_before["pada"] == 4
    assert at_boundary["nakshatra"] == "Bharani"
    assert at_boundary["nakshatra_index"] == 2
    assert at_boundary["pada"] == 1

    pada_before = detail(pada_size - 1e-7)
    pada_at = detail(pada_size)
    assert pada_before["pada"] == 1
    assert pada_at["pada"] == 2


def test_longitude_wraparound_and_sign_boundary_are_stable():
    assert detail(360)["longitude"] == 0
    assert detail(360)["sign"] == "Aries"
    assert detail(360)["nakshatra"] == "Ashwini"
    assert detail(-360) == detail(0)
    assert detail(720) == detail(0)
    assert detail(360 - 1e-7)["sign"] == "Pisces"
    assert detail(30 - 1e-7)["sign"] == "Aries"
    assert detail(30)["sign"] == "Taurus"


def test_navamsa_boundaries_follow_sign_modality_mapping():
    just_before = navamsa((30 / 9) - 1e-7)
    at_boundary = navamsa(30 / 9)
    assert just_before["sign"] == "Aries"
    assert at_boundary["sign"] == "Taurus"
    assert navamsa(30)["sign"] == "Capricorn"
    assert navamsa(360)["sign"] == "Aries"



@pytest.mark.parametrize(
    "longitude,expected_sign",
    [
        (0, "Aries"),
        (30, "Capricorn"),
        (60, "Libra"),
        (90, "Cancer"),
        (120, "Aries"),
        (150, "Capricorn"),
        (180, "Libra"),
        (210, "Cancer"),
        (240, "Aries"),
        (270, "Capricorn"),
        (300, "Libra"),
        (330, "Cancer"),
    ],
)
def test_navamsa_first_segment_mapping_for_all_twelve_signs(longitude, expected_sign):
    assert navamsa(longitude)["sign"] == expected_sign


def test_report_topics_include_matching_chart_context_and_pdf_sections():
    chart = build_chart(SAMPLE)
    payload = {**SAMPLE, "chart": chart, "pages": 16, "language": "en"}
    generated = asyncio.run(generate_report_pages(payload))

    assert generated[0]["topic_key"] == "Chart foundations"
    assert "Calculation basis:" in generated[0]["content"]
    assert generated[1]["topic_key"] == "Ascendant"
    assert "Calculated ascendant:" in generated[1]["content"]
    assert generated[2]["topic_key"] == "Moon and Nakshatra"
    assert "Moon placement:" in generated[2]["content"]
    assert generated[4]["topic_key"] == "Planetary map"
    assert "Planetary placement summary:" in generated[4]["content"]
    assert "Sun: Core placement" not in generated[0]["title"]

    pdf = create_kundli_pdf({**payload, "generated_pages": generated})
    page_texts = [page.extract_text() or "" for page in PdfReader(BytesIO(pdf)).pages]
    assert "Calculated ascendant" in page_texts[2]
    assert "Calculated Moon" in page_texts[3]
    assert "Body" in page_texts[5]


def test_hindi_report_topic_contexts_are_localised():
    chart = build_chart(SAMPLE)
    payload = {**SAMPLE, "chart": chart, "pages": 16, "language": "hi"}
    generated = asyncio.run(generate_report_pages(payload))
    assert generated[1]["topic_key"] == "Ascendant"
    assert "लग्न का गणना किया गया स्थान" in generated[1]["content"]
    assert generated[2]["topic_key"] == "Moon and Nakshatra"
    assert "चंद्रमा की स्थिति" in generated[2]["content"]
    assert generated[4]["topic_key"] == "Planetary map"
    assert "ग्रह-स्थिति सारांश" in generated[4]["content"]
    combined = " ".join(page["title"] + " " + page["content"] for page in generated)
    assert not re.search(r"\b[A-Za-z]{3,}\b", combined)



def _independent_tropical_ascendant(jd_ut, latitude, longitude):
    # Independent approximate spherical-astronomy solution: compute GMST,
    # mean obliquity, transform ecliptic points to RA/Dec, then solve the
    # eastern horizon crossing numerically (negative hour angle = rising).
    centuries = (jd_ut - 2451545.0) / 36525.0
    gmst = (
        280.46061837
        + 360.98564736629 * (jd_ut - 2451545.0)
        + 0.000387933 * centuries**2
        - centuries**3 / 38710000.0
    ) % 360.0
    local_sidereal = math.radians((gmst + longitude) % 360.0)
    obliquity = math.radians(
        23.439291 - 0.0130042 * centuries
        - 1.64e-7 * centuries**2 + 5.04e-7 * centuries**3
    )
    phi = math.radians(latitude)

    def horizon_value(ecliptic_longitude):
        lam = math.radians(ecliptic_longitude)
        right_ascension = math.atan2(
            math.cos(obliquity) * math.sin(lam), math.cos(lam)
        )
        declination = math.asin(math.sin(obliquity) * math.sin(lam))
        hour_angle = (local_sidereal - right_ascension + math.pi) % (2 * math.pi) - math.pi
        altitude_sine = (
            math.sin(phi) * math.sin(declination)
            + math.cos(phi) * math.cos(declination) * math.cos(hour_angle)
        )
        return altitude_sine, hour_angle

    previous_lon = 0.0
    previous_value, _ = horizon_value(previous_lon)
    for index in range(1, 3601):
        current_lon = index / 10.0
        current_value, _ = horizon_value(current_lon)
        if previous_value * current_value < 0:
            low, high = previous_lon, current_lon
            low_value = previous_value
            for _ in range(48):
                middle = (low + high) / 2
                middle_value, _ = horizon_value(middle)
                if low_value * middle_value > 0:
                    low, low_value = middle, middle_value
                else:
                    high = middle
            root = (low + high) / 2
            _, hour_angle = horizon_value(root)
            if hour_angle < 0:
                return root
        previous_lon, previous_value = current_lon, current_value
    raise AssertionError("Could not identify the eastern ecliptic horizon crossing")


@pytest.mark.parametrize(
    "jd_ut,latitude,longitude",
    [
        (swe.julday(2007, 4, 24, 4 + 51 / 60), 26.4499, 74.6399),
        (swe.julday(2024, 3, 10, 7.5), 40.7128, -74.0060),
        (swe.julday(2024, 10, 5, 16.5), -33.8688, 151.2093),
    ],
)
def test_tropical_ascendant_matches_independent_horizon_geometry(
    jd_ut, latitude, longitude
):
    _, ascmc = swe.houses_ex(jd_ut, latitude, longitude, b"P")
    independently_calculated = _independent_tropical_ascendant(
        jd_ut, latitude, longitude
    )
    difference = abs((ascmc[0] - independently_calculated + 180) % 360 - 180)
    # Mean sidereal time/obliquity approximation is intentionally independent
    # but less precise than Swiss Ephemeris' full nutation model.
    assert difference < 0.005


def test_vimshottari_nakshatra_boundaries_and_antardasha_partition():
    birth = datetime(2000, 1, 1, 12, 0)
    at_ashwini_start = vimshottari(0, birth, cycles=2)
    assert at_ashwini_start["mahadasha_at_birth"] == "Ketu"
    assert at_ashwini_start["balance_at_birth_years"] == pytest.approx(7.0)

    halfway_through_ashwini = vimshottari(NAK_SIZE / 2, birth, cycles=2)
    assert halfway_through_ashwini["mahadasha_at_birth"] == "Ketu"
    assert halfway_through_ashwini["balance_at_birth_years"] == pytest.approx(3.5)

    immediately_before_bharani = vimshottari(NAK_SIZE - 1e-8, birth, cycles=2)
    assert immediately_before_bharani["mahadasha_at_birth"] == "Ketu"

    at_bharani_start = vimshottari(NAK_SIZE, birth, cycles=2)
    assert at_bharani_start["mahadasha_at_birth"] == "Venus"
    first = at_bharani_start["mahadashas"][0]
    assert first["lord"] == "Venus"
    assert first["start"] == birth.isoformat()
    assert sum(item["duration_years"] for item in first["antardashas"]) == pytest.approx(20.0)
    expected_antardasha_lords = LORDS[LORDS.index("Venus"):] + LORDS[:LORDS.index("Venus")]
    assert [item["lord"] for item in first["antardashas"]] == expected_antardasha_lords
    assert first["end"] == at_bharani_start["mahadashas"][1]["full_start"]
    assert at_bharani_start["year_length_days"] == pytest.approx(365.2425)


def test_true_lahiri_ayanamsa_matches_indian_astronomical_ephemeris_reference():
    # Swiss Ephemeris documentation, IAE 1985 standard Lahiri value:
    # 23°15'00.658" at 21 March 1956, 00:00 TDT.
    jd_tt = swe.julday(1956, 3, 21, 0.0)
    jd_ut = jd_tt
    for _ in range(4):
        jd_ut = jd_tt - swe.deltat(jd_ut)
    swe.set_sid_mode(swe.SIDM_LAHIRI)
    _, actual = swe.get_ayanamsa_ex_ut(jd_ut, swe.FLG_SWIEPH)
    expected = 23 + 15 / 60 + 0.658 / 3600
    assert abs(actual - expected) < 0.0001  # 0.36 arcsec


def test_ascendant_uses_same_true_lahiri_ayanamsa_as_sidereal_planets():
    local = _birth_local_datetime(
        SAMPLE["birth_date"], SAMPLE["birth_time"], SAMPLE["timezone"]
    )
    utc = local.astimezone(ZoneInfo("UTC"))
    jd = swe.julday(
        utc.year, utc.month, utc.day,
        utc.hour + utc.minute / 60 + utc.second / 3600
    )
    _, ascmc = swe.houses_ex(jd, SAMPLE["latitude"], SAMPLE["longitude"], b"P")
    _, true_ayanamsa = swe.get_ayanamsa_ex_ut(jd, swe.FLG_SWIEPH)
    mean_ayanamsa = swe.get_ayanamsa_ut(jd)
    chart = build_chart(SAMPLE)
    expected_lagna = (ascmc[0] - true_ayanamsa) % 360
    difference = abs((chart["lagna"] - expected_lagna + 180) % 360 - 180)
    assert difference < 1e-9
    assert abs(true_ayanamsa - mean_ayanamsa) > 0.0001
