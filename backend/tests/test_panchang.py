from datetime import date, datetime
from zoneinfo import ZoneInfo

import swisseph as swe

from app.panchang import calculate_panchang, _jd


def test_hindu_sunrise_uses_center_no_refraction_convention():
    day = datetime(2026, 12, 22, 0, 0, tzinfo=ZoneInfo("Asia/Kolkata"))
    jd = _jd(day)
    ordinary_rc, ordinary = swe.rise_trans(
        jd, swe.SUN, swe.CALC_RISE, (74.6399, 26.4499, 0.0), 0.0, 15.0, swe.FLG_SWIEPH
    )
    hindu_rc, hindu = swe.rise_trans(
        jd, swe.SUN, swe.CALC_RISE | swe.BIT_HINDU_RISING,
        (74.6399, 26.4499, 0.0), 0.0, 15.0, swe.FLG_SWIEPH
    )
    assert ordinary_rc == 0 and hindu_rc == 0
    assert hindu[0] > ordinary[0]
    assert 150 < (hindu[0] - ordinary[0]) * 86400 < 360


def test_panchang_day_and_timings_are_location_aware():
    result = calculate_panchang(date(2026, 12, 22), 26.4499, 74.6399, "Asia/Kolkata", "Ajmer, Rajasthan, India")
    tz = ZoneInfo("Asia/Kolkata")
    sunrise = datetime.fromisoformat(result["sunrise"])
    sunset = datetime.fromisoformat(result["sunset"])
    next_sunrise = datetime.fromisoformat(result["next_sunrise"])
    assert result["ayanamsa"] == "Lahiri (Chitrapaksha)"
    assert result["day_definition"] == "Sunrise to next sunrise"
    assert "geocentric center" in result["sunrise_convention"]
    assert "हिंदू सूर्योदय" in result["sunrise_convention_hi"]
    assert "moonrise" in result and "moonset" in result
    for key in ("moonrise", "moonset"):
        if result[key]:
            assert datetime.fromisoformat(result[key]).date() == date(2026, 12, 22)
    assert sunrise.tzinfo is not None and sunrise.utcoffset() == tz.utcoffset(sunrise)
    assert sunrise < sunset < next_sunrise
    assert set(result["limbs"]) >= {"tithi", "nakshatra", "yoga", "karana"}
    assert set(result["ends_at"]) == {"tithi", "nakshatra", "yoga", "karana"}
    for value in result["ends_at"].values():
        if value:
            boundary = datetime.fromisoformat(value)
            assert sunrise < boundary <= next_sunrise
    for name in ("rahu_kaal", "yamaganda", "gulika_kaal", "brahma_muhurta"):
        start = datetime.fromisoformat(result["daily_timings"][name]["start"])
        end = datetime.fromisoformat(result["daily_timings"][name]["end"])
        assert start < end
    brahma_start = datetime.fromisoformat(result["daily_timings"]["brahma_muhurta"]["start"])
    brahma_end = datetime.fromisoformat(result["daily_timings"]["brahma_muhurta"]["end"])
    assert brahma_start < brahma_end < sunrise
    assert result["daily_timings"]["abhijit_muhurta"] is not None



def test_wednesday_inauspicious_periods_use_standard_eighths_of_day():
    result = calculate_panchang(date(2026, 12, 23), 26.4499, 74.6399, "Asia/Kolkata", "Ajmer, Rajasthan, India")
    sunrise = datetime.fromisoformat(result["sunrise"])
    sunset = datetime.fromisoformat(result["sunset"])
    eighth = (sunset - sunrise) / 8
    expected = {"rahu_kaal": 4, "yamaganda": 1, "gulika_kaal": 3}
    for name, index in expected.items():
        start = datetime.fromisoformat(result["daily_timings"][name]["start"])
        end = datetime.fromisoformat(result["daily_timings"][name]["end"])
        assert abs((start - (sunrise + eighth * index)).total_seconds()) < 1
        assert abs((end - (sunrise + eighth * (index + 1))).total_seconds()) < 1


def test_abhijit_is_suppressed_on_wednesday():
    # 23 Dec 2026 is Wednesday.
    result = calculate_panchang(date(2026, 12, 23), 26.4499, 74.6399, "Asia/Kolkata", "Ajmer, Rajasthan, India")
    assert result["daily_timings"]["abhijit_muhurta"] is None

def test_panchang_includes_explanations_for_all_five_limbs_and_daily_windows():
    result = calculate_panchang(date(2026, 12, 22), 26.4499, 74.6399, "Asia/Kolkata", "Ajmer, Rajasthan, India")
    explanations = result["explanations"]
    for key in ("tithi", "nakshatra", "yoga", "karana", "rahu_kaal", "yamaganda", "gulika_kaal", "abhijit_muhurta", "brahma_muhurta"):
        assert explanations[key]["en"]
        assert explanations[key]["hi"]


def test_panchang_spot_check_against_published_jaipur_reference():
    # Independent spot-check: YogaPanchang's Jaipur Panchang for 22 Dec 2026.
    # Its published sunrise uses a conventional refraction-aware definition;
    # this engine uses Swiss Ephemeris Hindu center-of-disc rising, so compare
    # the lunar limbs and boundary times rather than requiring identical sunrise.
    result = calculate_panchang(
        date(2026, 12, 22), 26.92, 75.82, "Asia/Kolkata", "Jaipur, Rajasthan, India"
    )
    assert result["limbs"]["tithi"] == "Shukla Trayodashi"
    assert result["limbs"]["nakshatra"] == "Krittika"
    assert result["limbs"]["yoga"] == "Sadhya"
    tz = ZoneInfo("Asia/Kolkata")
    expected = {
        "tithi": datetime(2026, 12, 22, 14, 24, tzinfo=tz),
        "nakshatra": datetime(2026, 12, 22, 10, 45, tzinfo=tz),
        "yoga": datetime(2026, 12, 22, 21, 32, tzinfo=tz),
    }
    for limb, reference_time in expected.items():
        actual = datetime.fromisoformat(result["ends_at"][limb])
        assert abs((actual - reference_time).total_seconds()) <= 2 * 60

    expected_windows = {
        "rahu_kaal": ("15:01", "16:20"),
        "yamaganda": ("09:48", "11:06"),
        "gulika_kaal": ("12:25", "13:43"),
        "abhijit_muhurta": ("12:04", "12:46"),
        "brahma_muhurta": ("05:23", "06:17"),
    }
    for key, (start_ref, end_ref) in expected_windows.items():
        window = result["daily_timings"][key]
        start_actual = datetime.fromisoformat(window["start"]).strftime("%H:%M")
        end_actual = datetime.fromisoformat(window["end"]).strftime("%H:%M")
        for actual_time, reference_time in ((start_actual, start_ref), (end_actual, end_ref)):
            actual_minutes = int(actual_time[:2]) * 60 + int(actual_time[3:])
            reference_minutes = int(reference_time[:2]) * 60 + int(reference_time[3:])
            assert abs(actual_minutes - reference_minutes) <= 4

