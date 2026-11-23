"""Local resume import and fact-preserving tailoring."""

import re
import sqlite3
from pathlib import Path

from .database import database
from .jobs import JobcatError
from .matching import match_job, terms

MAX_RESUME_BYTES = 1024 * 1024
_BULLET = re.compile(r"^\s*(?:[-*]|\d+[.)])\s+")


def import_resume(path: Path) -> int:
    if not path.is_file():
        raise JobcatError(f"Resume file does not exist or is not a regular file: {path}")
    if path.stat().st_size > MAX_RESUME_BYTES:
        raise JobcatError(f"Resume exceeds the {MAX_RESUME_BYTES}-byte size limit.")
    try:
        content = path.read_text(encoding="utf-8")
    except UnicodeDecodeError as exc:
        raise JobcatError("Resume must be a UTF-8 text file.") from exc
    if not content.strip():
        raise JobcatError("Resume file is empty.")
    with database() as conn:
        cursor = conn.execute(
            "INSERT INTO resumes (name, content) VALUES (?, ?)",
            (path.name, content),
        )
        return int(cursor.lastrowid)


def list_resumes() -> list[sqlite3.Row]:
    with database() as conn:
        return list(conn.execute("SELECT id, name, created_at FROM resumes ORDER BY id DESC"))


def get_resume(resume_id: int | None = None) -> sqlite3.Row:
    with database() as conn:
        if resume_id is None:
            row = conn.execute("SELECT * FROM resumes ORDER BY id DESC LIMIT 1").fetchone()
        else:
            row = conn.execute("SELECT * FROM resumes WHERE id = ?", (resume_id,)).fetchone()
    if row is None:
        raise JobcatError("No imported resume found. Import one with 'jobcat resume import <file>'.")
    return row


def tailor_resume(job: object, content: str) -> str:
    """Promote matching existing bullet points without changing their wording."""
    result = match_job(job, content)
    keywords = set(result.matching_skills)
    lines = content.splitlines()
    output: list[str] = []
    bullets: list[str] = []

    def flush_bullets() -> None:
        if bullets:
            output.extend(sorted(
                bullets,
                key=lambda line: -len(keywords & set(terms(line))),
            ))
            bullets.clear()

    for line in lines:
        if _BULLET.match(line):
            bullets.append(line)
        else:
            flush_bullets()
            output.append(line)
    flush_bullets()
    return "\n".join(output)
