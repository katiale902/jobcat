
"""Evidence-based career capability discovery."""

import re
from dataclasses import dataclass, field

from .skill_taxonomy import (
    SKILL_TAXONOMY,
    TRANSFERABLE_SKILLS,
    TAXONOMY_VERSION,
)


MAX_SOURCE_LENGTH = 1024 * 1024


UNCERTAIN_CONTEXT = re.compile(
    r"\b(?:"
    r"no|not|never|without|"
    r"learning|studying|beginner|"
    r"interested in|planning to|"
    r"aspiring|want to learn|"
    r"currently pursuing|"
    r"lack of|limited experience"
    r")\b",
    re.IGNORECASE,
)


@dataclass
class SkillEvidence:

    source: str
    excerpt: str
    matched_term: str
    start: int
    end: int


@dataclass
class DetectedSkill:

    skill_id: str
    name: str
    category: str
    status: str = "unreviewed"
        review_id: str = ""
    review_note: str = ""

    evidence: list[SkillEvidence] = field(
        default_factory=list
    )


def skill_label(skill_id: str) -> str:

    special_names = {
        "html": "HTML",
        "css": "CSS",
        "sql": "SQL",
        "javascript": "JavaScript",
        "typescript": "TypeScript",
        "quickbooks": "QuickBooks",
        "ediscovery": "eDiscovery",
        "api_integration": "API Integration",
        "ux_design": "UX Design",
        "ui_design": "UI Design",
    }

    return special_names.get(
        skill_id,
        skill_id.replace("_", " ").title()
    )


def extract_skills(
    text: str,
    source: str = "Career profile"
) -> list[DetectedSkill]:

    if not text or not text.strip():
        return []

    if len(text) > MAX_SOURCE_LENGTH:
        raise ValueError("Career source exceeds analysis limit.")

    detected = []

    for category, skills in SKILL_TAXONOMY.items():

        for skill_id, aliases in skills.items():

            evidence = []
            seen_positions = set()

            for alias in sorted(aliases, key=len, reverse=True):

                pattern = (
                    r"(?<!\w)"
                    + re.escape(alias)
                    + r"(?!\w)"
                )

                for match in re.finditer(
                    pattern,
                    text,
                    re.IGNORECASE
                ):

                    start, end = match.span()

                    if any(
                        start < previous_end
                        and end > previous_start
                        for previous_start, previous_end
                        in seen_positions
                    ):
                        continue

                    line_start = text.rfind(
                        "\n", 0, start
                    ) + 1

                    line_end = text.find("\n", end)

                    if line_end == -1:
                        line_end = len(text)

                    line = text[line_start:line_end]

                    # Conservatively omit uncertain statements.
                    if UNCERTAIN_CONTEXT.search(line):
                        continue

                    excerpt_start = max(
                        line_start, start - 120
                    )

                    excerpt_end = min(
                        line_end, end + 120
                    )

                    evidence.append(
                        SkillEvidence(
                            source=source,
                            excerpt=text[
                                excerpt_start:excerpt_end
                            ].strip(),
                            matched_term=match.group(),
                            start=start,
                            end=end
                        )
                    )

                    seen_positions.add((start, end))

                    if len(evidence) >= 3:
                        break

                if len(evidence) >= 3:
                    break

            if evidence:

                detected.append(
                    DetectedSkill(
                        skill_id=skill_id,
                        name=skill_label(skill_id),
                        category=category,
                        evidence=evidence
                    )
                )

    return sorted(
        detected,
        key=lambda skill: (
            skill.category,
            skill.name
        )
    )


def identify_transferable_skills(
            if skill.status in {"dismissed", "corrected"}:
            continue
    skills: list[DetectedSkill]
) -> list[dict]:

    suggestions = {}

    for skill in skills:

        for capability in TRANSFERABLE_SKILLS.get(
            skill.skill_id, []
        ):

            if capability not in suggestions:

                suggestions[capability] = {
                    "name": capability,
                    "derived_from": [],
                    "status": "suggested"
                }

            suggestions[capability][
                "derived_from"
            ].append(skill.name)

    return sorted(
        suggestions.values(),
        key=lambda item: item["name"]
    )


def build_career_dna(
    sources: dict[str, str]
) -> dict:

    combined = {}

    for source, text in sources.items():

        for skill in extract_skills(text, source):

            if skill.skill_id not in combined:

                combined[skill.skill_id] = skill

            else:

                combined[skill.skill_id].evidence.extend(
                    skill.evidence
                )

    skills = sorted(
        combined.values(),
        key=lambda skill: (
            skill.category,
            skill.name
        )
    )

    categories = {}

    for skill in skills:

        categories.setdefault(
            skill.category, []
        ).append(skill)

    return {
        "taxonomy_version": TAXONOMY_VERSION,
        "total_skills": len(skills),
        "total_categories": len(categories),
        "categories": categories,
        "skills": skills,
        "transferable_skills":
            identify_transferable_skills(skills),
        "method": "Deterministic keyword extraction",
        "review_required": True
    }
