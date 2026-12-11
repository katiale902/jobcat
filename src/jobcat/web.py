"""Browser dashboard. Application submission is always manual."""

import hashlib
import hmac
import json
import os
import secrets
import sqlite3
from datetime import date
from urllib.parse import urlsplit

from flask import (
    Flask, abort, flash, make_response, redirect,
    render_template, request, session, url_for,
)
from werkzeug.exceptions import RequestEntityTooLarge
from werkzeug.serving import WSGIRequestHandler, run_simple

from .applications import prepare_application
from .approval import confirm_submitted
from .database import database
from .documents import MAX_UPLOAD, save_resume
from .jobs import (
    JobcatError, add_job, add_source,
    delete_job, get_job, search_jobs,
)
from .matching import match_job
from .fit_review import evaluate_fit, rank_key
from .draft_quality import review_draft
from .preference_store import load_preferences
from .detective_web import detective_bp
from .comparison_web import comparison_bp
from .discovery_web import discovery_bp

from .evidence_vault import (
    EVIDENCE_TYPES,
    add_evidence,
    list_evidence,
    update_evidence,
    delete_evidence,
    evidence_summary,
)

from .evidence_analysis import build_evidence_map
from .career_intelligence import build_professional_intelligence

from .skill_reviews import (
    save_review,
    finding_id,
)

from .feature_flags import is_enabled, set_enabled
from .resume import get_resume, list_resumes

STAGES = (
    "saved",
    "drafting",
    "applied",
    "interviewing",
    "offer",
    "rejected",
)

# =========================================
# APPLICATION HELPERS
# =========================================

def _digest(application: sqlite3.Row) -> str:
    content = json.dumps(
        [
            application["job_id"],
            application["tailored_resume"],
            application["cover_letter"],
            application["answers"],
        ],
        ensure_ascii=False,
    )

    return hashlib.sha256(
        content.encode("utf-8")
    ).hexdigest()

def _rows() -> list[sqlite3.Row]:

    with database() as conn:
        return list(conn.execute(
            """
            SELECT j.*,
                   COALESCE(d.favorite, 0) favorite,
                   d.salary_min,
                   d.salary_max,
                   COALESCE(d.currency, '') currency,
                   COALESCE(d.stage, 'saved') stage,
                   a.status application_status
            FROM jobs j
            LEFT JOIN job_details d ON d.job_id = j.id
            LEFT JOIN applications a ON a.job_id = j.id
            ORDER BY j.id DESC
            """
        ))

def _stage(row: sqlite3.Row) -> str:

    status = row["application_status"]

    if status in ("prepared", "approved"):
        return "drafting"

    if status == "withdrawn":
        return "rejected"

    if status in ("submitted", "interview", "rejected"):

        if row["stage"] in (
            "applied",
            "interviewing",
            "offer",
            "rejected",
        ):
            return row["stage"]

        return {
            "submitted": "applied",
            "interview": "interviewing",
            "rejected": "rejected",
        }[status]

    return "saved"

# =========================================
# APPLICATION FACTORY
# =========================================

def create_app() -> Flask:

    app = Flask(__name__)

    app.secret_key = secrets.token_bytes(32)

    app.config.update(
        MAX_CONTENT_LENGTH=MAX_UPLOAD + 128 * 1024,
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Strict",
    )

    mode = os.environ.get("JOBCAT_MODE", "local")

    if mode not in ("local", "railway"):
        raise RuntimeError(
            "JOBCAT_MODE must be local or railway."
        )

    if (
        os.environ.get("RAILWAY_ENVIRONMENT_ID")
        and mode != "railway"
    ):
        raise RuntimeError(
            "Railway deployments require JOBCAT_MODE=railway."
        )

    public_url = None

    if mode == "railway":

        from .hosted import configure_hosted

        public_url = configure_hosted(app)

    # Register intelligence modules under the shared security hooks.
    app.register_blueprint(detective_bp)
    app.register_blueprint(comparison_bp)
    app.register_blueprint(discovery_bp)

    # =====================================
    # SECURITY AND PRIVACY
    # =====================================

    @app.before_request
    def protect_local_data():

        if not public_url:

            host = request.host.lower()

            try:

                parts = urlsplit(f"http://{host}")

                valid_host = (
                    parts.hostname in (
                        "localhost",
                        "127.0.0.1",
                        "::1",
                    )
                    and parts.username is None
                    and parts.password is None
                    and parts.path == ""
                    and (
                        parts.port is None
                        or 1 <= parts.port <= 65535
                    )
                )
            except ValueError:

                valid_host = False

            if not valid_host:
                abort(403)

        origin = request.headers.get("Origin")

        if origin and origin != (
            public_url or request.host_url.rstrip("/")
        ):
            abort(403)

        if request.method not in (
            "GET", "HEAD", "OPTIONS"
        ):

            token = request.form.get("csrf_token", "")
            expected = session.get("csrf", "")

            if (
                not isinstance(expected, str)
                or not expected
                or not token.isascii()
                or not expected.isascii()
                or not hmac.compare_digest(token, expected)
            ):
                abort(403)

    @app.context_processor
    def common():

        if "csrf" not in session:
            session["csrf"] = secrets.token_urlsafe(32)

        return {
            "csrf": session["csrf"],
            "stages": STAGES,
            "hosted": bool(public_url),
        }

    @app.after_request
    def security_headers(response):

        response.headers["Cache-Control"] = "no-store"

        response.headers[
            "X-Content-Type-Options"
        ] = "nosniff"

        response.headers[
            "X-Frame-Options"
        ] = "DENY"

        response.headers[
            "Referrer-Policy"
        ] = "same-origin"

        # Private, single-account dashboard: keep every page,
        # the sign-in page included, out of search results.
        response.headers[
            "X-Robots-Tag"
        ] = "noindex, nofollow"

        response.headers[
            "Content-Security-Policy"
        ] = (
            "default-src 'self'; "
            "style-src 'self'; "
            "script-src 'self'; "
            "img-src 'self'; "
            "form-action 'self'; "
            "frame-ancestors 'none'; "
            "base-uri 'none'"
        )

        if public_url:

            response.headers[
                "Strict-Transport-Security"
            ] = "max-age=31536000"

        return response

    # =====================================
    # ERROR HANDLING
    # =====================================

    @app.errorhandler(JobcatError)
    def expected_error(error):

        return render_template(
            "error.html",
            message=str(error),
        ), 400

    @app.errorhandler(RequestEntityTooLarge)
    def upload_too_large(_error):

        return render_template(
            "error.html",
            message="Upload exceeds the 5 MiB limit.",
        ), 413

    @app.errorhandler(sqlite3.Error)
    def database_error(_error):

        return render_template(
            "error.html",
            message=(
                "The local database could not be accessed. "
                "Check its permissions and available space."
            ),
        ), 500

    # =====================================
    # DASHBOARD
    # =====================================

    @app.get("/")
    def home():

        jobs = _rows()

        with database() as conn:

            reminders = list(conn.execute(
                """
                SELECT r.*, j.title, j.company
                FROM reminders r
                JOIN jobs j ON j.id = r.job_id
                WHERE r.completed = 0
                ORDER BY r.due_date, r.id
                """
            ))

        return render_template(
            "home.html",
            jobs=jobs,
            reminders=reminders,
            stage=_stage,
        )

    @app.post("/theme")
    def theme():

        choice = request.form.get("theme")

        if choice not in ("light", "dark"):
            abort(400)

        session["theme"] = choice

        return redirect(url_for("home"))

    # =====================================
    # CAREER PROFILE
    # =====================================

    @app.route("/profile", methods=["GET", "POST"])
    def profile():

        if request.method == "POST":

            fields = [
                request.form.get(key, "").strip()
                for key in (
                    "name",
                    "headline",
                    "skills",
                    "experience",
                    "goals",
                )
            ]

            if any(len(field) > 10000 for field in fields):

                raise JobcatError(
                    "Each profile field must be at most "
                    "10,000 characters."
                )

            with database() as conn:

                conn.execute(
                    """
                    INSERT INTO career_profile (
                        id,
                        name,
                        headline,
                        skills,
                        experience,
                        goals
                    )
                    VALUES (1, ?, ?, ?, ?, ?)

                    ON CONFLICT(id) DO UPDATE SET
                        name=excluded.name,
                        headline=excluded.headline,
                        skills=excluded.skills,
                        experience=excluded.experience,
                        goals=excluded.goals
                    """,
                    fields,
                )

            flash("Career profile saved.")

            return redirect(url_for("profile"))

        with database() as conn:

            row = conn.execute(
                "SELECT * FROM career_profile WHERE id = 1"
            ).fetchone()

        return render_template(
            "profile.html",
            profile=row,
            resumes=list_resumes(),
        )

    # =====================================
    # RESUME IMPORT
    # =====================================

    @app.post("/resume")
    def upload_resume():

        uploaded = request.files.get("resume")

        if not uploaded or not uploaded.filename:

            raise JobcatError(
                "Choose a resume to upload."
            )

        save_resume(
            uploaded.filename,
            uploaded.stream.read(MAX_UPLOAD + 1),
        )

        flash(
            "Resume imported. "
            "Your original file was not modified."
        )

        return redirect(url_for("profile"))

    # =====================================
    # JOB DISCOVERY AND FILTERS
    # =====================================

    @app.get("/jobs")
    def jobs():

        query = request.args.get(
            "q", ""
        ).strip()[:200].lower()

        location = request.args.get(
            "location", ""
        ).strip().lower()

        experience = request.args.get(
            "experience", ""
        ).strip().lower()

        minimum = request.args.get(
            "salary", ""
        ).strip()

        if minimum and (
            not minimum.isdecimal()
            or len(minimum) > 10
        ):

            raise JobcatError(
                "Minimum salary must be a "
                "non-negative whole number."
            )

        from .us_market import market_status
        filtered = []
        review_scope = request.args.get("scope_review") == "1"
        for job in _rows():
            scope = market_status(job["country"], job["location"])
            if scope != "us" and not review_scope:
                continue
            if review_scope and scope == "us":
                continue

            searchable = (
                job["title"] + " "
                + job["company"] + " "
                + job["description"]
            ).lower()

            if query and query not in searchable:
                continue

            job_location = (
                job["location"] + " "
                + job["country"]
            ).lower()

            if location and location not in job_location:
                continue

            if (
                experience
                and experience not in job["experience"].lower()
            ):
                continue

            if (
                request.args.get("remote")
                and not job["remote"]
            ):
                continue

            if (
                request.args.get("favorites")
                and not job["favorite"]
            ):
                continue

            if minimum and (
                job["salary_max"]
                or job["salary_min"]
                or 0
            ) < int(minimum):
                continue

            filtered.append(job)

        ranked = request.args.get("rank") == "1"
        ranking = {}
        if ranked:
            preferences = load_preferences()
            try:
                resume = get_resume()
            except JobcatError:
                resume = None
            for item in filtered[:200]:
                rows = evaluate_fit(item, item, preferences)
                try:
                    coverage = match_job(item, resume["content"]).score if resume else None
                except JobcatError:
                    coverage = None
                ranking[item["id"]] = {"rows": rows, "coverage": coverage, "key": rank_key(rows, coverage)}
            filtered = sorted(filtered[:200], key=lambda item: ranking[item["id"]]["key"])
        return render_template(
            "jobs.html",
            jobs=filtered,
            ranking=ranking,
            ranked=ranked,
            review_scope=review_scope,
        )

    @app.post("/jobs/refresh")
    def refresh_jobs():

        if request.form.get("source") == "remoteok":
            add_source("remoteok")

        try:

            search_jobs()
        except JobcatError as exc:

            flash(
                f"Job feed unavailable: {exc} "
                "Your previously saved jobs remain available.",
                "error",
            )

            return redirect(url_for("jobs"))

        flash(
            "Job feed refreshed; duplicates were not added."
        )

        return redirect(url_for("jobs"))

    @app.post("/jobs/<int:job_id>/favorite")
    def favorite(job_id):

        get_job(job_id)

        with database() as conn:

            conn.execute(
                """
                INSERT INTO job_details (
                    job_id,
                    favorite
                )
                VALUES (?, 1)

                ON CONFLICT(job_id) DO UPDATE SET
                    favorite = 1 - favorite
                """,
                (job_id,),
            )

        return redirect(url_for("jobs"))

    # =====================================
    # QUICK JOB CAPTURE
    # =====================================

    @app.post("/jobs/lens/preview")
    def lens_preview():
        from .lens_import import parse_lens_handoff
        item = parse_lens_handoff(request.form.get("handoff", ""))
        return render_template("lens_preview.html", item=item)

    @app.post("/jobs/lens/save")
    def lens_save():
        from .lens_import import parse_lens_handoff
        if request.form.get("confirmation") != "SAVE":
            raise JobcatError("Confirm the reviewed handoff before saving.")
        item = parse_lens_handoff(json.dumps({
            "schema": "jobcat-lens-handoff-v1",
            **{key: request.form.get(key, "") for key in ("title","company","url","description")}
        }))
        # Imported assessment is not original listing evidence; keep it out
        # of the detection engine's description input.
        job_id, created = add_job(title=item["title"], company=item["company"],
                                  url=item["url"], source="manual")
        flash("Job saved." if created else "This job is already saved.")
        return redirect(url_for("job", job_id=job_id))

    @app.post("/jobs/add")
    def add_manual_job():

        title = request.form.get("title", "").strip()
        company = request.form.get("company", "").strip()
        url = request.form.get("url", "").strip()

        if not title or not company:

            raise JobcatError(
                "Enter a job title and employer."
            )

        job_id, created = add_job(
            title=title,
            company=company,
            url=url,
            description=request.form.get(
                "description", ""
            ).strip(),
            location=request.form.get(
                "location", ""
            ).strip(),
            remote=bool(request.form.get("remote")),
            country="US" if request.form.get("us_confirmed") == "1" else "",
        )

        flash(
            "Job saved."
            if created
            else "This job is already saved."
        )

        return redirect(
            url_for("job", job_id=job_id)
        )

    # =====================================
    # EVIDENCE VAULT
    # =====================================

    @app.route(
        "/evidence-vault",
        methods=["GET", "POST"],
    )
    def evidence_vault():

        if request.method == "POST":

            action = request.form.get("action", "")

            evidence_id = request.form.get(
                "evidence_id", ""
            )

            evidence_type = request.form.get(
                "evidence_type", ""
            )

            description = request.form.get(
                "description", ""
            )

            source_reference = request.form.get(
                "source_reference", ""
            )

            if action == "add":

                add_evidence(
                    evidence_type,
                    description,
                    source_reference,
                )

                flash("Evidence added to your vault.")
            elif action == "update":

                update_evidence(
                    evidence_id,
                    evidence_type,
                    description,
                    source_reference,
                )

                flash("Evidence updated.")
            elif action == "delete":

                if request.form.get(
                    "confirmation"
                ) != "DELETE":

                    raise JobcatError(
                        "Type DELETE to remove this evidence."
                    )

                delete_evidence(evidence_id)

                flash("Evidence deleted.")
            else:

                abort(400)

            return redirect(
                url_for("evidence_vault")
            )

        records = list_evidence()

        summary = evidence_summary(records)

        evidence_map = build_evidence_map(records)

        query = request.args.get(
            "q", ""
        ).strip()[:200]

        category = request.args.get(
            "category", ""
        )

        if category and category not in EVIDENCE_TYPES:
            abort(400)

        filtered_records = []

        for record in records:

            if (
                category
                and record["evidence_type"] != category
            ):
                continue

            searchable = " ".join([
                record["description"],
                record["source_reference"] or "",
                EVIDENCE_TYPES.get(
                    record["evidence_type"], ""
                ),
            ]).casefold()

            if (
                query
                and query.casefold() not in searchable
            ):
                continue

            filtered_records.append(record)

        suggestions_by_evidence = {}

        for capability in evidence_map["capabilities"]:

            for evidence in capability["evidence"]:

                suggestions_by_evidence.setdefault(
                    evidence["evidence_id"], []
                ).append(capability["name"])

        return render_template(
            "evidence_vault.html",
            records=filtered_records,
            summary=summary,
            evidence_map=evidence_map,
            evidence_types=EVIDENCE_TYPES,
            suggestions=suggestions_by_evidence,
            query=query,
            category=category,
        )

    # =====================================
    # CAREER DNA AND INTELLIGENCE
    # =====================================

    @app.route(
        "/career-dna",
        methods=["GET", "POST"],
    )
    def career_dna():

        if (
            request.method == "POST"
            and request.form.get("action") == "toggle"
        ):

            enabled = request.form.get("enabled")

            if enabled not in ("0", "1"):
                abort(400)

            set_enabled(
                "career_dna",
                enabled == "1",
            )

            return redirect(url_for("career_dna"))

        enabled = is_enabled("career_dna")

        if not enabled:

            if request.method == "POST":
                abort(403)

            return render_template(
                "career_dna.html",
                enabled=False,
                dna=None,
            )

        sources = {}

        with database() as conn:

            profile_row = conn.execute(
                """
                SELECT *
                FROM career_profile
                WHERE id = 1
                """
            ).fetchone()

            resume_row = conn.execute(
                """
                SELECT id, content
                FROM resumes
                ORDER BY id DESC
                LIMIT 1
                """
            ).fetchone()

        if profile_row:

            fields = {
                "headline": "Professional headline",
                "skills": "Profile skills",
                "experience": "Professional experience",
            }

            for field, label in fields.items():

                content = profile_row[field]

                if content:
                    sources[label] = content

        if resume_row:

            sources[
                "Latest imported resume"
            ] = resume_row["content"]

        try:

            intelligence = build_professional_intelligence(
                sources
            )

            dna = intelligence["career_dna"]
        except ValueError as error:

            raise JobcatError(str(error)) from error

        if request.method == "POST":

            if request.form.get("action") != "review":
                abort(400)

            submitted_id = request.form.get(
                "review_id", ""
            )

            skill = next(
                (
                    item
                    for item in dna["skills"]
                    if finding_id(item) == submitted_id
                ),
                None,
            )

            if skill is None:

                raise JobcatError(
                    "This skill finding has changed. "
                    "Refresh Career DNA and review it again."
                )

            save_review(
                skill,
                request.form.get("status", ""),
                request.form.get("note", ""),
            )

            flash("Skill review saved.")

            return redirect(
                url_for(
                    "career_dna",
                    _anchor=submitted_id,
                )
            )

        return render_template(
            "career_dna.html",
            enabled=True,
            dna=dna,
            source_count=intelligence["source_count"],
        )

    # =====================================
    # JOB MANAGEMENT
    # =====================================

    @app.post("/jobs/<int:job_id>/delete")
    def remove_job(job_id):

        if request.form.get(
            "confirmation"
        ) != "DELETE":

            raise JobcatError(
                "Type DELETE to remove this job "
                "and its associated data."
            )

        delete_job(job_id)

        flash(
            "Job and its associated draft "
            "and reminders deleted."
        )

        return redirect(url_for("jobs"))

    @app.route(
        "/jobs/<int:job_id>",
        methods=["GET"],
    )
    def job(job_id):

        job_row = get_job(job_id)

        try:

            resume = get_resume()
        except JobcatError:

            resume = None

        result = (
            match_job(job_row, resume["content"])
            if resume
            else None
        )

        with database() as conn:

            conn.execute("BEGIN")

            application = conn.execute(
                """
                SELECT *
                FROM applications
                WHERE job_id = ?
                """,
                (job_id,),
            ).fetchone()

            detail = conn.execute(
                """
                SELECT *
                FROM job_details
                WHERE job_id = ?
                """,
                (job_id,),
            ).fetchone()

            reminders = list(conn.execute(
                """
                SELECT *
                FROM reminders
                WHERE job_id = ?
                ORDER BY due_date
                """,
                (job_id,),
            ))

        fit = evaluate_fit(job_row, detail, load_preferences())
        quality = None
        if application:
            try:
                original_resume = get_resume(application["resume_id"])["content"]
            except JobcatError:
                original_resume = ""
            quality = review_draft(job_row, original_resume, application["tailored_resume"], application["cover_letter"])
        return render_template(
            "job.html",
            fit=fit,
            quality=quality,
            job=job_row,
            result=result,
            application=application,
            detail=detail,
            reminders=reminders,
            digest=(
                _digest(application)
                if application
                else ""
            ),
            answers_text=(
                json.dumps(
                    json.loads(application["answers"]),
                    ensure_ascii=False,
                    indent=2,
                )
                if application
                else ""
            ),
        )

    # =====================================
    # APPLICATION PREPARATION
    # =====================================

    @app.post("/jobs/<int:job_id>/prepare")
    def prepare(job_id):

        prepare_application(job_id)

        with database() as conn:

            conn.execute(
                """
                INSERT INTO job_details (
                    job_id,
                    stage
                )
                VALUES (?, 'drafting')

                ON CONFLICT(job_id) DO UPDATE SET
                    stage='drafting'
                """,
                (job_id,),
            )

        flash(
            "Draft created from your resume. "
            "Review and edit every detail."
        )

        return redirect(
            url_for("job", job_id=job_id)
        )

    @app.post("/jobs/<int:job_id>/draft")
    def edit_draft(job_id):

        resume_text = request.form.get(
            "resume", ""
        ).strip()

        cover = request.form.get(
            "cover", ""
        ).strip()

        try:

            answers = json.loads(
                request.form.get("answers", "{}")
            )
        except json.JSONDecodeError as exc:

            raise JobcatError(
                "Application answers must be a JSON "
                "object of questions and answers."
            ) from exc

        if not isinstance(answers, dict) or not all(
            isinstance(key, str)
            and isinstance(value, str)
            for key, value in answers.items()
        ):

            raise JobcatError(
                "Application answers must be a JSON "
                "object of questions and answers."
            )

        if (
            not resume_text
            or not cover
            or len(resume_text) > 1024 * 1024
            or len(cover) > 1024 * 1024
        ):

            raise JobcatError(
                "Resume and cover letter must be "
                "nonempty and under 1 MiB."
            )

        with database() as conn:

            cursor = conn.execute(
                """
                UPDATE applications
                SET tailored_resume=?,
                    cover_letter=?,
                    answers=?,
                    status='prepared',
                    updated_at=CURRENT_TIMESTAMP
                WHERE job_id=?
                AND status IN ('prepared', 'approved')
                """,
                (
                    resume_text,
                    cover,
                    json.dumps(
                        answers,
                        ensure_ascii=False,
                    ),
                    job_id,
                ),
            )

            if not cursor.rowcount:

                raise JobcatError(
                    "Only an unsubmitted draft can be edited."
                )

        flash(
            "Draft saved; any previous approval was revoked."
        )

        return redirect(
            url_for("job", job_id=job_id)
        )

    # =====================================
    # HUMAN APPROVAL
    # =====================================

    @app.post("/jobs/<int:job_id>/approve")
    def approve(job_id):

        if request.form.get(
            "approval"
        ) != "APPROVE":

            raise JobcatError(
                "Type APPROVE to approve the displayed draft."
            )

        with database() as conn:

            conn.execute("BEGIN IMMEDIATE")

            application = conn.execute(
                """
                SELECT *
                FROM applications
                WHERE job_id = ?
                """,
                (job_id,),
            ).fetchone()

            if (
                not application
                or application["status"] != "prepared"
            ):

                raise JobcatError(
                    "Only a prepared draft can be approved."
                )

            submitted_digest = request.form.get(
                "digest", ""
            )

            if (
                not submitted_digest.isascii()
                or not hmac.compare_digest(
                    submitted_digest,
                    _digest(application),
                )
            ):

                raise JobcatError(
                    "The draft changed since review; "
                    "review it again before approving."
                )

            conn.execute(
                """
                UPDATE applications
                SET status='approved',
                    updated_at=CURRENT_TIMESTAMP
                WHERE job_id=?
                """,
                (job_id,),
            )

        flash(
            "Approved for manual submission. "
            "Nothing was submitted."
        )

        return redirect(
            url_for("job", job_id=job_id)
        )

    @app.post("/jobs/<int:job_id>/submitted")
    def submitted(job_id):

        if request.form.get(
            "confirmation"
        ) != "SUBMITTED":

            raise JobcatError(
                "Type SUBMITTED only after submitting "
                "the application yourself."
            )

        confirm_submitted(job_id)

        flash("Your manual submission was recorded.")

        return redirect(
            url_for("job", job_id=job_id)
        )

    # =====================================
    # APPLICATION BOARD
    # =====================================

    @app.get("/board")
    def board():

        return render_template(
            "board.html",
            jobs=_rows(),
            stage=_stage,
        )

    @app.post("/jobs/<int:job_id>/stage")
    def set_stage(job_id):

        stage = request.form.get("stage")

        if stage not in (
            "applied",
            "interviewing",
            "offer",
            "rejected",
        ):

            raise JobcatError(
                "Prepare drafts or confirm submission "
                "to move into this stage."
            )

        with database() as conn:

            app_row = conn.execute(
                """
                SELECT status
                FROM applications
                WHERE job_id = ?
                """,
                (job_id,),
            ).fetchone()

            if not app_row or app_row["status"] not in (
                "submitted",
                "interview",
                "rejected",
            ):

                raise JobcatError(
                    "Confirm your manual submission "
                    "before setting an outcome."
                )

            if (
                stage == "applied"
                and app_row["status"] != "submitted"
            ):

                raise JobcatError(
                    "This record does not establish "
                    "a confirmed submission; it cannot "
                    "be moved to Applied."
                )

            conn.execute(
                """
                INSERT INTO job_details (
                    job_id,
                    stage
                )
                VALUES (?, ?)

                ON CONFLICT(job_id) DO UPDATE SET
                    stage=excluded.stage
                """,
                (job_id, stage),
            )

        return redirect(url_for("board"))

    # =====================================
    # FOLLOW-UP REMINDERS
    # =====================================

    @app.post("/jobs/<int:job_id>/reminder")
    def reminder(job_id):

        get_job(job_id)

        due = request.form.get("due", "")

        note = request.form.get(
            "note", ""
        ).strip()

        try:

            date.fromisoformat(due)
        except ValueError as exc:

            raise JobcatError(
                "Choose a valid reminder date."
            ) from exc

        if not note or len(note) > 2000:

            raise JobcatError(
                "Enter a reminder of at most "
                "2,000 characters."
            )

        with database() as conn:

            conn.execute(
                """
                INSERT INTO reminders (
                    job_id,
                    due_date,
                    note
                )
                VALUES (?, ?, ?)
                """,
                (job_id, due, note),
            )

        return redirect(
            url_for("job", job_id=job_id)
        )

    @app.post(
        "/reminders/<int:reminder_id>/complete"
    )
    def complete_reminder(reminder_id):

        with database() as conn:

            conn.execute(
                """
                UPDATE reminders
                SET completed=1
                WHERE id=?
                """,
                (reminder_id,),
            )

        return redirect(url_for("home"))

    # =====================================
    # INTERVIEW PREPARATION
    # =====================================

    @app.post("/jobs/<int:job_id>/interview")
    def interview(job_id):

        get_job(job_id)

        notes = request.form.get(
            "notes", ""
        ).strip()

        if len(notes) > 20000:

            raise JobcatError(
                "Interview notes may not exceed "
                "20,000 characters."
            )

        with database() as conn:

            conn.execute(
                """
                INSERT INTO job_details (
                    job_id,
                    interview_notes
                )
                VALUES (?, ?)

                ON CONFLICT(job_id) DO UPDATE SET
                    interview_notes=excluded.interview_notes
                """,
                (job_id, notes),
            )

        flash("Interview preparation saved locally.")

        return redirect(
            url_for("job", job_id=job_id)
        )

    # =====================================
    # PRIVACY AND DATA MANAGEMENT
    # =====================================

    @app.get("/data")
    def data():

        return render_template("data.html")

    @app.get("/data/export")
    def export_data():

        with database() as conn:

            queries = {
                "career_profile":
                    "SELECT * FROM career_profile",

                "jobs":
                    "SELECT * FROM jobs",

                "job_details":
                    "SELECT * FROM job_details",

                "resumes":
                    "SELECT * FROM resumes",

                "applications":
                    "SELECT * FROM applications",

                "reminders":
                    "SELECT * FROM reminders",

                "sources":
                    "SELECT * FROM sources",

                "skills":
                    "SELECT * FROM skills",

                "skill_aliases":
                    "SELECT * FROM skill_aliases",

                "skill_relations":
                    "SELECT * FROM skill_relations",

                "career_evidence":
                    "SELECT * FROM career_evidence",

                "career_requirements":
                    "SELECT * FROM career_requirements",

                "analysis_findings":
                    "SELECT * FROM analysis_findings",

                "finding_evidence":
                    "SELECT * FROM finding_evidence",

                "job_investigations":
                    "SELECT * FROM job_investigations",

                "investigation_reviews":
                    "SELECT * FROM investigation_reviews",

                "feature_flags":
                    "SELECT * FROM feature_flags",
            }

            data = {
                table: [
                    dict(row)
                    for row in conn.execute(query)
                ]
                for table, query in queries.items()
            }

        response = make_response(
            json.dumps(
                data,
                ensure_ascii=False,
                indent=2,
            )
        )

        response.headers[
            "Content-Type"
        ] = "application/json; charset=utf-8"

        response.headers[
            "Content-Disposition"
        ] = 'attachment; filename="jobcat-export.json"'

        return response

    @app.post("/data/delete")
    def delete_data():

        if request.form.get(
            "confirmation"
        ) != "DELETE":

            raise JobcatError(
                "Type DELETE to permanently remove "
                "all Jobcat data."
            )

        with database() as conn:

            conn.execute("PRAGMA secure_delete = ON")

            for query in (
                "DELETE FROM investigation_reviews",
                "DELETE FROM job_investigations",
                "DELETE FROM finding_evidence",
                "DELETE FROM analysis_findings",
                "DELETE FROM career_requirements",
                "DELETE FROM career_evidence",
                "DELETE FROM skill_relations",
                "DELETE FROM skill_aliases",
                "DELETE FROM skills",
                "DELETE FROM reminders",
                "DELETE FROM applications",
                "DELETE FROM job_details",
                "DELETE FROM jobs",
                "DELETE FROM resumes",
                "DELETE FROM career_profile",
                "DELETE FROM sources",
            ):

                conn.execute(query)

            conn.execute(
                """
                UPDATE feature_flags
                SET enabled=0,
                    updated_at=CURRENT_TIMESTAMP
                """
            )

        flash(
            "All Jobcat records deleted. "
            "Previously exported copies are unaffected."
        )

        return redirect(url_for("home"))

    return app

# =========================================
# LOCAL SERVER
# =========================================

class _QuietHandler(WSGIRequestHandler):

    def log_request(self, code="-", size="-"):
        pass

def main():

    print(
        "Jobcat dashboard: "
        "http://127.0.0.1:8765 "
        "(local access only)"
    )

    run_simple(
        "127.0.0.1",
        8765,
        create_app(),
        request_handler=_QuietHandler,
    )

if __name__ == "__main__":
    main()
