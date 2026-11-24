
"""Persistent, versioned Job Detective investigations."""

import json
from uuid import uuid4

from .database import database
from .jobs import JobcatError
from .job_detective import analyze_job


VALID_STATUSES = {
    "unreviewed",
    "confirmed",
    "dismissed",
}

MAX_NOTE_LENGTH = 2000


def save_investigation(job_id, expected_hash=None):
    """Save a snapshot of the current listing analysis."""

    with database() as conn:

        conn.execute("BEGIN IMMEDIATE")

        job = conn.execute(
            "SELECT * FROM jobs WHERE id = ?",
            (job_id,),
        ).fetchone()

        if job is None:
            raise JobcatError("Opportunity not found.")

        try:
            report = analyze_job(job["description"] or "")
        except ValueError as error:
            raise JobcatError(str(error)) from error

        if report["analysis_status"] != "analyzed":
            raise JobcatError(
                "A job description is required."
            )

        if (
            expected_hash is not None
            and report["source_hash"] != expected_hash
        ):
            raise JobcatError(
                "The listing has changed. "
                "Review the updated analysis first."
            )

        existing = conn.execute(
            """
            SELECT id
            FROM job_investigations
            WHERE job_id = ?
              AND source_hash = ?
              AND rules_version = ?
            """,
            (
                job_id,
                report["source_hash"],
                report["version"],
            ),
        ).fetchone()

        if existing:
            return existing["id"]

        investigation_id = str(uuid4())

        conn.execute(
            """
            INSERT INTO job_investigations (
                id,
                job_id,
                source_hash,
                rules_version,
                report_json
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                investigation_id,
                job_id,
                report["source_hash"],
                report["version"],
                json.dumps(
                    report,
                    ensure_ascii=False,
                ),
            ),
        )

    return investigation_id


def get_current_investigation(job_id, report):

    with database() as conn:

        row = conn.execute(
            """
            SELECT *
            FROM job_investigations
            WHERE job_id = ?
              AND source_hash = ?
              AND rules_version = ?
            """,
            (
                job_id,
                report["source_hash"],
                report["version"],
            ),
        ).fetchone()

    return dict(row) if row else None


def get_investigation(investigation_id):

    with database() as conn:

        row = conn.execute(
            """
            SELECT
                i.*,
                j.title,
                j.company
            FROM job_investigations i
            JOIN jobs j ON j.id = i.job_id
            WHERE i.id = ?
            """,
            (investigation_id,),
        ).fetchone()

    if row is None:
        raise JobcatError(
            "Investigation not found."
        )

    result = dict(row)

    result["report"] = json.loads(
        result.pop("report_json")
    )

    return result


def list_investigations(job_id=None):

    query = """
        SELECT
            i.id,
            i.job_id,
            i.source_hash,
            i.rules_version,
            i.created_at,
            j.title,
            j.company
        FROM job_investigations i
        JOIN jobs j ON j.id = i.job_id
    """

    parameters = ()

    if job_id is not None:
        query += " WHERE i.job_id = ?"
        parameters = (job_id,)

    query += " ORDER BY i.created_at DESC, i.id DESC"

    with database() as conn:

        rows = conn.execute(
            query,
            parameters,
        ).fetchall()

    return [dict(row) for row in rows]


def load_reviews(investigation_id):

    with database() as conn:

        rows = conn.execute(
            """
            SELECT
                rule_id,
                status,
                note,
                updated_at
            FROM investigation_reviews
            WHERE investigation_id = ?
            """,
            (investigation_id,),
        ).fetchall()

    return {
        row["rule_id"]: dict(row)
        for row in rows
    }


def save_finding_review(
    investigation_id,
    rule_id,
    status,
    note="",
):

    if status not in VALID_STATUSES:
        raise JobcatError("Invalid review status.")

    note = note.strip()

    if len(note) > MAX_NOTE_LENGTH:
        raise JobcatError(
            "Review notes cannot exceed "
            "2,000 characters."
        )

    with database() as conn:

        conn.execute("BEGIN IMMEDIATE")

        investigation = conn.execute(
            """
            SELECT
                i.*,
                j.description
            FROM job_investigations i
            JOIN jobs j ON j.id = i.job_id
            WHERE i.id = ?
            """,
            (investigation_id,),
        ).fetchone()

        if investigation is None:
            raise JobcatError(
                "Investigation not found."
            )

        try:
            current_report = analyze_job(
                investigation["description"] or ""
            )
        except ValueError as error:
            raise JobcatError(str(error)) from error

        if (
            current_report["source_hash"]
            != investigation["source_hash"]
            or current_report["version"]
            != investigation["rules_version"]
        ):
            raise JobcatError(
                "This investigation is outdated. "
                "Review the current listing instead."
            )

        report = json.loads(
            investigation["report_json"]
        )

        valid_rules = {
            finding["rule_id"]
            for finding in report["findings"]
        }

        if rule_id not in valid_rules:
            raise JobcatError(
                "Finding does not belong "
                "to this investigation."
            )

        if status == "unreviewed":

            conn.execute(
                """
                DELETE FROM investigation_reviews
                WHERE investigation_id = ?
                  AND rule_id = ?
                """,
                (investigation_id, rule_id),
            )

            return

        conn.execute(
            """
            INSERT INTO investigation_reviews (
                investigation_id,
                rule_id,
                status,
                note
            )
            VALUES (?, ?, ?, ?)

            ON CONFLICT(
                investigation_id,
                rule_id
            )
            DO UPDATE SET
                status = excluded.status,
                note = excluded.note,
                updated_at = CURRENT_TIMESTAMP
            """,
            (
                investigation_id,
                rule_id,
                status,
                note,
            ),
        )


def apply_finding_reviews(report, reviews):

    counts = {
        "confirmed": 0,
        "dismissed": 0,
        "unreviewed": 0,
    }

    for finding in report["findings"]:

        review = reviews.get(
            finding["rule_id"],
            {},
        )

        status = review.get(
            "status",
            "unreviewed",
        )

        finding["status"] = status

        finding["review_note"] = review.get(
            "note",
            "",
        )

        counts[status] += 1

    total = len(report["findings"])

    reviewed = (
        counts["confirmed"]
        + counts["dismissed"]
    )

    report["review_summary"] = {
        **counts,
        "total": total,
        "reviewed": reviewed,
        "progress": (
            round(reviewed / total * 100)
            if total else 0
        ),
    }

    return report


def delete_investigation(investigation_id):

    with database() as conn:

        cursor = conn.execute(
            """
            DELETE FROM job_investigations
            WHERE id = ?
            """,
            (investigation_id,),
        )

        if not cursor.rowcount:
            raise JobcatError(
                "Investigation not found."
            )
