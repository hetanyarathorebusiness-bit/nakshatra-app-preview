# Project Nakshatra — app preview

**Live web preview:** https://hetanyarathorebusiness-bit.github.io/nakshatra-app-preview/

This repository contains the current Expo / React Native application and its backend service. The GitHub Pages URL is a browser preview of the app; it is **not** an Android APK or Play Store release.

## What currently works in the preview

- English and Hindi interface with language switching.
- Birth-chart calculation through the live backend.
- Rishi chart-grounded responses. The backend labels whether a response is rule-based or model-generated; availability of generative AI depends on server configuration.
- Daily Panchang, horoscope/transit summary, Ashtakoota compatibility and remedies.
- English and Hindi remedy descriptions and options.
- Downloadable English and Hindi Kundli PDF reports, with requested lengths from 15 to 200 pages.
- Responsive browser layout checks at 320×640, 360×800 and 412×915.

## Licensing

Nakshatra is released under the GNU Affero General Public License v3 (AGPL-3.0-only). This project selects the AGPL route for Swiss Ephemeris; the corresponding source and applicable notices are provided in this repository. See [LICENSE](LICENSE) and [third-party notices](THIRD_PARTY_NOTICES.md). The AGPL route has no Swiss Ephemeris Professional License purchase fee, but it requires compliance with the AGPL, including source-availability obligations for covered network services. Do not combine this code with incompatible closed-source components or distribute modified builds without meeting the licence terms.

## Source and service links

- Application source: https://github.com/hetanyarathorebusiness-bit/nakshatra-app-preview
- Private product/source repository: https://github.com/hetanyarathorebusiness-bit/project-nakshatra
- Backend service: https://nakshatra-api-kj7c.onrender.com
- Backend calculation conventions and known limitations: [backend/CALCULATION_ENGINE.md](backend/CALCULATION_ENGINE.md)
- Backend setup and API notes: [backend/README.md](backend/README.md)
- Current project handoff and verification checkpoint: [PROJECT_STATUS.md](PROJECT_STATUS.md)

## Important limitations

- The preview does not yet provide customer sign-in, persistent cloud profiles, saved report history, payment verification or a production billing flow.
- Prices visible in the preview are not a live checkout; do not enter payment details.
- The currently deployed Rishi mode is `nakshatra-conversational-rule-engine` (deterministic/rule-based); model-generated responses are not currently enabled in the live preview.
- PDF narrative text is deterministic, chart-grounded template content in this version; the 50/200-page length is not evidence of AI-generated or expert-authored interpretation.
- The calculation engine is provisional and only partially independently validated. Panchang and compatibility conventions vary by tradition; the app discloses selected methods and known limitations.
- Comprehensive divisional charts beyond D9, Shadbala, Ashtakavarga, full transit-aspect rules, festival/vrata observance and regional Muhurta logic are not implemented.
- Browser viewport QA is automated; physical Android-device testing and Play Store release checks remain outstanding.

For local development, use Node.js 20+, then run `npm install` and `npx expo start`. Backend setup is documented in [backend/README.md](backend/README.md).
