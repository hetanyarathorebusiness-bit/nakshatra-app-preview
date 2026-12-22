from app.rishi import _offline_answer


def test_hindi_rishi_follow_up_stays_in_devanagari():
    chart = {
        "lagna_details": {"sign": "Taurus"},
        "planets": {
            "Moon": {"sign": "Virgo", "nakshatra": "Hasta", "whole_sign_house": 5},
            "Sun": {"sign": "Leo", "whole_sign_house": 4},
            "Mars": {"sign": "Cancer", "whole_sign_house": 3},
            "Mercury": {"sign": "Virgo", "whole_sign_house": 5},
            "Jupiter": {"sign": "Pisces", "whole_sign_house": 11},
            "Venus": {"sign": "Libra", "whole_sign_house": 6},
            "Saturn": {"sign": "Aquarius", "whole_sign_house": 10},
            "Rahu": {"sign": "Aries", "whole_sign_house": 12},
            "Ketu": {"sign": "Libra", "whole_sign_house": 6},
        },
        "vimshottari_dasha": {"mahadasha_at_birth": "Venus", "mahadashas": []},
    }
    result = _offline_answer({
        "question": "और विस्तार से बताइए",
        "chart": chart,
        "language": "hi",
        "history": [
            {"role": "user", "content": "मेरा करियर कैसा रहेगा?"},
            {"role": "assistant", "content": "पिछला उत्तर"},
        ],
    })
    assert result["ai_generated"] is False
    assert "हमारी पिछली बातचीत" in result["answer"]
    assert "Following up" not in result["answer"]
    assert "Treat this as" not in result["answer"]


def test_rishi_hindi_localises_chart_terms():
    chart = {
        "lagna_details": {"sign": "Aries"},
        "planets": {
            "Moon": {"sign": "Taurus", "nakshatra": "Rohini", "whole_sign_house": 5},
            "Sun": {"sign": "Leo", "whole_sign_house": 2},
        },
        "vimshottari_dasha": {"mahadasha_at_birth": "Moon", "mahadashas": []},
    }
    result = _offline_answer({"question": "शिक्षा के बारे में बताइए", "chart": chart, "language": "hi"})
    assert "मेष" in result["answer"]
    assert "वृषभ" in result["answer"]
    assert "रोहिणी" in result["answer"]
    assert "पाँचवें भाव" in result["answer"]
    assert "5वें भाव" not in result["answer"]
    assert "Taurus" not in result["answer"]
    assert "Rohini" not in result["answer"]
