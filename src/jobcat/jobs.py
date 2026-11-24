"""Job-source configuration, feed import, and saved-job operations."""

import json
import sqlite3
from urllib.error import HTTPError, URLError
from urllib.parse import urlparse
from urllib.request import HTTPRedirectHandler, Request, build_opener

from .database import database

MAX_FEED_BYTES = 2 * 1024 * 1024
FETCH_TIMEOUT_SECONDS = 15
REMOTEOK_API_URL = "https://remoteok.com/api"


class JobcatError(Exception):
    """An expected, user-actionable Jobcat error."""


def validate_web_url(value: str, *, require_https: bool = False) -> str:
    parsed = urlparse(value)
    if parsed.scheme not in {"https", "http"} or not parsed.netloc:
        raise JobcatError("URL must be an absolute HTTP or HTTPS URL.")
    if parsed.username is not None or parsed.password is not None:
        raise JobcatError("URLs must not contain embedded credentials.")
    if require_https and parsed.scheme != "https":
        raise JobcatError("Job feeds must use HTTPS.")
    return value


class _HTTPSRedirectHandler(HTTPRedirectHandler):
    def redirect_request(self, request, file, code, message, headers, new_url):
        validate_web_url(new_url, require_https=True)
        return super().redirect_request(request, file, code, message, headers, new_url)


def add_job(
    *,
    title: str,
    company: str,
    url: str,
    description: str = "",
    location: str = "",
    remote: bool = False,
    country: str = "",
    experience: str = "",
    employment_type: str = "",
    source: str = "manual",
    source_url: str = "",
    external_id: str | None = None,
    salary_min: int | None = None,
    salary_max: int | None = None,
    currency: str = "",
) -> tuple[int, bool]:
    validate_web_url(url)
    if source_url:
        validate_web_url(source_url)
    with database() as conn:
        existing = conn.execute(
            "SELECT id FROM jobs WHERE url = ? OR (source = ? AND external_id = ?)",
            (url, source, external_id),
        ).fetchone()
        if existing:
            return int(existing["id"]), False
        cursor = conn.execute(
            """INSERT INTO jobs
               (source, source_url, external_id, title, company, url, description,
                location, remote, country, experience, employment_type)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                source, source_url, external_id, title.strip(), company.strip(), url,
                description, location, int(remote), country, experience,
                employment_type,
            ),
        )
        conn.execute(
            "INSERT INTO job_details (job_id, salary_min, salary_max, currency) VALUES (?, ?, ?, ?)",
            (cursor.lastrowid, salary_min, salary_max, currency),
        )
        return int(cursor.lastrowid), True


def list_jobs() -> list[sqlite3.Row]:
    with database() as conn:
        return list(conn.execute("SELECT * FROM jobs ORDER BY id DESC"))


def get_job(job_id: int) -> sqlite3.Row:
    with database() as conn:
        row = conn.execute("SELECT * FROM jobs WHERE id = ?", (job_id,)).fetchone()
    if row is None:
        raise JobcatError(f"Job {job_id} was not found.")
    return row


def delete_job(job_id: int) -> None:
    with database() as conn:
        cursor = conn.execute("DELETE FROM jobs WHERE id = ?", (job_id,))
        if cursor.rowcount == 0:
            raise JobcatError(f"Job {job_id} was not found.")


def add_source(url: str) -> None:
    if url.strip().lower() == "remoteok":
        url = REMOTEOK_API_URL
    validate_web_url(url, require_https=True)
    with database() as conn:
        conn.execute("INSERT OR IGNORE INTO sources (url) VALUES (?)", (url,))


def list_sources() -> list[sqlite3.Row]:
    with database() as conn:
        return list(conn.execute("SELECT * FROM sources ORDER BY id"))


def remove_source(source_id: int) -> None:
    with database() as conn:
        cursor = conn.execute("DELETE FROM sources WHERE id = ?", (source_id,))
        if cursor.rowcount == 0:
            raise JobcatError(f"Source {source_id} was not found.")


def _feed_records(payload: object) -> list[dict]:
    if isinstance(payload, list):
        records = payload
    elif isinstance(payload, dict) and isinstance(payload.get("jobs"), list):
        records = payload["jobs"]
    else:
        raise JobcatError("Feed JSON must be a list of jobs or an object with a 'jobs' list.")
    if not all(isinstance(item, dict) for item in records):
        raise JobcatError("Every feed job must be a JSON object.")
    return records


def _feed_value(record: dict, *keys: str, default: str = "") -> str:
    for key in keys:
        value = record.get(key)
        if isinstance(value, str) and value.strip():
            return value.strip()
    return default


def _normalize_record(record: dict, source_url: str) -> dict | None:
    listing_url = _feed_value(record, "url", "job_url", "listing_url", "source_url")
    application_url = _feed_value(record, "application_url", "apply_url")
    is_remoteok = source_url == REMOTEOK_API_URL
    if is_remoteok and not application_url:
        return None
    url = application_url or listing_url
    title = _feed_value(record, "title", "job_title", "position")
    company = _feed_value(record, "company", "company_name", "employer")
    if not (url and title and company):
        return None
    try:
        validate_web_url(url)
        if listing_url:
            validate_web_url(listing_url)
    except JobcatError:
        return None
    remote_value = record.get("remote", record.get("remote_ok", False))
    remote = remote_value is True or (
        isinstance(remote_value, str) and remote_value.lower() in {"yes", "true", "remote"}
    )
    location = _feed_value(record, "location", "candidate_required_location")
    country = _feed_value(record, "country", "eligible_countries", default=location)
    raw_id = record.get("id", record.get("job_id"))
    external_id = str(raw_id).strip() if isinstance(raw_id, (str, int)) else ""
    def salary(key: str) -> int | None:
        value = record.get(key)
        return value if isinstance(value, int) and not isinstance(value, bool) and value > 0 else None

    return {
        "title": title,
        "company": company,
        "url": url,
        "description": _feed_value(record, "description", "job_description"),
        "location": location,
        "remote": remote or is_remoteok or "remote" in location.lower(),
        "country": country,
        "experience": _feed_value(record, "experience", "experience_level"),
        "employment_type": _feed_value(record, "employment_type", "job_type", "type"),
        "source": source_url,
        "source_url": listing_url or (url if is_remoteok else ""),
        "external_id": external_id or None,
        "salary_min": salary("salary_min") or salary("min_salary"),
        "salary_max": salary("salary_max") or salary("max_salary"),
        "currency": _feed_value(record, "currency", "salary_currency"),
    }


def _fetch_json(url: str) -> object:
    validate_web_url(url, require_https=True)
    request = Request(url, headers={"User-Agent": "jobcat/0.1 (+https://github.com/katiale902/jobcat)"})
    try:
        opener = build_opener(_HTTPSRedirectHandler)
        with opener.open(request, timeout=FETCH_TIMEOUT_SECONDS) as response:
            if response.status < 200 or response.status >= 300:
                raise JobcatError(f"Feed returned HTTP {response.status}: {url}")
            length = response.headers.get("Content-Length")
            if length:
                try:
                    too_large = int(length) > MAX_FEED_BYTES
                except ValueError:
                    raise JobcatError(f"Feed returned an invalid Content-Length: {url}") from None
                if too_large:
                    raise JobcatError(f"Feed exceeds the {MAX_FEED_BYTES}-byte size limit: {url}")
            data = response.read(MAX_FEED_BYTES + 1)
    except (HTTPError, URLError, TimeoutError) as exc:
        raise JobcatError(f"Could not fetch feed {url}: {exc}") from exc
    if len(data) > MAX_FEED_BYTES:
        raise JobcatError(f"Feed exceeds the {MAX_FEED_BYTES}-byte size limit: {url}")
    try:
        return json.loads(data)
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise JobcatError(f"Feed did not return valid JSON: {url}") from exc


def search_jobs(
    query: str = "",
    *,
    remote: bool = False,
    country: str = "",
    experience: str = "",
    employment_type: str = "",
) -> list[sqlite3.Row]:
    """Fetch configured JSON feeds, save new jobs, then apply local filters."""
    with database() as conn:
        source_rows = list(conn.execute("SELECT url FROM sources ORDER BY id"))
    if not source_rows:
        raise JobcatError(
            "No job sources configured. Add the Remote OK public API with "
            "'jobcat sources add remoteok' or configure an authorized HTTPS JSON feed. "
            "Jobcat does not scrape job sites."
        )

    for source_row in source_rows:
        source_url = source_row["url"]
        payload = _fetch_json(source_url)
        for raw in _feed_records(payload):
            job = _normalize_record(raw, source_url)
            if job:
                add_job(**job)

    pattern = f"%{query.lower()}%"
    with database() as conn:
        return list(conn.execute(
            """SELECT * FROM jobs
               WHERE (? = '' OR lower(title) LIKE ? OR lower(company) LIKE ?
                      OR lower(description) LIKE ?)
                 AND (? = 0 OR remote = 1)
                 AND (? = '' OR lower(country) LIKE ?)
                 AND (? = '' OR lower(experience) LIKE ?)
                 AND (? = '' OR lower(employment_type) LIKE ?)
               ORDER BY id DESC""",
            (
                query, pattern, pattern, pattern, int(remote),
                country, f"%{country.lower()}%",
                experience, f"%{experience.lower()}%",
                employment_type, f"%{employment_type.lower()}%",
            ),
        ))
