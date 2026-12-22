"""Provisional Swiss Ephemeris based sidereal chart calculations."""
from datetime import datetime
from zoneinfo import ZoneInfo
import swisseph as swe

SIGNS=["Aries","Taurus","Gemini","Cancer","Leo","Virgo","Libra","Scorpio","Sagittarius","Capricorn","Aquarius","Pisces"]
NAKSHATRAS=["Ashwini","Bharani","Krittika","Rohini","Mrigashira","Ardra","Punarvasu","Pushya","Ashlesha","Magha","Purva Phalguni","Uttara Phalguni","Hasta","Chitra","Swati","Vishakha","Anuradha","Jyeshtha","Mula","Purva Ashadha","Uttara Ashadha","Shravana","Dhanishta","Shatabhisha","Purva Bhadrapada","Uttara Bhadrapada","Revati"]
BODIES={"Sun":swe.SUN,"Moon":swe.MOON,"Mars":swe.MARS,"Mercury":swe.MERCURY,"Jupiter":swe.JUPITER,"Venus":swe.VENUS,"Saturn":swe.SATURN,"Rahu":swe.MEAN_NODE}
NAK_SIZE=360/27

def detail(longitude):
    lon=longitude%360
    nak=int(lon/NAK_SIZE)
    return {"longitude":round(lon,6),"sign":SIGNS[int(lon//30)],"degrees_in_sign":round(lon%30,6),"nakshatra":NAKSHATRAS[nak],"nakshatra_index":nak+1,"pada":int((lon%NAK_SIZE)/(NAK_SIZE/4))+1}

from .dasha import vimshottari

def navamsa(longitude):
    lon=longitude%360
    sign=int(lon//30)
    part=int((lon%30)/(30/9))
    modality=sign%3
    start=sign if modality==0 else (sign+8)%12 if modality==1 else (sign+4)%12
    return {"sign":SIGNS[(start+part)%12],"segment_1_based":part+1,"degrees_in_navamsa_sign":round((lon % (30/9)) * 9,6)}

def _birth_local_datetime(birth_date, birth_time, timezone_name):
    """Attach an IANA timezone while rejecting DST gaps and folds.

    The API accepts a local wall-clock birth time but has no explicit fold
    selector. Reject ambiguous/nonexistent local times rather than silently
    calculating a chart for the wrong UTC instant.
    """
    if birth_time.tzinfo is not None:
        raise ValueError("Birth time must be a local wall-clock time without a UTC offset.")
    try:
        zone = ZoneInfo(timezone_name)
    except Exception as exc:
        raise ValueError("Use a valid IANA timezone such as Asia/Kolkata.") from exc
    naive = datetime.combine(birth_date, birth_time)
    first = naive.replace(tzinfo=zone, fold=0)
    second = naive.replace(tzinfo=zone, fold=1)
    utc = ZoneInfo("UTC")
    valid_first = first.astimezone(utc).astimezone(zone).replace(tzinfo=None) == naive
    valid_second = second.astimezone(utc).astimezone(zone).replace(tzinfo=None) == naive
    if not valid_first and not valid_second:
        raise ValueError("Birth time does not exist in this timezone because of a daylight-saving clock change.")
    if valid_first and valid_second and first.utcoffset() != second.utcoffset():
        raise ValueError("Birth time is ambiguous in this timezone because clocks change. A precise UTC offset is required.")
    return first if valid_first else second


def build_chart(data):
    local=_birth_local_datetime(data["birth_date"],data["birth_time"],data["timezone"])
    utc=local.astimezone(ZoneInfo("UTC"))
    jd=swe.julday(utc.year,utc.month,utc.day,utc.hour+utc.minute/60+utc.second/3600)
    swe.set_sid_mode(swe.SIDM_LAHIRI)
    flags=swe.FLG_SWIEPH|swe.FLG_SIDEREAL|swe.FLG_SPEED
    planets={}
    ephemeris_modes=set()
    ephemeris_mode_by_body={}
    for name,body in BODIES.items():
        pos,used_flags=swe.calc_ut(jd,body,flags)
        if used_flags & swe.FLG_SWIEPH:
            mode="Swiss Ephemeris files"
        elif used_flags & swe.FLG_MOSEPH:
            mode="Moshier analytical fallback"
        else:
            mode="Unidentified ephemeris mode"
        ephemeris_modes.add(mode)
        ephemeris_mode_by_body[name]=mode
        planets[name]=detail(pos[0])
        planets[name]["retrograde"]=pos[3]<0
    planets["Ketu"]=detail((planets["Rahu"]["longitude"]+180)%360)
    planets["Ketu"]["retrograde"]=planets["Rahu"]["retrograde"]
    ephemeris_mode_by_body["Ketu"]="Derived from mean Rahu node"
    # Ascendant is computed in the sidereal zodiac. Whole-sign houses are
    # derived from the sidereal ascendant sign, a common Jyotish convention.
    _,ascmc=swe.houses_ex(jd,data["latitude"],data["longitude"],b'P')
    # Match the true Lahiri ayanamsa used by calc_ut(..., FLG_SIDEREAL); the
    # plain get_ayanamsa_ut() returns mean ayanamsa and offsets the Lagna.
    _,ayan=swe.get_ayanamsa_ex_ut(jd,swe.FLG_SWIEPH)
    asc_lon=(ascmc[0]-ayan)%360
    asc=detail(asc_lon)
    asc_sign=int(asc_lon//30)
    houses=[]
    for n in range(12):
        sign_index=(asc_sign+n)%12
        houses.append({"house":n+1,"sign":SIGNS[sign_index],"start_longitude":sign_index*30})
    for p in planets.values():
        p["whole_sign_house"]=((int(p["longitude"]//30)-asc_sign)%12)+1
        p["navamsa"]=navamsa(p["longitude"])
    return {"system":{"zodiac":"sidereal","ayanamsa":"Lahiri","house_system":"Whole-sign houses","ephemeris_library":"Swiss Ephemeris","ephemeris_modes":sorted(ephemeris_modes),"ephemeris_mode_by_body":ephemeris_mode_by_body,"calculation_version":"0.2.2","validation_status":"partial_independent_reference_check","node":"Mean lunar node"},
      "birth":{"name":data["name"],"local_datetime":local.isoformat(),"utc_datetime":utc.isoformat(),"place":data["place"],"latitude":data["latitude"],"longitude":data["longitude"],"timezone":data["timezone"]},
      "lagna":asc_lon,"lagna_details":asc,"lagna_navamsa":navamsa(asc_lon),"planets":planets,"houses":houses,
      "vimshottari_dasha":vimshottari(planets["Moon"]["longitude"],local),
      "calculation_notes":["Planetary longitudes use Swiss Ephemeris in Lahiri sidereal mode; actual ephemeris data mode is reported. Independent regression checks include Mars against JPL Horizons at two epochs, Venus against a printed Astronomical Almanac example, and an approximate tropical-ascendant horizon-geometry comparison at three locations. These do not validate the full Lahiri sidereal chart pipeline or every body.","Whole-sign houses are derived from the sidereal ascendant sign.","Rahu uses the mean lunar node; Ketu is exactly opposite.","Vimshottari Mahadasha and Antardasha timing and Navamsa placements are included in this calculation version. Other divisional charts and strength calculations are not yet included and must not be inferred by Rishi."]}
