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



## Live verification checkpoint — 2026-12-23 (01:45 IST)

### Source and deployed services
- Active app repository: https://github.com/hetanyarathorebusiness-bit/nakshatra-app-preview
- Private product/source repository: https://github.com/hetanyarathorebusiness-bit/project-nakshatra
- Verified GitHub Pages preview URL: https://hetanyarathorebusiness-bit.github.io/nakshatra-app-preview/
- Backend URL: https://nakshatra-api-kj7c.onrender.com
- Latest frontend workflow `51157147614` on commit `87f5aedc094fc11d3f1ff3e49b9ad8558bf515cf`: **success**. Type-check, configured backend health check, English/Hindi Rishi smoke tests, Panchang/horoscope/compatibility/remedies API smoke tests, web export, mobile viewport QA, artifact upload and GitHub Pages deployment all completed successfully.
- Latest backend workflow `51156810239` on commit `6770d638872bea2ab76dff686767859a03780add`: **61 passed, 1 warning**.
- Render deployment `dep-dclddsifngtc73acr4kg` is **live** on backend commit `4afde506147f795373c2cf0b34fe7fa75604243a`. This contains the English planet-specific remedy options. Backend runtime commit `1818c10585a41c44952610be97b2f7e52e582d79` adds per-body ephemeris mode disclosure; it is included in live Render deployment `dep-dcldhqt9fdbs73f0l530` on commit `6232930d11040670ff239874c6804e3031b6a763`.
- Render logs from the post-deploy live smoke test show HTTP 200 for `POST /api/chart`, both `POST /api/rishi` language requests, `POST /api/panchang`, `POST /api/horoscope`, `POST /api/compatibility` and `POST /api/remedies`, plus repeated `GET /health` 200 responses. This is stronger evidence than health-only checking.
- The root README was corrected: it now distinguishes the web preview from an Android APK and documents implemented features and limitations.

### Changes completed in this continuation
- Added four planet-specific English remedy options to match the four Hindi options for every returned remedy item.
- Fixed the Devanagari-detection regression assertion to check Unicode code points, not a literal escaped string.
- Fixed the Hindi report prose leakage test's word-boundary regular expression so it actually detects ASCII words.
- Added boundary regression tests for Nakshatra/Pada transitions, 0°/360° wraparound, zodiac sign boundaries, and Navamsa segment mapping across all twelve sign starts.
- Documented the actual Moshier fallback in CI: the JPL Mars fixture now checks the ephemeris mode and applies mode-specific tolerance (Swiss files: 0.00002°, Moshier fallback: 0.00005°). The observed CI fallback difference is approximately 0.0000433° in longitude and 0.0000112° in latitude. The test remains a single-body, single-epoch reference fixture.
- Updated `backend/README.md` to match the implemented API, calculation scope, AI fallback, temporary rate limits and production limitations.
- Fixed Rishi API error rendering to use the Hindi-safe error localiser.
- Strengthened the live frontend smoke tests to check Hindi Rishi, Hindi Panchang fields, four English/four Hindi remedy options, and absence of Devanagari in English remedy options.
- Fixed the duplicated heredoc terminator and corrected the live smoke-test Devanagari regex to use the actual Unicode block range.

### Mission status
1. **Hindi localisation — substantially improved; final audit still open.** The main UI and FeatureHub dictionaries cover visible static labels; backend Rishi/Panchang/remedies return Hindi fields; English remedy options now exist; Rishi API errors use the safe Hindi fallback. Live English/Hindi smoke tests pass. Still inspect the full report text and editorial quality of the generated 50/200-page PDFs; this checkpoint does not claim every possible string has been exhaustively audited.
2. **Calculation and Rishi validation — in progress.** Backend suite passes 61 tests. Boundary invariants, timezone cases, D9 mapping, dasha structure, Ashtakoota structure and one Mars/JPL fixture are covered. Jaipur Panchang has one independent spot-check. There is still no independent multi-body/multi-epoch comparison for all planets, ascendant, D9, dasha or every Panchang boundary. Brahma Muhurta discrepancy and selected convention are documented in `CALCULATION_ENGINE.md`. Rishi remains rule-based unless a model key is configured; do not promise unrestricted AI.
3. **Android-first QA — automated browser QA passed; physical-device QA remains.** The latest frontend run completed viewport checks at 320×640, 360×800 and 412×915, switching English/Hindi and opening Home, Kundli, Rishi, Reports, Profile and Panchang. This is Chromium mobile emulation, not a physical Android phone. Real keyboard interaction, real-device PDF opening/downloading and native Android release testing remain outstanding.

### PDF inspection carried forward
- English and Hindi sample reports at 50 and 200 pages were generated and structurally checked: exact page counts, no blank pages and non-empty extracted text on each page.
- Selected covers and interior/final pages were visually inspected; Devanagari rendered and no obvious clipping was found.
- These generated samples are deterministic chart-personalised reports in the no-model path, not proof of 200 pages of expert-authored or unrestricted AI interpretation. Content density and commercial editorial quality still need a full review.

### Exact next steps
1. Continue Mission 1 by reviewing complete English/Hindi report text, error states and any remaining mixed-script strings. Do not market the PDFs as expert AI reports without a configured model and content-quality validation.
2. Continue Mission 2 with additional independent multi-body/multi-epoch reference fixtures, ascendant and D9 validation, dasha boundary cases, and more regional Panchang comparisons. Keep every convention and discrepancy explicit.
3. Continue Mission 3 with real Android testing when a device is available; verify keyboard behavior, form entry, language switching, chart/Rishi workflows and native PDF open/share/download.
4. Only after these three missions are genuinely complete, perform the final release audit and then return to the deferred Nakshatra Shop plan.



## Follow-on live verification — 2026-12-23 (01:55 IST)

- Backend runtime now exposes `system.ephemeris_mode_by_body` for all nine chart bodies. Ketu is explicitly labelled `Derived from mean Rahu node`; the other bodies report Swiss Ephemeris files, Moshier fallback or an unidentified mode.
- Backend test run `51157659658` on commit `3db4aa3887075a0b11320a46eff35ddf4caad69b`: **61 passed, 1 warning**, including the per-body ephemeris disclosure assertions.
- Render deploy `dep-dcldhqt9fdbs73f0l530` is **live** on commit `6232930d11040670ff239874c6804e3031b6a763`, which includes runtime commit `1818c10585a41c44952610be97b2f7e52e582d79`.
- The latest frontend workflow `51158009573` on commit `8b8b177f0a767c0f479208e926f6a12153a0e530`: **success**. Its live API smoke test asserts that the per-body ephemeris map contains all nine bodies and the derived Ketu label. English/Hindi Rishi, Panchang, horoscope, compatibility, bilingual remedies, web export, 320×640 / 360×800 / 412×915 viewport QA and GitHub Pages deployment all passed.
- Render request logs after the new backend deploy show HTTP 200 for chart, both Rishi language requests, Panchang, horoscope, compatibility and remedies. The frontend smoke test's per-body assertion passed against this newly deployed backend.
- Latest verified preview: https://hetanyarathorebusiness-bit.github.io/nakshatra-app-preview/

The mission boundaries remain unchanged: calculation validation is still partial and physical Android-device QA remains outstanding. Do not call the app production-certified or claim that browser emulation replaces a real device test.


## Expanded validation and live PDF checkpoint — 2026-12-23 (02:05 IST)

### Current live state
- Render backend latest live deploy: `dep-dcldoro473hc738cu8g0`, commit `e05d2da363a9932180285a061ac31a57593ab0f5`.
- Live Rishi mode reported by the integration workflow is `nakshatra-conversational-rule-engine`. It is deterministic/rule-based; model-generated responses are **not currently enabled** in the live preview.
- Latest completed frontend workflow `51161383812` on commit `bec497d32fbd94c99703ca56644e7bb39f4c35c1`: **success**. Type-check, live API smoke tests, web export, mobile viewport QA at 320×640 / 360×800 / 412×915, screenshot upload and GitHub Pages publication all passed.
- The same workflow successfully requested a live **50-page Hindi PDF**. It verified the response filename, `application/pdf` content type, `%PDF-` header and response size; the PDF was 145,106 bytes. Render logs show `POST /api/reports/kundli.pdf` returned HTTP 200.
- Render logs also show HTTP 200 for chart, English/Hindi Rishi, Panchang, horoscope, compatibility and remedies after the current backend deployment.
- Live preview: https://hetanyarathorebusiness-bit.github.io/nakshatra-app-preview/

### Report quality and localisation changes
- PDF sections now carry topic-specific chart context for career, education, relationships, resources, family, wellbeing, Dasha, planetary placements and methodology.
- PDF summary blocks are aligned to the matching sections for ascendant, Moon/Nakshatra and planetary map.
- Hindi report text now has an automated English-word leakage test; English reports have an automated Devanagari leakage test. House summaries now use a Hindi fallback instead of leaking the English phrase "not calculated" when optional house metadata is absent.
- A typography increase caused 50-page samples to expand to 53 pages; it was reverted to preserve exact requested page counts. The small planetary table font was also kept at the stable setting. Do not increase body font/leading without rerunning 50- and 200-page exact-count tests.
- Root README now states that PDF narratives are deterministic template content, not AI-generated. The current live Rishi is rule-based, not generative.

### Expanded calculation validation
- Backend run `51160651440` on commit `723318272785dc0c9a9f1bfc3d1bcc3bea8dfa14`: **65 passed, 1 warning**. Added independent Venus comparison against the 2016 Astronomical Almanac example and a historical 1800 Mars fixture, alongside the existing 2016 Mars fixture.
- Backend run `51161095203` on commit `de6ae2b25edb21ffd478d685d794843164f2354e`: **70 passed, 1 warning**, including independent tropical ascendant checks using horizon geometry at three locations.
- Backend run `51161117951` on commit `a5fe5dd2b96b97313eeeab17ff26fc744e64fe32`: **71 passed, 1 warning**, including Nakshatra/Pada boundary and Antardasha partition checks.
- An explicit Vimshottari timeline fixture was added for Moon at 42° (Rohini, 15% elapsed; 8.5 years remaining). Its expected remaining Rahu Antardasha duration was corrected in commit `9f77c7dd6554404336624db2944f16ba2737e4be`. The final backend run `51161283769` on that commit completed successfully: **72 passed, 1 warning**. The corrected fixture is now verified by CI.
- The calculation engine remains only partially independently validated. There are still no broad independent fixtures for every planet, every epoch, Lahiri ayanamsha, all D9 placements or all regional Panchang conventions.

### Mission status
1. **Hindi localisation — substantially improved; editorial review remains.** Static UI, Rishi errors, Panchang, remedies and PDF narratives have bilingual coverage. Live English/Hindi API checks pass, and the PDF leakage tests are in CI. Still review the full 200-page report for editorial repetition and practitioner-level quality.
2. **Calculation/Rishi validation — progressing, not complete.** Per-body ephemeris source disclosure is live; independent Venus/Mars and ascendant fixtures pass; Rishi no longer uses unrelated placements as topic evidence. The corrected explicit Vimshottari timeline fixture passed in run `51161283769` (72 passed, 1 warning). The live Rishi remains deterministic.
3. **Android-first QA — browser automation passes; physical-device testing remains.** Automated viewport and language-switch tests pass at three sizes. No physical Android device test, native APK/Play Store validation or real-device PDF open/share test has been completed.

### Exact next steps
1. Keep the 72-test suite green while expanding independent references for additional bodies, epochs, Lahiri conversion and Panchang boundaries.
2. Continue independent calculation comparisons for additional bodies/epochs and validate Lahiri conversion, D9 and Panchang boundary cases.
3. Review 200-page PDF content for repetition and practitioner-level accuracy; keep its deterministic/non-AI status explicit.
4. Complete physical Android QA when a device is available. Only then move to the final release audit and the deferred Nakshatra Shop work.


## Dasha PDF regression-test correction — 2026-12-23

- During continuation, inspection found the English Dasha PDF test used an over-escaped decimal-point regex (`\\.`), which matched a literal backslash instead of the decimal separator. Corrected it to (`\.`) so the assertion checks the actual two-decimal-year balance rendered in the report.
- Commit: `8903ca476e684153ed593a21bfdf4627d3d89b08` — “Fix decimal-point matcher in Dasha PDF regression test”.
- GitHub Actions preview workflow `51162787990` is running on this commit; dependency installation was in progress at checkpoint. Do not mark this regression verified until the workflow and PDF checks finish.
- The preceding Dasha formatting change keeps birth-relative Vimshottari dates readable in the birth location's local timezone and adds a local-time label in both English and Hindi. The chart engine carries the birth IANA timezone through the timezone-aware birth datetime.


## Quality completion continuation — 2026-12-23 (02:xx IST)

### Workflow cancellation investigation
- Preview workflow run `51162787990` was cancelled during dependency installation. The workflow had `concurrency.group: pages` and `cancel-in-progress: true`; later pushes to the same group automatically cancelled older preview builds. This was a workflow concurrency cancellation, not evidence of a Dasha test failure.
- The Dasha regression itself passed in backend run `51162787961` on commit `8903ca476e684153ed593a21bfdf4627d3d89b08`. The subsequent full preview workflow `51163025288` on commit `185a7647987193894c67dddd633c1d7cd63b0e0e` also completed successfully, including type-check, live API smoke tests, mobile viewport QA and Pages deployment.
- Changed preview concurrency to `cancel-in-progress: false` in commit `c128ffe1e4bc09a155d0098bdd081bc9cefd48a6`, so an active QA/deploy run is not automatically cancelled by a newer push.

### New Hindi/English regression found and fixed
- Source audit found an English Rishi follow-up branch that accidentally appended a Hindi sentence when the selected language was English.
- Fixed the sentence to English in `backend/app/rishi.py`, commit `85ec1fccc658564e95ebdd2b98e7c9e24cd4005e`.
- Added a regression test to `backend/tests/test_rishi_localisation.py` asserting that an English follow-up remains English and contains no Devanagari code points. The test assertion uses explicit Unicode code-point bounds.
- Test commits: `57f08842cbb6204e2bbabd0f311d8af5267dfdb5` and `9838937479f6c025c6d901ef3172f526ac032786`. CI result for the latest test commit is pending; do not mark this new regression verified until backend CI completes.

### Current in-flight verification
- Preview run `51164009981` on commit `33065a0d674a88752726621ff0a4e84070de5ed3` passed dependency installation, type-check, live backend readiness, chart/Rishi smoke tests, Panchang/horoscope/compatibility/remedies and PDF smoke tests for both languages. Mobile viewport QA was still running at the last check; deployment had not yet completed.
- The new Rishi fix and regression test are committed after that run, so they require their own backend CI result and a new preview workflow result.
- Missions 1–3 remain in progress. Final release audit item 5 and Nakshatra Shop remain deferred.


## Quality completion continuation — 2026-12-23 (latest verified checkpoint)

### Workflow and language regression
- The earlier Dasha preview run `51162787990` was cancelled by the old `pages` concurrency policy, not by a Dasha test failure. The Dasha regression passed in backend run `51162787961`; the later complete preview run `51163025288` also succeeded.
- Preview concurrency now uses `cancel-in-progress: false` (commit `c128ffe1e4bc09a155d0098bdd081bc9cefd48a6`). Active QA/deploy runs are preserved; GitHub may still replace older pending runs when a newer pending build is queued.
- Fixed an English Rishi follow-up that accidentally appended Hindi prose (commit `85ec1fccc658564e95ebdd2b98e7c9e24cd4005e`). Added an English follow-up language regression and explicit Devanagari exclusion check (commits `57f08842cbb6204e2bbabd0f311d8af5267dfdb5`, `9838937479f6c025c6d901ef3172f526ac032786`). Backend run `51164475944` passed: **73 passed, 1 warning**.
- Added a stricter Hindi Rishi regression asserting no ASCII prose in the deterministic Hindi follow-up (commit `96839a593c3bb21474cccb17437047f06f998fcb`); its backend workflow is queued/in progress at this checkpoint.

### Calculation validation and compatibility
- Added an independent Jupiter geocentric apparent position comparison against the Swiss Ephemeris Appendix C JPL Horizons example for 2016-10-25 00:00 TT (test commit `d1d9bd6fd2ad11204e6d8dca9a06b046b2156a04`; documentation commit `dd878d0876c3ebf814d2982211322cd7e39059c1`). Backend run `51164909435` passed.
- Audited Ashtakoota scoring against a documented transcription of the Muhurta Chintamani tables. The implementation's selected Vashya/Yoni matrices, bride-row/groom-column orientation, Tara, Gana, Varna, Graha Maitri, Bhakoot and Nadi scoring align with the declared variant. Source and lineage differences are now documented in `backend/CALCULATION_ENGINE.md`.
- Found missing Gana exception reporting. Added Gana exception checks for same-sign/different-star, same-star/different-sign, same-star/same-sign/different-Pada and mutual Rasi/Navamsa lord friendship, without altering the numeric 36-point score. Added a visible Gana dosha/exception indicator and Hindi label.
- Added regression coverage for Gana exception cases and Navamsa-lord friendship. Latest backend run `51165147537` on commit `561564b341d281c944a872b3385748396f860b79` passed: **78 passed, 1 warning**.
- Manglik remains deliberately limited to a basic Mars-house screen from Lagna, Moon and Venus. Added tests for its three reference points and missing-data behavior; cancellation, aspects and full-chart synthesis are not implemented.

### Mobile QA expansion
- Expanded `scripts/mobile-viewport-qa.mjs` to exercise English and Hindi birth forms, focus/scroll visibility of the birth-time input, Rishi composer, report-generation controls, and English navigation-label leakage in Hindi mode. It still does not submit personal data or consume backend rate limits.
- Relevant commits: `a25fdc3eaa7280259ce1e309b6fc15e0c4a032c3`, `2b7df99537eca8e57f0659d5b85c5246c7d4580e`, `27db375143227a31e56390dbc56b8396bacad5a9`.
- The earlier preview run `51164009981` passed the previous viewport suite, live English/Hindi API smoke tests and both 50-page PDF smoke tests, and published GitHub Pages. The expanded form/workflow/leakage checks in the latest script are awaiting preview workflow `51165276826`.
- Browser emulation remains distinct from physical Android testing. No physical-device keyboard or real-device PDF open/share test has been completed.

### Current mission status
1. Hindi localisation: broad bilingual coverage and Rishi language regressions improved; expanded mobile Hindi leak checks are pending. Full-screen/API/PDF editorial review is not yet complete.
2. Calculation/Rishi: backend suite has 78 passing tests, including Jupiter/JPL, existing Mars/Venus/ascendant, timezone, boundary, Dasha and Gana exception tests. Independent coverage remains incomplete for all planets/epochs, full Lahiri conversion, all D9 results and regional Panchang conventions. Rishi remains deterministic/rule-based in the live environment.
3. Android-first QA: prior 320×640, 360×800 and 412×915 browser viewport suite passed; expanded forms/Rishi/report checks are pending. Physical Android and real-device PDF tests remain outstanding.

Do not begin final release audit item 5 or Nakshatra Shop. Continue these three missions until the achievable work is complete, then report remaining external/device limitations honestly.


## Quality completion mission — verified continuation checkpoint (2026-12-23)

### Latest successful preview build and deployment
- GitHub Actions run `51168453770` on commit `1bfb33732b0046c96028b0ca718df008d3b99d5d` completed successfully. Type-check, configured live backend health, chart/Rishi smoke tests, Panchang/horoscope/compatibility/remedies smoke tests, web export, expanded mobile viewport QA, Pages artifact upload and GitHub Pages deployment all passed.
- Live English and Hindi Rishi responses were chart-grounded; English follow-up remained English and Hindi follow-up remained Hindi. The live Rishi mode reported by CI is `nakshatra-conversational-rule-engine` (deterministic/rule-based), not a generative AI model.
- Live feature smoke tests passed for Panchang, horoscope (including current transits and running Dasha), all eight Ashtakoota factors/36-point total, and bilingual remedies.
- Live PDF smoke tests passed: Hindi 50-page PDF, 145,043 bytes; English 50-page PDF, 108,260 bytes. The workflow now retries HTTP 429 responses with bounded backoff so transient report rate limits do not cause avoidable false failures.
- GitHub Pages deployment job succeeded. Preview: https://hetanyarathorebusiness-bit.github.io/nakshatra-app-preview/
- Live backend was previously confirmed healthy on Render at commit `490fa0370063a3d8882a86187791489cfaa43ddc`, including the true-Lahiri ascendant correction and compatibility exception additions.

### Hindi localisation and navigation fixes
- Added missing Hindi labels for chart-driven feature headings, Panchang date/time descriptions, compatibility labels and empty/result states. Removed duplicate dictionary keys and corrected dictionary syntax; current TypeScript check passes.
- Fixed the Kundli Matching home-card route: it now opens the compatibility form instead of incorrectly routing to the birth-chart entry screen.
- Compatibility role controls now display complete Hindi wording for both वर and वधू.
- Automated Hindi mobile QA now verifies the compatibility fields and screen titles, and the remedies/horoscope screens.
- Full end-to-end localisation editorial review across every dynamic backend message and all generated PDF prose is still not certified complete; retain that as outstanding rather than treating dictionary coverage as universal proof.

### Calculation and Rishi validation
- Latest backend test result from the true-Lahiri/compatibility test commits: **82 passed, 1 warning** (backend workflow run `51165618114`). Coverage includes DST nonexistent/ambiguous birth times, Ajmer/New York/Sydney timezone cases, chart invariants, reproducibility, independent Venus/Mars/Jupiter ephemeris examples, tropical ascendant geometry, Lahiri reference epoch, Dasha boundaries, and Ashtakoota exception regressions.
- Corrected ascendant conversion to use true Lahiri ayanamsha, matching the sidereal planetary calculation frame. Independent IAE 1985 reference test uses 23°15′00.658″ at 21 March 1956 00:00 TDT, with a 0.36-arcsecond test tolerance.
- Compatibility now reports Bhakoot, Nadi and Gana exception indicators separately without changing the numeric 36-point score. Selected table lineage and known Yoni/Vashya variant differences are documented in `backend/CALCULATION_ENGINE.md`.
- Calculation validation remains provisional: further independent multi-body/multi-epoch comparisons, comprehensive Lahiri conversion checks, D9 independent references, regional Panchang convention comparisons and qualified practitioner review are still needed. Existing Panchang Brahma Muhurta discrepancy remains documented. Mangal dosha is a basic Mars-house screen, not full-chart Kuja dosha judgement.
- Rishi remains deterministic/rule-based. Do not describe it as AI-generated or model-powered until an actual generative model is configured and verified.

### Mobile QA and fixes
- Expanded browser viewport QA passed in English and Hindi at **320×640, 360×800 and 412×915**. It covers the five-tab navigation, birth forms, time-field focus/visibility, Rishi composer, report controls, Panchang, horoscope, compatibility and remedies; screenshots were uploaded as workflow artifact.
- Screenshot review found that changing tabs could preserve the previous scroll offset and hide the top of a new feature screen on narrow devices. Added a ScrollView ref and reset-to-top on tab changes, plus QA assertions that feature titles remain visible after navigation. The updated screenshot at 320×640 now shows the compatibility title and role controls at the top.
- Android browser emulation is not physical Android device testing. Real-device keyboard appearance/avoidance, native APK behaviour, PDF open/share/download handling and multiple OEM/browser checks remain outstanding.

### Mission state and next actions
1. Hindi localisation: major screen and backend coverage improved; remaining full-screen dynamic-string/editorial/PDF audit is not yet complete.
2. Calculation/Rishi validation: 82 backend tests and live API/PDF smoke tests pass; additional independent references and practitioner review remain.
3. Android-first mobile QA: browser suite passes at three viewport sizes; physical Android and native PDF/keyboard tests remain.
4. Do not begin final release audit item 5 or Nakshatra Shop. After the three quality missions are complete, proceed to the user's next planned feature: the palm scanner / palm reader.


## Quality mission resume — latest CI result (2026-12-23)

### Verified since the previous checkpoint
- Frontend commit `31813429125fe7cc76f03402e9623d46b2c7781b` adds UTC timestamp disclosure for current sidereal transits in the horoscope screen.
- GitHub Actions preview workflow `51169275710` completed with conclusion **success** on that exact commit.
- Both workflow jobs passed: build and deploy. The build job completed type-check, live backend readiness, chart/Rishi smoke tests, Panchang/horoscope/compatibility/remedies smoke tests, web export, mobile viewport QA, screenshot artifact upload and Pages artifact upload. The deployment job completed GitHub Pages publication.
- Workflow artifacts include the mobile viewport screenshots and the GitHub Pages site artifact. The screenshot artifact is available for review from workflow run `51169275710`.
- Latest preview source commit: https://github.com/hetanyarathorebusiness-bit/nakshatra-app-preview/commit/31813429125fe7cc76f03402e9623d46b2c7781b
- Preview URL remains https://hetanyarathorebusiness-bit.github.io/nakshatra-app-preview/

### Mission state — do not overclaim
1. **Hindi localisation:** core UI/API/Rishi/Panchang/remedies coverage and automated language regressions are in place; expanded mobile QA passed. Exhaustive editorial review of every dynamic string and complete 200-page PDF content quality are still not certified.
2. **Calculation/Rishi:** latest documented backend regression suite passed 82 tests (one warning), and the live feature smoke tests passed. Independent validation is still limited relative to the full calculation surface; additional multi-body/multi-epoch, D9 and regional Panchang comparisons plus practitioner review remain. Live Rishi is deterministic/rule-based, not generative AI.
3. **Android-first QA:** automated browser viewport checks passed at 320×640, 360×800 and 412×915, including language, navigation, forms, Rishi and report controls. This is not physical-device QA. Native Android keyboard behavior, APK installation, and real-device PDF open/share/download still require a physical Android device.

### Next execution
- Continue closing the remaining achievable Hindi string/PDF editorial audit and calculation-reference gaps without claiming unsupported accuracy.
- Keep the three missions in order. Do not start final release audit item 5 or Nakshatra Shop.
- Once the three missions are complete, the next planned feature is the palm scanner / palm reader.


## Continuation checkpoint — 2026-12-23 (02:55 IST)

### CI investigation and Hindi Panchang fix
- Inspected GitHub Actions run `51172648584`: the build job failed only at the expanded mobile viewport QA step; TypeScript, live backend readiness, chart/Rishi API smoke tests, Panchang/horoscope/compatibility/remedies smoke tests and web export passed. The deployment job was skipped, so this run did not publish a new Pages build.
- The failing assertion was reproduced from the workflow logs at all three viewport sizes (320×640, 360×800 and 412×915): the Hindi Panchang screen did not contain its expected Hindi calculation disclaimer.
- Source inspection found the root cause: the disclaimer was hardcoded in English in `FeatureHub.tsx`, bypassing the existing Hindi translation dictionary. The same Panchang screen also contained hardcoded English labels for city, date, timezone/sunrise convention, result heading, moonrise/moonset and end-of-day values.
- Fixed the disclaimer and these Panchang labels/empty states with explicit language-aware rendering. Commit: `bcf96a04a9ca36ce0241dbea91741a08224822ab` ("Fix Hindi Panchang disclaimer and result labels").
- New preview workflow `51173733377` was created for this commit and was pending/queued at the time of this checkpoint. Do not mark the fix verified or claim a new deployment until its build, mobile QA and Pages deployment jobs reach terminal success.

### Current mission status
1. Hindi localisation: this concrete Panchang leak is fixed in source; the full regression workflow is pending. Remaining broad dynamic-string and 200-page PDF editorial review remains open.
2. Calculation/Rishi validation: the latest documented backend suite remains 82 passing tests (1 warning). Existing independent reference coverage and known limits remain as documented above; do not claim full independent validation or generative Rishi.
3. Android-first QA: run `51172648584` exposed a Hindi Panchang assertion failure, now addressed in source. Await the new viewport run. Browser emulation is not physical Android testing; device keyboard, APK installation and native PDF open/share/download still require a real device.

### Deployment and scope guard
- No new frontend deployment has been verified from this continuation yet. The previously verified Pages preview remains the last known deployed version until workflow `51173733377` succeeds.
- Keep the three missions in order. Do not begin the final release audit or Nakshatra Shop. Palm reading remains after these missions.


## Autonomous execution checkpoint — 2026-12-23 (13:10 IST)

### Repository and CI findings
- The active preview application remains `nakshatra-app-preview`; the private `project-nakshatra` repository is a separate Expo prototype and is not the currently deployed GitHub Pages application.
- Private prototype CI initially failed TypeScript checks in `api/calculate.ts` (Astronomy Engine body inferred as unknown) and `api/payment/verify.ts` (Buffer/ArrayBufferView mismatch). Fixed in commits `54e5de05dd94ab61e20d9a7bbf16ebbbb8431a6d` and `208ed284c3f2f47f9c02dd334334a56571bcba5e`.
- The next private prototype build failed because `web.output: static` invoked Expo static rendering and attempted to resolve `expo-router/node/render.js`, although this app is a single-screen Expo app without expo-router. Changed output to `single` in commit `0c6df5efcc9335c05065ca63e6e880f977b9db80`. GitHub Actions run `51278553502` then passed both TypeScript typecheck and web export; the build artifact was uploaded. This validates the private prototype build only, not the live preview app.
- Preview backend workflow `51275690651` on backend report commit `64e469e91b5d35354d28579ecb17f75cb7206ad0` passed **82 tests, 1 warning** and generated four fresh PDF review samples (English/Hindi, 50/200 pages), artifact `17638636804`.
- Preview workflow `51277597282` on commit `84315c75210f146df775facfb31f4a606b9fe06e` failed at TypeScript parsing: `FeatureHub.tsx(64,1): TS1005 ',' expected`. Root cause: missing comma between the Hindi dictionary entries `BRAHMA MUHURTA` and `Varna`. Fixed in commit `d111f3a346cbdfd79ba9274ac6402546ed9fdcbe`. A follow-up workflow for this fix has not yet been observed; do not claim preview typecheck, viewport QA or Pages publication passed on this commit.

### Mission 1 — localisation and PDFs
- Latest generated PDFs were downloaded from artifact `17638636804`, not merely inspected from source. All four files have exact requested page counts and A4 size; every page contains extractable text. Selected covers, page 2, page 100 and final pages were rendered to images and visually inspected. Devanagari is legible; no obvious clipping or blank pages were observed in inspected samples.
- The latest report source includes eight editorial lenses and rotates topic/planet/lens combinations. Text analysis found 199 distinct body pages in each 200-page report, but a number of general explanatory/caution sentences still repeat across many pages. The reports are deterministic chart-personalised template interpretations, not AI-authored or practitioner-reviewed 200-page readings. This remains an editorial/commercial-quality limitation.
- Hindi cover intentionally preserves the supplied person name and place name in Latin script; these are user-entered proper nouns. Hindi headings, date digits and report prose render in Devanagari.
- The preview UI's latest dictionary syntax fix is committed but still awaits a successful follow-up frontend workflow.

### Mission 2 — calculation and Rishi
- Backend regression workflow `51275690651`: **82 passed, 1 warning**. Current documented independent checks include selected Mars/Jupiter/Venus ephemeris fixtures, ascendant geometry, true Lahiri reference epoch, timezone/DST, Dasha boundaries, chart invariants and Ashtakoota exception regressions.
- These checks are not complete independent validation of every planet, date range, D9, regional Panchang boundary or Jyotish technique. The documented Brahma Muhurta discrepancy remains unresolved; practitioner review remains outstanding.
- Render service `nakshatra-api-kj7c` is live on commit `490fa0370063a3d8882a86187791489cfaa43ddc`. Latest backend source commit `64e469e91b5d35354d28579ecb17f75cb7206ad0` is newer and has not been verified deployed. Render configuration reports auto-deploy enabled, but no newer deploy event is present in the observed deployment history; investigate before manually triggering anything.
- Render environment variable names include `CORS_ORIGINS`, `NAKSHATRA_SIGNING_SECRET` and `OPENAI_MODEL`; `OPENAI_API_KEY` is absent. Live Rishi is therefore deterministic/rule-based, not generative AI. Recent service logs show successful `GET /health` and PDF POST 200 responses, plus PDF POST 429 responses from the configured temporary rate limit.
- Swiss Ephemeris licensing is a commercial release gate. The calculation notes explicitly require choosing and complying with AGPL or the Professional License; no root LICENSE file was found in the repository.

### Mission 3 — Android-first QA
- Earlier browser viewport QA passed at 320×640, 360×800 and 412×915, covering core screens, language switching, forms, Rishi and report controls. This was browser emulation only, not a physical Android device.
- The latest preview frontend workflow failed before mobile QA because of the FeatureHub syntax error. The syntax fix is committed but not yet re-tested. Physical-device keyboard, APK installation and native PDF open/share/download tests remain outstanding.

### Current release status
- Not launch-ready. The three missions remain open pending follow-up frontend CI/deployment, current backend deployment verification, remaining calculation/localisation review, physical-device testing where available, Swiss Ephemeris licensing decision, and product gates including authentication, persistent profiles and production payments.
- Do not begin palm scanner or Nakshatra Shop until the three missions and final launch-readiness checks are genuinely complete.


## Follow-up verification — 2026-12-23 (13:20 IST)

The previously pending frontend run completed successfully after the FeatureHub dictionary separator fix:
- Workflow run `51279035925`, head commit `e90df525b1c639728b6f29f290a63f1c33df5c28`: **success**.
- TypeScript check, live chart/Rishi smoke tests, Panchang/horoscope/compatibility/remedies smoke tests, web export and mobile viewport QA all passed.
- GitHub Pages deploy job completed successfully. The current preview URL is `https://hetanyarathorebusiness-bit.github.io/nakshatra-app-preview/`.
- Fresh artifacts: mobile viewport screenshots `17641005050` (42 screenshots) and Pages site bundle `17639439992`. The site artifact contains `index.html`, `.nojekyll` and the referenced Expo JavaScript bundle.
- The latest mobile screenshot set was downloaded and inspected at 320×640, 360×800 and 412×915. No obvious horizontal overflow or clipped primary controls were found in the inspected screens; forms and report cards scroll on smaller viewports as designed.

This successful frontend run supersedes the earlier pending/failing status recorded above. It does not resolve the separate Render backend deployment mismatch: the live Render service still reports commit `490fa0370063a3d8882a86187791489cfaa43ddc`, while the newer backend report source `64e469e91b5d35354d28579ecb17f75cb7206ad0` remains unverified on Render. The current live API feature smoke tests passed against the running service, but the latest PDF narrative source must still be deployed and verified. Render auto-deploy is configured as enabled, yet no post-commit deployment event appeared in the observed history; do not claim the backend is current.


## Backend deployment completed — 2026-12-23 (13:00 IST)

- Root cause of stale Render source: the service repo source is a public Git repository URL. Render's current deployment documentation states that public Git URL services require manual deploys; the `autoDeploy=yes` setting alone did not result in an auto-deploy on the latest commits. Documentation reviewed: https://render.com/docs/deploys.md and https://render.com/docs/health-checks.md.
- Triggered a manual latest-branch deployment (not a pinned historical SHA) for Render service `nakshatra-api-kj7c`, target `main` commit `3abd7059cc63e0f9b4a73aa98b94a12cd4c56a7b`.
- Deploy `dep-dclntqdbedkc7387bf2g` reached terminal status **live** at 2026-12-23T07:58:13Z. Build succeeded; new instance `srv-dcl9jt7avr4c73f1g6gg-p6f88` logged startup complete, bound to `0.0.0.0:8000`, and returned HTTP 200 for `GET /health`. Render emitted `Your service is live`; old instance shut down cleanly. No error-level Render logs were observed during the deployment window.
- The live deployment now includes backend report source commit `64e469e91b5d35354d28579ecb17f75cb7206ad0` and the latest API, Rishi and calculation code. The successful backend CI/PDF artifact run `51275690651` (82 tests, 1 warning; four bilingual 50/200-page PDF artifacts) is associated with this report source.
- Live health check is confirmed by Render logs; a direct external API request/POST to generate a new live PDF could not be made through the available app actions in this session. Do not claim a fresh live PDF POST was tested. The API health response in code indicates `ai_ready=false` because `OPENAI_API_KEY` is not configured; Rishi remains deterministic/rule-based. The service environment key names currently include `CORS_ORIGINS`, `NAKSHATRA_SIGNING_SECRET`, and `OPENAI_MODEL` (no secret values recorded).
- Render auto-deploy should not be trusted as a post-push guarantee while this service uses a public Git URL. Keep manually deploying after backend changes and verify the resulting commit/status until the repository is connected through a supported Git provider integration.


## Report quality and deployment checkpoint — 2026-12-23 (08:06 UTC)

### Report narrative improvement
- Reworked `backend/app/report_ai.py` in commit `23f21d431d31f566a439fa7a05c61b5d4ad2b218` to add planet-specific traditional significations for all nine chart bodies in English and Hindi, while retaining each page's calculated sign, house, Nakshatra, Navamsa and motion status. Replaced several repeated generic paragraphs with planet-specific practical checks and reflection prompts.
- Added English regression coverage in commit `b9759ca78b8dc4a66a86c72514a1abccdcc52528` and Hindi coverage in `65c7ae8ac53d7c7bcc9332f2ceff267bd2bab4f1`, asserting that all nine planet-specific themes appear in generated reports.
- Backend workflow `51282122002` passed **82 tests, 1 warning** on commit `b9759ca78b8dc4a66a86c72514a1abccdcc52528`. The latest test-only workflow `51282738405` also passed **82 tests, 1 warning** on `65c7ae8ac53d7c7bcc9332f2ceff267bd2bab4f1`.
- Fresh artifact `17640444526` contains English/Hindi 50-page and 200-page PDFs. All four were downloaded and inspected: exact page counts, minimum 399 extracted characters per page, 199 distinct body-page text blocks in each 200-page report, all nine English and Hindi planet-theme checks present, and no Latin-script English words in Hindi body text. Selected cover, interior, mid-report and final pages were rendered and visually checked; no obvious clipping or blank pages. The pages are still deterministic, chart-personalised template interpretations, not 200 pages of expert-authored or generative-AI prose; practitioner/editorial certification remains outstanding.
- Latest backend source deployment: Render deploy `dep-dclo18ec6qcc73e0klcg` is **live** on commit `b9759ca78b8dc4a66a86c72514a1abccdcc52528` (report source change included). Build succeeded; new instance started, and Render health checks returned HTTP 200. The later `65c7ae8` commit changes tests only, not backend runtime code.
- Render continues to require manual deployment because the service is connected through a public Git URL. Do not assume pushes auto-deploy.

### Frontend / live API verification
- Preview workflow `51282101765` on `23f21d431d31f566a439fa7a05c61b5d4ad2b218` passed type-check, live Rishi, chart, Panchang, horoscope, compatibility/remedies smoke tests and web export, but its mobile viewport QA step remained in progress at checkpoint time. It was started before the new Render deploy, so its API smoke tests are not proof of the new report source being live.
- Preview workflow `51282121984` on `b9759ca78b8dc4a66a86c72514a1abccdcc52528` was queued then cancelled by a newer push. Preview workflow `51282737961` for `65c7ae8` is queued/pending at checkpoint time. Wait for a successful run after Render deploy to verify live PDF POSTs against the updated backend and publish the current frontend bundle.
- Last independently confirmed live Pages preview: https://hetanyarathorebusiness-bit.github.io/nakshatra-app-preview/

### Remaining hard gates — not resolved by these changes
1. Rishi still uses the deterministic rule engine because `OPENAI_API_KEY` is absent from Render. The report generator itself is deterministic; enabling model-generated report content requires an explicit model/API implementation, a valid credential, cost/usage limits and end-to-end tests. Do not describe current reports as AI-authored.
2. Swiss Ephemeris licensing remains a product/legal choice: comply with AGPL obligations or obtain the Professional License. Do not silently choose on the user's behalf.
3. Physical Android QA remains outstanding: keyboard/IME behavior, native APK installation and native PDF open/share/download cannot be certified by browser viewport emulation.
4. Calculation validation remains provisional: existing 82-test suite and selected independent fixtures do not replace comprehensive multi-epoch, multi-body and regional Panchang comparisons or qualified practitioner review.
5. Authentication, durable user profiles and production payment enforcement remain separate launch gates.

Continue the three quality missions in order. Do not begin palm reading or Nakshatra Shop until the quality missions and final release audit are genuinely complete.


## Swiss Ephemeris licensing decision — 2026-12-23

- Product decision confirmed by the user: use the no-fee GNU AGPL route, not the paid Swiss Ephemeris Professional License.
- Added the complete AGPL-3.0-only text at `LICENSE` (commit `b4ead275b9b89050fa695fba7d9dd6b38df4006a`).
- Added `THIRD_PARTY_NOTICES.md` with Swiss Ephemeris attribution and the selected AGPL route (commit `e0886f458426dbdbfa152f0a60b4bfef448a15c4`).
- Declared `AGPL-3.0-only` in root `package.json` (commit `daf2efbce6c5d2542b08b63eccf38fa885d9f54e`).
- Documented the choice and its implications in `README.md` (commit `f07343c32a3f974a47b67e146453cbb7d3499d1e`) and `backend/CALCULATION_ENGINE.md` (commit `0c47b2f563a41e73db4fa43648146fb85a679621`).
- Official Astrodienst guidance says the AGPL route applies to the whole software project or a compatible licence, and the choice must precede distribution/public service activation. The no-fee route is not compatible with keeping covered application/backend code closed source.
- **Not yet a completed legal-compliance certification:** still audit all dependencies/assets and copyright authority; add visible AGPL legal notices in the interactive app; provide a clear corresponding-source offer/link for network users and verify the deployed source matches the running service; review the separate prototype repository if it is incorporated into or distributed as part of this product. Do not claim full AGPL compliance until those checks pass.


## In-app licence notice and prototype repository alignment — 2026-12-23

- Added a Licences & Open Source section to the Profile screen in `App.tsx`, with links to the corresponding source repository, AGPL-3.0 licence text and third-party notices. Hindi and English copy are included. Commit: `f7621a094cf0aaa1f6a02da301991622f8a0812f`.
- The separate `project-nakshatra` prototype repository also now declares AGPL-3.0-only: added root `LICENSE`, updated README licensing statement and npm package metadata. Commits: `a51c5df9be6ddf54d89d645932e7c66175fc3e5e`, `b1abd865949722d6add943dd5afb7ee52ef642f3`, `0cadb3f2fc932df09b60b30318a11cd5e3d91c57`.
- Remaining: dependency and asset compatibility audit; ensure the source link offers the exact corresponding source for the currently deployed service/build; check source-availability obligations for each distributed/hosted variant. A legal review is still needed before claiming complete compliance.
- Latest preview CI run for the UI licence-link change: run `51284861076` (run #460), pending at time of this update.
