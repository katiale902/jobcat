import json
import os
import sqlite3
import subprocess
import sys
import threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest

from jobcat import migrations
from jobcat.database import SCHEMA, connect, database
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
        ).fetchone()[0] == migrations.LATEST_SCHEMA_VERSION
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
        assert connection.execute(
            "SELECT COUNT(*) FROM feature_flags WHERE enabled != 0"
        ).fetchone()[0] == 0
        assert is_enabled("career_dna") is False
        set_enabled("career_dna", True)
        assert is_enabled("career_dna") is True
        assert connection.execute(
            "SELECT COUNT(*) FROM feature_flags"
        ).fetchone()[0] == 3
        connection.execute("INSERT INTO career_profile (id, name) VALUES (1, 'Example')")
        profile_id = connection.execute(
            "SELECT stable_id FROM career_profile WHERE id=1"
        ).fetchone()[0]
        assert profile_id
    with database() as connection:
        assert connection.execute("SELECT stable_id FROM jobs WHERE id=?", (job_id,)).fetchone()[0] == job["stable_id"]
        assert connection.execute("SELECT stable_id FROM career_profile WHERE id=1").fetchone()[0] == profile_id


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


def test_full_legacy_database_and_ids_survive_repeated_process_restarts(tmp_path):
    home = tmp_path / "home"
    home.mkdir()
    path = home / "jobcat.sqlite3"
    with sqlite3.connect(path) as old:
        old.executescript(SCHEMA)
        old.execute(
            "INSERT INTO jobs(id, title, company, url) VALUES(7, 'Analyst', 'Example', 'https://example.test/7')"
        )
        old.execute("INSERT INTO resumes(id, name, content) VALUES(9, 'example.txt', 'Synthetic resume')")
        old.execute(
            """INSERT INTO applications(id, job_id, resume_id, status, tailored_resume, cover_letter, notes)
               VALUES(11, 7, 9, 'approved', 'Synthetic draft', 'Synthetic letter', 'Keep this note')"""
        )
        old.execute("INSERT INTO career_profile(id, name, skills) VALUES(1, 'Example Person', 'Bookkeeping')")
        old.execute("INSERT INTO sources(id, url) VALUES(12, 'https://example.test/feed')")
        old.execute("INSERT INTO job_details(job_id, favorite) VALUES(7, 1)")
        old.execute("INSERT INTO reminders(id, job_id, due_date, note) VALUES(13, 7, '2026-12-01', 'Follow up')")

    script = (
        "import json; from jobcat.database import database; "
        "c = database(); db = c.__enter__(); "
        "print(json.dumps([dict(db.execute('SELECT * FROM jobs').fetchone()), "
        "dict(db.execute('SELECT * FROM career_profile').fetchone())])); c.__exit__(None,None,None)"
    )
    env = {**os.environ, "JOBCAT_HOME": str(home)}
    first = json.loads(subprocess.check_output([sys.executable, "-c", script], env=env, text=True))
    second = json.loads(subprocess.check_output([sys.executable, "-c", script], env=env, text=True))
    assert first == second
    assert first[0]["id"] == 7 and first[0]["stable_id"]
    assert first[1]["id"] == 1 and first[1]["stable_id"]
    cli_output = subprocess.check_output(
        [sys.executable, "-c",
         "from jobcat.cli import main; raise SystemExit(main(['jobs', 'show', '7']))"],
        env=env, text=True,
    )
    assert "Job 7: Analyst - Example" in cli_output
    with database(path) as migrated:
        assert tuple(migrated.execute(
            "SELECT id, job_id, resume_id, status, notes FROM applications"
        ).fetchone()) == (11, 7, 9, "approved", "Keep this note")
        assert migrated.execute("SELECT content FROM resumes WHERE id=9").fetchone()[0] == "Synthetic resume"
        assert migrated.execute("SELECT id FROM sources").fetchone()[0] == 12
        assert migrated.execute("SELECT favorite FROM job_details WHERE job_id=7").fetchone()[0] == 1
        assert migrated.execute("SELECT note FROM reminders WHERE id=13").fetchone()[0] == "Follow up"
        assert migrated.execute("PRAGMA foreign_key_check").fetchall() == []


def test_failed_pending_migration_rolls_back_all_changes(tmp_path, monkeypatch):
    path = tmp_path / "legacy.sqlite3"
    with sqlite3.connect(path) as old:
        old.execute("CREATE TABLE legacy_record (id INTEGER PRIMARY KEY, content TEXT)")
        old.execute("INSERT INTO legacy_record VALUES (1, 'Keep this record')")

    def fail_after_writing(connection, _schema):
        connection.execute("CREATE TABLE partial_change (id INTEGER)")
        connection.execute("UPDATE legacy_record SET content='changed'")
        raise RuntimeError("Injected migration failure")

    monkeypatch.setattr(
        migrations, "MIGRATIONS",
        (*migrations.MIGRATIONS, (migrations.LATEST_SCHEMA_VERSION + 1, "injected_failure", fail_after_writing)),
    )
    with pytest.raises(RuntimeError, match="Injected migration failure"):
        connect(path)
    with sqlite3.connect(path) as old:
        assert old.execute("SELECT content FROM legacy_record").fetchone()[0] == "Keep this record"
        assert old.execute(
            "SELECT name FROM sqlite_master WHERE name IN ('schema_migrations', 'jobs', 'partial_change')"
        ).fetchall() == []


def test_version_two_database_upgrades_without_losing_records(tmp_path):
    path = tmp_path / "version-two.sqlite3"
    with sqlite3.connect(path) as old:
        old.execute(
            "CREATE TABLE schema_migrations (version INTEGER PRIMARY KEY, name TEXT NOT NULL, "
            "applied_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP)"
        )
        for version, name, apply in migrations.MIGRATIONS[:2]:
            apply(old, SCHEMA)
            old.execute(
                "INSERT INTO schema_migrations (version, name) VALUES (?, ?)",
                (version, name),
            )
        old.execute(
            "INSERT INTO jobs (id, title, company, url) "
            "VALUES (7, 'Researcher', 'Example', 'https://example.test/7')"
        )

    with database(path) as upgraded:
        assert upgraded.execute("SELECT title FROM jobs WHERE id=7").fetchone()[0] == "Researcher"
        assert migrations.get_schema_version(upgraded) == migrations.LATEST_SCHEMA_VERSION
        assert upgraded.execute("SELECT COUNT(*) FROM job_investigations").fetchone()[0] == 0
        assert upgraded.execute("SELECT COUNT(*) FROM career_preferences").fetchone()[0] == 0


def test_schema_validation_failure_rolls_back_pending_migrations(tmp_path, monkeypatch):
    path = tmp_path / "legacy.sqlite3"
    monkeypatch.setitem(migrations.REQUIRED_COLUMNS, "jobs", {"missing_required_column"})
    with pytest.raises(RuntimeError, match="missing_required_column"):
        connect(path)
    with sqlite3.connect(path) as old:
        assert old.execute(
            "SELECT name FROM sqlite_master WHERE name IN ('schema_migrations', 'jobs', 'skills')"
        ).fetchall() == []


def test_concurrent_first_open_serializes_migrations(tmp_path, monkeypatch):
    path = tmp_path / "concurrent.sqlite3"
    started = threading.Event()
    contender_started = threading.Event()
    original = migrations.MIGRATIONS

    def delayed_core(connection, schema):
        original[0][2](connection, schema)
        started.set()
        if not contender_started.wait(timeout=10):
            raise RuntimeError("Second connection did not start")

    monkeypatch.setattr(
        migrations, "MIGRATIONS",
        ((original[0][0], original[0][1], delayed_core), *original[1:]),
    )

    def open_database(contender=False):
        connection = sqlite3.connect(path, timeout=15)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys=ON")
        if contender:
            connection.set_trace_callback(
                lambda statement: contender_started.set()
                if statement == "BEGIN IMMEDIATE" else None
            )
        try:
            migrations.migrate(connection, SCHEMA)
            return connection.execute("SELECT COUNT(*) FROM schema_migrations").fetchone()[0]
        finally:
            connection.close()

    with ThreadPoolExecutor(max_workers=2) as pool:
        first = pool.submit(open_database)
        assert started.wait(timeout=10)
        second = pool.submit(open_database, True)
        assert first.result(timeout=20) == len(original)
        assert second.result(timeout=20) == len(original)


def test_invalid_migration_history_fails_closed(tmp_path):
    path = tmp_path / "invalid.sqlite3"
    with database(path) as connection:
        connection.execute("DELETE FROM schema_migrations WHERE version=1")
    with pytest.raises(RuntimeError, match="migration history"):
        connect(path)


def test_new_foreign_keys_cascade_or_restrict_as_documented(tmp_path):
    with database(tmp_path / "data.sqlite3") as connection:
        connection.execute("INSERT INTO skills(id, canonical_name, taxonomy_version) VALUES('a', 'Analysis', 'v1')")
        connection.execute("INSERT INTO skills(id, canonical_name, taxonomy_version) VALUES('b', 'Research', 'v1')")
        connection.execute("INSERT INTO skill_aliases(skill_id, alias) VALUES('a', 'Analyze')")
        connection.execute("INSERT INTO skill_relations(from_skill_id, to_skill_id, relation_type) VALUES('a', 'b', 'related')")
        connection.execute("INSERT INTO career_evidence(id, evidence_type, description) VALUES('e', 'project', 'Example')")
        connection.execute("""INSERT INTO analysis_findings
            (id, finding_type, explanation, confidence, algorithm_version)
            VALUES('f', 'example', 'Example', 'low', 'v1')""")
        connection.execute("INSERT INTO finding_evidence(finding_id, evidence_id) VALUES('f', 'e')")
        with pytest.raises(sqlite3.IntegrityError):
            connection.execute("DELETE FROM career_evidence WHERE id='e'")
        with pytest.raises(sqlite3.IntegrityError):
            connection.execute("INSERT INTO finding_evidence(finding_id, evidence_id) VALUES('missing', 'e')")
        connection.execute("DELETE FROM skills WHERE id='a'")
        assert connection.execute("SELECT COUNT(*) FROM skill_aliases").fetchone()[0] == 0
        assert connection.execute("SELECT COUNT(*) FROM skill_relations").fetchone()[0] == 0
        connection.execute("DELETE FROM analysis_findings WHERE id='f'")
        assert connection.execute("SELECT COUNT(*) FROM finding_evidence").fetchone()[0] == 0
        connection.execute("DELETE FROM career_evidence WHERE id='e'")
        assert connection.execute("PRAGMA foreign_key_check").fetchall() == []
