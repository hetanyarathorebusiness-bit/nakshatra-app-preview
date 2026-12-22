# Nakshatra backend (early development)

## Deployment (Render)

The Render blueprint is `render.yaml`. Create the web service from this repository, then set these values in the Render service environment dashboard (never commit them):

- `OPENAI_API_KEY`: a server-side API key created in the OpenAI platform.
- `NAKSHATRA_SIGNING_SECRET`: a cryptographically random secret of at least 32 characters.
- `OPENAI_MODEL`: `gpt-4.1-mini` unless deliberately changed.
- `CORS_ORIGINS`: `https://hetanyarathorebusiness-bit.github.io`.

After Render deploys, copy its HTTPS service URL into the GitHub repository Actions variable named `EXPO_PUBLIC_API_URL`. The preview workflow injects that variable only at web-export time. Do not put API keys or signing secrets in GitHub variables, frontend code, or this repository. The live AI service cannot run until the two Render secrets are configured.

## Local run
Use Python 3.11+, then:

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Set OPENAI_API_KEY and NAKSHATRA_SIGNING_SECRET (32+ random characters) in your local environment; never commit either secret.
uvicorn app.main:app --reload
```

Health check: GET /health

## Endpoints
- POST /api/chart — Swiss Ephemeris sidereal positions and whole-sign houses.
- POST /api/rishi — live model response grounded in supplied calculated chart JSON.
- POST /api/reports/kundli.pdf — AI-written, chart-grounded PDF generation for 15–200 pages. Each page is generated in validated batches before PDF rendering. The chart signature is required.

## Important current limitations
This is a development scaffold, not a production-verified astrology service. Validate Swiss Ephemeris licensing and deployment requirements before commercial use. Confirm historical timezone handling and birth-place coordinates. Vimshottari Dasha, divisional charts, Shadbala, yogas and full Jyotish interpretation rules are not implemented yet. The PDF renderer currently creates a paginated structured report and transparently discloses where full chart-specific prose is not yet available; do not market it as a complete expert 100-page reading. Authentication, database, rate limits, audit logs, durable PDF storage, payment verification, native Android PDF sharing and full multi-body, ascendant, timezone and historical validation remain incomplete. One Mars position is regression-tested against the independent NASA JPL Horizons published reference fixture; this is a partial cross-check, not certification of the complete chart pipeline. The PDF API uses multiple model calls for longer reports; monitor token spend and add per-user quotas before public launch. Swiss Ephemeris licensing must be reviewed for a closed-source commercial product.
