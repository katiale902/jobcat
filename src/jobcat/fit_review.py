"""Preference-aware review; unknown listing details never become automatic exclusions."""
from .job_detective import analyze_job
from .career_preferences import validate_preferences
from .preference_catalog import DEALBREAKERS

def evaluate_fit(job, detail, preferences):
    p = validate_preferences(preferences)
    j, d = dict(job), dict(detail or {})
    rows = []
    def add(label, status, level, reason):
        rows.append(dict(label=label,status=status,level=level,reason=reason))
    if p["minimum_salary"] is not None:
        low, high = d.get("salary_min"), d.get("salary_max")
        # Metadata does not establish annual pay period. Never assume it.
        reason = "Pay period and currency must be confirmed before comparing annual salary."
        if d.get("currency") == p["currency"] and (low is not None or high is not None):
            reason = "Listed range: {} to {} {}; confirm annual pay period and base pay.".format(
                low if low is not None else "unknown", high if high is not None else "unknown", p["currency"])
        add("Minimum annual salary","unknown",p["salary_level"],reason)
    if p["work_arrangement"] != "any":
        # A remote marker does not establish fully remote eligibility.
        add("Work arrangement","unknown",p["arrangement_level"],
            "Remote marker present; verify location and hybrid restrictions." if j.get("remote")
            else "No remote marker; verify actual work arrangement.")
    if p["maximum_weekly_hours"] is not None:
        add("Maximum weekly hours","unknown",p["hours_level"],"Confirm contracted hours and overtime.")
    if p["employment_types"]:
        actual = str(j.get("employment_type") or "").lower().strip().replace("-","_").replace(" ","_")
        known = {"full_time","part_time","contract","temporary","freelance","internship"}
        status = ("match" if actual in p["employment_types"] else "conflict") if actual in known else "unknown"
        add("Employment type",status,p["employment_level"],"Listing metadata: "+actual if actual in known else "Employment type not established.")
    description = j.get("description") or ""
    if p["dealbreakers"]:
        # The existing engine supplies evidence; its absence is not a guarantee.
        report = analyze_job(description)
        ids = {f["rule_id"] for f in report["findings"]}
        for key in p["dealbreakers"]:
            if key == "unclear_compensation":
                status = "unknown"
                reason = "Confirm compensation disclosure independently."
            else:
                status = "review" if key in ids else "unknown"
                reason = "Configured warning pattern found; review in Job Detective." if key in ids else "No configured pattern found; confirm independently."
            add(DEALBREAKERS[key],status,"required",reason)
    for priority in p["priorities"]:
        add(priority.replace("_"," ").capitalize(),"unknown","preferred","Discuss this priority with the employer.")
    return rows

def rank_key(rows, coverage):
    # Required conflicts and warning patterns are review priorities, not automatic rejection.
    conflicts = sum(r["status"]=="conflict" and r["level"]=="required" for r in rows)
    reviews = sum(r["status"]=="review" for r in rows)
    unknown = sum(r["status"]=="unknown" and r["level"]=="required" for r in rows)
    return (conflicts,reviews,unknown, -(coverage if coverage is not None else -1))
