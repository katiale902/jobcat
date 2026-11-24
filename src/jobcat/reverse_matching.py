
"""Explainable personal compatibility analysis.

Professional qualifications and personal preferences
are evaluated independently.
"""

from .career_preferences import validate_preferences

from .preference_catalog import (
    WORK_ARRANGEMENTS,
    EMPLOYMENT_TYPES,
    PRIORITIES,
    DEALBREAKERS,
)


REVERSE_MATCH_VERSION = "1.0.0"


def finding(
    criterion,
    label,
    status,
    explanation,
    importance="preferred",
    evidence=None,
):

    return {
        "criterion": criterion,
        "label": label,
        "status": status,
        "explanation": explanation,
        "importance": importance,
        "evidence": evidence or [],
    }


def valid_amount(value):

    return (
        isinstance(value, int)
        and not isinstance(value, bool)
        and value >= 0
    )


# =========================================
# COMPENSATION
# =========================================

def evaluate_salary(preferences, facts):

    minimum = preferences["minimum_salary"]

    if minimum is None:
        return None

    importance = preferences["salary_level"]

    def result(status, explanation):

        return finding(
            "salary",
            "Annual base salary",
            status,
            explanation,
            importance,
        )

    low = facts.get("salary_min")
    high = facts.get("salary_max")

    currency = facts.get("currency")

    if not currency:
        return result(
            "unknown",
            "The compensation currency is unknown.",
        )

    if currency != preferences["currency"]:
        return result(
            "unknown",
            "Compensation uses a different currency. "
            "No automatic currency conversion was applied.",
        )

    if (
        facts.get("salary_period") != "annual"
        or facts.get("salary_basis") != "base"
    ):
        return result(
            "unknown",
            "Annual base compensation has not "
            "been established.",
        )

    if low is not None and not valid_amount(low):
        return result(
            "unknown",
            "The minimum salary is invalid.",
        )

    if high is not None and not valid_amount(high):
        return result(
            "unknown",
            "The maximum salary is invalid.",
        )

    if (
        low is not None
        and high is not None
        and low > high
    ):
        return result(
            "unknown",
            "The reported salary range is inconsistent.",
        )

    if high is not None and high < minimum:
        return result(
            "conflicts",
            "The reported maximum salary is below "
            "your desired minimum.",
        )

    if low is not None and low >= minimum:
        return result(
            "meets",
            "The reported minimum salary meets "
            "your compensation preference.",
        )

    if (
        low is not None
        and high is not None
        and low < minimum <= high
    ):
        return result(
            "partial",
            "The reported salary range overlaps "
            "your desired minimum.",
        )

    return result(
        "unknown",
        "The available compensation information "
        "does not establish compatibility.",
    )


# =========================================
# WORK ARRANGEMENT
# =========================================

def evaluate_arrangement(preferences, facts):

    desired = preferences["work_arrangement"]

    if desired == "any":
        return None

    actual = facts.get("work_arrangement")

    importance = preferences["arrangement_level"]

    if actual not in {
        "remote", "hybrid", "onsite"
    }:

        status = "unknown"

        explanation = (
            "The work arrangement has not "
            "been established."
        )

    elif actual == desired:

        status = "meets"

        explanation = (
            f"The reported arrangement is "
            f"{WORK_ARRANGEMENTS[actual]}."
        )

    else:

        status = "conflicts"

        explanation = (
            f"You prefer "
            f"{WORK_ARRANGEMENTS[desired]}, "
            f"but the reported arrangement is "
            f"{WORK_ARRANGEMENTS[actual]}."
        )

    return finding(
        "work_arrangement",
        "Work arrangement",
        status,
        explanation,
        importance,
    )


# =========================================
# WORKING HOURS
# =========================================

def evaluate_hours(preferences, facts):

    maximum = preferences["maximum_weekly_hours"]

    if maximum is None:
        return None

    hours = facts.get("weekly_hours")

    importance = preferences["hours_level"]

    if (
        not valid_amount(hours)
        or hours < 1
        or hours > 168
    ):

        status = "unknown"

        explanation = (
            "Expected weekly working hours "
            "have not been established."
        )

    elif hours <= maximum:

        status = "meets"

        explanation = (
            f"The reported {hours}-hour workweek "
            f"meets your preference."
        )

    else:

        status = "conflicts"

        explanation = (
            f"The reported {hours}-hour workweek "
            f"exceeds your {maximum}-hour limit."
        )

    return finding(
        "working_hours",
        "Weekly working hours",
        status,
        explanation,
        importance,
    )


# =========================================
# EMPLOYMENT TYPE
# =========================================

def evaluate_employment(preferences, facts):

    desired = preferences["employment_types"]

    if not desired:
        return None

    actual = facts.get("employment_type")

    importance = preferences["employment_level"]

    if (
        not isinstance(actual, str)
        or actual not in EMPLOYMENT_TYPES
    ):

        status = "unknown"

        explanation = (
            "The employment type has not "
            "been established."
        )

    elif actual in desired:

        status = "meets"

        explanation = (
            f"{EMPLOYMENT_TYPES[actual]} employment "
            f"matches your preferences."
        )

    else:

        status = "conflicts"

        explanation = (
            f"{EMPLOYMENT_TYPES[actual]} employment "
            f"is outside your selected preferences."
        )

    return finding(
        "employment_type",
        "Employment type",
        status,
        explanation,
        importance,
    )


# =========================================
# PROFESSIONAL PRIORITIES
# =========================================

def evaluate_priorities(preferences, facts):

    reported = facts.get("priorities") or {}

    if not isinstance(reported, dict):
        reported = {}

    results = []

    for priority in preferences["priorities"]:

        value = reported.get(priority)

        if value is True:

            status = "meets"

            explanation = (
                "Available information supports "
                "this priority."
            )

        elif value is False:

            status = "conflicts"

            explanation = (
                "Available information indicates "
                "this priority is not provided."
            )

        else:

            status = "unknown"

            explanation = (
                "This priority has not been "
                "established. Ask the employer."
            )

        results.append(
            finding(
                priority,
                PRIORITIES[priority],
                status,
                explanation,
            )
        )

    return results


# =========================================
# DEAL-BREAKER ANALYSIS
# =========================================

def evaluate_dealbreakers(
    preferences,
    detective_report=None,
):

    report = detective_report or {}

    warnings = {
        item["rule_id"]: item
        for item in report.get("findings", [])
    }

    information = {
        item["id"]: item
        for item in report.get("information", [])
    }

    results = []

    for rule_id in preferences["dealbreakers"]:

        warning = warnings.get(rule_id)

        if rule_id == "unclear_compensation":

            compensation = information.get(
                "compensation", {}
            )

            if (
                compensation.get("status")
                == "not_detected"
            ):

                results.append(
                    finding(
                        rule_id,
                        DEALBREAKERS[rule_id],
                        "needs_review",
                        "Compensation information was "
                        "not detected in the listing.",
                        "required",
                    )
                )

                continue

        if warning:

            review_status = warning.get("status")

            if review_status == "confirmed":

                status = "conflicts"

                explanation = (
                    "You confirmed this concern "
                    "in Job Detective."
                )

            elif review_status == "dismissed":

                status = "unknown"

                explanation = (
                    "The detected concern was dismissed. "
                    "Its absence is not independently "
                    "established."
                )

            else:

                status = "needs_review"

                explanation = (
                    "Job Detective detected a potential "
                    "conflict requiring your review."
                )

            results.append(
                finding(
                    rule_id,
                    DEALBREAKERS[rule_id],
                    status,
                    explanation,
                    "required",
                    warning.get("evidence", []),
                )
            )

        else:

            results.append(
                finding(
                    rule_id,
                    DEALBREAKERS[rule_id],
                    "unknown",
                    "No accepted evidence establishes "
                    "whether this condition is present.",
                    "required",
                )
            )

    return results


# =========================================
# COMPATIBILITY SUMMARY
# =========================================

def summarize_findings(findings):

    counts = {
        "meets": 0,
        "partial": 0,
        "conflicts": 0,
        "unknown": 0,
        "needs_review": 0,
    }

    required_conflicts = []
    required_unresolved = []

    for item in findings:

        counts[item["status"]] += 1

        if item["importance"] != "required":
            continue

        if item["status"] == "conflicts":
            required_conflicts.append(item)

        elif item["status"] in {
            "unknown",
            "partial",
            "needs_review",
        }:
            required_unresolved.append(item)

    if not findings:

        classification = "not_configured"

        label = "No preferences configured"

    elif required_conflicts:

        classification = "required_conflict"

        label = "Conflicts with a required condition"

    elif required_unresolved:

        classification = "required_unresolved"

        label = "Required conditions need clarification"

    elif counts["conflicts"]:

        classification = "mixed"

        label = "Some preferences conflict"

    elif (
        counts["unknown"]
        or counts["partial"]
        or counts["needs_review"]
    ):

        classification = "incomplete"

        label = "Compatibility remains incomplete"

    else:

        classification = "reported_alignment"

        label = "Reported conditions meet preferences"

    return {
        "total": len(findings),
        "counts": counts,
        "classification": classification,
        "label": label,
        "required_conflicts": required_conflicts,
        "required_unresolved": required_unresolved,
    }


# =========================================
# EMPLOYER QUESTIONS
# =========================================

def build_employer_questions(findings):

    questions = []

    for item in findings:

        if item["status"] not in {
            "unknown",
            "partial",
            "needs_review",
        }:
            continue

        questions.append({
            "criterion": item["criterion"],
            "importance": item["importance"],
            "question": (
                f"Could you clarify the conditions "
                f"regarding {item['label'].lower()}?"
            ),
        })

    questions.sort(
        key=lambda item: (
            item["importance"] != "required",
            item["criterion"],
        )
    )

    return questions


# =========================================
# MAIN REVERSE MATCHING ENGINE
# =========================================

def reverse_match(
    preferences,
    job_facts,
    detective_report=None,
):

    preferences = validate_preferences(
        preferences
    )

    facts = job_facts or {}

    findings = []

    evaluators = (
        evaluate_salary,
        evaluate_arrangement,
        evaluate_hours,
        evaluate_employment,
    )

    for evaluator in evaluators:

        result = evaluator(
            preferences,
            facts,
        )

        if result is not None:
            findings.append(result)

    findings.extend(
        evaluate_priorities(
            preferences,
            facts,
        )
    )

    findings.extend(
        evaluate_dealbreakers(
            preferences,
            detective_report,
        )
    )

    return {
        "version": REVERSE_MATCH_VERSION,
        "findings": findings,
        "summary": summarize_findings(findings),
        "questions": build_employer_questions(
            findings
        ),
        "independently_verified": False,
        "hiring_probability": None,
        "professional_match_evaluated": False,
        "methodology": (
            "Personal preferences compared with "
            "reported employment conditions and "
            "reviewed listing concerns."
        ),
    }
