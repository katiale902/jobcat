from jobcat.us_market import market_status
from jobcat.contact_intelligence import inspect_contacts

def test_market_conservative():
    assert market_status("US","Remote")=="us"
    assert market_status("","Boston, United States")=="us"
    assert market_status("Canada","Remote")=="outside"
    assert market_status("Worldwide","Remote")=="unknown"
    assert market_status("US","Canada")=="unknown"
    assert market_status("","")=="unknown"

def test_contacts_not_verification():
    result=inspect_contacts("user@mailinator.com other@example.com http://bit.ly/test")
    assert {"host":"mailinator.com","type":"disposable-provider list"} in result["emails"]
    assert {"host":"example.com","type":"unverified domain"} in result["emails"]
    assert "Shortened destination" in result["links"][0]["notes"]
    assert "user@" not in str(result)
