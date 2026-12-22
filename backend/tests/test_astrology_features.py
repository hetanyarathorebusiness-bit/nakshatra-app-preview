from app.astrology_features import compatibility, horoscope, remedies


def chart(sign, nak_index, pada=1, house=1):
    return {
        "lagna_details": {"sign": sign},
        "planets": {
            "Moon": {"sign": sign, "nakshatra": "test", "nakshatra_index": nak_index, "pada": pada},
            "Sun": {"sign": "Leo", "whole_sign_house": 5},
            "Mars": {"sign": "Cancer", "whole_sign_house": house},
            "Venus": {"sign": "Libra", "whole_sign_house": 7},
            "Saturn": {"sign": "Aquarius", "whole_sign_house": 11},
            "Jupiter": {"sign": "Pisces", "whole_sign_house": 12},
            "Mercury": {"sign": "Virgo", "whole_sign_house": 6},
            "Rahu": {"sign": "Aries", "whole_sign_house": 1},
            "Ketu": {"sign": "Libra", "whole_sign_house": 7},
        },
        "vimshottari_dasha": {"mahadashas": []},
    }


def test_ashtakoota_has_all_eight_kootas_and_36_point_maximum():
    result = compatibility(chart("Taurus", 4), chart("Taurus", 4, pada=2))
    assert result["maximum"] == 36
    assert len(result["factors"]) == 8
    assert sum(x["maximum"] for x in result["factors"]) == 36
    assert result["score"] == 28
    assert result["dosha_indicators"]["nadi"] is True
    assert result["traditional_exceptions"]


def test_ashtakoota_sample_rohini_hasta_uses_declared_table_variant():
    # Taurus/Rohini groom, Virgo/Hasta bride; Muhurta Chintamani table variant.
    result = compatibility(chart("Taurus", 4, 2), chart("Virgo", 13, 3), "groom")
    scores = {x["name"]: x["score"] for x in result["factors"]}
    assert scores == {
        "Varna": 1, "Vashya": 0.5, "Tara (Dina)": 3, "Yoni": 2,
        "Graha Maitri": 5, "Gana": 5, "Bhakoot": 0, "Nadi": 8
    }
    assert result["score"] == 24.5


def test_ashtakoota_direction_is_explicit():
    a, b = chart("Taurus", 4), chart("Virgo", 13)
    as_groom = compatibility(a, b, "groom")
    as_bride = compatibility(a, b, "bride")
    assert as_groom["orientation"]["person_a_role"] == "groom"
    assert as_bride["orientation"]["person_a_role"] == "bride"
    assert as_groom["score"] != as_bride["score"]


def test_horoscope_returns_current_transits_and_dasha_fields():
    result = horoscope(chart("Taurus", 4))
    assert set(result["current_transits"]) == {"Sun","Moon","Mars","Mercury","Jupiter","Venus","Saturn","Rahu","Ketu"}
    assert "running_dasha" in result
    assert result["transit_as_of_utc"].endswith("+00:00")
    assert len(result["transit_interpretations"]) == 9
    assert all(item["explanation_hi"] for item in result["transit_interpretations"])
    assert all(not any(name in item["explanation_hi"] for name in ("Sun","Moon","Mars","Jupiter","Saturn")) for item in result["transit_interpretations"])


def test_remedies_are_non_prescriptive():
    result = remedies(chart("Taurus", 4))
    assert result["items"]
    assert "not proven treatments" in result["safety"]
    assert "प्रमाणित उपचार" in result["safety_hi"]
    assert all(item.get("practice_hi") for item in result["items"])
    assert all(isinstance(item.get("options_hi"), list) for item in result["items"])
    assert all(len(item.get("options_hi", [])) == 4 for item in result["items"])
    assert all(len(item.get("options", [])) == 4 for item in result["items"])
    assert all(all(option.get("title") and option.get("detail") for option in item["options"]) for item in result["items"])
    assert all(not any("\\u0900" <= ch <= "\\u097f" for option in item["options"] for ch in option["title"] + option["detail"]) for item in result["items"])

def test_all_eight_koota_factors_include_plain_language_explanations():
    result = compatibility(chart("Taurus", 4), chart("Taurus", 4, pada=2))
    assert len(result["factors"]) == 8
    assert all(item.get("meaning") and item.get("meaning_hi") for item in result["factors"])
