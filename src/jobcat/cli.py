"""Command-line interface for Jobcat."""

import argparse
import builtins
import re
import sqlite3
import sys
import unicodedata
import webbrowser
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit

from . import __version__
from .approval import approve_application, confirm_submitted, review_application
from .applications import export_drafts, get_application, prepare_application
from .config import database_path
from .cover_letter import generate_cover_letter
from .database import database
from .jobs import (
    JobcatError,
    REMOTEOK_API_URL,
    add_job,
    add_source,
    delete_job,
    get_job,
    list_jobs,
    list_sources,
    remove_source,
    search_jobs,
)
from .matching import match_job
from .resume import get_resume, import_resume, list_resumes
from .tracker import (
    delete_application,
    list_applications,
    update_application,
)

_TERMINAL_ESCAPE = re.compile(r"\x1b(?:\[[0-?]*[ -/]*[@-~]|\][^\x07\x1b]*(?:\x07|\x1b\\)|.)")


def _terminal_safe(value: object) -> str:
    text = _TERMINAL_ESCAPE.sub("", str(value))
    return "".join(
        char for char in text
        if char in "\n\t" or not unicodedata.category(char).startswith("C")
    )


def print(*values, **kwargs):
    """Prevent untrusted listing text from controlling the terminal."""
    builtins.print(*(_terminal_safe(value) for value in values), **kwargs)


def _source_name(source: str) -> str:
    if source == REMOTEOK_API_URL:
        return "Remote OK (https://remoteok.com)"
    return source


def _show_job(job: object) -> None:
    print(f"Job {job['id']}: {job['title']} - {job['company']}")
    print(f"  Application URL: {job['url']}")
    print(f"  Source attribution: {_source_name(job['source'])}")
    if job["source_url"]:
        print(f"  Source listing: {job['source_url']}")
    print(f"  Location: {job['location'] or 'not specified'}")
    print(f"  Remote: {'yes' if job['remote'] else 'not specified'}")
    if job["country"]:
        print(f"  Country eligibility: {job['country']}")
    if job["experience"]:
        print(f"  Experience: {job['experience']}")
    if job["employment_type"]:
        print(f"  Employment: {job['employment_type']}")
    print(f"  Source: {job['source']}")
    if job["description"]:
        print(f"\n{job['description']}")


def _show_jobs(jobs: list) -> None:
    if not jobs:
        print("No matching jobs.")
        return
    for job in jobs:
        print(
            f"{job['id']}\t{job['title']}\t{job['company']}\t"
            f"{job['url']}\t{job['source_url'] or job['source']}\t"
            f"via {_source_name(job['source'])}"
        )


def _show_match(job: object, result: object) -> None:
    print(f"Estimated match: {result.score}%")
    print(result.explanation)
    print(f"Matching skills/terms: {', '.join(result.matching_skills) or 'none found'}")
    print(
        "Missing terms (not found in resume; not proof of missing qualification): "
        f"{', '.join(result.missing_qualifications) or 'none'}"
    )
    print("Relevant resume excerpts:")
    if result.relevant_experience:
        for excerpt in result.relevant_experience:
            print(f"  {excerpt}")
    else:
        print("  No matching resume lines found.")


def _answer_pairs(raw_answers: list[str]) -> dict[str, str]:
    answers: dict[str, str] = {}
    for item in raw_answers:
        question, separator, answer = item.partition("=")
        if not separator or not question.strip() or not answer.strip():
            raise JobcatError("Answers must use --answer 'question=your answer' with both values.")
        answers[question.strip()] = answer.strip()
    return answers


def _print_application(job: object, application: object, answers: dict[str, str]) -> None:
    print(f"Employer: {job['company']}")
    print(f"Job title: {job['title']}")
    print(f"Application URL: {job['url']}")
    print(f"Application destination host: {urlsplit(job['url']).hostname}")
    print(f"Source attribution: {_source_name(job['source'])}")
    if job["source_url"]:
        print(f"Source listing: {job['source_url']}")
    print(f"Draft status: {application['status']}")
    print("\n--- Tailored resume draft (based only on your imported resume) ---")
    print(application["tailored_resume"])
    print("--- Cover letter draft ---")
    print(application["cover_letter"])
    print("--- Proposed application answers ---")
    if answers:
        for question, answer in answers.items():
            print(f"{question}: {answer}")
    else:
        print("No answers proposed. Add your own with jobcat prepare --answer.")


def _setup(_args: argparse.Namespace) -> int:
    with database():
        pass
    print(f"Jobcat is ready. Local database: {database_path()}")
    print("Add a public, authorized HTTPS JSON feed with: jobcat sources add <url>")
    return 0


def _sources(args: argparse.Namespace) -> int:
    if args.sources_action == "add":
        add_source(args.url)
        print("Source saved. Jobcat will fetch it when you run 'jobcat search'.")
    elif args.sources_action == "list":
        sources = list_sources()
        if not sources:
            print("No sources configured. Add a public, authorized HTTPS JSON feed.")
        for source in sources:
            print(f"{source['id']}\t{source['url']}")
    else:
        remove_source(args.source_id)
        print(f"Removed source {args.source_id}.")
    return 0


def _jobs(args: argparse.Namespace) -> int:
    if args.jobs_action == "add":
        job_id, created = add_job(
            title=args.title,
            company=args.company,
            url=args.url,
            description=args.description,
            location=args.location,
            remote=args.remote,
            country=args.country,
            experience=args.experience,
            employment_type=args.employment_type,
        )
        print(f"{'Saved' if created else 'Already saved'} job {job_id}.")
    elif args.jobs_action == "list":
        _show_jobs(list_jobs())
    elif args.jobs_action == "show":
        _show_job(get_job(args.job_id))
    else:
        delete_job(args.job_id)
        print(f"Deleted job {args.job_id} and its application draft, if any.")
    return 0


def _search(args: argparse.Namespace) -> int:
    jobs = search_jobs(
        args.query or "",
        remote=args.remote,
        country=args.country or "",
        experience=args.experience or "",
        employment_type=args.employment_type or "",
    )
    _show_jobs(jobs)
    return 0


def _resume(args: argparse.Namespace) -> int:
    if args.resume_action == "import":
        resume_id = import_resume(Path(args.path).expanduser())
        print(f"Imported resume {resume_id}. Original file was not changed.")
    elif args.resume_action == "list":
        resumes = list_resumes()
        if not resumes:
            print("No resumes imported. Use 'jobcat resume import <file>'.")
        for resume in resumes:
            print(f"{resume['id']}\t{resume['name']}\t{resume['created_at']}")
    elif args.resume_action == "show":
        resume = get_resume(args.resume_id)
        print(resume["content"], end="" if resume["content"].endswith("\n") else "\n")
    else:
        application = prepare_application(
            args.job_id,
            resume_id=args.resume_id,
            answers=_answer_pairs(args.answer),
        )
        print(f"Prepared resume draft for job {args.job_id}; review it with 'jobcat review {args.job_id}'.")
        print(application["tailored_resume"])
    return 0


def _match(args: argparse.Namespace) -> int:
    job = get_job(args.job_id)
    resume = get_resume(args.resume_id)
    _show_match(job, match_job(job, resume["content"]))
    return 0


def _cover_letter(args: argparse.Namespace) -> int:
    job = get_job(args.job_id)
    resume = get_resume(args.resume_id)
    print(generate_cover_letter(job, resume["content"]), end="")
    return 0


def _prepare(args: argparse.Namespace) -> int:
    application = prepare_application(
        args.job_id,
        resume_id=args.resume_id,
        answers=_answer_pairs(args.answer),
        resume_draft=Path(args.resume_draft).expanduser() if args.resume_draft else None,
        cover_letter_draft=(
            Path(args.cover_letter_draft).expanduser() if args.cover_letter_draft else None
        ),
    )
    if args.export_dir:
        resume_path, letter_path = export_drafts(application, Path(args.export_dir).expanduser())
        print(f"Exported resume draft: {resume_path}")
        print(f"Exported cover-letter draft: {letter_path}")
        print("Edit these files, then use --resume-draft and --cover-letter-draft to save edits.")
    print(f"Prepared application draft for job {args.job_id}. No application was submitted.")
    return 0


def _review(args: argparse.Namespace) -> int:
    job, application, answers = review_application(args.job_id)
    _print_application(job, application, answers)
    if application["status"] != "prepared":
        print(f"\nThis draft is {application['status']}; prepare a new draft to review it again.")
        return 0
    response = input("\nApprove this exact draft for manual submission? Type APPROVE: ")
    if response != "APPROVE":
        print("Draft remains unapproved.")
        return 0
    approve_application(args.job_id)
    print("Draft approved. Jobcat has not submitted it; use 'jobcat apply' for manual submission.")
    return 0


def _apply(args: argparse.Namespace) -> int:
    job, application, answers = review_application(args.job_id)
    if application["status"] != "approved":
        raise JobcatError("Application is not approved. Review and approve it with 'jobcat review'.")
    _print_application(job, application, answers)
    response = input("\nType OPEN to open the official application page in your browser: ")
    if response != "OPEN":
        print("Application page was not opened. Draft remains approved and unsubmitted.")
        return 0
    opened = webbrowser.open(job["url"])
    if not opened:
        print(f"Could not open a browser. Open this official application URL manually: {job['url']}")
    else:
        print("Application page opened. Complete and submit it yourself in the employer's website.")
    submitted = input("Only after you submit it yourself, type SUBMITTED to update your tracker: ")
    if submitted != "SUBMITTED":
        print("No submission recorded. The draft remains approved.")
        return 0
    confirm_submitted(args.job_id)
    print("Recorded your confirmation that you submitted the application.")
    return 0


def _track(args: argparse.Namespace) -> int:
    if args.track_action == "list":
        applications = list_applications()
        if not applications:
            print("No application drafts to track.")
        for application in applications:
            follow_up = application["follow_up_date"] or "-"
            print(
                f"{application['job_id']}\t{application['title']}\t"
                f"{application['company']}\t{application['status']}\tfollow-up: {follow_up}"
            )
    elif args.track_action == "show":
        job, application, answers = review_application(args.job_id)
        _print_application(job, application, answers)
        if application["notes"]:
            print(f"Notes: {application['notes']}")
        if application["follow_up_date"]:
            print(f"Follow-up: {application['follow_up_date']}")
    elif args.track_action == "update":
        if args.follow_up_date:
            try:
                date.fromisoformat(args.follow_up_date)
            except ValueError as exc:
                raise JobcatError("Follow-up date must use YYYY-MM-DD.") from exc
        if args.status is None and args.follow_up_date is None and args.notes is None:
            raise JobcatError("Provide at least one of --status, --follow-up-date, or --notes.")
        update_application(
            args.job_id,
            status=args.status,
            follow_up_date=args.follow_up_date,
            notes=args.notes,
        )
        print(f"Updated tracking record for job {args.job_id}.")
    elif args.track_action == "delete":
        delete_application(args.job_id)
        print(f"Deleted tracking record for job {args.job_id}.")
    else:
        application = get_application(args.job_id)
        if application["status"] != "approved":
            raise JobcatError("Only an approved application can be confirmed as submitted.")
        response = input("Confirm you personally submitted this application? Type SUBMITTED: ")
        if response != "SUBMITTED":
            print("No submission recorded.")
            return 0
        confirm_submitted(args.job_id)
        print(f"Recorded your confirmation for job {args.job_id}.")
    return 0


def _stats(_args: argparse.Namespace) -> int:
    with database() as conn:
        job_count = conn.execute("SELECT COUNT(*) FROM jobs").fetchone()[0]
        resume_count = conn.execute("SELECT COUNT(*) FROM resumes").fetchone()[0]
        source_count = conn.execute("SELECT COUNT(*) FROM sources").fetchone()[0]
        statuses = dict(conn.execute(
            "SELECT status, COUNT(*) FROM applications GROUP BY status"
        ).fetchall())
    print(f"Saved jobs: {job_count}")
    print(f"Imported resumes: {resume_count}")
    print(f"Configured sources: {source_count}")
    for status in ("prepared", "approved", "submitted", "interview", "rejected", "withdrawn"):
        print(f"{status.title()}: {statuses.get(status, 0)}")
    return 0


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="jobcat",
        description="Find jobs. Prepare. Get hired. Your job search stays on your device.",
    )
    parser.add_argument("--version", action="version", version=f"jobcat {__version__}")
    commands = parser.add_subparsers(dest="command", required=True)

    setup_parser = commands.add_parser("setup", help="initialize the local database")
    setup_parser.set_defaults(handler=_setup)

    source_parser = commands.add_parser("sources", help="manage authorized JSON job feeds")
    source_commands = source_parser.add_subparsers(dest="sources_action", required=True)
    source_add = source_commands.add_parser(
        "add", help="add the Remote OK public API or an authorized HTTPS JSON feed"
    )
    source_add.add_argument("url", help="'remoteok' or a public HTTPS JSON feed URL")
    source_add.set_defaults(handler=_sources)
    source_list = source_commands.add_parser("list", help="list configured feeds")
    source_list.set_defaults(handler=_sources)
    source_remove = source_commands.add_parser("remove", help="remove a configured feed")
    source_remove.add_argument("source_id", type=int)
    source_remove.set_defaults(handler=_sources)

    job_parser = commands.add_parser("jobs", help="manage saved jobs")
    job_commands = job_parser.add_subparsers(dest="jobs_action", required=True)
    job_add = job_commands.add_parser("add", help="save a job from its official listing")
    for name in ("title", "company", "url"):
        job_add.add_argument(f"--{name}", required=True)
    job_add.add_argument("--description", default="")
    job_add.add_argument("--location", default="")
    job_add.add_argument("--remote", action="store_true")
    job_add.add_argument("--country", default="")
    job_add.add_argument("--experience", default="")
    job_add.add_argument("--employment-type", default="")
    job_add.set_defaults(handler=_jobs)
    job_list = job_commands.add_parser("list", help="list saved jobs")
    job_list.set_defaults(handler=_jobs)
    job_show = job_commands.add_parser("show", help="show a saved job")
    job_show.add_argument("job_id", type=int)
    job_show.set_defaults(handler=_jobs)
    job_delete = job_commands.add_parser("delete", help="delete a saved job")
    job_delete.add_argument("job_id", type=int)
    job_delete.set_defaults(handler=_jobs)

    search_parser = commands.add_parser("search", help="fetch configured feeds and filter saved jobs")
    search_parser.add_argument("query", nargs="?")
    search_parser.add_argument("--remote", action="store_true")
    search_parser.add_argument("--country")
    search_parser.add_argument("--experience")
    search_parser.add_argument("--employment-type")
    search_parser.set_defaults(handler=_search)

    resume_parser = commands.add_parser("resume", help="import, inspect, and tailor local resumes")
    resume_commands = resume_parser.add_subparsers(dest="resume_action", required=True)
    resume_import = resume_commands.add_parser("import", help="import a UTF-8 text resume")
    resume_import.add_argument("path")
    resume_import.set_defaults(handler=_resume)
    resume_list = resume_commands.add_parser("list", help="list imported resumes")
    resume_list.set_defaults(handler=_resume)
    resume_show = resume_commands.add_parser("show", help="show an imported resume")
    resume_show.add_argument("resume_id", nargs="?", type=int)
    resume_show.set_defaults(handler=_resume)
    resume_draft = resume_commands.add_parser("draft", help="create a tailored resume draft for a job")
    resume_draft.add_argument("job_id", type=int)
    resume_draft.add_argument("--resume-id", type=int)
    resume_draft.add_argument("--answer", action="append", default=[])
    resume_draft.set_defaults(handler=_resume)

    match_parser = commands.add_parser("match", help="compare a job with an imported resume")
    match_parser.add_argument("job_id", type=int)
    match_parser.add_argument("--resume-id", type=int)
    match_parser.set_defaults(handler=_match)

    letter_parser = commands.add_parser("cover-letter", help="generate a review-required letter draft")
    letter_parser.add_argument("job_id", type=int)
    letter_parser.add_argument("--resume-id", type=int)
    letter_parser.set_defaults(handler=_cover_letter)

    prepare_parser = commands.add_parser("prepare", help="save an application draft locally")
    prepare_parser.add_argument("job_id", type=int)
    prepare_parser.add_argument("--resume-id", type=int)
    prepare_parser.add_argument("--answer", action="append", default=[])
    prepare_parser.add_argument("--resume-draft", help="edited UTF-8 resume draft to save")
    prepare_parser.add_argument("--cover-letter-draft", help="edited UTF-8 cover letter to save")
    prepare_parser.add_argument("--export-dir", help="export drafts to a new pair of local files")
    prepare_parser.set_defaults(handler=_prepare)

    review_parser = commands.add_parser("review", help="review and explicitly approve an application")
    review_parser.add_argument("job_id", type=int)
    review_parser.set_defaults(handler=_review)

    apply_parser = commands.add_parser("apply", help="open an approved job for manual application")
    apply_parser.add_argument("job_id", type=int)
    apply_parser.set_defaults(handler=_apply)

    track_parser = commands.add_parser("track", help="track application outcomes and follow-ups")
    track_commands = track_parser.add_subparsers(dest="track_action", required=True)
    track_list = track_commands.add_parser("list", help="list application tracking records")
    track_list.set_defaults(handler=_track)
    track_show = track_commands.add_parser("show", help="show a tracking record")
    track_show.add_argument("job_id", type=int)
    track_show.set_defaults(handler=_track)
    track_update = track_commands.add_parser("update", help="update notes, follow-up, or outcome")
    track_update.add_argument("job_id", type=int)
    track_update.add_argument("--status", choices=("interview", "rejected", "withdrawn"))
    track_update.add_argument("--follow-up-date")
    track_update.add_argument("--notes")
    track_update.set_defaults(handler=_track)
    track_delete = track_commands.add_parser("delete", help="delete a tracking record")
    track_delete.add_argument("job_id", type=int)
    track_delete.set_defaults(handler=_track)
    track_confirm = track_commands.add_parser(
        "confirm-submitted", help="record a submission you personally completed"
    )
    track_confirm.add_argument("job_id", type=int)
    track_confirm.set_defaults(handler=_track)

    stats_parser = commands.add_parser("stats", help="summarize the local job search")
    stats_parser.set_defaults(handler=_stats)
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)
    try:
        return args.handler(args)
    except (JobcatError, sqlite3.Error, OSError, UnicodeError) as exc:
        print(f"jobcat: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
