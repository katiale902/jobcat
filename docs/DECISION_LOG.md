# Decision log

## 2026-11-24 — Preserve the local-first SQLite and CLI/dashboard architecture

**Decision:** Build on the existing Python package, Flask dashboard, CLI, and
SQLite database rather than replacing them.

**Reason:** The existing workflows are functional, tested, and include local
resume handling, explicit application approval, and data export/deletion.
Replacing them would risk existing data and user-facing behavior.

## 2026-11-24 — Use additive versioned migrations

**Decision:** Apply numbered SQLite migrations transactionally and preserve
existing integer primary keys while adding stable text identifiers.

**Reason:** Existing CLI and database records use integer IDs. Stable IDs are
needed for new cross-record evidence and analysis references, but changing
legacy identifiers is unnecessary and risks compatibility.

**Review update:** Pending migrations and schema validation now share one
transaction. Migration history is rechecked after acquiring the SQLite write
lock to avoid concurrent initialization races.

## 2026-11-24 — Keep unfinished modules disabled

**Decision:** Add separate disabled-by-default flags for Career DNA,
evidence analysis, and opportunity discovery.

**Reason:** This allows independent rollout without exposing incomplete
features. The existing job-search workflow and keyword matcher remain
available.

## 2026-11-24 — Confidence describes evidence quality, not hiring likelihood

**Decision:** Findings store a constrained confidence classification alongside
the algorithm version and supporting evidence links.

**Reason:** Jobcat must not imply hiring probabilities. Explicit provenance,
versioning, and user correction status make uncertainty reviewable.

## 2026-11-24 — No occupational taxonomy import in the foundation

**Decision:** Provide versioned taxonomy fields and skill relationships, but
do not download or bundle O*NET or ESCO content yet.

**Reason:** O*NET's public licensing information distinguishes bulk data,
Web Services data, and third-party exceptions. ESCO is downloadable and
available as an API, but the data reuse notice and API software license are
separate considerations. Each exact dataset, license, attribution, and
redistribution condition must be checked before importing or distributing it.
The preliminary source review is recorded in
[the implementation plan](IMPLEMENTATION_PLAN.md).

## 2026-11-24 — Keep rule-driven analysis deterministic and configurable

**Decision:** Preserve the existing keyword-coverage algorithm and allow
callers to pass explicit, versioned stop-word rules.

**Reason:** Existing matching output remains compatible; future findings can
identify which deterministic rule set produced them. External AI is not a
runtime dependency.
