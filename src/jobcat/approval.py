"""Human approval gate for every application."""

import json
import sqlite3

from .applications import get_application
from .database import database
from .jobs import JobcatError, get_job


def review_application(job_id: int) -> tuple[sqlite3.Row, sqlite3.Row, dict[str, str]]:
    job = get_job(job_id)
    application = get_application(job_id)
    answers = json.loads(application["answers"])
    return job, application, answers


def approve_application(job_id: int) -> None:
    with database() as conn:
        cursor = conn.execute(
            """UPDATE applications SET status = 'approved', updated_at = CURRENT_TIMESTAMP
               WHERE job_id = ? AND status = 'prepared'""",
            (job_id,),
        )
        if cursor.rowcount == 0:
            application = conn.execute(
                "SELECT status FROM applications WHERE job_id = ?", (job_id,)
            ).fetchone()
            if application is None:
                raise JobcatError(f"No application draft for job {job_id}.")
            raise JobcatError(
                f"Application is {application['status']}; prepare a fresh draft before approving."
            )


def confirm_submitted(job_id: int) -> None:
    with database() as conn:
        cursor = conn.execute(
            """UPDATE applications SET status = 'submitted', updated_at = CURRENT_TIMESTAMP
               WHERE job_id = ? AND status = 'approved'""",
            (job_id,),
        )
        if cursor.rowcount == 0:
            application = conn.execute(
                "SELECT status FROM applications WHERE job_id = ?", (job_id,)
            ).fetchone()
            if application is None:
                raise JobcatError(f"No application draft for job {job_id}.")
            raise JobcatError(
                f"Application is {application['status']}; only an approved draft can be confirmed."
            )
        conn.execute(
            """INSERT INTO job_details (job_id, stage) VALUES (?, 'applied')
               ON CONFLICT(job_id) DO UPDATE SET stage='applied'""",
            (job_id,),
        )
