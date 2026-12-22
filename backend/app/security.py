import hashlib
import hmac
import json
import os

def _secret():
    value=os.getenv("NAKSHATRA_SIGNING_SECRET")
    if not value or len(value)<32:
        raise RuntimeError("NAKSHATRA_SIGNING_SECRET must be configured as a 32+ character backend secret.")
    return value.encode("utf-8")

def sign_chart(chart):
    canonical=json.dumps(chart,sort_keys=True,separators=(",",":"),ensure_ascii=False,default=str).encode("utf-8")
    return hmac.new(_secret(),canonical,hashlib.sha256).hexdigest()

def verify_chart(chart,signature):
    if not signature:
        return False
    expected=sign_chart(chart)
    return hmac.compare_digest(expected,signature)
