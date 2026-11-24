"""Application draft creation and local editing helpers."""

import json
import sqlite3
from pathlib import Path

from .cover_letter import generate_cover_letter
from .database import database
from .jobs import JobcatError, get_job
from .resume import get_resume, tailor_resume

MAX_DRAFT_BYTES = 1024 * 1024


def _read_draft(path: Path | None, generated: str, label: str) -> str:
    if path is None:
        return generated
    if not path.is_file():
        raise JobcatError(f"{label} draft is not a regular file: {path}")
    if path.stat().st_size > MAX_DRAFT_BYTES:
        raise JobcatError(f"{label} draft exceeds the {MAX_DRAFT_BYTES}-byte size limit.")
    try:
        content = path.read_text(encoding="utf-8")
    except UnicodeDecodeError as exc:
        raise JobcatError(f"{label} draft must be UTF-8 text.") from exc
    if not content.strip():
        raise JobcatError(f"{label} draft is empty.")
    return content


def prepare_application(
    job_id: int,
    *,
    resume_id: int | None = None,
    answers: dict[str, str] | None = None,
    resume_draft: Path | None = None,
    cover_letter_draft: Path | None = None,
) -> sqlite3.Row:
    job = get_job(job_id)
    resume = get_resume(resume_id)
    tailored = _read_draft(
        resume_draft,
        tailor_resume(job, resume["content"]),
        "Resume",
    )
    letter = _read_draft(
        cover_letter_draft,
        generate_cover_letter(job, resume["content"]),
        "Cover letter",
    )
    answers_json = json.dumps(answers or {}, ensure_ascii=False, sort_keys=True)
    with database() as conn:
        existing = conn.execute(
            "SELECT status FROM applications WHERE job_id = ?", (job_id,)
        ).fetchone()
        if existing and existing["status"] in {"submitted", "interview", "rejected", "withdrawn"}:
            raise JobcatError(
                "This application has a recorded outcome; delete the tracking record "
                "before replacing its draft."
            )
        conn.execute(
            """INSERT INTO applications
               (job_id, resume_id, status, tailored_resume, cover_letter, answers, updated_at)
               VALUES (?, ?, 'prepared', ?, ?, ?, CURRENT_TIMESTAMP)
               ON CONFLICT(job_id) DO UPDATE SET
                   resume_id = excluded.resume_id,
                   status = 'prepared',
                   tailored_resume = excluded.tailored_resume,
                   cover_letter = excluded.cover_letter,
                   answers = excluded.answers,
                   updated_at = CURRENT_TIMESTAMP""",
            (job_id, resume["id"], tailored, letter, answers_json),
        )
        row = conn.execute("SELECT * FROM applications WHERE job_id = ?", (job_id,)).fetchone()
    return row


def get_application(job_id: int) -> sqlite3.Row:
    with database() as conn:
        row = conn.execute(
            "SELECT * FROM applications WHERE job_id = ?", (job_id,)
        ).fetchone()
    if row is None:
        raise JobcatError(f"No application draft for job {job_id}. Run 'jobcat prepare {job_id}' first.")
    return row


def export_drafts(application: sqlite3.Row, directory: Path) -> tuple[Path, Path]:
    directory.mkdir(parents=True, exist_ok=True)
    resume_path = directory / f"jobcat-{application['job_id']}-resume.txt"
    letter_path = directory / f"jobcat-{application['job_id']}-cover-letter.txt"
    if resume_path.exists() or letter_path.exists():
        raise JobcatError(
            f"Draft export files already exist in {directory}; choose an empty export directory."
        )
    created: list[Path] = []
    for path, content in (
        (resume_path, application["tailored_resume"]),
        (letter_path, application["cover_letter"]),
    ):
        try:
            with path.open("x", encoding="utf-8") as file:
                file.write(content)
            created.append(path)
        except FileExistsError as exc:
            for created_path in created:
                created_path.unlink(missing_ok=True)
            raise JobcatError(
                f"Refusing to overwrite {path}; choose an empty export directory."
            ) from exc
        except OSError:
            for created_path in created:
                created_path.unlink(missing_ok=True)
            raise
    return resume_path, letter_path
