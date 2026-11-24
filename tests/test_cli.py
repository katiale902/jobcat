import os
import stat
from pathlib import Path

import jobcat.jobs as job_service
from jobcat.cli import main


def test_setup_jobs_and_stats_use_local_database(tmp_path: Path, monkeypatch, capsys):
    home = tmp_path / "jobcat-home"
    monkeypatch.setenv("JOBCAT_HOME", str(home))
    assert main(["setup"]) == 0
    assert "jobcat.sqlite3" in capsys.readouterr().out
    if os.name == "posix":
        assert stat.S_IMODE(home.stat().st_mode) == 0o700
        assert stat.S_IMODE((home / "jobcat.sqlite3").stat().st_mode) == 0o600

    args = [
        "jobs", "add",
        "--title", "Python Engineer",
        "--company", "Example Co",
        "--url", "https://employer.example/jobs/1",
        "--description", "Python and SQL",
        "--remote",
        "--country", "Canada",
    ]
    assert main(args) == 0
    output = capsys.readouterr().out
    assert "Saved job 1" in output
    assert main(args) == 0
    assert "Already saved job 1" in capsys.readouterr().out

    assert main(["jobs", "list"]) == 0
    assert "Python Engineer" in capsys.readouterr().out
    assert main(["stats"]) == 0
    assert "Saved jobs: 1" in capsys.readouterr().out


def test_search_without_sources_explains_authorized_feed_setup(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("JOBCAT_HOME", str(tmp_path / "jobcat-home"))
    assert main(["search", "engineer"]) == 1
    assert "authorized HTTPS JSON feed" in capsys.readouterr().err


def test_search_imports_deduplicates_and_filters_authorized_feed(
    tmp_path, monkeypatch, capsys
):
    monkeypatch.setenv("JOBCAT_HOME", str(tmp_path / "jobcat-home"))
    feed_url = "https://feeds.example/jobs.json"
    assert main(["sources", "add", feed_url]) == 0
    capsys.readouterr()
    payload = {
        "jobs": [
            {
                "id": "42",
                "title": "Python Engineer",
                "company_name": "Example Co",
                "url": "https://employer.example/jobs/python",
                "description": "Python and SQL",
                "remote": True,
                "country": "Canada",
                "experience_level": "mid",
                "job_type": "full-time",
            },
            {
                "title": "On-site Designer",
                "company": "Other Co",
                "url": "https://employer.example/jobs/designer",
                "remote": False,
                "country": "US",
            },
        ]
    }
    monkeypatch.setattr(job_service, "_fetch_json", lambda _url: payload)

    args = [
        "search", "python", "--remote", "--country", "Canada",
        "--experience", "mid", "--employment-type", "full-time",
    ]
    assert main(args) == 0
    output = capsys.readouterr().out
    assert "Python Engineer" in output
    assert "On-site Designer" not in output

    assert main(args) == 0
    assert "Python Engineer" in capsys.readouterr().out
    assert main(["jobs", "list"]) == 0
    assert capsys.readouterr().out.count("Python Engineer") == 1


def test_remoteok_api_adapter_preserves_real_links_and_source_credit(
    tmp_path, monkeypatch, capsys
):
    monkeypatch.setenv("JOBCAT_HOME", str(tmp_path / "jobcat-home"))
    assert main(["sources", "add", "remoteok"]) == 0
    capsys.readouterr()
    payload = [
        {"legal": "API terms and source-credit notice"},
        {
            "id": 12345,
            "position": "Remote Python Engineer",
            "company": "Example Co",
            "description": "Build Python services.",
            "location": "Worldwide",
            "apply_url": "https://employer.example/apply/12345",
            "url": "https://remoteok.com/remote-jobs/python-engineer-example",
        },
        {
            "id": 12346,
            "position": "Listing without an application URL",
            "company": "Other Co",
            "url": "https://remoteok.com/remote-jobs/no-apply-link",
        },
    ]
    monkeypatch.setattr(job_service, "_fetch_json", lambda _url: payload)

    assert main(["search", "python", "--remote"]) == 0
    assert "https://employer.example/apply/12345" in capsys.readouterr().out
    assert main(["jobs", "show", "1"]) == 0
    output = capsys.readouterr().out
    assert "Source attribution: Remote OK" in output
    assert "https://remoteok.com/remote-jobs/python-engineer-example" in output
    assert main(["jobs", "list"]) == 0
    output = capsys.readouterr().out
    assert "Listing without an application URL" not in output


def test_preparing_draft_does_not_change_original_resume(prepared_job, tmp_path, capsys):
    job_id, resume_id = prepared_job
    original = "Ada Example\n\nExperience\n- Built Python services with SQL.\n- Led a product team.\n"
    resume_path = tmp_path / "resume.txt"
    resume_path.write_text(original, encoding="utf-8")
    assert main(["resume", "import", str(resume_path)]) == 0
    capsys.readouterr()

    assert main(["prepare", str(job_id), "--resume-id", str(resume_id)]) == 0
    assert "No application was submitted" in capsys.readouterr().out
    assert resume_path.read_text(encoding="utf-8") == original


def test_job_delete_removes_saved_record(prepared_job, capsys):
    job_id, _ = prepared_job
    assert main(["jobs", "delete", str(job_id)]) == 0
    assert "Deleted job" in capsys.readouterr().out
    assert main(["jobs", "list"]) == 0
    assert "No matching jobs." in capsys.readouterr().out


def test_review_removes_terminal_control_sequences(prepared_job, capsys, monkeypatch):
    from jobcat.applications import prepare_application
    from jobcat.database import database

    job_id, resume_id = prepared_job
    with database() as conn:
        conn.execute("UPDATE jobs SET title=? WHERE id=?", ("\x1b[2J\x1b]0;spoof\x07Engineer", job_id))
    prepare_application(job_id, resume_id=resume_id)
    monkeypatch.setattr("builtins.input", lambda _prompt: "no")
    assert main(["review", str(job_id)]) == 0
    output = capsys.readouterr().out
    assert "\x1b" not in output
    assert "spoof" not in output
    assert "Application destination host: employer.example" in output
