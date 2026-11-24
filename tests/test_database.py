import sqlite3
from pathlib import Path

from jobcat.database import connect, database
from jobcat.domain import new_id
from jobcat.feature_flags import is_enabled, set_enabled
from jobcat.jobs import add_job
from jobcat.matching import AnalysisRules, match_job


def test_legacy_database_migrates_without_losing_records(tmp_path: Path):
    path = tmp_path / "legacy.sqlite3"
    connection = sqlite3.connect(path)
    connection.executescript(
        """
        CREATE TABLE jobs (
            id INTEGER PRIMARY KEY,
            source TEXT NOT NULL DEFAULT 'manual',
            external_id TEXT,
            title TEXT NOT NULL,
            company TEXT NOT NULL,
            url TEXT NOT NULL UNIQUE,
            description TEXT NOT NULL DEFAULT '',
            location TEXT NOT NULL DEFAULT '',
            remote INTEGER NOT NULL DEFAULT 0,
            country TEXT NOT NULL DEFAULT '',
            experience TEXT NOT NULL DEFAULT '',
            employment_type TEXT NOT NULL DEFAULT '',
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE career_profile (
            id INTEGER PRIMARY KEY CHECK(id = 1),
            name TEXT NOT NULL DEFAULT '',
            headline TEXT NOT NULL DEFAULT '',
            skills TEXT NOT NULL DEFAULT '',
            experience TEXT NOT NULL DEFAULT '',
            goals TEXT NOT NULL DEFAULT ''
        );
        INSERT INTO jobs (id, title, company, url)
        VALUES (7, 'Researcher', 'Example', 'https://example.test/7');
        INSERT INTO career_profile (id, name) VALUES (1, 'Existing profile');
        """
    )
    connection.commit()
    connection.close()

    connection = connect(path)
    try:
        job = connection.execute("SELECT * FROM jobs WHERE id=7").fetchone()
        profile = connection.execute(
            "SELECT * FROM career_profile WHERE id=1"
        ).fetchone()
        assert job["title"] == "Researcher"
        assert job["source_url"] == ""
        assert len(job["stable_id"]) == 32
        assert profile["name"] == "Existing profile"
        assert len(profile["stable_id"]) == 32
        assert connection.execute(
            "SELECT MAX(version) FROM schema_migrations"
        ).fetchone()[0] == 2
        assert connection.execute("SELECT COUNT(*) FROM skills").fetchone()[0] == 0
    finally:
        connection.close()

    connection = connect(path)
    connection.close()


def test_new_records_receive_stable_ids_and_features_default_off(tmp_path, monkeypatch):
    monkeypatch.setenv("JOBCAT_HOME", str(tmp_path / "home"))
    job_id, _ = add_job(
        title="Engineer",
        company="Example",
        url="https://example.test/engineer",
    )
    with database() as connection:
        job = connection.execute(
            "SELECT stable_id FROM jobs WHERE id=?", (job_id,)
        ).fetchone()
        assert job["stable_id"]
        assert is_enabled("career_dna") is False
        set_enabled("career_dna", True)
        assert is_enabled("career_dna") is True
        assert connection.execute(
            "SELECT COUNT(*) FROM feature_flags"
        ).fetchone()[0] == 3


def test_analysis_rules_are_explicit_and_versioned():
    rules = AnalysisRules(version="test-rules", stop_words=frozenset())
    result = match_job(
        {"title": "Python Engineer", "description": "Use SQL"},
        "Python",
        rules,
    )
    assert result.algorithm_version == "test-rules"
    assert result.matching_skills == ["python"]
    assert result.missing_qualifications == ["engineer", "use", "sql"]


def test_domain_ids_are_unique_and_opaque():
    assert new_id() != new_id()
