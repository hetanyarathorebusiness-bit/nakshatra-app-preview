# Nakshatra project handoff

Last updated: 2026-12-22

## Source of truth
- Repository: https://github.com/hetanyarathorebusiness-bit/nakshatra-app-preview
- Main branch latest commit at handoff: cd162a7df4863493f275b47f99a8e30641bb6b14
- Frontend preview: https://hetanyarathorebusiness-bit.github.io/nakshatra-app-preview/
- Backend service: https://nakshatra-api-kj7c.onrender.com

All implementation changes are committed to the GitHub repository. Continue from the latest main branch; do not recreate earlier work or overwrite it with an old snapshot.

## Verified in the latest CI run
For commit cd162a7df4863493f275b47f99a8e30641bb6b14:
- Nakshatra backend checks: completed successfully.
- Build and publish Nakshatra preview: completed successfully.

A separate successful backend run at b678c427765aaacfaca74481b1450012e2eaa2f3 generated downloadable review PDFs for English and Hindi, 50 and 200 pages. The temporary Actions artifact is not the source of truth; the tests and generation code are committed and can regenerate the samples.

## Work already implemented
- Backend chart and astrology feature endpoints, including Panchang, horoscope, compatibility and remedies.
- Hindi UI and API localisation work, including Hindi Panchang terms and time/place formatting.
- Hindi Rishi response localisation, including planet, sign and nakshatra names; Rishi remains a deterministic offline/rule-based assistant, not an unrestricted LLM.
- Panchang weekday Rahu Kaal, Yamaganda and Gulika interval corrections, Hindu sunrise convention and explanatory labels.
- Kundli PDF generation for 50/200-page requests, Devanagari shaping support, language-specific font selection and mixed-script cover handling.
- Tests for PDF page counts/content/localisation and astrology feature behavior.
- PDF review samples are generated in CI on demand via NAKSHATRA_SAVE_PDF_ARTIFACTS=1.

## Main priorities still requiring verification / completion
1. Inspect the generated English and Hindi PDFs visually, including several interior pages, to confirm readable typography, no clipping/blank pages, and genuinely useful content density.
2. Test the live API end-to-end for chart creation, Rishi, Panchang, horoscope, compatibility, remedies and PDF downloads. Verify the deployed Render commit matches the intended backend commit before calling it live.
3. Recheck the published GitHub Pages preview on a real mobile viewport; test language switching, date auto-formatting and birth-time input.
4. Review Hindi mode end-to-end for English words accidentally leaking through backend values or report content.
5. Validate astrology calculations against trusted Panchang/Jyotish references and clearly retain tradition/accuracy limitations.

## Deferred feature
Nakshatra Shop was explicitly deferred until the main priorities above are completed. The user's scope decision is: products “everything plus more categories”; both physical and digital fulfilment; operated only by the Nakshatra team (not a third-party seller marketplace). Plan the feature before implementation.

## Product constraints and honesty
- Do not claim the app or any feature is complete solely because CI passes.
- Do not describe Rishi as live generative AI; no OpenAI API key is configured.
- Remedies are cultural/reflection suggestions, not guaranteed outcomes.
- Compatibility, transit and Panchang calculations have known tradition-specific limitations; keep disclosures visible.
- No payment integration yet. When payment integration is actually reached, ask the user for their UPI QR and preferred bank-transfer details.
