from datetime import datetime, timezone
from app.dasha import vimshottari

def test_vimshottari_balance_is_within_lord_duration():
    result=vimshottari(42.0,datetime(2000,1,1,tzinfo=timezone.utc))
    lord=result["mahadasha_at_birth"]
    assert 0 < result["balance_at_birth_years"] <= 20
    assert result["mahadashas"][0]["lord"]==lord
    assert result["mahadashas"][0]["antardashas"]

def test_dasha_sequence_has_nine_lords_in_order():
    result=vimshottari(0.0,datetime(2000,1,1,tzinfo=timezone.utc),cycles=1)
    assert [x["lord"] for x in result["mahadashas"]]==["Ketu","Venus","Sun","Moon","Mars","Rahu","Jupiter","Saturn","Mercury"]



def test_vimshottari_timeline_matches_explicit_moon_longitude_fixture():
    birth = datetime(2000, 1, 1, 12, 0, tzinfo=timezone.utc)
    # 42 degrees is 15% of Rohini (Moon-ruled), so 15% of the
    # ten-year Mahadasha has elapsed and 85% remains at birth.
    result = vimshottari(42.0, birth, cycles=1)
    assert result["mahadasha_at_birth"] == "Moon"
    assert result["birth_nakshatra_index_0_based"] == 3
    assert result["birth_nakshatra_fraction_elapsed"] == 0.15
    assert result["balance_at_birth_years"] == 8.5
    first = result["mahadashas"][0]
    assert first["lord"] == "Moon"
    assert datetime.fromisoformat(first["start"]) == birth
    assert abs(
        (datetime.fromisoformat(first["end"]) - birth).total_seconds()
        - 8.5 * 365.2425 * 86400
    ) < 0.01
    # At birth, the elapsed 1.5 years places the native in Moon/Rahu
    # Antardasha under the implementation's proportional subperiod rule.
    active_ad = first["antardashas"][0]
    assert active_ad["lord"] == "Rahu"
    assert datetime.fromisoformat(active_ad["start"]) == birth
    assert abs(
        (datetime.fromisoformat(active_ad["end"]) - birth).total_seconds()
        - ((10 * 18 / 120) - (1.5 - (10 * 10 / 120) - (10 * 7 / 120))) * 365.2425 * 86400
    ) < 0.01
