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
    assert all(not any(0x0900 <= ord(ch) <= 0x097F for option in item["options"] for ch in option["title"] + option["detail"]) for item in result["items"])

def test_all_eight_koota_factors_include_plain_language_explanations():
    result = compatibility(chart("Taurus", 4), chart("Taurus", 4, pada=2))
    assert len(result["factors"]) == 8
    assert all(item.get("meaning") and item.get("meaning_hi") for item in result["factors"])


def test_manglik_screen_reports_lagna_moon_venus_and_its_limitations():
    from app.astrology_features import _manglik

    result = _manglik({
        "planets": {
            "Mars": {"sign": "Virgo", "whole_sign_house": 4},
            "Moon": {"sign": "Pisces"},
            "Venus": {"sign": "Aries"},
        }
    })
    assert result["from_lagna"] is True
    assert result["from_moon"] is True
    assert result["from_venus"] is False
    assert result["mars_house_from_lagna"] == 4
    assert "cancellation conditions are not calculated" in result["note"]


def test_manglik_screen_does_not_invent_missing_reference_houses():
    from app.astrology_features import _manglik

    result = _manglik({"planets": {"Mars": {"sign": "Virgo"}}})
    assert result["from_lagna"] is None
    assert result["from_moon"] is None
    assert result["from_venus"] is None


def test_gana_exception_is_reported_for_same_sign_different_nakshatras():
    groom = chart("Taurus", 4, pada=1)
    bride = chart("Taurus", 5, pada=2)
    result = compatibility(groom, bride, "groom")
    assert next(item for item in result["factors"] if item["name"] == "Gana")["score"] == 5
    assert result["dosha_indicators"]["gana"] is True
    assert result["dosha_indicators"]["gana_cancelled"] is True
    assert any("Gana exception" in item for item in result["traditional_exceptions"])
    assert any("गण के लिए पारंपरिक अपवाद" in item for item in result["traditional_exceptions_hi"])


def test_gana_exception_uses_both_rasi_and_navamsa_lord_friendship_in_role_order():
    bride = chart("Taurus", 1, pada=1)
    groom = chart("Virgo", 2, pada=2)
    bride["planets"]["Moon"]["navamsa"] = {"sign": "Virgo"}
    groom["planets"]["Moon"]["navamsa"] = {"sign": "Taurus"}
    result = compatibility(bride, groom, "bride")
    gana = next(item for item in result["factors"] if item["name"] == "Gana")
    assert gana["score"] == 5
    assert result["dosha_indicators"]["gana"] is True
    assert result["dosha_indicators"]["gana_cancelled"] is True


def test_bhakoot_exception_requires_friendly_rasi_lords_and_different_nadi():
    a = chart("Aries", 4)
    b = chart("Leo", 5)
    result = compatibility(a, b, "groom")
    assert next(item for item in result["factors"] if item["name"] == "Bhakoot")["score"] == 0
    assert result["dosha_indicators"]["bhakoot"] is True
    assert any("Bhakoot exception" in item for item in result["traditional_exceptions"])


def test_nadi_exception_is_reported_for_same_rasi_different_stars():
    a = chart("Aries", 1)
    b = chart("Aries", 6)
    result = compatibility(a, b, "groom")
    assert next(item for item in result["factors"] if item["name"] == "Nadi")["score"] == 0
    assert any("Nadi exception" in item for item in result["traditional_exceptions"])
