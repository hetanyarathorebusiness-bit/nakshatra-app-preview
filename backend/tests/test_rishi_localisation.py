import asyncio
from types import SimpleNamespace

from app import rishi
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
    assert not any(char.isascii() and char.isalpha() for char in result["answer"])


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



def test_rishi_does_not_present_unrelated_planets_as_career_evidence():
    chart = {
        "lagna_details": {"sign": "Aries"},
        "planets": {
            "Moon": {"sign": "Taurus", "nakshatra": "Rohini", "whole_sign_house": 5},
            "Sun": {"sign": "Leo", "whole_sign_house": 4},
        },
        "vimshottari_dasha": {"mahadasha_at_birth": "Moon", "mahadashas": []},
    }
    result = _offline_answer({
        "question": "How will my career develop?",
        "chart": chart,
        "language": "en",
    })
    answer = result["answer"]
    assert "No planet is recorded in the houses selected for this topic" in answer
    assert "Moon is in Taurus, house 5" not in answer
    assert "Sun is in Leo, house 4" not in answer
    assert result["grounded_in_chart"] is True


def test_hindi_rishi_does_not_present_unrelated_planets_as_career_evidence():
    chart = {
        "lagna_details": {"sign": "मेष"},
        "planets": {
            "Moon": {"sign": "Taurus", "nakshatra": "Rohini", "whole_sign_house": 5},
            "Sun": {"sign": "Leo", "whole_sign_house": 4},
        },
        "vimshottari_dasha": {"mahadasha_at_birth": "Moon", "mahadashas": []},
    }
    result = _offline_answer({
        "question": "मेरा करियर कैसा रहेगा?",
        "chart": chart,
        "language": "hi",
    })
    answer = result["answer"]
    assert "इस विषय के लिए चुने गए भावों में कोई ग्रह-स्थिति" in answer
    assert "चंद्रमा वृषभ राशि के पाँचवें भाव में है" not in answer
    assert "सूर्य सिंह राशि के चौथे भाव में है" not in answer
    assert "Taurus" not in answer and "Rohini" not in answer


def test_english_rishi_follow_up_stays_in_english():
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
        "question": "Can you explain more?",
        "chart": chart,
        "language": "en",
        "history": [
            {"role": "user", "content": "How will my career develop?"},
            {"role": "assistant", "content": "Earlier answer"},
        ],
    })
    assert result["ai_generated"] is False
    assert "Following up on our earlier conversation" in result["answer"]
    assert not any(0x0900 <= ord(char) <= 0x097F for char in result["answer"])


def test_hindi_rishi_falls_back_if_model_emits_even_one_english_word(monkeypatch):
    chart = {
        "lagna_details": {"sign": "Taurus"},
        "planets": {
            "Moon": {"sign": "Virgo", "nakshatra": "Hasta", "whole_sign_house": 5},
            "Sun": {"sign": "Leo", "whole_sign_house": 4},
        },
        "vimshottari_dasha": {"mahadasha_at_birth": "Venus", "mahadashas": []},
    }

    class FakeCompletions:
        async def create(self, **kwargs):
            return SimpleNamespace(
                choices=[SimpleNamespace(message=SimpleNamespace(content="आपका career अच्छा रहेगा।"))],
                model="fake-model",
            )

    class FakeClient:
        def __init__(self, **kwargs):
            self.chat = SimpleNamespace(completions=FakeCompletions())

    monkeypatch.setenv("OPENAI_API_KEY", "test-key")
    monkeypatch.setattr(rishi, "AsyncOpenAI", FakeClient)
    result = asyncio.run(rishi.answer_with_rishi({
        "question": "मेरा करियर कैसा रहेगा?",
        "chart": chart,
        "language": "hi",
        "history": [],
    }))
    assert result["language_fallback"] == "rule_based_hindi_after_strict_language_check"
    assert not any(char.isascii() and char.isalpha() for char in result["answer"])
