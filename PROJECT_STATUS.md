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


## Quality completion mission checkpoint — 2026-12-23

Scope: finish checklist items 2, 3 and 4 only (Hindi localisation, calculation/Rishi validation, mobile usability). Final release audit item 5 and Nakshatra Shop remain explicitly deferred.

### Current source checkpoints
- Latest main branch commit at this checkpoint: `f9b6a21dd91febb6a62dad2a15b7332fa9a44795`.
- Latest backend calculation/remedy source checkpoint: `560cbb351625bf3ce57a84a67279e9ab1649aa7e`.
- Latest backend regression-test checkpoint: `30989ff6e2e9e135fba748e45aed8914a5e6d15e`.
- Render still reports the previously live backend commit `cd162a7df4863493f275b47f99a8e30641bb6b14`; the new backend code is not yet verified live.
- Latest frontend and backend CI runs are still in progress; do not report a pass until terminal results are checked.

### Mission 1 — Hindi localisation: in progress
- FeatureHub now selects `limbs_hi` for Hindi Panchang display and localises feature labels, explanatory text and the Panchang date display.
- Remedies now return a separate `practice_hi` field and `options_hi`; the feature screen selects language-specific fields rather than showing Hindi-only remedy text in English mode.
- Rishi Hindi system instructions are stronger. If an AI-generated Hindi answer contains too much Latin-script English, it falls back to the deterministic Hindi rule engine. An English fallback closing line was accidentally changed in an early commit; the regression was corrected in `220eec471ac7ff4888cafe7fffc62a0bc375cbfc`.
- Added Hindi Rishi follow-up regression tests in `6ef23662e2850b4373a0cbdc2015cebd2b93e9bd`.
- Remaining: audit every remaining UI/API/PDF string, verify generated Hindi PDFs visually and inspect their text. English remedy optional-options are currently omitted rather than showing Hindi-only text; this needs a proper English options set.

### Mission 2 — calculation and Rishi validation: in progress
- Birth-time localisation now rejects nonexistent and ambiguous DST wall-clock times rather than silently choosing an instant; regression tests cover New York spring-forward/fall-back and an unambiguous post-transition time.
- Added multi-location/timezone chart invariant and reproducibility tests for Ajmer, New York and Sydney.
- Remedy basis now distinguishes chart-linked suggestions from generic fallback suggestions when there are no planets in houses 6, 8 or 12.
- Updated `backend/CALCULATION_ENGINE.md` to accurately document implemented Panchang and basic transit functionality, calculation conventions, DST behavior, and unimplemented techniques.
- Independent validation remains limited: the suite has one Mars/JPL Horizons fixture for one epoch. It does not independently validate every planet, ascendant, D9, dasha, Ashtakoota table or Panchang event.
- Ashtakoota remains one declared Muhurta Chintamani table variant; role direction is explicit, and Manglik is only a basic Mars-house screen.

### Mission 3 — mobile usability: in progress
- Added keyboard-aware scrolling, persistent tap handling and keyboard dismissal behavior to the main screen.
- Increased the main navigation's minimum touch height; feature role controls now wrap on narrow screens and meet a 44-point minimum height.
- Code-level responsive review only so far. No physical Android device or visual viewport run has been completed. Narrow/medium/large viewport screenshots, keyboard behavior and real mobile PDF open/download still require verification.

### CI / deployment notes
- An earlier backend CI run (`51149207371`) failed one pre-existing English Rishi expectation because the English closing prompt was inadvertently changed during Hindi work. The English prompt was restored; rerun the complete suite and verify the new test cases.
- The preview workflow runs type-check, live API smoke tests and web export; latest run must be inspected before treating the frontend as deployed.
- Render service remains free-tier and configured with `/health`; wait for automatic deployment and verify the deployed commit before claiming backend changes are live.

### Exact resume order
1. Finish Mission 1 string/API/PDF audit; inspect real English and Hindi PDF artifacts.
2. Finish Mission 2 tests and external reference comparisons; record unresolved differences.
3. Finish Mission 3 automated viewport checks and mobile workflow verification; disclose unavailable physical-device testing.
4. Update this file with terminal CI/deploy outcomes. Do not start item 5 or Shop.

## Deferred feature
Nakshatra Shop was explicitly deferred until the main priorities above are completed. The user's scope decision is: products “everything plus more categories”; both physical and digital fulfilment; operated only by the Nakshatra team (not a third-party seller marketplace). Plan the feature before implementation.

## Product constraints and honesty
- Do not claim the app or any feature is complete solely because CI passes.
- Do not describe Rishi as live generative AI; no OpenAI API key is configured.
- Remedies are cultural/reflection suggestions, not guaranteed outcomes.
- Compatibility, transit and Panchang calculations have known tradition-specific limitations; keep disclosures visible.
- No payment integration yet. When payment integration is actually reached, ask the user for their UPI QR and preferred bank-transfer details.


## Resume verification checkpoint — 2026-12-23 (01:21 IST)

### Current source and deployment
- Active application repository: https://github.com/hetanyarathorebusiness-bit/nakshatra-app-preview
- Private product/source repository: https://github.com/hetanyarathorebusiness-bit/project-nakshatra
- Latest main branch commit observed: `013df77fe2caa9618a6d8cfb9f83c717f5584acf`.
- Render backend service: `nakshatra-api-kj7c`, https://nakshatra-api-kj7c.onrender.com.
- Manually deployed latest main commit after backend source commits had not auto-deployed. New Render deploy `dep-dcldc08u01pc73drajjg` is **live** on commit `013df77fe2caa9618a6d8cfb9f83c717f5584acf`.
- Render logs immediately after deployment show repeated `GET /health` responses with HTTP 200 and successful application startup.
- Do not treat health 200 as proof that every POST feature endpoint works. The successful frontend API smoke tests below ran before this latest deployment, against the previously live backend commit; repeat feature POST smoke tests against the new deployment when a workflow/run path is available.

### CI and test results
- Backend checks run `51150359009` on commit `1a6166322f59bae58d98f0c5e946158e38f8dda3`: **44 passed, 1 warning**. This includes the updated Rishi Hindi localisation fixture and backend regression suite.
- A prior backend run `51149543644` failed because the Hindi Rishi localisation test fixture placed Moon in house 2 while the education-topic selector correctly focuses houses 4, 5 and 9. Commit `c13d88612dec62e14f63a16ab8916aaeb79ea080` corrected the fixture to place Moon in house 5; the later full backend run passed. Treat this as a test-fixture correction, not a confirmed production calculation defect.
- Frontend preview workflow `51153416478` on commit `013df77fe2caa9618a6d8cfb9f83c717f5584acf`: **success**. Type-check, live API smoke-test steps, web export, mobile viewport QA, screenshot upload and GitHub Pages publish all completed successfully.
- Frontend workflow's API smoke tests were performed before the latest Render deploy; re-run after the deploy before calling the new live backend fully verified.

### PDF review — generated and visually inspected
- Backend CI artifact `17587030198` contains English/Hindi 50-page and 200-page sample PDFs.
- Structural inspection: exact requested page counts; every page has non-empty text; all pages have distinct extracted text; no blank pages.
- Visual inspection of covers and selected interior/final pages found Devanagari rendering and no obvious clipping or blank-page defects.
- Hindi samples contain Latin-script sample person/place names only (Test User, Jaipur, Rajasthan, India); no unexpected English prose was detected in extracted report text.
- These are deterministic, chart-personalised report pages generated locally by `report_ai.py`; they are **not AI-authored generative interpretations**. Content density/editorial quality for a paid 200-page product still needs a deeper review.

### Mobile viewport review
- Frontend CI produced 21 viewport screenshots covering 320×640, 360×800 and 412×915, with English/Hindi home, chart, Rishi, Panchang, reports and profile views represented.
- Visual review found no obvious horizontal overflow or broken navigation in the inspected screenshots. Narrow-screen pages scroll beneath a fixed bottom navigation bar as expected.
- This is browser viewport QA only. No physical Android device test has been completed; keyboard interaction and real-device PDF open/download still need verification.

### Updated mission status and exact next work
1. **Hindi localisation — in progress:** Continue exhaustive UI/API/PDF language audit. Add proper English optional remedy options (currently Hindi-only optional options are omitted in English mode). Recheck backend error messages and mixed-script labels. Repeat live POST smoke tests after the latest deploy.
2. **Calculation and Rishi validation — in progress:** Current calculation documentation describes Swiss Ephemeris/Lahiri, mean Rahu and opposite Ketu, whole-sign houses, D9 and Vimshottari implementation, plus known limitations. Independent validation remains narrow: one Mars/JPL Horizons fixture and one Jaipur Panchang spot-check. Add more multi-body/multi-epoch references and boundary tests. Preserve the documented Brahma Muhurta discrepancy; do not claim a universal regional convention. Rishi is deterministic rule-based unless an OpenAI key is configured; do not claim unrestricted generative AI.
3. **Android-first QA — in progress:** Automated viewport screenshots reviewed. Still test keyboard behavior, form submission, language switching, scrolling, chart/Rishi flows and PDF opening/downloading on a real Android device when available. Clearly disclose if physical-device testing is unavailable.
4. Update this file again with final mission outcomes. Do not begin final release audit item 5 or Nakshatra Shop until these missions are complete.

