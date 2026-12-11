
"""Job Detective browser interface."""

from flask import (
    Blueprint,
    flash,
    redirect,
    render_template,
    request,
    url_for,
)

from .database import database
from .jobs import JobcatError
from .job_detective import analyze_job
from .posting_integrity import inspect_text
from .phone_intelligence import inspect_phones
from .contact_intelligence import inspect_contacts

from .investigation_store import (
    save_investigation,
    get_current_investigation,
    get_investigation,
    list_investigations,
    load_reviews,
    save_finding_review,
    apply_finding_reviews,
    delete_investigation,
)


detective_bp = Blueprint(
    "detective",
    __name__,
)


def parse_job_id(value):

    if (
        not value
        or not value.isascii()
        or not value.isdecimal()
        or len(value) > 18
        or int(value) <= 0
    ):
        raise JobcatError(
            "Invalid opportunity identifier."
        )

    return int(value)


def get_saved_opportunities():

    with database() as conn:

        rows = conn.execute(
            """
            SELECT
                id,
                title,
                company,
                location,
                remote
            FROM jobs
            ORDER BY id DESC
            """
        ).fetchall()

    return [dict(row) for row in rows]


def get_selected_opportunity(job_id):

    with database() as conn:

        row = conn.execute(
            "SELECT * FROM jobs WHERE id = ?",
            (job_id,),
        ).fetchone()

    if row is None:
        raise JobcatError(
            "Opportunity not found."
        )

    return dict(row)


def analyze_opportunity(job):

    try:
        return analyze_job(
            job.get("description") or ""
        )
    except ValueError as error:
        raise JobcatError(str(error)) from error


@detective_bp.get("/job-detective")
def dashboard():

    opportunities = get_saved_opportunities()

    selected_job = None
    analysis = None
    investigation = None
    history = []

    selected_id = request.args.get(
        "job_id", ""
    ).strip()

    if selected_id:

        job_id = parse_job_id(selected_id)

        selected_job = get_selected_opportunity(
            job_id
        )

        analysis = analyze_opportunity(
            selected_job
        )

        investigation = get_current_investigation(
            job_id,
            analysis,
        )

        history = list_investigations(job_id)

        reviews = {}

        if investigation:

            reviews = load_reviews(
                investigation["id"]
            )

        analysis = apply_finding_reviews(
            analysis,
            reviews,
        )

    return render_template(
        "job_detective.html",
        opportunities=opportunities,
        selected_job=selected_job,
        analysis=analysis,
        investigation=investigation,
        history=history,
        contacts=inspect_contacts(selected_job.get('description') or '') if selected_job else None,
        phones=inspect_phones(selected_job.get('description') or '') if selected_job else None,
        integrity=inspect_text(selected_job.get('description') or '') if selected_job else None,
    )


@detective_bp.post("/job-detective/save")
def save():

    job_id = parse_job_id(
        request.form.get("job_id", "")
    )

    expected_hash = request.form.get(
        "source_hash", ""
    )

    if len(expected_hash) != 64:
        raise JobcatError(
            "Refresh the listing analysis."
        )

    save_investigation(
        job_id,
        expected_hash=expected_hash,
    )

    flash("Investigation saved.")

    return redirect(
        url_for(
            "detective.dashboard",
            job_id=job_id,
        )
    )


@detective_bp.post(
    "/job-detective/<investigation_id>/review"
)
def review(investigation_id):

    investigation = get_investigation(
        investigation_id
    )

    save_finding_review(
        investigation_id=investigation_id,
        rule_id=request.form.get("rule_id", ""),
        status=request.form.get("status", ""),
        note=request.form.get("note", ""),
    )

    flash("Finding review saved.")

    return redirect(
        url_for(
            "detective.dashboard",
            job_id=investigation["job_id"],
        )
    )


@detective_bp.get("/job-detective/history")
def investigation_history():

    records = list_investigations()

    return render_template(
        "detective_history.html",
        records=records,
    )


@detective_bp.get(
    "/job-detective/history/<investigation_id>"
)
def investigation_detail(investigation_id):

    investigation = get_investigation(
        investigation_id
    )

    reviews = load_reviews(
        investigation_id
    )

    analysis = apply_finding_reviews(
        investigation["report"],
        reviews,
    )

    job = get_selected_opportunity(
        investigation["job_id"]
    )

    current = analyze_opportunity(job)

    outdated = (
        current["source_hash"]
        != investigation["source_hash"]
        or current["version"]
        != investigation["rules_version"]
    )

    return render_template(
        "detective_archive.html",
        investigation=investigation,
        analysis=analysis,
        outdated=outdated,
        read_only=True,
    )


@detective_bp.post(
    "/job-detective/<investigation_id>/delete"
)
def remove_investigation(investigation_id):

    if request.form.get("confirmation") != "DELETE":
        raise JobcatError(
            "Type DELETE to remove the investigation."
        )

    delete_investigation(investigation_id)

    flash("Investigation deleted.")

    return redirect(
        url_for(
            "detective.investigation_history"
        )
    )
