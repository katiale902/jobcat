
"""Evidence-based job listing intelligence.

Findings are heuristic signals, not verified facts
about an employer or predictions of workplace quality.
"""

import hashlib
import re

from .detective_rules import (
    RULES_VERSION,
    DETECTIVE_RULES,
    POSITIVE_RULES,
    INFORMATION_RULES,
)


MAX_DESCRIPTION_LENGTH = 1024 * 1024
MAX_EXCERPTS = 3

SEVERITY_ORDER = {
    "high": 0,
    "moderate": 1,
    "low": 2,
}


NEGATION_PATTERN = re.compile(
    r"\b(?:no|never|not|without|do not|does not|"
    r"will not|won't|not required)\b",
    re.IGNORECASE,
)


def normalize_description(description):

    if not isinstance(description, str):
        raise ValueError(
            "Job description must be text."
        )

    if len(description) > MAX_DESCRIPTION_LENGTH:
        raise ValueError(
            "Job description exceeds the analysis limit."
        )

    return (
        description
        .replace("\r\n", "\n")
        .replace("\r", "\n")
        .strip()
    )


def extract_excerpt(text, start, end):

    left = max(0, start - 100)
    right = min(len(text), end + 100)

    return text[left:right].strip()


def is_negated(text, start, end):

    before = text[max(0, start - 80):start]

    # Negation only counts in the same clause, so "No interview needed,
    # just pay a fee" is not read as "no fee".
    before = re.split(
        r"[.!?;:,\n]|\b(?:but|just|then|and|so)\b",
        before,
        flags=re.IGNORECASE,
    )[-1]

    # ...and only when it is close to the match ("never ask you to pay").
    before = " ".join(before.split()[-5:])

    after = text[end:min(len(text), end + 40)]

    after = re.split(
        r"[.!?;\n]",
        after,
    )[0]

    return bool(
        NEGATION_PATTERN.search(before)
        or re.search(
            r"\b(?:is|are)?\s*not required\b",
            after,
            re.IGNORECASE,
        )
    )


def find_matches(
    text,
    patterns,
    exclude_negated=True,
):

    matches = []
    seen = set()

    for pattern in patterns:

        for match in re.finditer(
            pattern,
            text,
            re.IGNORECASE,
        ):

            start, end = match.span()

            if exclude_negated and is_negated(
                text,
                start,
                end,
            ):
                continue

            position = (start, end)

            if position in seen:
                continue

            seen.add(position)

            matches.append({
                "matched_text": match.group(0),
                "excerpt": extract_excerpt(
                    text,
                    start,
                    end,
                ),
                "start": start,
                "end": end,
            })

    matches.sort(
        key=lambda item: item["start"]
    )

    return matches[:MAX_EXCERPTS]


def analyze_warning_signs(text):

    findings = []

    for rule in DETECTIVE_RULES:

        evidence = find_matches(
            text,
            rule["patterns"],
        )

        if not evidence:
            continue

        findings.append({
            "rule_id": rule["id"],
            "kind": rule["kind"],
            "category": rule["category"],
            "title": rule["title"],
            "severity": rule["severity"],
            "explanation": rule["explanation"],
            "recommendation": rule["recommendation"],
            "evidence": evidence,
            "status": "unreviewed",
            "verification": "not_verified",
        })

    findings.sort(
        key=lambda item: (
            SEVERITY_ORDER[item["severity"]],
            item["category"],
            item["title"],
        )
    )

    return findings


def analyze_positive_signals(text):

    signals = []

    for rule in POSITIVE_RULES:

        evidence = find_matches(
            text,
            rule["patterns"],
        )

        if not evidence:
            continue

        signals.append({
            "rule_id": rule["id"],
            "title": rule["title"],
            "evidence": evidence,
            "verification": "not_verified",
        })

    return signals


def analyze_information(text):

    information = []

    for key, rule in INFORMATION_RULES.items():

        evidence = find_matches(
            text,
            rule["patterns"],
        )

        information.append({
            "id": key,
            "title": rule["title"],
            "status": (
                "mentioned"
                if evidence
                else "not_detected"
            ),
            "evidence": evidence,
            "question": rule["question"],
        })

    return information


def build_questions(findings, information):

    questions = []
    seen = set()

    for item in information:

        if item["status"] != "not_detected":
            continue

        question = item["question"]

        if question not in seen:

            seen.add(question)

            questions.append({
                "category": item["title"],
                "text": question,
                "priority": "clarification",
            })

    for finding in findings:

        recommendation = finding["recommendation"]

        if recommendation not in seen:

            seen.add(recommendation)

            questions.append({
                "category": finding["category"],
                "text": recommendation,
                "priority": finding["severity"],
            })

    return questions


def analyze_job(description):

    text = normalize_description(description)

    source_hash = hashlib.sha256(
        text.encode("utf-8")
    ).hexdigest()

    if not text:

        return {
            "version": RULES_VERSION,
            "source_hash": source_hash,
            "analysis_status": "insufficient_information",
            "findings": [],
            "positive_signals": [],
            "information": [],
            "questions": [],
            "summary": {
                "high": 0,
                "moderate": 0,
                "low": 0,
                "total_findings": 0,
                "positive_signals": 0,
                "information_mentioned": 0,
                "information_not_detected": 0,
            },
            "review_required": True,
        }

    findings = analyze_warning_signs(text)

    positive_signals = analyze_positive_signals(text)

    information = analyze_information(text)

    questions = build_questions(
        findings,
        information,
    )

    severity_counts = {
        "high": 0,
        "moderate": 0,
        "low": 0,
    }

    for finding in findings:

        severity_counts[
            finding["severity"]
        ] += 1

    return {
        "version": RULES_VERSION,

        "source_hash": source_hash,

        "analysis_status": "analyzed",

        "findings": findings,

        "positive_signals": positive_signals,

        "information": information,

        "questions": questions,

        "summary": {
            **severity_counts,

            "total_findings": len(findings),

            "positive_signals": len(
                positive_signals
            ),

            "information_mentioned": sum(
                item["status"] == "mentioned"
                for item in information
            ),

            "information_not_detected": sum(
                item["status"] == "not_detected"
                for item in information
            ),
        },

        "review_required": True,

        "independently_verified": False,

        "methodology": (
            "Deterministic text analysis using "
            "versioned listing rules."
        ),
    }
