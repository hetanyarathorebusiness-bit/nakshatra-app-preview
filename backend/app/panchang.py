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
WEEKDAYS_HI = ["सोमवार","मंगलवार","बुधवार","गुरुवार","शुक्रवार","शनिवार","रविवार"]
TITHI_HI = ["शुक्ल प्रतिपदा","शुक्ल द्वितीया","शुक्ल तृतीया","शुक्ल चतुर्थी","शुक्ल पंचमी","शुक्ल षष्ठी","शुक्ल सप्तमी","शुक्ल अष्टमी","शुक्ल नवमी","शुक्ल दशमी","शुक्ल एकादशी","शुक्ल द्वादशी","शुक्ल त्रयोदशी","शुक्ल चतुर्दशी","पूर्णिमा","कृष्ण प्रतिपदा","कृष्ण द्वितीया","कृष्ण तृतीया","कृष्ण चतुर्थी","कृष्ण पंचमी","कृष्ण षष्ठी","कृष्ण सप्तमी","कृष्ण अष्टमी","कृष्ण नवमी","कृष्ण दशमी","कृष्ण एकादशी","कृष्ण द्वादशी","कृष्ण त्रयोदशी","कृष्ण चतुर्दशी","अमावस्या"]
NAKSHATRAS_HI = ["अश्विनी","भरणी","कृत्तिका","रोहिणी","मृगशिरा","आर्द्रा","पुनर्वसु","पुष्य","आश्लेषा","मघा","पूर्वा फाल्गुनी","उत्तरा फाल्गुनी","हस्त","चित्रा","स्वाती","विशाखा","अनुराधा","ज्येष्ठा","मूल","पूर्वाषाढ़ा","उत्तराषाढ़ा","श्रवण","धनिष्ठा","शतभिषा","पूर्वाभाद्रपद","उत्तराभाद्रपद","रेवती"]
YOGAS_HI = ["विष्कुम्भ","प्रीति","आयुष्मान","सौभाग्य","शोभन","अतिगण्ड","सुकर्मा","धृति","शूल","गण्ड","वृद्धि","ध्रुव","व्याघात","हर्षण","वज्र","सिद्धि","व्यतीपात","वरीयान","परिघ","शिव","सिद्ध","साध्य","शुभ","शुक्ल","ब्रह्म","इन्द्र","वैधृति"]
KARANA_HI = {"Bava":"बव","Balava":"बालव","Kaulava":"कौलव","Taitila":"तैतिल","Garaja":"गरज","Vanija":"वणिज","Vishti":"विष्टि","Shakuni":"शकुनि","Chatushpada":"चतुष्पद","Naga":"नाग","Kimstughna":"किंस्तुघ्न"}
RAHU = [1,6,4,5,3,2,7]
YAMA = [3,2,1,0,6,5,4]
GULIKA = [5,4,3,2,1,0,6]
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
    # Use the same Hindu center-of-disc, no-refraction convention for sunrise and sunset.
    result, times = swe.rise_trans(_jd(sunrise), swe.SUN, swe.CALC_SET | swe.BIT_HINDU_RISING, (longitude, latitude, 0.0), 0.0, 15.0, swe.FLG_SWIEPH)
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
      "ayanamsa":"Lahiri (Chitrapaksha)","day_definition":"Sunrise to next sunrise","sunrise_convention":"Hindu sunrise: geocentric center of the solar disc at the horizon, without atmospheric refraction.","sunrise_convention_hi":"हिंदू सूर्योदय पद्धति: वायुमंडलीय अपवर्तन के बिना सूर्य-बिंब का भू-केंद्रीय केंद्र क्षितिज पर।",
      "sunrise":sunrise.isoformat(),"sunset":sunset.isoformat(),"next_sunrise":next_sunrise.isoformat(),
      "moonrise":moonrise.isoformat() if moonrise else None,"moonset":moonset.isoformat() if moonset else None,
      "weekday":WEEKDAYS[weekday], "limbs":limbs,
      "ends_at":{k:(v.isoformat() if v else None) for k,v in transitions.items()},
      "daily_timings":{"rahu_kaal":window(rahu_i),"yamaganda":window(yama_i),"gulika_kaal":window(gulika_i),"abhijit_muhurta":abhijit,"brahma_muhurta":brahma},
      "calculation_note":"Astronomical values are computed, not copied. Festival/vrata observance rules and regional calendar conventions are not yet included. Validate against the selected regional Panchang before relying on ritual dates.",
      "weekday_hi":WEEKDAYS_HI[weekday],
      "limbs_hi":{"tithi":TITHI_HI[limbs["tithi_index"]-1],"nakshatra":NAKSHATRAS_HI[limbs["nakshatra_index"]-1],"yoga":YOGAS_HI[YOGAS.index(limbs["yoga"])],"karana":KARANA_HI.get(limbs["karana"],limbs["karana"])},
      "calculation_note_hi":"खगोलीय मानों की गणना की गई है, उन्हें किसी पंचांग से नकल नहीं किया गया। पर्व, व्रत और क्षेत्रीय पंचांग की परंपराएँ अभी शामिल नहीं हैं। धार्मिक तिथियों के लिए अपने क्षेत्र के मान्य पंचांग से पुष्टि करें।",
      "explanations":{
        "tithi":{"en":"Tithi is the lunar day, calculated from the angular distance between the Moon and Sun. Each tithi spans 12 degrees of elongation; its name and ending time can change during the sunrise-to-sunrise Panchang day.","hi":"तिथि चंद्र और सूर्य के बीच कोणीय दूरी से निकला चंद्र दिवस है। प्रत्येक तिथि १२ अंश की दूरी पर आधारित होती है; उसका नाम और समाप्ति समय सूर्योदय से अगले सूर्योदय वाले दिन के भीतर बदल सकता है।"},
        "nakshatra":{"en":"Nakshatra is the Moon's position in one of 27 equal sections of the sidereal zodiac. It is a traditional lunar reference, not a standalone prediction.","hi":"नक्षत्र निरयन राशि चक्र के २७ समान भागों में चंद्रमा की स्थिति बताता है। यह पारंपरिक चंद्र संदर्भ है, अपने आप में भविष्यवाणी नहीं।"},
        "yoga":{"en":"Panchang Yoga is calculated from the combined sidereal longitudes of the Sun and Moon. It is distinct from the planetary combinations also called yogas in birth-chart interpretation.","hi":"पंचांग योग सूर्य और चंद्रमा के निरयन देशांतर के योग से निकाला जाता है। यह जन्म कुंडली में बताए जाने वाले ग्रह-योगों से अलग गणना है।"},
        "karana":{"en":"Karana is half of a tithi, covering 6 degrees of Sun–Moon angular separation. Traditional almanacs use it as one of the five daily Panchang limbs.","hi":"करण तिथि का आधा भाग है और सूर्य-चंद्रमा की कोणीय दूरी के ६ अंश पर आधारित होता है। पारंपरिक पंचांग में यह पाँच दैनिक अंगों में से एक है।"},
        "rahu_kaal":{"en":"A traditional weekday-based interval used by some communities to avoid beginning selected auspicious activities. It is not an astronomical danger period.","hi":"यह वार के आधार पर निकाला गया पारंपरिक समय-अंतराल है, जिसे कुछ समुदाय विशेष शुभ कार्य शुरू करने से बचने के लिए देखते हैं। यह खगोलीय खतरे का समय नहीं है।"},
        "yamaganda":{"en":"A traditional weekday-based interval used in some Panchang customs when planning selected ceremonies or beginnings.","hi":"कुछ पंचांग परंपराओं में विशेष समारोह या नई शुरुआत की योजना बनाते समय देखा जाने वाला वार-आधारित पारंपरिक समय-अंतराल।"},
        "gulika_kaal":{"en":"A traditional weekday-based interval whose interpretation and use vary across regional Panchang traditions.","hi":"यह वार के आधार पर निकाला गया पारंपरिक समय-अंतराल है। इसका अर्थ और उपयोग अलग-अलग क्षेत्रीय पंचांग परंपराओं में बदल सकता है।"},
        "abhijit_muhurta":{"en":"A commonly cited midday muhurta derived from the daylight interval. Some traditions omit it on Wednesday; local practice should be checked.","hi":"दिन के उजाले की अवधि से निकाला गया प्रचलित मध्याह्न मुहूर्त। कुछ परंपराएँ बुधवार को इसे नहीं मानतीं; स्थानीय रीति की पुष्टि करें।"},
        "brahma_muhurta":{"en":"A traditional pre-sunrise period, often described as the final 96 to 48 minutes before sunrise. Actual customs and definitions can vary.","hi":"सूर्योदय से पहले का पारंपरिक समय, जिसे अक्सर सूर्योदय से ९६ से ४८ मिनट पहले की अवधि माना जाता है। स्थानीय परंपराओं में इसकी परिभाषा बदल सकती है।"}
      }
    }
