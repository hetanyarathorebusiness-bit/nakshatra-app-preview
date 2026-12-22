from datetime import datetime, timezone
from app.dasha import vimshottari

def test_vimshottari_balance_is_within_lord_duration():
    result=vimshottari(42.0,datetime(2000,1,1,tzinfo=timezone.utc))
    lord=result["mahadasha_at_birth"]
    assert 0 < result["balance_at_birth_years"] <= 20
    assert result["mahadashas"][0]["lord"]==lord
    assert result["mahadashas"][0]["antardashas"]

def test_dasha_sequence_has_nine_lords_in_order():
    result=vimshottari(0.0,datetime(2000,1,1,tzinfo=timezone.utc),cycles=1)
    assert [x["lord"] for x in result["mahadashas"]]==["Ketu","Venus","Sun","Moon","Mars","Rahu","Jupiter","Saturn","Mercury"]
