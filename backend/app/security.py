import hashlib
import hmac
import json
import os
from decimal import Decimal, InvalidOperation, ROUND_HALF_EVEN


def _secret():
    value = os.getenv("NAKSHATRA_SIGNING_SECRET")
    if not value or len(value) < 32:
        raise RuntimeError("NAKSHATRA_SIGNING_SECRET must be configured as a 32+ character backend secret.")
    return value.encode("utf-8")


def _canonical_number(value):
    """Use a fixed decimal representation shared by Python and browser JSON numbers."""
    try:
        number = Decimal(str(value)).quantize(Decimal("0.00000001"), rounding=ROUND_HALF_EVEN)
    except (InvalidOperation, ValueError) as exc:
        raise ValueError("Chart contains an invalid numeric value.") from exc
    if not number.is_finite():
        raise ValueError("Chart contains a non-finite numeric value.")
    if number == 0:
        return "0"
    normalized = format(number, "f").rstrip("0").rstrip(".")
    return normalized or "0"


def _json_safe(value):
    """Normalize JSON values, including JS/Python number formatting differences."""
    if isinstance(value, bool) or value is None or isinstance(value, str):
        return value
    if isinstance(value, (int, float, Decimal)):
        return {"$number": _canonical_number(value)}
    if isinstance(value, dict):
        return {str(key): _json_safe(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [_json_safe(item) for item in value]
    raise ValueError(f"Unsupported chart value type: {type(value).__name__}")


def _canonical_chart(chart):
    normalized = _json_safe(chart)
    return json.dumps(normalized, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode("utf-8")


def sign_chart(chart):
    return hmac.new(_secret(), _canonical_chart(chart), hashlib.sha256).hexdigest()


def verify_chart(chart, signature):
    if not signature:
        return False
    expected = sign_chart(chart)
    return hmac.compare_digest(expected, signature)
