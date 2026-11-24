"""Shared, typed domain records for evidence-driven career analysis."""

from dataclasses import dataclass
from datetime import datetime, timezone
from enum import StrEnum
from uuid import uuid4


class EvidenceConfidence(StrEnum):
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    UNASSESSED = "unassessed"


class FindingConfidence(StrEnum):
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    INSUFFICIENT = "insufficient"


class CorrectionStatus(StrEnum):
    UNREVIEWED = "unreviewed"
    CONFIRMED = "confirmed"
    CORRECTED = "corrected"
    DISMISSED = "dismissed"


class SkillRelationType(StrEnum):
    RELATED = "related"
    PARENT = "parent"
    CHILD = "child"
    TRANSFERABLE = "transferable"
    OCCUPATIONAL = "occupational"


def new_id() -> str:
    """Return a stable opaque identifier suitable for persisted domain records."""
    return str(uuid4())


def utc_timestamp() -> str:
    return datetime.now(timezone.utc).isoformat()


@dataclass(frozen=True)
class EvidenceReference:
    evidence_id: str
    position: int = 0


@dataclass(frozen=True)
class JobReference:
    id: str
    title: str
    url: str


@dataclass(frozen=True)
class CareerProfile:
    id: str
    name: str
    headline: str
    skills: str
    experience: str
    goals: str


@dataclass(frozen=True)
class Skill:
    id: str
    canonical_name: str
    taxonomy_version: str
    category: str = ""
    source: str = "user"
    aliases: tuple[str, ...] = ()


@dataclass(frozen=True)
class CareerRequirement:
    id: str
    requirement_type: str
    label: str
    description: str
    source_reference: str


@dataclass(frozen=True)
class CareerEvidence:
    id: str
    evidence_type: str
    description: str
    source_reference: str
    provenance: str
    confidence: EvidenceConfidence
    created_at: str


@dataclass(frozen=True)
class AnalysisFinding:
    id: str
    finding_type: str
    explanation: str
    source_reference: str
    supporting_evidence: tuple[EvidenceReference, ...]
    confidence: FindingConfidence
    algorithm_version: str
    created_at: str
    correction_status: CorrectionStatus = CorrectionStatus.UNREVIEWED
    correction_note: str = ""
