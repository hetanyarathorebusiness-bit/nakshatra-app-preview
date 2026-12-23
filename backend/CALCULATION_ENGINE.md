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
- Compatibility implements the Muhurta Chintamani Ashtakoota table variant: bride-row/groom-column orientation, all eight factors totalling 36, and explicit Varna, Vashya, Tara, Yoni, Graha Maitri, Gana, Bhakoot and Nadi calculations. Bhakoot, Nadi and Gana exception indicators are reported separately; exceptions do not alter the numeric score. The selected Yoni/Vashya tables are lineage-specific and differ from other published variants. Mangal dosha is only a basic Mars-house screen from Lagna, Moon and Venus; cancellation, aspects and full-chart synthesis are not included.
- Remedies are optional, low-risk cultural/reflection suggestions. When no placements occur in houses 6, 8 or 12, the service now explicitly labels its suggestions as generic rather than chart-specific.

## Independent validation status

The automated suite contains a Mars reference fixture based on the Swiss Ephemeris documentation's comparison with NASA JPL Horizons for 2016-10-25 00:00 TT. This is one reference fixture in a broader but still limited validation set. Additional tests now cover a Venus almanac reference, a historical Mars/JPL epoch, an independent spherical-horizon ascendant calculation, Vimshottari boundary/timeline fixtures and implementation-invariant Navamsa/Nakshatra/Pada transitions. These tests improve coverage but do not amount to full independent validation of every planet, date range or astrological technique.

The test compares the apparent position returned by PySwisseph with Horizons' published apparent position. Horizons uses IAU 1976/1980 precession-nutation for this output, while the default Swiss Ephemeris uses IAU 2000/2006. The official Swiss documentation reports about 46–49 milliarcseconds of ecliptic-longitude difference and up to 41 mas in latitude when using the Swiss ephemeris files. The current CI image, however, has no separate .se1 data files installed or copied by the backend Dockerfile; the test therefore observed the Moshier analytical fallback (`FLG_MOSEPH`) and a longitude difference of about 0.0000433 degrees (156 mas), with about 0.0000112 degrees (40 mas) in latitude. The test now checks which ephemeris mode was actually used and applies a mode-specific tolerance: 0.00002 degrees for Swiss ephemeris files and 0.00005 degrees for Moshier. The live chart response exposes both `ephemeris_modes` and `ephemeris_mode_by_body`. In the live smoke-test sample (1995-05-17, Jaipur, 12:00), Sun, Moon, Mars, Mercury, Jupiter, Venus and Saturn used the Moshier analytical fallback; Rahu used Swiss Ephemeris files; Ketu was derived from the mean Rahu node. This is sample-specific runtime disclosure and may vary with date and available ephemeris data. This remains a tropical Mars fixture, not a test of the sidereal Lahiri conversion or the complete chart pipeline.

Additional reference and geometry checks now include:
- Jupiter geocentric apparent longitude/latitude against the Swiss Ephemeris Appendix C JPL Horizons observer-table example for 2016-10-25 00:00 TT. The CI Moshier fallback differs by about 0.118 arcsec in longitude and 0.030 arcsec in latitude; the test uses 0.18-arcsecond bounds and notes the small Jupiter center-of-body versus system-barycenter distinction. This is one epoch, not a general Jupiter accuracy certification.
- Venus apparent geocentric equatorial coordinates against the printed Astronomical Almanac example in Swiss Ephemeris Appendix D. The current Moshier-capable CI test uses a 0.001-degree (3.6 arcsecond) tolerance; this is a coarse regression check, not a high-precision certification.
- Mars at the 1800-10-25 TT JPL Horizons reference epoch. The Moshier fallback test uses a deliberately coarse 0.01-degree (36 arcsecond) tolerance and explicitly does not claim modern sub-arcsecond accuracy for that historical epoch.
- Tropical ascendant against an independent spherical-horizon geometry solver at three date/location samples. The independent solver uses mean sidereal time and mean obliquity, so its comparison tolerance is 0.005 degrees (18 arcseconds); it is a geometry cross-check, not a replacement for Swiss Ephemeris nutation.
- Vimshottari timing at exact Ashwini/Bharani Nakshatra boundaries, half-Nakshatra balance, a 42-degree Moon-longitude fixture, Antardasha ordering and duration partitioning. The declared 365.2425-day year convention remains explicit.
- Rishi regression tests that check chart grounding and prevent claims based on unrelated planetary placements.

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



## Swiss Ephemeris licensing decision

**Selected route: GNU Affero General Public License version 3 (AGPL-3.0-only).** The repository now includes the AGPL-3.0 license text and a third-party notice identifying Swiss Ephemeris and its upstream authors. The project README and npm package metadata also declare AGPL-3.0-only.

Astrodienst's official licensing guidance states that the AGPL route requires the whole software project to be under AGPL or a compatible license, and that the choice must be made before distribution or activation of a public service. This means the Nakshatra application, backend, integration code and relevant build/deployment source must remain available under AGPL-compatible terms. The AGPL route has no Professional License purchase fee, but it is not a route for keeping the covered application closed-source. Review the complete licence obligations, especially source availability for network users, before further distribution and commercial operation.

This is a project licensing implementation checkpoint, not a legal opinion. Confirm copyright ownership/authority for all first-party code and audit every dependency and bundled asset for compatibility. Preserve the upstream Swiss Ephemeris copyright and licence notices. Do not use Astrodienst's or the authors' names to imply endorsement.

Official documentation: https://www.astro.com/swisseph/swisseph.htm (licensing section).


### Ashtakoota reference and exception scope

The selected score tables and directional conventions were cross-checked against a documented transcription of Daivajna Rama's *Muhurta Chintamani* (vivaha prakarana, verses 21–37, Piyushadhara commentary and Kedar Datt Joshi charts), with comparison to Nemichandra Shastri's *Bharatiya Jyotish* and B. V. Raman's *Muhurtha*. The source explicitly notes that Yoni and Vashya tables differ between the two printed traditions, while six other koota tables agree. The implementation selects the Muhurta Chintamani Yoni/Vashya variant.

The exception review now reports:
- Bhakoot: same or mutually friendly Rasi lords, provided Nadi is not the same.
- Nadi: same Rasi with different Nakshatras; same Nakshatra in different Rasis; or same Nakshatra and Rasi with different Padas.
- Gana: the same sign/star and Pada exception cases, or mutual friendship of both Rasi lords and Navamsa lords when the Gana score is below maximum.

These exception indicators do not change the raw 36-point score. They are rule-set indicators, not a final marriage verdict. The selected reference also describes additional Gana and full-chart checks that remain lineage- and practitioner-dependent. Mangal dosha remains a separate basic screen, not a comprehensive Kuja dosha judgement.

Reference transcription and source notes: https://thetelugucalendar.com/marriage-matching/method/ (see the table sources, directional rows, and parihara section). The original works cited there are Daivajna Rama, *Muhurta Chintamani*, vivaha prakarana; Nemichandra Shastri, *Bharatiya Jyotish* (1970), chapter 5; and B. V. Raman, *Muhurtha or Electional Astrology* (1948).


### Lahiri ayanamsha and ascendant consistency correction

The ascendant conversion previously subtracted `get_ayanamsa_ut()`, which returns the mean Lahiri ayanamsha, while sidereal planetary positions from `calc_ut(..., FLG_SIDEREAL)` use the true ayanamsha convention. The ascendant could therefore differ by roughly the nutation component (around 16–17 arcseconds in a tested epoch) from the planetary sidereal frame. The code now uses `get_ayanamsa_ex_ut(..., FLG_SWIEPH)` for the ascendant conversion, matching the true Lahiri frame used for planets.

Regression tests compare the true Lahiri value at 21 March 1956 00:00 TDT with the IAE 1985 reference of 23°15′00.658″ (0.36-arcsecond test tolerance), and verify that the ascendant conversion uses that same true ayanamsha. This validates the reference epoch and internal frame consistency; it does not certify every sidereal longitude or the complete chart against an external Jyotish almanac.

Reference: Swiss Ephemeris documentation, “The Spica/Citra tradition and the Lahiri ayanamsha”: https://www.astro.com/swisseph/swisseph.htm
