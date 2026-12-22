# Nakshatra backend (early development)

## Local run
Use Python 3.11+, then:

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Set OPENAI_API_KEY in your local environment; do not commit it.
uvicorn app.main:app --reload
```

Health check: GET /health

## Endpoints
- POST /api/chart — Swiss Ephemeris sidereal positions and whole-sign houses.
- POST /api/rishi — live model response grounded in supplied calculated chart JSON.
- POST /api/reports/kundli.pdf — PDF rendering for 15–100 pages.

## Important current limitations
This is a development scaffold, not a production-verified astrology service. Validate Swiss Ephemeris licensing and deployment requirements before commercial use. Confirm historical timezone handling and birth-place coordinates. Vimshottari Dasha, divisional charts, Shadbala, yogas and full Jyotish interpretation rules are not implemented yet. The PDF renderer currently creates a paginated structured report and transparently discloses where full chart-specific prose is not yet available; do not market it as a complete expert 100-page reading. Authentication, database, rate limits, audit logs, PDF storage and payment verification remain to be implemented.
