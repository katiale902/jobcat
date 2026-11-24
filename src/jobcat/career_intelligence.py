
"""Unified professional intelligence engine."""

from .career_dna import (
    build_career_dna,
    identify_transferable_skills,
)

from .evidence_analysis import (
    get_evidence_sources,
    build_evidence_map,
)

from .evidence_vault import list_evidence

from .skill_reviews import apply_reviews


INTELLIGENCE_VERSION = "1.0.0"


def collect_career_sources(
    profile_sources=None,
    evidence_records=None,
):

    sources = dict(profile_sources or {})

    sources.update(
        get_evidence_sources(evidence_records)
    )

    return sources


def build_professional_intelligence(
    profile_sources=None,
):

    evidence_records = list_evidence()

    sources = collect_career_sources(
        profile_sources,
        evidence_records,
    )

    dna = build_career_dna(sources)

    dna = apply_reviews(dna)

    dna["transferable_skills"] = (
        identify_transferable_skills(
            dna["skills"]
        )
    )

    evidence_map = build_evidence_map(
        evidence_records
    )

    confirmed = []
    unreviewed = []
    corrected = []
    dismissed = []

    for skill in dna["skills"]:

        if skill.status == "confirmed":
            confirmed.append(skill)

        elif skill.status == "corrected":
            corrected.append(skill)

        elif skill.status == "dismissed":
            dismissed.append(skill)

        else:
            unreviewed.append(skill)

    return {
        "version": INTELLIGENCE_VERSION,

        "career_dna": dna,

        "evidence_map": evidence_map,

        "source_count": len(sources),

        "confirmed_skills": confirmed,

        "unreviewed_skills": unreviewed,

        "corrected_skills": corrected,

        "dismissed_skills": dismissed,

        "summary": {
            "total_detected": dna["total_skills"],

            "total_confirmed": len(confirmed),

            "total_unreviewed": len(unreviewed),

            "total_corrected": len(corrected),

            "total_dismissed": len(dismissed),

            "total_evidence": len(evidence_records),

            "total_domains": dna["total_categories"],

            "total_transferable": len(
                dna["transferable_skills"]
            ),
        },

        "independently_verified": False,
    }


def get_confirmed_capabilities(intelligence):
    """Return only explicitly confirmed capabilities."""

    return [
        {
            "skill_id": skill.skill_id,

            "name": skill.name,

            "category": skill.category,

            "status": "user_confirmed",

            "evidence": [
                {
                    "source": item.source,

                    "excerpt": item.excerpt,

                    "matched_term": item.matched_term,
                }

                for item in skill.evidence
            ],
        }

        for skill in intelligence["confirmed_skills"]
    ]
