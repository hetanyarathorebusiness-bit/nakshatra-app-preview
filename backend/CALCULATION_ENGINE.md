# Calculation engine notes

Current implementation includes:
- Swiss Ephemeris planetary longitudes in Lahiri sidereal mode.
- Mean Rahu and opposite Ketu.
- Whole-sign house assignments from the sidereal ascendant.
- Navamsa (D9) sign mapping for the ascendant and calculated bodies.
- Vimshottari Mahadasha and Antardasha timing derived from the Moon's sidereal longitude and birth Nakshatra.

Calculation assumptions are explicit in each chart response. Dates use a 365.2425-day year for Vimshottari period arithmetic. The implementation is a first engineering pass and requires independent ephemeris cross-checks against trusted Jyotish software, test cases around Nakshatra boundaries, timezone edge cases, polar latitudes, and review by a qualified Vedic astrology practitioner before commercial claims.

Not yet implemented: D2/D3/D7/D10/D12/D16/D20/D24/D30/D60, Shadbala, Ashtakavarga, Jaimini systems, yoga rule library, transit engine, Panchang/tithi calculations, sunrise/sunset and Muhurta.
