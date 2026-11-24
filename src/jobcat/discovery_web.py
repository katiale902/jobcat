
"""Hidden Career Discovery browser interface."""

from flask import (
    Blueprint,
    abort,
    flash,
    redirect,
    render_template,
    request,
    url_for,
)

from .career_discovery import (
    discover_careers,
    get_discovered_career,
)

from .feature_flags import (
    is_enabled,
    set_enabled,
)

from .jobs import JobcatError


discovery_bp = Blueprint(
    "discovery",
    __name__,
)


FEATURE_NAME = "opportunity_discovery"


# =========================================
# DISCOVERY DASHBOARD
# =========================================

@discovery_bp.get("/career-discovery")
def dashboard():

    enabled = is_enabled(
        FEATURE_NAME
    )

    if not enabled:

        return render_template(
            "career_discovery.html",
            enabled=False,
            discovery=None,
        )

    category = request.args.get(
        "category",
        "",
    ).strip()[:100]

    query = request.args.get(
        "q",
        "",
    ).strip()[:200]

    include_limited = (
        request.args.get("include_limited")
        == "1"
    )

    discovery = discover_careers(
        category=category,
        query=query,
        include_limited=include_limited,
    )

    return render_template(
        "career_discovery.html",
        enabled=True,
        discovery=discovery,
    )


# =========================================
# FEATURE ACTIVATION
# =========================================

@discovery_bp.post("/career-discovery/settings")
def settings():

    enabled = request.form.get(
        "enabled",
        "",
    )

    if enabled not in {"0", "1"}:

        raise JobcatError(
            "Invalid discovery setting."
        )

    set_enabled(
        FEATURE_NAME,
        enabled == "1",
    )

    if enabled == "1":

        flash(
            "Career Discovery enabled."
        )

    else:

        flash(
            "Career Discovery disabled."
        )

    return redirect(
        url_for("discovery.dashboard")
    )


# =========================================
# INDIVIDUAL CAREER PATHWAY
# =========================================

@discovery_bp.get(
    "/career-discovery/<career_id>"
)
def career_detail(career_id):

    if not is_enabled(FEATURE_NAME):

        abort(403)

    if len(career_id) > 100:

        abort(404)

    career = get_discovered_career(
        career_id
    )

    return render_template(
        "career_pathway.html",
        career=career,
    )
