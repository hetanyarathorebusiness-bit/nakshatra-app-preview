import os
from datetime import date, time
from collections import defaultdict, deque
from threading import Lock
from time import monotonic
from io import BytesIO
from typing import Literal

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, StreamingResponse
from geopy.geocoders import Nominatim
from pydantic import BaseModel, Field
from timezonefinder import TimezoneFinder

from .vedic import build_chart
from .reports import create_kundli_pdf
from .rishi import answer_with_rishi
from .security import sign_chart, verify_chart
from .report_ai import generate_report_pages
from .panchang import calculate_panchang
from .astrology_features import horoscope, compatibility, remedies

app = FastAPI(title="Nakshatra Services", version="0.2.0")
origins = [x.strip() for x in os.getenv("CORS_ORIGINS", "http://localhost:8081").split(",") if x.strip()]
app.add_middleware(CORSMiddleware, allow_origins=origins, allow_credentials=False, allow_methods=["GET", "POST"], allow_headers=["Content-Type"])


# Temporary per-IP abuse controls. Durable account quotas and authentication
# are still required before opening paid AI endpoints to the public.
RATE_LIMITS = {
    "/api/chart": (30, 60),
    "/api/chart/from-place": (10, 60),
    "/api/rishi": (10, 60),
    "/api/reports/kundli.pdf": (3, 900),
    "/api/panchang": (30, 60),
    "/api/panchang/from-place": (10, 60),
    "/api/horoscope": (20, 60),
    "/api/compatibility": (10, 60),
    "/api/remedies": (20, 60),
}
_rate_events = defaultdict(deque)
_rate_lock = Lock()

@app.middleware("http")
async def enforce_api_rate_limits(request, call_next):
    rule = RATE_LIMITS.get(request.url.path) if request.method == "POST" else None
    if rule:
        limit, window_seconds = rule
        client_ip = request.client.host if request.client else "unknown"
        key = (client_ip, request.url.path)
        now = monotonic()
        with _rate_lock:
            events = _rate_events[key]
            while events and now - events[0] >= window_seconds:
                events.popleft()
            if len(events) >= limit:
                retry_after = max(1, int(window_seconds - (now - events[0])))
                return JSONResponse(
                    status_code=429,
                    content={"detail": "Too many requests. Please wait before trying again."},
                    headers={"Retry-After": str(retry_after)},
                )
            events.append(now)
    return await call_next(request)

class BirthInput(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    birth_date: date
    birth_time: time
    place: str = Field(min_length=2, max_length=160)
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)
    timezone: str = Field(min_length=3, max_length=80)

class PlaceBirthInput(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    birth_date: date
    birth_time: time
    place: str = Field(min_length=2, max_length=160)

class PanchangInput(BaseModel):
    day: date
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)
    timezone: str = Field(min_length=3, max_length=80)
    place: str = Field(min_length=2, max_length=160)

class PanchangPlaceInput(BaseModel):
    day: date
    place: str = Field(min_length=2, max_length=160)

class ChartFeatureInput(BaseModel):
    chart: dict
    chart_signature: str = Field(min_length=64, max_length=64)

class CompatibilityInput(BaseModel):
    chart_a: dict
    signature_a: str = Field(min_length=64, max_length=64)
    chart_b: dict
    signature_b: str = Field(min_length=64, max_length=64)
    person_a_role: Literal["groom", "bride"] = "groom"

class ChatInput(BaseModel):
    question: str = Field(min_length=2, max_length=6000)
    chart: dict
    chart_signature: str = Field(min_length=64, max_length=64)
    language: Literal["en", "hi"] = "en"
    history: list[dict] = Field(default_factory=list, max_length=20)

class ReportInput(BirthInput):
    chart: dict
    chart_signature: str = Field(min_length=64, max_length=64)
    pages: int = Field(ge=15, le=200)
    language: Literal["en", "hi"] = "en"

def _signed(chart_data):
    try:
        return {"chart": chart_data, "signature": sign_chart(chart_data)}
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc

@app.get("/health")
def health():
    signing_secret = os.getenv("NAKSHATRA_SIGNING_SECRET", "")
    ai_ready = bool(os.getenv("OPENAI_API_KEY"))
    chart_ready = len(signing_secret) >= 32
    return {
        "status": "ok" if chart_ready else "degraded",
        "service": "nakshatra-backend",
        "version": "0.2.1",
        "rishi_ready": chart_ready,
        "chart_ready": chart_ready,
        "ai_ready": ai_ready,
        "rishi_mode": "ai" if ai_ready else ("rule_based" if chart_ready else "unavailable"),
    }

@app.post("/api/chart")
def chart(payload: BirthInput):
    try:
        return _signed(build_chart(payload.model_dump()))
    except HTTPException:
        raise
    except (ValueError, KeyError) as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail="Chart calculation failed. Check server logs.") from exc

@app.post("/api/chart/from-place")
def chart_from_place(payload: PlaceBirthInput):
    try:
        geocoder = Nominatim(user_agent="nakshatra-vedic-chart/0.2")
        location = geocoder.geocode(payload.place, exactly_one=True, timeout=12)
        if not location:
            raise HTTPException(status_code=422, detail="Birthplace could not be found. Add city and country.")
        timezone = TimezoneFinder().timezone_at(lat=location.latitude, lng=location.longitude)
        if not timezone:
            raise HTTPException(status_code=422, detail="Timezone could not be resolved for this birthplace.")
        values = payload.model_dump()
        values.update({"latitude": location.latitude, "longitude": location.longitude, "timezone": timezone, "place": location.address})
        return _signed(build_chart(values))
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=503, detail="Birthplace lookup or chart calculation failed. Please retry.") from exc

@app.post("/api/panchang")
def panchang(payload: PanchangInput):
    try:
        return calculate_panchang(payload.day, payload.latitude, payload.longitude, payload.timezone, payload.place)
    except (ValueError, KeyError) as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail="Panchang calculation failed. Check server logs.") from exc

@app.post("/api/panchang/from-place")
def panchang_from_place(payload: PanchangPlaceInput):
    try:
        geocoder = Nominatim(user_agent="nakshatra-panchang/0.1")
        location = geocoder.geocode(payload.place, exactly_one=True, timeout=12)
        if not location:
            raise HTTPException(status_code=422, detail="Place could not be found. Add city, state and country.")
        timezone_name = TimezoneFinder().timezone_at(lat=location.latitude, lng=location.longitude)
        if not timezone_name:
            raise HTTPException(status_code=422, detail="Timezone could not be resolved for this place.")
        return calculate_panchang(payload.day, location.latitude, location.longitude, timezone_name, location.address)
    except HTTPException:
        raise
    except (ValueError, KeyError) as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=503, detail="Place lookup or Panchang calculation failed. Please retry.") from exc

@app.post("/api/horoscope")
def chart_horoscope(payload: ChartFeatureInput):
    if not verify_chart(payload.chart, payload.chart_signature):
        raise HTTPException(status_code=400, detail="Chart signature is invalid. Recalculate the birth chart.")
    try:
        return horoscope(payload.chart)
    except (ValueError, KeyError) as exc:
        raise HTTPException(status_code=422, detail="Chart is missing required planetary data.") from exc

@app.post("/api/compatibility")
def chart_compatibility(payload: CompatibilityInput):
    if not verify_chart(payload.chart_a, payload.signature_a) or not verify_chart(payload.chart_b, payload.signature_b):
        raise HTTPException(status_code=400, detail="One or both chart signatures are invalid. Recalculate both birth charts.")
    try:
        return compatibility(payload.chart_a, payload.chart_b, payload.person_a_role)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

@app.post("/api/remedies")
def chart_remedies(payload: ChartFeatureInput):
    if not verify_chart(payload.chart, payload.chart_signature):
        raise HTTPException(status_code=400, detail="Chart signature is invalid. Recalculate the birth chart.")
    try:
        return remedies(payload.chart)
    except (ValueError, KeyError) as exc:
        raise HTTPException(status_code=422, detail="Chart is missing required planetary data.") from exc

@app.post("/api/rishi")
async def rishi(payload: ChatInput):
    try:
        if not verify_chart(payload.chart, payload.chart_signature):
            raise HTTPException(status_code=400, detail="Chart signature is invalid. Recalculate the birth chart.")
        return await answer_with_rishi(payload.model_dump())
    except HTTPException:
        raise
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc

@app.post("/api/reports/kundli.pdf")
async def kundli_pdf(payload: ReportInput):
    try:
        if not verify_chart(payload.chart, payload.chart_signature):
            raise HTTPException(status_code=400, detail="Chart signature is invalid. Recalculate the birth chart.")
        report_data = payload.model_dump()
        report_data["generated_pages"] = await generate_report_pages(report_data)
        data = create_kundli_pdf(report_data)
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=500, detail="PDF generation failed. Check server logs.") from exc
    filename = f"nakshatra-kundli-{payload.pages}-pages.pdf"
    return StreamingResponse(BytesIO(data), media_type="application/pdf", headers={"Content-Disposition": f'attachment; filename="{filename}"'})
