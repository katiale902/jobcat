
from jobcat.approval import approve_application, confirm_submitted
from jobcat.applications import get_application, prepare_application
from jobcat.cli import main
from jobcat.jobs import JobcatError


def test_submission_requires_review_approval_and_user_confirmation(
    prepared_job, monkeypatch, capsys
):
    job_id, resume_id = prepared_job
    prepare_application(job_id, resume_id=resume_id)
    monkeypatch.setattr("builtins.input", lambda _prompt: "no")

    assert main(["review", str(job_id)]) == 0
    assert "Draft remains unapproved" in capsys.readouterr().out

    try:
        confirm_submitted(job_id)
    except JobcatError as exc:
        assert "only an approved draft" in str(exc)
    else:
        raise AssertionError("An unapproved application must not be recorded as submitted.")

    monkeypatch.setattr("builtins.input", lambda _prompt: "APPROVE")
    assert main(["review", str(job_id)]) == 0
    assert "has not submitted it" in capsys.readouterr().out

    opened_urls = []
    monkeypatch.setattr("jobcat.cli.webbrowser.open", lambda url: opened_urls.append(url) or True)
    prompts = iter(["OPEN", "not submitted"])
    monkeypatch.setattr("builtins.input", lambda _prompt: next(prompts))
    assert main(["apply", str(job_id)]) == 0
    output = capsys.readouterr().out
    assert "No submission recorded" in output
    assert opened_urls == ["https://employer.example/jobs/python"]

    prompts = iter(["OPEN", "SUBMITTED"])
    monkeypatch.setattr("builtins.input", lambda _prompt: next(prompts))
    assert main(["apply", str(job_id)]) == 0
    assert "Recorded your confirmation" in capsys.readouterr().out
    assert get_application(job_id)["status"] == "submitted"


def test_approval_is_only_allowed_for_prepared_drafts(prepared_job):
    job_id, resume_id = prepared_job
    prepare_application(job_id, resume_id=resume_id)
    approve_application(job_id)
    try:
        approve_application(job_id)
    except JobcatError as exc:
        assert "approved" in str(exc)
    else:
        raise AssertionError("An already approved draft must not be approved again.")
