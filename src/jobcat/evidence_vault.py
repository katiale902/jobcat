
"""Jobcat's professional evidence repository."""

from uuid import uuid4

from .database import database
from .jobs import JobcatError


EVIDENCE_TYPES = {
    "employment": "Employment history",
    "education": "Education",
    "certification": "Certification",
    "project": "Portfolio project",
    "achievement": "Professional achievement",
    "training": "Training and coursework",
    "volunteer": "Volunteer experience",
    "work_sample": "Work sample",
    "reference": "Professional reference",
    "other": "Other evidence",
}

MAX_DESCRIPTION = 10000
MAX_REFERENCE = 1000


def validate_evidence(
    evidence_type,
    description,
    source_reference=""
):

    evidence_type = evidence_type.strip()
    description = description.strip()
    source_reference = source_reference.strip()

    if evidence_type not in EVIDENCE_TYPES:
        raise JobcatError("Invalid evidence category.")

    if not description:
        raise JobcatError(
            "An evidence description is required."
        )

    if len(description) > MAX_DESCRIPTION:
        raise JobcatError(
            "Evidence must not exceed 10,000 characters."
        )

    if len(source_reference) > MAX_REFERENCE:
        raise JobcatError(
            "Source reference must not exceed 1,000 characters."
        )

    return (
        evidence_type,
        description,
        source_reference,
    )


def add_evidence(
    evidence_type,
    description,
    source_reference=""
):

    (
        evidence_type,
        description,
        source_reference,
    ) = validate_evidence(
        evidence_type,
        description,
        source_reference,
    )

    evidence_id = str(uuid4())

    with database() as conn:

        conn.execute(
            """
            INSERT INTO career_evidence (
                id,
                evidence_type,
                description,
                source_reference,
                provenance,
                confidence
            )
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                evidence_id,
                evidence_type,
                description,
                source_reference,
                "user",
                "unassessed",
            ),
        )

    return evidence_id


def list_evidence():

    with database() as conn:

        rows = conn.execute(
            """
            SELECT *
            FROM career_evidence
            ORDER BY created_at DESC, id DESC
            """
        ).fetchall()

    return [dict(row) for row in rows]


def get_evidence(evidence_id):

    with database() as conn:

        row = conn.execute(
            """
            SELECT *
            FROM career_evidence
            WHERE id = ?
            """,
            (evidence_id,),
        ).fetchone()

    if row is None:
        raise JobcatError("Evidence record not found.")

    return dict(row)


def update_evidence(
    evidence_id,
    evidence_type,
    description,
    source_reference=""
):

    (
        evidence_type,
        description,
        source_reference,
    ) = validate_evidence(
        evidence_type,
        description,
        source_reference,
    )

    with database() as conn:

        conn.execute("BEGIN IMMEDIATE")

        linked = conn.execute(
            """
            SELECT 1
            FROM finding_evidence
            WHERE evidence_id = ?
            LIMIT 1
            """,
            (evidence_id,),
        ).fetchone()

        if linked:
            raise JobcatError(
                "This evidence supports an existing finding. "
                "Create a new evidence record instead."
            )

        cursor = conn.execute(
            """
            UPDATE career_evidence
            SET evidence_type = ?,
                description = ?,
                source_reference = ?,
                confidence = 'unassessed'
            WHERE id = ?
              AND provenance = 'user'
            """,
            (
                evidence_type,
                description,
                source_reference,
                evidence_id,
            ),
        )

        if cursor.rowcount != 1:
            raise JobcatError(
                "Editable evidence record not found."
            )


def delete_evidence(evidence_id):

    with database() as conn:

        conn.execute("BEGIN IMMEDIATE")

        linked = conn.execute(
            """
            SELECT 1
            FROM finding_evidence
            WHERE evidence_id = ?
            LIMIT 1
            """,
            (evidence_id,),
        ).fetchone()

        if linked:
            raise JobcatError(
                "This evidence supports an existing finding. "
                "Remove its finding links before deleting it."
            )

        cursor = conn.execute(
            """
            DELETE FROM career_evidence
            WHERE id = ?
              AND provenance = 'user'
            """,
            (evidence_id,),
        )

        if cursor.rowcount != 1:
            raise JobcatError(
                "Deletable evidence record not found."
            )


def evidence_summary(records):

    categories = {
        key: 0 for key in EVIDENCE_TYPES
    }

    for record in records:

        category = record["evidence_type"]

        categories[category] = (
            categories.get(category, 0) + 1
        )

    return {
        "total": len(records),
        "categories": categories,
        "represented_categories": sum(
            count > 0
            for count in categories.values()
        ),
        "user_provided": sum(
            record["provenance"] == "user"
            for record in records
        ),
    }
