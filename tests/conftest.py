from pathlib import Path

import pytest

from jobcat.jobs import add_job
from jobcat.resume import import_resume


@pytest.fixture
def prepared_job(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> tuple[int, int]:
    monkeypatch.setenv("JOBCAT_HOME", str(tmp_path / "home"))
    job_id, _ = add_job(
        title="Python Engineer",
        company="Example Co",
        url="https://employer.example/jobs/python",
        description="Build Python services with SQL and React.",
        remote=True,
        country="Canada",
        experience="mid",
        employment_type="full-time",
    )
    resume_path = tmp_path / "resume.txt"
    resume_path.write_text(
        "Ada Example\n\nExperience\n- Built Python services with SQL.\n- Led a product team.\n",
        encoding="utf-8",
    )
    resume_id = import_resume(resume_path)
    return job_id, resume_id
