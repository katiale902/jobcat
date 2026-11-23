
from types import SimpleNamespace

from jobcat.matching import match_job


def test_match_is_explainable_and_does_not_treat_missing_terms_as_facts():
    job = SimpleNamespace(
        title="Python Engineer",
        description="Build Python services using SQL and React.",
    )
    result = match_job(job, "Experience\n- Built Python services with SQL.")

    assert 0 < result.score < 100
    assert "python" in result.matching_skills
    assert "sql" in result.matching_skills
    assert "react" in result.missing_qualifications
    assert result.relevant_experience == ["- Built Python services with SQL."]
    assert "Estimated keyword coverage" in result.explanation
    assert "not a hiring prediction" in result.explanation
