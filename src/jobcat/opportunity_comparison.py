
"""Explainable opportunity comparison for Jobcat.

Compares saved opportunities without assigning
employer trust scores or hiring probabilities.
"""

from decimal import Decimal, InvalidOperation

from .database import database
from .jobs import JobcatError
from .job_detective import analyze_job

from .investigation_store import (
    get_current_investigation,
    load_reviews,
    apply_finding_reviews,
)


COMPARISON_VERSION = "1.0.0"

MIN_OPPORTUNITIES = 2
MAX_OPPORTUNITIES = 4


# =========================================
# OPPORTUNITY VALIDATION
# =========================================

def validate_job_ids(job_ids):

    if not isinstance(job_ids, (list, tuple)):
        raise JobcatError(
            "Select opportunities to compare."
        )

    validated = []

    for value in job_ids:

        text = str(value).strip()

        if (
            not text
            or not text.isascii()
            or not text.isdecimal()
            or len(text) > 18
            or int(text) <= 0
        ):
            raise JobcatError(
                "Invalid opportunity identifier."
            )

        job_id = int(text)

        if job_id not in validated:
            validated.append(job_id)

    if not (
        MIN_OPPORTUNITIES
        <= len(validated)
        <= MAX_OPPORTUNITIES
    ):
        raise JobcatError(
            "Select between two and four "
            "different opportunities."
        )

    return validated


# =========================================
# DATABASE ACCESS
# =========================================

def get_comparable_opportunities():

    with database() as conn:

        rows = conn.execute(
            """
            SELECT
                id,
                title,
                company,
                location,
                remote
            FROM jobs
            ORDER BY id DESC
            """
        ).fetchall()

    return [dict(row) for row in rows]


def load_opportunities(job_ids):

    job_ids = validate_job_ids(job_ids)

    parameters = [*job_ids, *([None] * (MAX_OPPORTUNITIES - len(job_ids)))]

    with database() as conn:

        rows = conn.execute(
            """
            SELECT
                j.*,
                d.salary_min AS listed_salary_min,
                d.salary_max AS listed_salary_max,
                d.currency AS listed_currency
            FROM jobs j

            LEFT JOIN job_details d
                ON d.job_id = j.id

            WHERE j.id IN (?, ?, ?, ?)
            """,
            parameters,
        ).fetchall()

    records = {
        row["id"]: dict(row)
        for row in rows
    }

    if len(records) != len(job_ids):

        raise JobcatError(
            "One or more selected opportunities "
            "could not be found."
        )

    return [
        records[job_id]
        for job_id in job_ids
    ]


# =========================================
# COMPENSATION NORMALIZATION
# =========================================

def normalize_amount(value):

    if value is None or value == "":
        return None

    try:
        amount = Decimal(str(value))

    except (
        InvalidOperation,
        ValueError,
        TypeError,
    ):
        return None

    if not amount.is_finite():
        return None

    if amount < 0:
        return None

    return amount


def build_compensation(job):

    minimum = normalize_amount(
        job.get("listed_salary_min")
    )

    maximum = normalize_amount(
        job.get("listed_salary_max")
    )

    currency = (
        job.get("listed_currency") or ""
    ).strip().upper()

    if (
        minimum is not None
        and maximum is not None
        and minimum > maximum
    ):
        return {
            "status": "invalid_range",
            "minimum": None,
            "maximum": None,
            "currency": currency,
            "pay_period": "unknown",
            "display": "Review salary data",
        }

    if minimum is None and maximum is None:

        return {
            "status": "unknown",
            "minimum": None,
            "maximum": None,
            "currency": currency,
            "pay_period": "unknown",
            "display": "Not recorded",
        }

    if minimum is not None and maximum is not None:

        display = (
            f"{minimum:,.2f} – "
            f"{maximum:,.2f}"
        )

    elif minimum is not None:

        display = f"From {minimum:,.2f}"

    else:

        display = f"Up to {maximum:,.2f}"

    if currency:
        display = f"{currency} {display}"

    return {
        "status": "recorded",
        "minimum": (
            str(minimum)
            if minimum is not None
            else None
        ),
        "maximum": (
            str(maximum)
            if maximum is not None
            else None
        ),
        "currency": currency,
        "pay_period": "unknown",
        "display": display,
    }


# =========================================
# LISTING INTELLIGENCE
# =========================================

def build_listing_intelligence(job):

    try:

        report = analyze_job(
            job.get("description") or ""
        )

    except ValueError as error:

        raise JobcatError(
            str(error)
        ) from error

    investigation = get_current_investigation(
        job["id"],
        report,
    )

    reviews = {}

    if investigation:

        reviews = load_reviews(
            investigation["id"]
        )

    report = apply_finding_reviews(
        report,
        reviews,
    )

    available = (
        report["analysis_status"]
        == "analyzed"
    )

    information = {
        item["id"]: item
        for item in report["information"]
    }

    positive_signals = {
        item["rule_id"]: item
        for item in report["positive_signals"]
    }

    return {
        "available": available,
        "report": report,
        "information": information,
        "positive_signals": positive_signals,
        "investigation_saved": bool(
            investigation
        ),
    }


# =========================================
# WORK ARRANGEMENT
# =========================================

def build_work_arrangement(job):

    if job.get("remote"):

        return {
            "status": "remote_marked",
            "display": "Marked remote",
        }

    location = (
        job.get("location") or ""
    ).strip()

    return {
        "status": "not_confirmed",
        "display": (
            location
            if location
            else "Not recorded"
        ),
    }


# =========================================
# OPPORTUNITY PROFILE
# =========================================

def build_opportunity_profile(job):

    intelligence = build_listing_intelligence(
        job
    )

    report = intelligence["report"]

    available = intelligence["available"]

    summary = report["summary"]

    reviews = report["review_summary"]

    return {
        "id": job["id"],

        "title": job["title"],

        "company": job["company"],

        "location": (
            job.get("location")
            or "Not recorded"
        ),

        "compensation": build_compensation(job),

        "work_arrangement": (
            build_work_arrangement(job)
        ),

        "analysis_available": available,

        "investigation_saved": (
            intelligence["investigation_saved"]
        ),

        "high_priority": (
            summary["high"]
            if available else None
        ),

        "moderate_priority": (
            summary["moderate"]
            if available else None
        ),

        "low_priority": (
            summary["low"]
            if available else None
        ),

        "other_concerns": (
            summary["moderate"]
            + summary["low"]
            if available else None
        ),

        "positive_count": (
            summary["positive_signals"]
            if available else None
        ),

        "information_gaps": (
            summary["information_not_detected"]
            if available else None
        ),

        "confirmed_concerns": (
            reviews["confirmed"]
            if available else None
        ),

        "dismissed_concerns": (
            reviews["dismissed"]
            if available else None
        ),

        "pending_reviews": (
            reviews["unreviewed"]
            if available else None
        ),

        "information": intelligence["information"],

        "positive_signals": (
            intelligence["positive_signals"]
        ),

        "findings": report["findings"],

        "questions": report["questions"],

        "rules_version": report["version"],
    }


# =========================================
# COMPARISON CELLS
# =========================================

def numeric_cell(value):

    if value is None:

        return {
            "display": "Unknown",
            "status": "unknown",
        }

    return {
        "display": str(value),
        "status": "recorded",
    }


def text_cell(value):

    return {
        "display": value or "Unknown",
        "status": (
            "recorded"
            if value
            else "unknown"
        ),
    }


def information_cell(profile, key):

    if not profile["analysis_available"]:

        return {
            "display": "Unknown",
            "status": "unknown",
        }

    item = profile["information"].get(key)

    if not item:

        return {
            "display": "Unknown",
            "status": "unknown",
        }

    mentioned = (
        item["status"] == "mentioned"
    )

    return {
        "display": (
            "Mention detected"
            if mentioned
            else "Not detected"
        ),
        "status": (
            "mentioned"
            if mentioned
            else "unknown"
        ),
    }


def positive_cell(profile, key):

    if not profile["analysis_available"]:

        return {
            "display": "Unknown",
            "status": "unknown",
        }

    detected = (
        key in profile["positive_signals"]
    )

    return {
        "display": (
            "Mention detected"
            if detected
            else "Not detected"
        ),
        "status": (
            "mentioned"
            if detected
            else "unknown"
        ),
    }


# =========================================
# COMPARISON MATRIX
# =========================================

def build_comparison_matrix(profiles):

    groups = []

    groups.append({
        "title": "Employment details",

        "rows": [

            {
                "label": "Recorded compensation",
                "cells": [
                    text_cell(
                        profile["compensation"]["display"]
                    )
                    for profile in profiles
                ],
            },

            {
                "label": "Pay period",
                "cells": [
                    text_cell(
                        profile["compensation"]["pay_period"]
                    )
                    for profile in profiles
                ],
            },

            {
                "label": "Work arrangement",
                "cells": [
                    text_cell(
                        profile["work_arrangement"]["display"]
                    )
                    for profile in profiles
                ],
            },

            {
                "label": "Location",
                "cells": [
                    text_cell(profile["location"])
                    for profile in profiles
                ],
            },

        ],
    })

    groups.append({
        "title": "Recruitment intelligence",

        "rows": [

            {
                "label": "High-priority signals",
                "cells": [
                    numeric_cell(
                        profile["high_priority"]
                    )
                    for profile in profiles
                ],
            },

            {
                "label": "Other detected concerns",
                "cells": [
                    numeric_cell(
                        profile["other_concerns"]
                    )
                    for profile in profiles
                ],
            },

            {
                "label": "Information gaps",
                "cells": [
                    numeric_cell(
                        profile["information_gaps"]
                    )
                    for profile in profiles
                ],
            },

            {
                "label": "Positive mentions",
                "cells": [
                    numeric_cell(
                        profile["positive_count"]
                    )
                    for profile in profiles
                ],
            },

        ],
    })

    groups.append({
        "title": "Human investigation",

        "rows": [

            {
                "label": "Confirmed concerns",
                "cells": [
                    numeric_cell(
                        profile["confirmed_concerns"]
                    )
                    for profile in profiles
                ],
            },

            {
                "label": "Dismissed concerns",
                "cells": [
                    numeric_cell(
                        profile["dismissed_concerns"]
                    )
                    for profile in profiles
                ],
            },

            {
                "label": "Pending reviews",
                "cells": [
                    numeric_cell(
                        profile["pending_reviews"]
                    )
                    for profile in profiles
                ],
            },

            {
                "label": "Saved investigation",
                "cells": [
                    text_cell(
                        "Saved"
                        if profile["investigation_saved"]
                        else "Not saved"
                    )
                    for profile in profiles
                ],
            },

        ],
    })

    information_fields = (
        ("compensation", "Compensation language"),
        ("working_hours", "Working hours"),
        ("employment_type", "Employment type"),
        ("work_arrangement", "Work arrangement"),
        ("benefits", "Benefits"),
        ("responsibilities", "Responsibilities"),
    )

    groups.append({
        "title": "Listing transparency",

        "rows": [
            {
                "label": label,

                "cells": [
                    information_cell(
                        profile,
                        key,
                    )
                    for profile in profiles
                ],
            }
            for key, label in information_fields
        ],
    })

    benefit_fields = (
        ("flexibility", "Flexible schedule"),
        ("paid_leave", "Paid leave"),
        ("health_benefits", "Health insurance"),
        (
            "professional_development",
            "Professional development",
        ),
        ("retirement", "Retirement benefits"),
        ("accessibility", "Recruitment accommodations"),
    )

    groups.append({
        "title": "Employment benefits",

        "rows": [
            {
                "label": label,

                "cells": [
                    positive_cell(
                        profile,
                        key,
                    )
                    for profile in profiles
                ],
            }
            for key, label in benefit_fields
        ],
    })

    return groups


# =========================================
# DECISION CONSIDERATIONS
# =========================================

def build_decision_considerations(profiles):

    considerations = []

    for profile in profiles:

        name = (
            f"{profile['title']} "
            f"at {profile['company']}"
        )

        if not profile["analysis_available"]:

            considerations.append({
                "job_id": profile["id"],
                "category": "Missing evidence",
                "text": (
                    f"{name} has insufficient "
                    "description text for analysis."
                ),
            })

            continue

        if profile["high_priority"]:

            considerations.append({
                "job_id": profile["id"],
                "category": "Recruitment safety",
                "text": (
                    f"{name} contains "
                    f"{profile['high_priority']} "
                    "high-priority text signal(s). "
                    "Review the supporting evidence."
                ),
            })

        if profile["confirmed_concerns"]:

            considerations.append({
                "job_id": profile["id"],
                "category": "Personal investigation",
                "text": (
                    f"You identified "
                    f"{profile['confirmed_concerns']} "
                    f"relevant concern(s) for {name}."
                ),
            })

        if profile["pending_reviews"]:

            considerations.append({
                "job_id": profile["id"],
                "category": "Pending review",
                "text": (
                    f"{name} has "
                    f"{profile['pending_reviews']} "
                    "finding(s) awaiting review."
                ),
            })

        if profile["information_gaps"]:

            considerations.append({
                "job_id": profile["id"],
                "category": "Information gaps",
                "text": (
                    f"{name} has "
                    f"{profile['information_gaps']} "
                    "information categories not detected "
                    "by the current rules."
                ),
            })

    considerations.append({
        "job_id": None,
        "category": "Compensation comparability",
        "text": (
            "Recorded compensation amounts are displayed "
            "without ranking. Confirm currency, pay period, "
            "base pay, working hours and compensation "
            "structure before comparing financial value."
        ),
    })

    return considerations


# =========================================
# EMPLOYER QUESTIONS
# =========================================

def build_comparison_questions(profiles):

    questions = {}

    for profile in profiles:

        for question in profile["questions"]:

            text = question["text"]

            key = text.strip().casefold()

            if key not in questions:

                questions[key] = {
                    "text": text,
                    "category": question["category"],
                    "opportunities": [],
                }

            opportunity = {
                "id": profile["id"],
                "title": profile["title"],
                "company": profile["company"],
            }

            if opportunity not in questions[key]["opportunities"]:

                questions[key]["opportunities"].append(
                    opportunity
                )

    return list(questions.values())


# =========================================
# MAIN COMPARISON ENGINE
# =========================================

def compare_opportunities(job_ids):

    jobs = load_opportunities(job_ids)

    profiles = [
        build_opportunity_profile(job)
        for job in jobs
    ]

    return {
        "version": COMPARISON_VERSION,

        "opportunity_count": len(profiles),

        "opportunities": profiles,

        "matrix": build_comparison_matrix(
            profiles
        ),

        "considerations": (
            build_decision_considerations(
                profiles
            )
        ),

        "questions": build_comparison_questions(
            profiles
        ),

        "methodology": (
            "Side-by-side comparison of recorded "
            "employment information, deterministic "
            "listing signals and user-reviewed findings."
        ),

        "ranking_generated": False,

        "independently_verified": False,

        "human_decision_required": True,
    }
