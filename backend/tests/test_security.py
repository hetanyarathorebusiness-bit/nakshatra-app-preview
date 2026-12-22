import pytest
from app.security import sign_chart, verify_chart

def test_signed_chart_detects_tampering(monkeypatch):
    monkeypatch.setenv("NAKSHATRA_SIGNING_SECRET", "test-secret-that-is-long-enough-for-hmac")
    chart = {"lagna": 12.34, "moon": {"sign": "Aries"}}
    signature = sign_chart(chart)
    assert verify_chart(chart, signature)
    assert not verify_chart({**chart, "lagna": 99.0}, signature)
    assert not verify_chart(chart, "0" * 64)

def test_missing_secret_fails_closed(monkeypatch):
    monkeypatch.delenv("NAKSHATRA_SIGNING_SECRET", raising=False)
    with pytest.raises(RuntimeError):
        sign_chart({"lagna": 1})
