
"""Persistent, evidence-bound Career DNA reviews."""

import hashlib
import json

from .database import database
from .jobs import JobcatError
from .skill_taxonomy import TAXONOMY_VERSION


REVIEW_VERSION = "career-dna-review-1"

VALID_STATUSES = {
    "unreviewed",
    "confirmed",
    "corrected",
    "dismissed",
}

MAX_NOTE_LENGTH = 2000


def finding_id(skill):

    payload = {
        "version": REVIEW_VERSION,
        "taxonomy": TAXONOMY_VERSION,
        "skill_id": skill.skill_id,
        "evidence": [
            {
                "source": item.source,
                "excerpt": item.excerpt,
                "term": item.matched_term,
                "start": item.start,
                "end": item.end,
            }
            for item in skill.evidence
        ],
    }

    serialized = json.dumps(
        payload,
        sort_keys=True,
        ensure_ascii=False,
    )

    digest = hashlib.sha256(
        serialized.encode("utf-8")
    ).hexdigest()

    return f"dna-{digest}"


def load_reviews():

    with database() as conn:

        rows = conn.execute(
            """
            SELECT id,
                   correction_status,
                   correction_note
            FROM analysis_findings
            WHERE finding_type = ?
            """,
            ("career_dna_skill",),
        ).fetchall()

    return {
        row["id"]: {
            "status": row["correction_status"],
            "note": row["correction_note"],
        }
        for row in rows
    }


def save_review(skill, status, note=""):

    if status not in VALID_STATUSES:
        raise JobcatError("Invalid skill review status.")

    note = note.strip()

    if len(note) > MAX_NOTE_LENGTH:
        raise JobcatError(
            "Review notes must be at most 2,000 characters."
        )

    if status == "corrected" and not note:
        raise JobcatError(
            "Explain what needs to be corrected."
        )

    review_id = finding_id(skill)

    with database() as conn:

        if status == "unreviewed":

            conn.execute(
                """
                DELETE FROM analysis_findings
                WHERE id = ?
                AND finding_type = ?
                """,
                (review_id, "career_dna_skill"),
            )

            return

        conn.execute(
            """
            INSERT INTO analysis_findings (
                id,
                finding_type,
                explanation,
                source_reference,
                confidence,
                algorithm_version,
                correction_status,
                correction_note
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)

            ON CONFLICT(id) DO UPDATE SET
                correction_status =
                    excluded.correction_status,
                correction_note =
                    excluded.correction_note
            """,
            (
                review_id,
                "career_dna_skill",
                f"Detected skill: {skill.name}",
                skill.skill_id,
                "insufficient",
                REVIEW_VERSION,
                status,
                note,
            ),
        )


def apply_reviews(dna):

    reviews = load_reviews()

    counts = {
        "unreviewed": 0,
        "confirmed": 0,
        "corrected": 0,
        "dismissed": 0,
    }

    for skill in dna["skills"]:

        skill.review_id = finding_id(skill)

        review = reviews.get(
            skill.review_id,
            {
                "status": "unreviewed",
                "note": "",
            },
        )

        skill.status = review["status"]
        skill.review_note = review["note"]

        counts[skill.status] += 1

    dna["review_counts"] = counts

    dna["reviewed_count"] = (
        counts["confirmed"]
        + counts["corrected"]
        + counts["dismissed"]
    )

    total = dna["total_skills"]

    dna["review_progress"] = (
        round(dna["reviewed_count"] / total * 100)
        if total else 0
    )

    return dna
