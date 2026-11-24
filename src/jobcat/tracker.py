"""Application tracking operations."""

import sqlite3

from .database import database
from .jobs import JobcatError

EDITABLE_STATUSES = {"interview", "rejected", "withdrawn"}


def list_applications() -> list[sqlite3.Row]:
    with database() as conn:
        return list(conn.execute(
            """SELECT a.*, j.title, j.company FROM applications a
               JOIN jobs j ON j.id = a.job_id ORDER BY a.updated_at DESC"""
        ))


def update_application(
    job_id: int,
    *,
    status: str | None = None,
    follow_up_date: str | None = None,
    notes: str | None = None,
) -> None:
    if status is not None and status not in EDITABLE_STATUSES:
        raise JobcatError(
            "Use 'apply' to confirm a submission; tracker status may be interview, rejected, or withdrawn."
        )
    with database() as conn:
        cursor = conn.execute(
            """UPDATE applications
               SET status = COALESCE(?, status),
                   follow_up_date = COALESCE(?, follow_up_date),
                   notes = COALESCE(?, notes),
                   updated_at = CURRENT_TIMESTAMP
               WHERE job_id = ?""",
            (status, follow_up_date, notes, job_id),
        )
        if cursor.rowcount == 0:
            raise JobcatError(f"No application draft for job {job_id}.")
        if status:
            stage = {"interview": "interviewing", "rejected": "rejected", "withdrawn": "rejected"}[status]
            conn.execute(
                """INSERT INTO job_details (job_id, stage) VALUES (?, ?)
                   ON CONFLICT(job_id) DO UPDATE SET stage=excluded.stage""",
                (job_id, stage),
            )


def delete_application(job_id: int) -> None:
    with database() as conn:
        cursor = conn.execute("DELETE FROM applications WHERE job_id = ?", (job_id,))
        if cursor.rowcount == 0:
            raise JobcatError(f"No application draft for job {job_id}.")
