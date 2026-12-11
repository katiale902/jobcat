from jobcat.phone_intelligence import normalize_phone, inspect_phones
from jobcat.us_market import market_status

def test_phone_format_only():
    assert normalize_phone("+1 (202) 555-0147")=="+12025550147"
    assert normalize_phone("+44 20 1234 5678") is None
    assert normalize_phone("202-155-0147") is None
    result=inspect_phones("Call (202) 555-0147 or 202-555-0147")
    assert result["count"]==1
    assert "2025550147" not in str(result)

def test_market_metadata():
    assert market_status("US","Remote")=="us"
    assert market_status("","Chicago, IL")=="us"
    assert market_status("","Remote")=="unknown"
    assert market_status("Canada","Toronto")!="us"
