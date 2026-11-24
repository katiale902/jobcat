"""A local, non-AI cover-letter draft built only from resume/job facts."""

from .matching import match_job


def generate_cover_letter(job: object, resume_text: str) -> str:
    result = match_job(job, resume_text)
    try:
        company, title = job["company"], job["title"]
    except (TypeError, KeyError, IndexError):
        company = getattr(job, "company", "the company")
        title = getattr(job, "title", "the role")
    skills = ", ".join(result.matching_skills[:5]) or "[add relevant skills from your experience]"
    return (
        f"Dear {company} hiring team,\n\n"
        f"I am writing to express my interest in the {title} position at {company}. "
        f"My resume mentions {skills}, which appear relevant to the role. "
        "I would welcome the opportunity to discuss how my experience aligns "
        "with the role's requirements.\n\n"
        "[Add a specific, truthful example from your experience before sending.]\n\n"
        "Thank you for your consideration.\n\n"
        "Sincerely,\n"
        "[Your name]\n"
    )
