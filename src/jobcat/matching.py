"""Transparent, estimate-only keyword matching."""

import re
from dataclasses import dataclass

from .jobs import JobcatError

STOP_WORDS = {
    "about", "able", "across", "after", "also", "and", "any", "are", "as",
    "at", "be", "because", "been", "before", "being", "but", "by", "can",
    "candidate", "company", "could", "day", "do", "does", "during", "each",
    "either", "employer", "etc", "experience", "for", "from", "get", "good",
    "great", "have", "he", "her", "here", "him", "his", "how", "if", "in",
    "include", "including", "into", "is", "it", "its", "job", "join", "just",
    "level", "may", "more", "most", "must", "new", "not", "of", "on", "one",
    "or", "our", "out", "over", "per", "please", "role", "same", "she",
    "should", "so", "some", "such", "team", "than", "that", "the", "their",
    "them", "there", "these", "they", "this", "those", "through", "to", "under",
    "up", "us", "use", "using", "various", "very", "want", "was", "we", "well",
    "were", "what", "when", "where", "which", "who", "will", "with", "work",
    "working", "would", "you", "your",
}


@dataclass(frozen=True)
class AnalysisRules:
    version: str = "keyword-coverage-v1"
    stop_words: frozenset[str] = frozenset(STOP_WORDS)


DEFAULT_RULES = AnalysisRules()


def terms(text: str, rules: AnalysisRules = DEFAULT_RULES) -> list[str]:
    words = re.findall(r"[a-zA-Z][a-zA-Z0-9+#.-]{1,}", text.lower())
    return list(
        dict.fromkeys(
            word.strip(".-") for word in words if word not in rules.stop_words
        )
    )


@dataclass(frozen=True)
class MatchResult:
    score: int
    matching_skills: list[str]
    missing_qualifications: list[str]
    relevant_experience: list[str]
    explanation: str
    algorithm_version: str = "keyword-coverage-v1"


def match_job(
    job: object, resume_text: str, rules: AnalysisRules = DEFAULT_RULES
) -> MatchResult:
    try:
        description = job["description"]
        title = job["title"]
    except (TypeError, KeyError, IndexError):
        description = getattr(job, "description", "")
        title = getattr(job, "title", "")
    description = description or ""
    title = title or ""
    requirements = terms(f"{title} {description}", rules)
    if not requirements:
        raise JobcatError("This job has no usable title or description to compare.")
    resume_terms = set(terms(resume_text, rules))
    matching = [term for term in requirements if term in resume_terms]
    missing = [term for term in requirements if term not in resume_terms]
    score = round(100 * len(matching) / len(requirements))
    relevant = [
        line.strip()[:240]
        for line in resume_text.splitlines()
        if line.strip() and any(term in set(terms(line, rules)) for term in matching)
    ][:10]
    explanation = (
        f"Estimated keyword coverage: {len(matching)} of {len(requirements)} "
        "distinct role terms also appear in the resume. This is a transparent "
        "keyword estimate, not a hiring prediction or qualification verification."
    )
    return MatchResult(score, matching, missing, relevant, explanation, rules.version)
