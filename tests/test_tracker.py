
import pytest

from jobcat.applications import prepare_application
from jobcat.jobs import JobcatError
from jobcat.tracker import (
    delete_application,
    list_applications,
    update_application,
)


def test_tracker_updates_follow_up_outcomes_and_deletes(prepared_job):
    job_id, resume_id = prepared_job
    prepare_application(job_id, resume_id=resume_id)

    update_application(job_id, follow_up_date="2026-12-01", notes="Follow up with recruiter")
    update_application(job_id, status="interview")
    record = list_applications()[0]
    assert record["status"] == "interview"
    assert record["follow_up_date"] == "2026-12-01"
    assert record["notes"] == "Follow up with recruiter"

    delete_application(job_id)
    assert list_applications() == []


def test_tracker_cannot_claim_a_submission_without_approval(prepared_job):
    job_id, resume_id = prepared_job
    prepare_application(job_id, resume_id=resume_id)
    with pytest.raises(JobcatError, match="Use 'apply'"):
        update_application(job_id, status="submitted")
