import hashlib
import hmac
import json
import os


def _secret():
    value = os.getenv("NAKSHATRA_SIGNING_SECRET")
    if not value or len(value) < 32:
        raise RuntimeError("NAKSHATRA_SIGNING_SECRET must be configured as a 32+ character backend secret.")
    return value.encode("utf-8")


def _json_safe(value):
    """Normalize JSON values so browser JSON.parse/stringify round-trips preserve signatures."""
    if isinstance(value, dict):
        return {str(key): _json_safe(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [_json_safe(item) for item in value]
    if isinstance(value, float):
        rounded = round(value, 8)
        return int(rounded) if rounded.is_integer() else rounded
    return value


def _canonical_chart(chart):
    normalized = _json_safe(chart)
    return json.dumps(
        normalized,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
        allow_nan=False,
    ).encode("utf-8")


def sign_chart(chart):
    return hmac.new(_secret(), _canonical_chart(chart), hashlib.sha256).hexdigest()


def verify_chart(chart, signature):
    if not signature:
        return False
    expected = sign_chart(chart)
    return hmac.compare_digest(expected, signature)
