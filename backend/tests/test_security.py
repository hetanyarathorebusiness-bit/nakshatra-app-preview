import json
import pytest
from app.security import sign_chart, verify_chart


def test_signed_chart_detects_tampering(monkeypatch):
    monkeypatch.setenv("NAKSHATRA_SIGNING_SECRET", "test-secret-that-is-long-enough-for-hmac")
    chart = {"lagna": 12.34, "moon": {"sign": "Aries"}}
    signature = sign_chart(chart)
    assert verify_chart(chart, signature)
    assert not verify_chart({**chart, "lagna": 99.0}, signature)
    assert not verify_chart(chart, "0" * 64)


def test_signature_survives_browser_json_round_trip(monkeypatch):
    monkeypatch.setenv("NAKSHATRA_SIGNING_SECRET", "test-secret-that-is-long-enough-for-hmac")
    chart = {
        "near_zero": 0.000001,
        "small_scientific": 0.00000001,
        "whole_float": 1.0,
        "negative_zero": -0.0,
        "nested": [26.9124, {"longitude": 75.7873, "flag": True}],
    }
    signature = sign_chart(chart)
    browser_round_trip = json.loads(json.dumps(chart, separators=(",", ":")))
    assert verify_chart(browser_round_trip, signature)


def test_missing_secret_fails_closed(monkeypatch):
    monkeypatch.delenv("NAKSHATRA_SIGNING_SECRET", raising=False)
    with pytest.raises(RuntimeError):
        sign_chart({"lagna": 1})
