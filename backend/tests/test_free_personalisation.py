import asyncio\nimport re

from app.report_ai import generate_report_pages

def _chart():
    return {
        "lagna_details":{"sign":"Aries","degrees_in_sign":12.3,"nakshatra":"Ashwini"},
        "lagna_navamsa":{"sign":"Leo"},
        "planets":{
            "Sun":{"sign":"Aries","whole_sign_house":1,"nakshatra":"Ashwini","navamsa":{"sign":"Leo"},"retrograde":False},
            "Moon":{"sign":"Taurus","whole_sign_house":2,"nakshatra":"Rohini","nakshatra_index":4,"pada":2,"navamsa":{"sign":"Cancer"},"retrograde":False},
            "Mars":{"sign":"Gemini","whole_sign_house":3,"nakshatra":"Mrigashira","navamsa":{"sign":"Libra"},"retrograde":True},
            "Mercury":{"sign":"Pisces","whole_sign_house":12,"nakshatra":"Revati","navamsa":{"sign":"Virgo"},"retrograde":False},
            "Jupiter":{"sign":"Cancer","whole_sign_house":4,"nakshatra":"Pushya","navamsa":{"sign":"Scorpio"},"retrograde":False},
            "Venus":{"sign":"Taurus","whole_sign_house":2,"nakshatra":"Rohini","navamsa":{"sign":"Capricorn"},"retrograde":False},
            "Saturn":{"sign":"Aquarius","whole_sign_house":11,"nakshatra":"Shatabhisha","navamsa":{"sign":"Taurus"},"retrograde":False},
            "Rahu":{"sign":"Pisces","whole_sign_house":12,"nakshatra":"Revati","navamsa":{"sign":"Virgo"},"retrograde":True},
            "Ketu":{"sign":"Virgo","whole_sign_house":6,"nakshatra":"Hasta","navamsa":{"sign":"Pisces"},"retrograde":True}
        },
        "vimshottari_dasha":{"mahadasha_at_birth":"Venus"}
    }

def test_free_report_engine_generates_50_and_200_chart_grounded_pages(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY",raising=False)
    for count in (50,200):
        data={"name":"Test","birth_date":"2000-01-01","birth_time":"12:00","place":"Jaipur","pages":count,"language":"en","chart":_rishi_chart()}
        pages=asyncio.run(generate_report_pages(data))
        assert len(pages)==count-1
        assert all(len(page["content"].split())>=35 for page in pages)
        assert all("Aries" in page["content"] or "Taurus" in page["content"] or "Gemini" in page["content"] or "Pisces" in page["content"] for page in pages)
        assert len({page["title"] for page in pages})==count-1
        assert len({page["content"] for page in pages})==count-1
        # Each lens must contribute a distinct editorial task, not only a new title.
        assert all(any(label in page["content"] for page in pages) for label in (
            "Placement check:", "Nakshatra check:", "Navamsa check:", "House check:",
            "Balance check:", "Practical exercise:", "Conversation prompt:", "Journal prompt:"
        ))

def test_free_report_engine_writes_hindi_in_devanagari():
    data={"name":"Test","birth_date":"2000-01-01","birth_time":"12:00","place":"Jaipur","pages":15,"language":"hi","chart":_rishi_chart()}
    pages=asyncio.run(generate_report_pages(data))
    assert pages[0]["topic_key"] == "Chart foundations"
    assert "गणना की नींव" in pages[0]["title"]
    assert "सूर्य" in pages[0]["content"]
    assert "लग्न" in pages[0]["content"]
    house_page = next(page for page in pages if page["topic_key"] == "House themes")
    assert "पहले भाव: राशि मेष" in house_page["content"]
    assert "दसवें भाव: राशि मकर" in house_page["content"]
    assert all(any(label in page["content"] for page in pages) for label in (
        "स्थिति की जाँच:", "नक्षत्र की जाँच:", "नवांश की जाँच:", "भाव की जाँच:",
        "संतुलन की जाँच:", "व्यावहारिक अभ्यास:", "संवाद का प्रश्न:", "आत्ममंथन का प्रश्न:"
    ))
    # Strict Hindi mode must never leak English words into report pages.
    mixed_script = [
        (page["page"], re.findall(r"[A-Za-z]+", page["title"] + " " + page["content"]))
        for page in pages
        if re.search(r"[A-Za-z]", page["title"] + " " + page["content"])
    ]
    assert not mixed_script, mixed_script[:10]


from app.rishi import _offline_answer

def _rishi_chart():
    return {
      "lagna_details":{"sign":"Aries"},
      "planets":{
        "Moon":{"sign":"Taurus","whole_sign_house":2,"nakshatra":"Rohini"},
        "Saturn":{"sign":"Aquarius","whole_sign_house":11,"nakshatra":"Shatabhisha"},
        "Jupiter":{"sign":"Cancer","whole_sign_house":4,"nakshatra":"Pushya"}
      },
      "vimshottari_dasha":{"mahadasha_at_birth":"Venus"}
    }

def test_free_rishi_uses_chart_and_is_conversation_aware():
    data={"chart":_rishi_chart(),"question":"What does my career look like?","language":"en","history":[{"role":"user","content":"I am worried about choosing a career."},{"role":"assistant","content":"Let's look at work-related chart factors."}]}
    result=_offline_answer(data)
    assert result["grounded_in_chart"] is True
    assert result["conversation_aware"] is True
    assert "Saturn" in result["answer"]
    assert "specific situation" in result["answer"]

def test_free_rishi_uses_devanagari_planet_sign_and_nakshatra_names():
    data={"chart":_rishi_chart(),"question":"मेरे करियर के बारे में बताइए","language":"hi","history":[]}
    answer=_offline_answer(data)["answer"]
    assert "मेष" in answer
    assert "शनि" in answer
    assert "रोहिणी" in answer
    assert "Saturn" not in answer
    assert "Aries" not in answer
    assert "Rohini" not in answer

def test_rishi_adds_house_context_for_topic_relevant_chart_factors():
    data = {"chart": _chart(), "question": "What does my career look like?", "language": "en", "history": []}
    answer = _offline_answer(data)["answer"]
    assert "house traditionally relates to" in answer
    assert "career" in answer.lower()

def test_hindi_rishi_does_not_echo_english_question_text():
    data = {"chart": _chart(), "question": "Tell me about my career", "language": "hi", "history": []}
    answer = _offline_answer(data)["answer"]
    assert "Tell me about my career" not in answer
    assert "शनि" in answer
