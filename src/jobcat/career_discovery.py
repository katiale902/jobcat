
"""Evidence-driven alternative career discovery."""

from .career_catalog import (
    CAREER_CATALOG,
    CATALOG_VERSION,
)

from .career_dna import skill_label

from .skill_taxonomy import SKILL_TAXONOMY

from .career_intelligence import (
    build_professional_intelligence,
)

from .database import database
from .jobs import JobcatError


DISCOVERY_VERSION = "1.0.0"


# =========================================
# PROFESSIONAL SOURCE COLLECTION
# =========================================

def collect_profile_sources():

    with database() as conn:

        profile = conn.execute(
            """
            SELECT headline, skills, experience
            FROM career_profile
            WHERE id = 1
            """
        ).fetchone()

        resume = conn.execute(
            """
            SELECT content
            FROM resumes
            ORDER BY id DESC
            LIMIT 1
            """
        ).fetchone()

    sources = {}

    if profile:

        fields = (
            ("headline", "Professional headline"),
            ("skills", "Profile skills"),
            ("experience", "Professional experience"),
        )

        for field, label in fields:

            value = profile[field]

            if value and value.strip():

                sources[label] = value

    if resume and resume["content"]:

        sources["Latest imported resume"] = (
            resume["content"]
        )

    return sources


# =========================================
# CATALOG VALIDATION
# =========================================

def get_taxonomy_skill_ids():

    return {
        skill_id

        for category in SKILL_TAXONOMY.values()

        for skill_id in category
    }


def validate_catalog():

    known_skills = get_taxonomy_skill_ids()

    career_ids = set()

    for career in CAREER_CATALOG:

        career_id = career["id"]

        if career_id in career_ids:

            raise JobcatError(
                f"Duplicate career identifier: "
                f"{career_id}"
            )

        career_ids.add(career_id)

        core = set(career["core_skills"])

        supporting = set(
            career["supporting_skills"]
        )

        if not core:

            raise JobcatError(
                f"Career has no core skills: "
                f"{career_id}"
            )

        if core & supporting:

            raise JobcatError(
                f"Duplicate skill classification: "
                f"{career_id}"
            )

        unknown = (
            core | supporting
        ) - known_skills

        if unknown:

            raise JobcatError(
                f"Unknown catalog skills in "
                f"{career_id}: "
                f"{', '.join(sorted(unknown))}"
            )


# =========================================
# SKILL EVIDENCE INDEX
# =========================================

def build_skill_index(intelligence):

    index = {}

    for skill in intelligence["career_dna"]["skills"]:

        index[skill.skill_id] = {

            "skill_id": skill.skill_id,

            "name": skill.name,

            "category": skill.category,

            "status": skill.status,

            "review_note": getattr(
                skill,
                "review_note",
                "",
            ),

            "evidence": [

                {
                    "source": item.source,
                    "excerpt": item.excerpt,
                    "matched_term": item.matched_term,
                }

                for item in skill.evidence

            ],

        }

    return index


# =========================================
# SKILL RELATIONSHIPS
# =========================================

def describe_skill(skill_id, index):

    skill = index.get(skill_id)

    if not skill:

        return {
            "skill_id": skill_id,
            "name": skill_label(skill_id),
            "status": "not_evidenced",
            "evidence": [],
            "review_note": "",
        }

    status = skill["status"]

    if status == "dismissed":

        return {
            "skill_id": skill_id,
            "name": skill["name"],
            "status": "not_evidenced",
            "evidence": [],
            "review_note": "",
        }

    if status == "corrected":

        status = "needs_clarification"

    elif status not in {
        "confirmed",
        "unreviewed",
    }:

        status = "needs_clarification"

    return {
        **skill,
        "status": status,
    }


def summarize_skills(skills):

    summary = {
        "confirmed": 0,
        "unreviewed": 0,
        "needs_clarification": 0,
        "not_evidenced": 0,
        "total": len(skills),
    }

    for skill in skills:

        summary[skill["status"]] += 1

    summary["evidenced"] = (
        summary["confirmed"]
        + summary["unreviewed"]
    )

    return summary


# =========================================
# EVIDENCE COVERAGE
# =========================================

def calculate_coverage(summary):

    total = summary["total"]

    if not total:

        return {
            "confirmed": 0,
            "detected": 0,
        }

    return {
        "confirmed": round(
            summary["confirmed"] / total * 100
        ),

        "detected": round(
            summary["evidenced"] / total * 100
        ),
    }


# =========================================
# CAREER EXPLORATION CLASSIFICATION
# =========================================

def classify_pathway(core, supporting):

    if core["confirmed"] == core["total"]:

        return "confirmed_core_connections"

    if core["confirmed"] > 0:

        return "confirmed_partial_connections"

    if core["unreviewed"] > 0:

        return "potential_core_connections"

    if supporting["evidenced"] > 0:

        return "supporting_connections"

    return "limited_evidence"


PATHWAY_LABELS = {

    "confirmed_core_connections":
        "Confirmed core connections",

    "confirmed_partial_connections":
        "Partial confirmed connections",

    "potential_core_connections":
        "Potential connections",

    "supporting_connections":
        "Adjacent career pathway",

    "limited_evidence":
        "Limited current evidence",

}


# =========================================
# EXPLAINABLE CAREER CONNECTIONS
# =========================================

def build_explanation(core_skills, supporting_skills):

    confirmed = [

        skill["name"]

        for skill in core_skills + supporting_skills

        if skill["status"] == "confirmed"

    ]

    unreviewed = [

        skill["name"]

        for skill in core_skills + supporting_skills

        if skill["status"] == "unreviewed"

    ]

    missing = [

        skill["name"]

        for skill in core_skills

        if skill["status"] == "not_evidenced"

    ]

    clarification = [

        skill["name"]

        for skill in core_skills + supporting_skills

        if skill["status"] == "needs_clarification"

    ]

    return {
        "confirmed_connections": confirmed,
        "potential_connections": unreviewed,
        "core_evidence_gaps": missing,
        "needs_clarification": clarification,
    }


# =========================================
# DEVELOPMENT ROADMAP
# =========================================

def build_development_plan(
    career,
    core_skills,
    supporting_skills,
):

    steps = []

    for skill in core_skills:

        if skill["status"] == "unreviewed":

            steps.append({
                "type": "review",
                "skill": skill["name"],
                "action": (
                    f"Review existing evidence for "
                    f"{skill['name']} in Career DNA."
                ),
            })

        elif skill["status"] == "needs_clarification":

            steps.append({
                "type": "clarification",
                "skill": skill["name"],
                "action": (
                    f"Clarify your experience with "
                    f"{skill['name']}."
                ),
            })

        elif skill["status"] == "not_evidenced":

            steps.append({
                "type": "development",
                "skill": skill["name"],
                "action": (
                    f"Determine whether you already "
                    f"have experience with "
                    f"{skill['name']}. Document it "
                    f"or develop it if needed."
                ),
            })

    steps.append({
        "type": "portfolio",
        "skill": None,
        "action": career["project"],
    })

    steps.append({
        "type": "research",
        "skill": None,
        "action": (
            "Review actual job descriptions to "
            "identify education, experience, "
            "certification and licensing requirements."
        ),
    })

    return steps


# =========================================
# INDIVIDUAL CAREER PROFILE
# =========================================

def evaluate_career(career, index):

    core_skills = [

        describe_skill(skill_id, index)

        for skill_id in career["core_skills"]

    ]

    supporting_skills = [

        describe_skill(skill_id, index)

        for skill_id in career["supporting_skills"]

    ]

    core_summary = summarize_skills(
        core_skills
    )

    supporting_summary = summarize_skills(
        supporting_skills
    )

    classification = classify_pathway(
        core_summary,
        supporting_summary,
    )

    return {

        "id": career["id"],

        "title": career["title"],

        "category": career["category"],

        "description": career["description"],

        "classification": classification,

        "classification_label":
            PATHWAY_LABELS[classification],

        "core_skills": core_skills,

        "supporting_skills": supporting_skills,

        "core_summary": core_summary,

        "supporting_summary": supporting_summary,

        "core_coverage": calculate_coverage(
            core_summary
        ),

        "supporting_coverage": calculate_coverage(
            supporting_summary
        ),

        "explanation": build_explanation(
            core_skills,
            supporting_skills,
        ),

        "development_plan": build_development_plan(
            career,
            core_skills,
            supporting_skills,
        ),

        "search_titles": list(
            career["search_titles"]
        ),

        "portfolio_project": career["project"],

        "qualification_verified": False,

        "market_demand_verified": False,

    }


# =========================================
# DISCOVERY FILTERS
# =========================================

def filter_careers(
    careers,
    category="",
    query="",
    include_limited=False,
):

    query = query.strip().casefold()[:200]

    results = []

    for career in careers:

        if (
            not include_limited
            and career["classification"]
            == "limited_evidence"
        ):

            continue

        if (
            category
            and career["category"] != category
        ):

            continue

        searchable = " ".join([

            career["title"],

            career["category"],

            career["description"],

            *career["search_titles"],

            *[
                skill["name"]
                for skill in career["core_skills"]
            ],

            *[
                skill["name"]
                for skill in career["supporting_skills"]
            ],

        ]).casefold()

        if query and not all(

            word in searchable

            for word in query.split()

        ):

            continue

        results.append(career)

    return results


# =========================================
# CAREER DISCOVERY SUMMARY
# =========================================

def build_discovery_summary(careers):

    counts = {

        key: 0

        for key in PATHWAY_LABELS

    }

    for career in careers:

        counts[career["classification"]] += 1

    return {

        "total_careers": len(careers),

        "connected_careers": (
            len(careers)
            - counts["limited_evidence"]
        ),

        "confirmed_connections": (
            counts["confirmed_core_connections"]
            + counts["confirmed_partial_connections"]
        ),

        "potential_connections":
            counts["potential_core_connections"],

        "adjacent_pathways":
            counts["supporting_connections"],

        "limited_evidence":
            counts["limited_evidence"],

        "classifications": counts,

    }


# =========================================
# MAIN DISCOVERY ENGINE
# =========================================

def discover_careers(
    category="",
    query="",
    include_limited=False,
):

    validate_catalog()

    sources = collect_profile_sources()

    try:

        intelligence = (
            build_professional_intelligence(
                sources
            )
        )

    except ValueError as error:

        raise JobcatError(
            str(error)
        ) from error

    index = build_skill_index(
        intelligence
    )

    careers = [

        evaluate_career(career, index)

        for career in CAREER_CATALOG

    ]

    careers.sort(
        key=lambda career: (

            -career["core_coverage"]["confirmed"],

            -career["core_coverage"]["detected"],

            -career["supporting_coverage"]["confirmed"],

            -career["supporting_coverage"]["detected"],

            career["title"].casefold(),

        )
    )

    filtered = filter_careers(
        careers,
        category=category,
        query=query,
        include_limited=include_limited,
    )

    categories = sorted({

        career["category"]

        for career in careers

    })

    return {

        "version": DISCOVERY_VERSION,

        "catalog_version": CATALOG_VERSION,

        "careers": filtered,

        "summary": build_discovery_summary(
            careers
        ),

        "categories": categories,

        "result_count": len(filtered),

        "source_count": intelligence["source_count"],

        "filters": {
            "category": category,
            "query": query,
            "include_limited": include_limited,
        },

        "methodology": (
            "Curated career profiles compared against "
            "confirmed and unreviewed professional "
            "skill evidence."
        ),

        "coverage_is_hiring_probability": False,

        "independently_verified": False,

    }


# =========================================
# INDIVIDUAL CAREER LOOKUP
# =========================================

def get_discovered_career(career_id):

    discovery = discover_careers(
        include_limited=True
    )

    for career in discovery["careers"]:

        if career["id"] == career_id:

            return career

    raise JobcatError(
        "Career pathway not found."
    )
