import os
from datetime import date, datetime, time
from io import BytesIO
from typing import Literal

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

from .vedic import build_chart
from .reports import create_kundli_pdf
from .rishi import answer_with_rishi\nfrom .security import sign_chart, verify_chart
from geopy.geocoders import Nominatim
from timezonefinder import TimezoneFinder

app = FastAPI(title="Nakshatra Services", version="0.1.0")
origins = [x.strip() for x in os.getenv("CORS_ORIGINS", "http://localhost:8081,http://localhost:19006").split(",") if x.strip()]
app.add_middleware(CORSMiddleware, allow_origins=origins, allow_credentials=True, allow_methods=["GET", "POST"], allow_headers=["*"])

class BirthInput(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    birth_date: date
    birth_time: time
    place: str = Field(min_length=2, max_length=160)
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)
    timezone: str = Field(min_length=3, max_length=80, description="IANA timezone, e.g. Asia/Kolkata")

class PlaceBirthInput(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    birth_date: date
    birth_time: time
    place: str = Field(min_length=2, max_length=160)

class ChatInput(BaseModel):
    question: str = Field(min_length=2, max_length=6000)
    chart: dict
    language: Literal["en", "hi"] = "en"
    history: list[dict] = Field(default_factory=list, max_length=20)

class ReportInput(BirthInput):
    chart: dict
    pages: int = Field(ge=15, le=100)
    language: Literal["en", "hi"] = "en"

@app.get("/health")
def health():
    return {"status": "ok", "service": "nakshatra-backend", "version": "0.1.0"}

@app.post("/api/chart")
def chart(payload: BirthInput):
    try:
        calculated = build_chart(payload.model_dump())\n        return {"chart": calculated, "signature": sign_chart(calculated)}
    except (ValueError, KeyError) as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail="Chart calculation failed. Check server logs.") from exc

@app.post("/api/rishi")
async def rishi(payload: ChatInput):
    try:
        return await answer_with_rishi(payload.model_dump())
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc

@app.post("/api/reports/kundli.pdf")
def kundli_pdf(payload: ReportInput):
    try:
        data = create_kundli_pdf(payload.model_dump())
    except Exception as exc:
        raise HTTPException(status_code=500, detail="PDF generation failed. Check server logs.") from exc
    filename = f"nakshatra-kundli-{payload.pages}-pages.pdf"
    return StreamingResponse(BytesIO(data), media_type="application/pdf", headers={"Content-Disposition": f'attachment; filename="{filename}"'})
