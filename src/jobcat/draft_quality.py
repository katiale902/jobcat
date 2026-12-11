"""Deterministic draft review; neither an ATS simulator nor a truth verifier."""
import re
from .matching import match_job, terms
from .jobs import JobcatError

def review_draft(job, source, resume, letter):
    source_terms = set(terms(source or ""))
    draft_terms = set(terms(resume or ""))
    novel = sorted(draft_terms - source_terms)[:30] if source else []
    issues = []
    if not source:
        issues.append("Original resume unavailable; evidence comparison not performed.")
    if re.search(r"\[[^\]\n]{1,200}\]", (resume or "")+"\n"+(letter or "")):
        issues.append("Possible unfilled bracketed placeholders; inspect before sending.")
    if "\ufffd" in (resume or "") or "\x00" in (resume or ""):
        issues.append("Replacement or null characters in draft text; inspect text extraction.")
    if not re.search(r"[\w.+-]+@[\w.-]+\.[a-zA-Z]{2,}", resume or ""):
        issues.append("No email-shaped text detected in resume; confirm contact details.")
    if novel:
        issues.append("Some draft terms are absent from the original resume; verify claims, not just wording.")
    try:
        original = match_job(job, source).score if source else None
        tailored = match_job(job, resume).score if resume else None
    except JobcatError:
        original = tailored = None
    return {"issues":issues,"new_terms":novel,"source_coverage":original,
            "draft_coverage":tailored,"source_available":bool(source)}
