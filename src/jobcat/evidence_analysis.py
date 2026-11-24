
"""Suggest connections between evidence and professional skills."""

from .career_dna import extract_skills
from .evidence_vault import list_evidence


ANALYSIS_VERSION = "evidence-analysis-1.0.0"


def analyze_evidence(record):

    skills = extract_skills(
        record["description"],
        source=f"Evidence:{record['id']}",
    )

    suggestions = []

    for skill in skills:

        suggestions.append({
            "skill_id": skill.skill_id,
            "skill_name": skill.name,
            "category": skill.category,
            "evidence_id": record["id"],
            "evidence_type": record["evidence_type"],
            "excerpts": [
                item.excerpt
                for item in skill.evidence
            ],
            "status": "suggested",
            "provenance": record["provenance"],
            "analysis_version": ANALYSIS_VERSION,
        })

    return suggestions


def build_evidence_map(records=None):

    if records is None:
        records = list_evidence()

    skill_map = {}

    for record in records:

        suggestions = analyze_evidence(record)

        for suggestion in suggestions:

            skill_id = suggestion["skill_id"]

            if skill_id not in skill_map:

                skill_map[skill_id] = {
                    "skill_id": skill_id,
                    "name": suggestion["skill_name"],
                    "category": suggestion["category"],
                    "evidence": [],
                    "status": "suggested",
                }

            skill_map[skill_id]["evidence"].append({
                "evidence_id": record["id"],
                "evidence_type": record["evidence_type"],
                "excerpts": suggestion["excerpts"],
                "provenance": record["provenance"],
            })

    capabilities = sorted(
        skill_map.values(),
        key=lambda item: (
            item["category"],
            item["name"],
        ),
    )

    for capability in capabilities:

        capability["evidence_count"] = len({
            item["evidence_id"]
            for item in capability["evidence"]
        })

    return {
        "version": ANALYSIS_VERSION,
        "total_evidence": len(records),
        "total_capabilities": len(capabilities),
        "capabilities": capabilities,
        "review_required": True,
    }
