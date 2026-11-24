
"""Opportunity comparison browser interface."""

from flask import (
    Blueprint,
    render_template,
    request,
)

from .opportunity_comparison import (
    get_comparable_opportunities,
    compare_opportunities,
    validate_job_ids,
    MAX_OPPORTUNITIES,
)


comparison_bp = Blueprint(
    "comparison",
    __name__,
)


@comparison_bp.get("/compare")
def dashboard():

    opportunities = get_comparable_opportunities()

    selected_ids = request.args.getlist(
        "job_id"
    )

    comparison = None

    if selected_ids:

        selected_ids = validate_job_ids(
            selected_ids
        )

        comparison = compare_opportunities(
            selected_ids
        )

    return render_template(
        "opportunity_comparison.html",
        opportunities=opportunities,
        selected_ids=selected_ids,
        comparison=comparison,
        max_opportunities=MAX_OPPORTUNITIES,
    )
