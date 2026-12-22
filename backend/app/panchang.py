"""Location-aware Drik-style Panchang calculations using Swiss Ephemeris.

Computed astronomical quantities are kept separate from traditional interpretations.
"""
from datetime import date, datetime, timedelta, timezone
from zoneinfo import ZoneInfo
import swisseph as swe

TITHI = ["Shukla Pratipada","Shukla Dwitiya","Shukla Tritiya","Shukla Chaturthi","Shukla Panchami","Shukla Shashthi","Shukla Saptami","Shukla Ashtami","Shukla Navami","Shukla Dashami","Shukla Ekadashi","Shukla Dwadashi","Shukla Trayodashi","Shukla Chaturdashi","Purnima","Krishna Pratipada","Krishna Dwitiya","Krishna Tritiya","Krishna Chaturthi","Krishna Panchami","Krishna Shashthi","Krishna Saptami","Krishna Ashtami","Krishna Navami","Krishna Dashami","Krishna Ekadashi","Krishna Dwadashi","Krishna Trayodashi","Krishna Chaturdashi","Amavasya"]
NAKSHATRAS = ["Ashwini","Bharani","Krittika","Rohini","Mrigashira","Ardra","Punarvasu","Pushya","Ashlesha","Magha","Purva Phalguni","Uttara Phalguni","Hasta","Chitra","Swati","Vishakha","Anuradha","Jyeshtha","Mula","Purva Ashadha","Uttara Ashadha","Shravana","Dhanishta","Shatabhisha","Purva Bhadrapada","Uttara Bhadrapada","Revati"]
YOGAS = ["Vishkumbha","Priti","Ayushman","Saubhagya","Shobhana","Atiganda","Sukarma","Dhriti","Shula","Ganda","Vriddhi","Dhruva","Vyaghata","Harshana","Vajra","Siddhi","Vyatipata","Variyana","Parigha","Shiva","Siddha","Sadhya","Shubha","Shukla","Brahma","Indra","Vaidhriti"]
KARANAS = ["Bava","Balava","Kaulava","Taitila","Garaja","Vanija","Vishti","Bava","Balava","Kaulava","Taitila","Garaja","Vanija","Vishti","Bava","Balava","Kaulava","Taitila","Garaja","Vanija","Vishti","Bava","Balava","Kaulava","Taitila","Garaja","Vanija","Vishti","Shakuni","Chatushpada","Naga","Kimstughna"]
WEEKDAYS = ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]
RAHU = [6,0,5,3,4,2,1]
YAMA = [4,3,2,1,0,6,5]
GULIKA = [6,5,4,3,2,1,0]
FLAGS = swe.FLG_SWIEPH | swe.FLG_SPEED

def _jd(dt):
    u = dt.astimezone(timezone.utc)
    return swe.julday(u.year, u.month, u.day, u.hour + u.minute/60 + u.second/3600)

def _sun_moon(jd):
    swe.set_sid_mode(swe.SIDM_LAHIRI)
    sun = swe.calc_ut(jd, swe.SUN, FLAGS | swe.FLG_SIDEREAL)[0][0] % 360
    moon = swe.calc_ut(jd, swe.MOON, FLAGS | swe.FLG_SIDEREAL)[0][0] % 360
    return sun, moon

def _rise(jd, lat, lon, body, tz):
    result, times = swe.rise_trans(jd, body, swe.CALC_RISE | swe.BIT_HINDU_RISING, (lon, lat, 0.0), 0.0, 15.0, swe.FLG_SWIEPH)
    if result < 0:
        raise ValueError("Sunrise or sunset could not be calculated for this location and date.")
    return datetime.fromtimestamp((times[0] - 2440587.5) * 86400, timezone.utc).astimezone(tz)

def _moon_event(jd, mode, lat, lon, tz, requested_day):
    result, times = swe.rise_trans(jd, swe.MOON, mode, (lon, lat, 0.0), 0.0, 15.0, swe.FLG_SWIEPH)
    if result < 0:
        return None
    event = datetime.fromtimestamp((times[0]-2440587.5)*86400, timezone.utc).astimezone(tz)
    return event if event.date() == requested_day else None

def _limbs(jd):
    sun, moon = _sun_moon(jd)
    elong = (moon - sun) % 360
    yoga = (sun + moon) % 360
    ti = min(29, int(elong // 12))
    ni = min(26, int(moon // (360/27)))
    yi = min(26, int(yoga // (360/27)))
    ki = min(60, int(elong // 6))
    karana = "Kimstughna" if ki == 0 else ("Shakuni" if ki == 57 else "Chatushpada" if ki == 58 else "Naga" if ki == 59 else ["Bava","Balava","Kaulava","Taitila","Garaja","Vanija","Vishti"][(ki-1)%7])
    return {"tithi":TITHI[ti], "tithi_index":ti+1, "nakshatra":NAKSHATRAS[ni], "nakshatra_index":ni+1, "yoga":YOGAS[yi], "karana":karana, "sun_sidereal_longitude":round(sun,6), "moon_sidereal_longitude":round(moon,6)}

def _next_boundary(start, end, field, step_minutes=10):
    start_jd, end_jd = _jd(start), _jd(end)
    initial = _limbs(start_jd)[field]
    prev = start_jd
    cursor = min(prev + step_minutes/1440, end_jd)
    while cursor <= end_jd:
        if _limbs(cursor)[field] != initial:
            lo, hi = prev, cursor
            for _ in range(40):
                mid = (lo+hi)/2
                if _limbs(mid)[field] == initial: lo = mid
                else: hi = mid
            return datetime.fromtimestamp((((lo+hi)/2)-2440587.5)*86400, timezone.utc).astimezone(start.tzinfo)
        prev = cursor
        cursor = min(cursor + step_minutes/1440, end_jd)
        if cursor == prev: break
    return None

def calculate_panchang(day: date, latitude: float, longitude: float, timezone_name: str, place: str):
    tz = ZoneInfo(timezone_name)
    local_midnight = datetime.combine(day, datetime.min.time(), tzinfo=tz)
    sunrise = _rise(_jd(local_midnight), latitude, longitude, swe.SUN, tz)
    # Search sunset from the morning instant; rise_trans with CALC_SET gives the same local solar day.
    result, times = swe.rise_trans(_jd(sunrise), swe.SUN, swe.CALC_SET | swe.BIT_DISC_CENTER | swe.BIT_NO_REFRACTION, (longitude, latitude, 0.0), 0.0, 15.0, swe.FLG_SWIEPH)
    if result < 0: raise ValueError("Sunset could not be calculated.")
    sunset = datetime.fromtimestamp((times[0]-2440587.5)*86400, timezone.utc).astimezone(tz)
    next_sunrise = _rise(_jd(local_midnight + timedelta(days=1)), latitude, longitude, swe.SUN, tz)
    moonrise = _moon_event(_jd(local_midnight), swe.CALC_RISE, latitude, longitude, tz, day)
    moonset = _moon_event(_jd(local_midnight), swe.CALC_SET, latitude, longitude, tz, day)
    limbs = _limbs(_jd(sunrise))
    transitions = {k:_next_boundary(sunrise,next_sunrise,k) for k in ("tithi","nakshatra","yoga","karana")}
    weekday = sunrise.weekday()
    duration = (sunset-sunrise).total_seconds()/8
    def window(index):
        a = sunrise + timedelta(seconds=duration*index)
        b = a + timedelta(seconds=duration)
        return {"start":a.isoformat(),"end":b.isoformat()}
    rahu_i, yama_i, gulika_i = RAHU[weekday], YAMA[weekday], GULIKA[weekday]
    abhijit = None if weekday == 2 else {
        "start":(sunrise + (sunset-sunrise)*7/15).isoformat(),
        "end":(sunrise + (sunset-sunrise)*8/15).isoformat()
    }
    brahma = {
        "start":(sunrise-timedelta(minutes=96)).isoformat(),
        "end":(sunrise-timedelta(minutes=48)).isoformat()
    }
    return {
      "date":day.isoformat(),"place":place,"timezone":timezone_name,"method":"Drik-style astronomical calculation",
      "ayanamsa":"Lahiri (Chitrapaksha)","day_definition":"Sunrise to next sunrise",
      "sunrise":sunrise.isoformat(),"sunset":sunset.isoformat(),"next_sunrise":next_sunrise.isoformat(),
      "moonrise":moonrise.isoformat() if moonrise else None,"moonset":moonset.isoformat() if moonset else None,
      "weekday":WEEKDAYS[weekday], "limbs":limbs,
      "ends_at":{k:(v.isoformat() if v else None) for k,v in transitions.items()},
      "daily_timings":{"rahu_kaal":window(rahu_i),"yamaganda":window(yama_i),"gulika_kaal":window(gulika_i),"abhijit_muhurta":abhijit,"brahma_muhurta":brahma},
      "calculation_note":"Astronomical values are computed, not copied. Festival/vrata observance rules and regional calendar conventions are not yet included. Validate against the selected regional Panchang before relying on ritual dates."
    }
