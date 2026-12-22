# Calculation engine notes

## Implemented calculations and conventions

- Birth-time conversion uses the supplied IANA timezone and Python `zoneinfo`. Nonexistent and ambiguous local wall-clock times at daylight-saving transitions are rejected because the input schema does not include a fold/UTC-offset selector.
- Planetary longitudes use Swiss Ephemeris with Lahiri sidereal mode. The chart reports whether Swiss Ephemeris files or the Moshier fallback supplied each body.
- Rahu uses the mean lunar node; Ketu is calculated exactly opposite Rahu.
- The ascendant is calculated with Swiss Ephemeris and converted from tropical to Lahiri sidereal longitude. Whole-sign houses are then derived from the sidereal ascendant sign.
- Navamsa (D9) sign mapping is calculated for the ascendant and all nine bodies.
- Vimshottari Mahadasha and Antardasha timing is derived from the Moon's sidereal longitude and birth Nakshatra. The implementation uses a 365.2425-day year; other year-length conventions exist in practice.
- Panchang calculations include sunrise/sunset, moonrise/moonset when available, Tithi, Nakshatra, Yoga, Karana, weekday, Rahu Kaal, Yamaganda, Gulika Kaal, Abhijit Muhurta and Brahma Muhurta. The day is sunrise-to-next-sunrise and sunrise/sunset use the Hindu center-of-disc, no-refraction convention. Festival/vrata and regional observance rules are not implemented.
- Horoscope output includes current geocentric sidereal sign placements and houses from natal Lagna/Moon. It is not a full transit-aspect, gochara-rule or event-timing engine.
- Compatibility implements one declared Ashtakoota table variant (Muhurta Chintamani presentation), all eight factors totalling 36, directional role orientation and basic exception indicators. Mangal dosha is only a basic Mars-house screen; cancellation, aspects and full-chart synthesis are not included.
- Remedies are optional, low-risk cultural/reflection suggestions. When no placements occur in houses 6, 8 or 12, the service now explicitly labels its suggestions as generic rather than chart-specific.

## Independent validation status

The automated suite contains a Mars reference fixture based on the Swiss Ephemeris documentation's comparison with NASA JPL Horizons for 2016-10-25 00:00 TT. This is a single-body, single-epoch cross-check, not an independent validation of every planet, the ascendant, divisional placements, dasha boundaries or Panchang calculations.

The test compares the apparent position returned by PySwisseph with Horizons' published apparent position. Horizons uses IAU 1976/1980 precession-nutation for this output, while the default Swiss Ephemeris uses IAU 2000/2006. The official Swiss documentation reports about 46–49 milliarcseconds of ecliptic-longitude difference and up to 41 mas in latitude when using the Swiss ephemeris files. The current CI image, however, has no separate .se1 data files installed or copied by the backend Dockerfile; the test therefore observed the Moshier analytical fallback (`FLG_MOSEPH`) and a longitude difference of about 0.0000433 degrees (156 mas), with about 0.0000112 degrees (40 mas) in latitude. The test now checks which ephemeris mode was actually used and applies a mode-specific tolerance: 0.00002 degrees for Swiss ephemeris files and 0.00005 degrees for Moshier. The live chart response exposes `ephemeris_modes`; confirm that field on a live sample before claiming which mode production used. This remains a tropical, single-body fixture, not a test of the sidereal Lahiri conversion or the complete chart pipeline.

The Swiss Ephemeris documentation explains that Horizons comparisons must use matching time scales and reference frames; apparent and astrometric coordinates are not interchangeable. Its documented JPL Horizons example gives the Mars ecliptic longitude/latitude used by the fixture. See:
- https://www.astro.com/swisseph/swisseph3.htm
- https://ssd.jpl.nasa.gov/horizons/manual.html

A second independent spot-check covers Jaipur on 2026-12-22 using the published YogaPanchang daily values: Shukla Trayodashi at sunrise, Krittika Nakshatra and Sadhya Yoga, with published Tithi/Nakshatra/Yoga end times used as approximate reference points (2-minute tolerance for limb boundaries and 4-minute tolerance for traditional daylight windows). A separate DrikPanchang date-specific result agrees on the sunrise Tithi, Nakshatra and Yoga, with minor minute-level differences in the end times. The sources report sunrise/sunset around 07:11–07:12/17:38–17:39 IST. This implementation deliberately uses Swiss Ephemeris `BIT_HINDU_RISING` (solar-disc center, no refraction), whereas published almanac sunrise values may use refraction-aware conventions; exact sunrise/sunset minute equality is therefore not a valid pass criterion. The YogaPanchang daily URL rolls forward to the current date, so use its date-specific search result/archive when reproducing the 2026-12-22 spot-check. Sources:
- https://yogapanchang.com/panchang/dainik/jaipur
- https://www.drikpanchang.com/panchang/day-panchang.html?geoname-id=1269515
- https://www.timeanddate.com/astronomy/india/jaipur

A known Panchang discrepancy remains for Brahma Muhurta. The engine follows its explicit convention of 96 to 48 minutes before its computed Hindu sunrise; the published Jaipur reference for 2026-12-22 lists approximately 05:23–06:17 IST, while this formula yields a later interval (about 05:39–06:27 for the engine's sunrise). This is not silently accepted as a match: regional almanacs differ in how this interval is defined, and the product must disclose its formula until the intended regional convention is selected and independently confirmed. The automated comparison therefore checks the other published daylight windows but does not assert Brahma Muhurta equality.

The calculation version remains provisional. Additional multi-body/multi-epoch reference fixtures, Nakshatra/Pada boundary tests, polar-latitude behavior, regional Panchang comparisons and review by a qualified Vedic astrology practitioner are still required before making commercial accuracy claims.

## Not implemented

D2/D3/D7/D10/D12/D16/D20/D24/D30/D60 divisional charts, Shadbala, Ashtakavarga, Jaimini systems, a comprehensive yoga rule library, full transit aspects/gochara rules, festival/vrata observance logic and regional Muhurta rules are not implemented. Rishi and report generation must not infer these techniques.


## Boundary and localisation regression coverage (2026-12-23)

The backend regression suite now also exercises:
- Nakshatra transitions immediately before and exactly at a 13°20′ boundary.
- Pada transitions immediately before and exactly at a 3°20′ boundary.
- 0°/360° longitude wraparound and a 30° sign boundary.
- D9/Navamsa segment transitions and fixed-sign mapping.
- Hindi report prose leakage using a real ASCII word-boundary expression.
- English remedy options checked for Devanagari code points, so a Hindi-script leak cannot pass because of an incorrectly escaped test range.

These are implementation-invariant tests, not independent astronomical reference comparisons. They improve regression coverage but do not replace multi-body, multi-epoch JPL Horizons comparisons or expert review.
