# Nakshatra backend

## Deployment (Render)

The backend is deployed as a Render web service. Configure secrets and environment variables in the Render dashboard; never commit them:

- `NAKSHATRA_SIGNING_SECRET`: cryptographically random secret of at least 32 characters. Required for signed chart features.
- `OPENAI_API_KEY`: optional; enables model-backed Rishi/report generation when configured.
- `OPENAI_MODEL`: model name used by the server-side integration, if enabled.
- `CORS_ORIGINS`: comma-separated allowed frontend origins, including `https://hetanyarathorebusiness-bit.github.io`.

The frontend build receives the public backend URL through the GitHub Actions variable `EXPO_PUBLIC_API_URL`. Do not place API keys or signing secrets in frontend code or GitHub frontend variables.

## Local run

Use Python 3.11+, then:

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Set NAKSHATRA_SIGNING_SECRET and, optionally, OPENAI_API_KEY locally.
uvicorn app.main:app --reload
```

Health check: `GET /health`. The response reports whether chart signing is ready and whether model-backed AI is configured. A healthy HTTP response does not prove every feature endpoint is working; use the API smoke tests and feature-specific checks.

## API endpoints

- `POST /api/chart` — signed birth chart using Swiss Ephemeris, Lahiri sidereal zodiac and whole-sign houses.
- `POST /api/chart/from-place` — geocode a birthplace, resolve its IANA timezone and calculate a signed chart.
- `POST /api/rishi` — chart-grounded Rishi response. Without `OPENAI_API_KEY`, the service uses deterministic rule-based/offline responses; it is not unrestricted generative AI.
- `POST /api/reports/kundli.pdf` — signed-chart PDF generation, 15–200 requested pages. Without a configured model key, report text uses the local deterministic content path; generated page count is not proof of equivalent expert-authored interpretation depth.
- `POST /api/panchang` and `POST /api/panchang/from-place` — location-aware Panchang values and timings.
- `POST /api/horoscope` — current sidereal transits relative to natal Lagna/Moon and current dasha fields; not a full gochara/aspect engine.
- `POST /api/compatibility` — Ashtakoota / 36-guna comparison using the declared Muhurta Chintamani table variant and explicit role orientation.
- `POST /api/remedies` — optional low-risk practical/cultural suggestions, with English and Hindi options. These are reflective practices, not proven treatments or guaranteed remedies.

## Calculation conventions and limitations

See [CALCULATION_ENGINE.md](CALCULATION_ENGINE.md) for the detailed calculation contract, validation fixtures, known discrepancies and unsupported techniques.

Current implementation includes:
- Swiss Ephemeris planetary positions with Lahiri sidereal mode; mean lunar node for Rahu and opposite Ketu.
- Sidereal ascendant and whole-sign houses.
- Navamsa (D9) placements.
- Vimshottari Mahadasha and Antardasha timing using a 365.2425-day year.
- Sunrise-to-next-sunrise Panchang values, with the explicitly documented Hindu center-of-disc/no-refraction sunrise convention.
- One declared Ashtakoota scoring variant and a limited Mars-house Manglik screen.

Not implemented: D2/D3/D7/D10/D12/D16/D20/D24/D30/D60, Shadbala, Ashtakavarga, Jaimini systems, comprehensive yoga rules, full transit aspects/gochara, festival/vrata observance logic or regional Muhurta rules. Rishi must not imply these calculations exist.

## Security and production readiness

- Chart-dependent feature endpoints verify an HMAC chart signature.
- Temporary in-memory per-IP rate limits are enabled. They are not durable account quotas and reset when the process restarts; production multi-instance abuse controls still require durable shared storage.
- There is no user authentication, account database, durable report storage or payment verification in this backend.
- Review Swiss Ephemeris licensing and deployment requirements before commercial use.
- Do not market this provisional engine as independently certified or as a substitute for a qualified practitioner. Independent reference coverage remains partial; see the calculation notes.
