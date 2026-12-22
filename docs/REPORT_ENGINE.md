# Nakshatra report engine — implementation blueprint

## Product requirement

Generate personalised Vedic astrology reports at 50 pages, 200 pages, and configurable lengths beyond 200 pages. Page count must come from a planned report structure and rendered layout, not repeated or padded text.

## Non-negotiable data flow

1. Collect and validate birth date, exact local birth time, birthplace, and timezone.
2. Resolve birthplace to coordinates and an IANA timezone; handle historical daylight-saving/timezone rules.
3. Calculate chart data with a deterministic Vedic ephemeris/calculation library configured for the chosen sidereal zodiac and Lahiri ayanamsa. Document house-system choices.
4. Store the calculated chart as structured, versioned data: planetary longitudes, signs, houses, nakshatras/padas, ascendant, divisional charts, dashas and calculation metadata.
5. Give Rishi only the verified chart facts plus a curated interpretation knowledge base. Rishi must not invent placements, dates, yogas, dashas or remedies.
6. Generate a report from a section plan. Each section must cite the chart facts and interpretation rules it uses.
7. Render to PDF, then validate page count, section coverage, missing data, duplicate paragraphs, and internal consistency before delivery.

## Report tiers

### 50-page Kundli
A compact report covering birth-chart overview, Lagna/Rashi/Nakshatra, planetary placements, twelve houses, key yogas, current/major dasha context, career, relationships, finances, education, family, wellbeing themes, and practical traditional guidance. Include limitations where chart data is unavailable.

### 200-page Kundli
A deeper report with expanded house and planet interpretations, relevant divisional charts, planetary dignity/strength, yogas, dasha and antardasha periods, transit context, topic-specific chapters, glossary, chart tables, and a transparent methodology section. Do not include a section unless the required calculation data exists.

### Custom length
Use a section-selection and depth planner. The customer can choose topics and detail level; the system estimates pages from actual rendered content and never pads to hit a target.

## Rishi assistant requirements

- Ask for missing birth details and clarify ambiguous birth times/places.
- Answer from the user's saved, verified chart when available.
- Explain which chart factors support an interpretation.
- Distinguish traditional astrological interpretation from factual or scientific claims.
- Avoid deterministic guarantees, especially for health, legal, financial, or safety decisions.
- Support English and Hindi, with consistent terminology.
- Keep conversation history and report generation behind authenticated, privacy-conscious backend services.

## Preview versus production

The current Expo preview can demonstrate screens, navigation, report tiers, and a sample report-generation journey. It is not yet a live AI service, verified astrology calculator, account system, PDF service, or payment processor. Production requires backend hosting, an AI provider credential stored server-side, an audited astrology calculation source/library, secure user storage, PDF generation, and payment verification.

## Acceptance tests

- Same birth inputs and calculation settings produce the same chart data.
- Invalid or incomplete birth details stop calculation rather than silently guessing.
- Rishi never states a placement that is absent from the chart payload.
- 50-page and 200-page outputs contain their required sections and pass duplicate-content checks.
- Custom reports can exceed 200 pages when the requested sections warrant it.
- PDF page counts are checked after rendering, not inferred from token count.
- Payment confirmation is verified server-side before paid report delivery.
