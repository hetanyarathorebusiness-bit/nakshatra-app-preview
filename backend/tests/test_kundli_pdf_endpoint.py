import asyncio
import os
import re
from datetime import date, time
from io import BytesIO

from pypdf import PdfReader

from app.main import ReportInput, kundli_pdf
from app.security import sign_chart
from app.vedic import build_chart


def _chart():
    # Use the real calculation engine for the PDF review fixture so the sample
    # report includes consistent houses, D9, Dasha and ephemeris metadata.
    return build_chart({
        "name": "Test User",
        "birth_date": date(2000, 1, 1),
        "birth_time": time(12, 0),
        "place": "Jaipur, Rajasthan, India",
        "latitude": 26.9124,
        "longitude": 75.7873,
        "timezone": "Asia/Kolkata",
    })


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
        for mode in chart["system"]["ephemeris_modes"]:
            assert mode in extracted[0]
        assert "Vimshottari Mahadasha at birth" in extracted[14]
        assert chart["vimshottari_dasha"]["mahadasha_at_birth"] in extracted[14]
        assert re.search(r"remaining balance about [0-9]+\.[0-9]{2} years", extracted[14])
        assert " local time" in extracted[14]
        assert "■" not in extracted[14]
        assert "Calculated ascendant" in extracted[2]
        assert "Moon placement" in extracted[3]
        assert "Body" in extracted[5]
        assert not any(0x0900 <= ord(ch) <= 0x097F for text in extracted for ch in text)
        assert all(len(text.strip()) >= 100 for text in extracted), [
            (index + 1, len(text.strip())) for index, text in enumerate(extracted)
            if len(text.strip()) < 100
        ]
        assert len({text.strip() for text in extracted[1:]}) == page_count - 1
        # Every planet must contribute its own chart-grounded traditional themes,
        # rather than the report repeating a generic paragraph under new headings.
        body_text = "\\n".join(extracted[1:])
        for phrase in (
            "identity, confidence", "emotional rhythms", "initiative, effort",
            "learning, analysis", "learning, principles", "relationships, aesthetics",
            "commitment, limits", "ambition, unfamiliar experience",
            "detachment, simplification",
        ):
            assert phrase in body_text, phrase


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
        for mode in chart["system"]["ephemeris_modes"]:
            if mode == "Moshier analytical fallback":
                assert "मोशियर" in extracted[0]
            elif mode == "Swiss Ephemeris files":
                assert "स्विस इफेमेरिस" in extracted[0]
        assert "विंशोत्तरी महादशा" in extracted[14]
        assert "स्थानीय समय" in extracted[14]
        assert "T" not in extracted[14]
        assert "लग्न का गणना किया गया स्थान" in extracted[2]
        assert "चंद्रमा की स्थिति" in extracted[3]
        narrative_text = "\n".join(extracted[1:])
        english_words = re.findall(r"\b[A-Za-z]{3,}\b", narrative_text)
        assert not english_words, english_words[:30]
        full_text = "\n".join(extracted)
        assert "नक्षत्र" in full_text
        assert "मेष" in full_text
        assert "Aries" not in full_text
        assert "Sun" not in full_text
        for phrase in (
            "आत्मबोध, आत्मविश्वास", "भावनात्मक लय", "पहल, प्रयास",
            "सीखना, विश्लेषण", "अध्ययन, सिद्धांत", "संबंध, सौंदर्यबोध",
            "प्रतिबद्धता, सीमाएँ", "महत्त्वाकांक्षा, नए अनुभव",
            "अनासक्ति, सरलीकरण",
        ):
            assert phrase in narrative_text, phrase
