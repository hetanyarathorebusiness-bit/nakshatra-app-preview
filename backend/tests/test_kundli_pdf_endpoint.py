import asyncio
import os
import re
from io import BytesIO

from pypdf import PdfReader

from app.main import ReportInput, kundli_pdf
from app.security import sign_chart


def _chart():
    return {
        "birth": {"place": "Jaipur"},
        "lagna_details": {"sign": "Aries", "degrees_in_sign": 12.3, "nakshatra": "Ashwini"},
        "lagna_navamsa": {"sign": "Leo"},
        "planets": {
            "Sun": {"sign": "Aries", "longitude": 12.3, "whole_sign_house": 1, "nakshatra": "Ashwini", "navamsa": {"sign": "Leo"}, "retrograde": False},
            "Moon": {"sign": "Taurus", "longitude": 45.2, "whole_sign_house": 2, "nakshatra": "Rohini", "pada": 2, "navamsa": {"sign": "Cancer"}, "retrograde": False},
            "Mars": {"sign": "Gemini", "longitude": 70.1, "whole_sign_house": 3, "nakshatra": "Mrigashira", "navamsa": {"sign": "Libra"}, "retrograde": True},
            "Mercury": {"sign": "Pisces", "longitude": 340.0, "whole_sign_house": 12, "nakshatra": "Revati", "navamsa": {"sign": "Virgo"}, "retrograde": False},
            "Jupiter": {"sign": "Cancer", "longitude": 100.0, "whole_sign_house": 4, "nakshatra": "Pushya", "navamsa": {"sign": "Scorpio"}, "retrograde": False},
            "Venus": {"sign": "Taurus", "longitude": 50.0, "whole_sign_house": 2, "nakshatra": "Rohini", "navamsa": {"sign": "Capricorn"}, "retrograde": False},
            "Saturn": {"sign": "Aquarius", "longitude": 310.0, "whole_sign_house": 11, "nakshatra": "Shatabhisha", "navamsa": {"sign": "Taurus"}, "retrograde": False},
            "Rahu": {"sign": "Pisces", "longitude": 340.0, "whole_sign_house": 12, "nakshatra": "Revati", "navamsa": {"sign": "Virgo"}, "retrograde": True},
            "Ketu": {"sign": "Virgo", "longitude": 160.0, "whole_sign_house": 6, "nakshatra": "Hasta", "navamsa": {"sign": "Pisces"}, "retrograde": True},
        },
        "vimshottari_dasha": {"mahadasha_at_birth": "Venus"},
    }


def test_kundli_endpoint_returns_real_50_and_200_page_pdfs(monkeypatch):
    monkeypatch.setenv("NAKSHATRA_SIGNING_SECRET", "test-secret-that-is-long-enough-for-hmac")
    chart = _chart()

    for page_count in (50, 200):
        payload = ReportInput(
            name="Test User",
            birth_date="2000-01-01",
            birth_time="12:00:00",
            place="Jaipur, Rajasthan, India",
            latitude=26.9124,
            longitude=75.7873,
            timezone="Asia/Kolkata",
            chart=chart,
            chart_signature=sign_chart(chart),
            pages=page_count,
            language="en",
        )
        response = asyncio.run(kundli_pdf(payload))
        assert response.media_type == "application/pdf"
        assert f"{page_count}-pages.pdf" in response.headers["content-disposition"]

        async def read_body():
            return b"".join([part async for part in response.body_iterator])

        pdf_bytes = asyncio.run(read_body())
        if os.getenv("NAKSHATRA_SAVE_PDF_ARTIFACTS") == "1":
            os.makedirs("test-artifacts", exist_ok=True)
            with open(f"test-artifacts/kundli-{payload.language}-{page_count}.pdf", "wb") as artifact:
                artifact.write(pdf_bytes)
        assert pdf_bytes.startswith(b"%PDF-")
        reader = PdfReader(BytesIO(pdf_bytes))
        assert len(reader.pages) == page_count
        assert len(pdf_bytes) > page_count * 1000
        # Catch the exact regression reported by the user: a PDF with blank or
        # nearly blank interior pages despite having the requested page count.
        extracted = [page.extract_text() or "" for page in reader.pages]
        assert not any(0x0900 <= ord(ch) <= 0x097F for text in extracted for ch in text)
        assert all(len(text.strip()) >= 100 for text in extracted), [
            (index + 1, len(text.strip())) for index, text in enumerate(extracted)
            if len(text.strip()) < 100
        ]
        assert len({text.strip() for text in extracted[1:]}) == page_count - 1


def test_kundli_endpoint_rejects_invalid_chart_signature(monkeypatch):
    monkeypatch.setenv("NAKSHATRA_SIGNING_SECRET", "test-secret-that-is-long-enough-for-hmac")
    chart = _chart()
    payload = ReportInput(
        name="Test User",
        birth_date="2000-01-01",
        birth_time="12:00:00",
        place="Jaipur, Rajasthan, India",
        latitude=26.9124,
        longitude=75.7873,
        timezone="Asia/Kolkata",
        chart=chart,
        chart_signature="0" * 64,
        pages=50,
        language="en",
    )
    try:
        asyncio.run(kundli_pdf(payload))
    except Exception as exc:
        assert getattr(exc, "status_code", None) == 400
    else:
        raise AssertionError("Invalid chart signature was accepted")


def test_hindi_kundli_pdfs_are_full_length_and_localised(monkeypatch):
    monkeypatch.setenv("NAKSHATRA_SIGNING_SECRET", "test-secret-that-is-long-enough-for-hmac")
    chart = _chart()

    for page_count in (50, 200):
        payload = ReportInput(
            name="Test User",
            birth_date="2000-01-01",
            birth_time="12:00:00",
            place="Jaipur, Rajasthan, India",
            latitude=26.9124,
            longitude=75.7873,
            timezone="Asia/Kolkata",
            chart=chart,
            chart_signature=sign_chart(chart),
            pages=page_count,
            language="hi",
        )
        response = asyncio.run(kundli_pdf(payload))

        async def read_body():
            return b"".join([part async for part in response.body_iterator])

        pdf_bytes = asyncio.run(read_body())
        if os.getenv("NAKSHATRA_SAVE_PDF_ARTIFACTS") == "1":
            os.makedirs("test-artifacts", exist_ok=True)
            with open(f"test-artifacts/kundli-{payload.language}-{page_count}.pdf", "wb") as artifact:
                artifact.write(pdf_bytes)
        assert response.media_type == "application/pdf"
        reader = PdfReader(BytesIO(pdf_bytes))
        assert len(reader.pages) == page_count
        extracted = [page.extract_text() or "" for page in reader.pages]
        assert all(len(page.strip()) >= 100 for page in extracted)
        assert len(set(extracted[1:])) == page_count - 1
        narrative_text = "\n".join(extracted[1:])
        english_words = re.findall(r"\b[A-Za-z]{3,}\b", narrative_text)
        assert not english_words, english_words[:30]
        full_text = "\n".join(extracted)
        assert "नक्षत्र" in full_text
        assert "मेष" in full_text
        assert "Aries" not in full_text
        assert "Sun" not in full_text
