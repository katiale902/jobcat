
"""Evidence-to-skill analysis and Career DNA integration."""

from .career_dna import build_career_dna, extract_skills, identify_transferable_skills
from .evidence_vault import list_evidence
from .skill_reviews import apply_reviews


ANALYSIS_VERSION = "evidence-analysis-1.1.0"


def build_professional_intelligence(sources):
    """Combine profile and vault evidence, then apply explicit skill reviews."""
    combined = {**sources, **get_evidence_sources()}
    dna = apply_reviews(build_career_dna(combined))
    dna["transferable_skills"] = identify_transferable_skills(dna["skills"])
    return {"career_dna": dna, "source_count": len(combined)}


def get_evidence_sources(records=None):
    """Prepare evidence records for Career DNA analysis."""

    if records is None:
        records = list_evidence()

    sources = {}

    for record in records:

        description = record.get("description") or ""

        if not description.strip():
            continue

        source_name = (
            f"Evidence Vault: "
            f"{record['evidence_type']} "
            f"[{record['id']}]"
        )

        sources[source_name] = description

    return sources


def analyze_evidence(record):
    """Identify possible skills within one evidence record."""

    description = record.get("description") or ""

    skills = extract_skills(
        description,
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
    """Consolidate proposed evidence-to-skill connections."""

    if records is None:
        records = list_evidence()

    skill_map = {}

    for record in records:

        for suggestion in analyze_evidence(record):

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
