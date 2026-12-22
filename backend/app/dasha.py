"""Vimshottari Dasha timing from the Moon's sidereal longitude."""
from datetime import timedelta

LORDS=["Ketu","Venus","Sun","Moon","Mars","Rahu","Jupiter","Saturn","Mercury"]
YEARS={"Ketu":7,"Venus":20,"Sun":6,"Moon":10,"Mars":7,"Rahu":18,"Jupiter":16,"Saturn":19,"Mercury":17}
YEAR_DAYS=365.2425
NAK_SIZE=360/27

def _date_after_years(start, years):
    return start + timedelta(days=years*YEAR_DAYS)

def vimshottari(moon_longitude, birth_datetime, cycles=2):
    lon=moon_longitude%360
    nak_index=int(lon/NAK_SIZE)
    fraction=(lon%NAK_SIZE)/NAK_SIZE
    first_lord=LORDS[nak_index%9]
    elapsed=YEARS[first_lord]*fraction
    md_start=_date_after_years(birth_datetime,-elapsed)
    result=[]
    lord_index=LORDS.index(first_lord)
    cursor=md_start
    for offset in range(9*cycles):
        lord=LORDS[(lord_index+offset)%9]
        duration=YEARS[lord]
        end=_date_after_years(cursor,duration)
        if end>birth_datetime:
            antardashas=[]
            ad_cursor=cursor
            start_ad_index=LORDS.index(lord)
            for ad_offset in range(9):
                ad_lord=LORDS[(start_ad_index+ad_offset)%9]
                ad_duration=duration*YEARS[ad_lord]/120
                ad_end=_date_after_years(ad_cursor,ad_duration)
                if ad_end>birth_datetime:
                    antardashas.append({"lord":ad_lord,"start":max(ad_cursor,birth_datetime).isoformat(),"end":ad_end.isoformat(),"full_start":ad_cursor.isoformat(),"duration_years":round(ad_duration,6)})
                ad_cursor=ad_end
            result.append({"lord":lord,"start":max(cursor,birth_datetime).isoformat(),"full_start":cursor.isoformat(),"end":end.isoformat(),"duration_years":round(duration,6),"antardashas":antardashas})
        cursor=end
    return {"system":"Vimshottari","birth_nakshatra_index_0_based":nak_index,"birth_nakshatra_fraction_elapsed":round(fraction,8),"mahadasha_at_birth":first_lord,"balance_at_birth_years":round(YEARS[first_lord]*(1-fraction),6),"mahadashas":result,"year_length_days":YEAR_DAYS,"note":"Mean-node-independent Vimshottari timeline derived from the Moon's sidereal longitude. Validate date conventions and interpretive rules before production."}
