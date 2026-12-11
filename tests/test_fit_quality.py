from jobcat.fit_review import evaluate_fit, rank_key
from jobcat.draft_quality import review_draft

def test_preference_review_preserves_unknown_and_required_conflict():
    job={"title":"Analyst","description":"Python analysis.","remote":False,"employment_type":"contract"}
    rows=evaluate_fit(job,{"salary_min":90000,"currency":"USD"},{"minimum_salary":60000,"salary_level":"required","employment_types":["full_time"],"employment_level":"required"})
    assert [r["status"] for r in rows]==["unknown","conflict"]
    assert rank_key(rows,90)>rank_key([],10)

def test_dealbreaker_is_review_not_verdict():
    rows=evaluate_fit({"description":"You must pay for training materials before your first shift."},{},{"dealbreakers":["upfront_payment"]})
    assert rows[0]["status"]=="review"

def test_draft_quality_flags_placeholders_and_novel_terms():
    report=review_draft({"title":"Python analyst","description":"Python SQL"},"Python analyst","Python analyst SQL","Dear team, [Your name]")
    assert "sql" in report["new_terms"]
    assert any("placeholder" in item for item in report["issues"])
    assert report["source_coverage"]==67
    assert report["draft_coverage"]==100

def test_draft_coverage_can_remain_equal_when_terms_are_replaced():
    report=review_draft({"title":"Python analyst","description":"Python SQL"},"Python analyst","Python SQL","Dear team")
    assert "sql" in report["new_terms"]
    assert report["source_coverage"]==report["draft_coverage"]==67

def test_missing_original_is_not_verified():
    report=review_draft({"title":"Analyst"},"","Analyst","Letter")
    assert report["source_coverage"] is None and not report["new_terms"]
