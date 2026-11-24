# Data dictionary

All records are stored locally in SQLite by default. Timestamps on legacy
tables are SQLite `CURRENT_TIMESTAMP` values; new domain records may use ISO
8601 UTC timestamps. IDs are opaque identifiers. Existing integer IDs remain
for compatibility; stable text IDs are additive.

## Existing workflow tables

| Table | Purpose | Important fields |
|---|---|---|
| `jobs` | Saved job listings | Integer `id`; stable `stable_id`; source and source URL; external ID; title, employer, URL, description, location, remote status, country, experience and employment type |
| `sources` | User-configured JSON feeds | Integer `id`; unique HTTPS feed `url`; creation time |
| `resumes` | Imported local resume text | Integer `id`; original filename/name; extracted `content`; creation time |
| `applications` | Drafts and user-confirmed application outcomes | Job and resume foreign keys; status; tailored resume, letter and answers; notes and follow-up date |
| `career_profile` | Existing singleton free-form profile | Integer key `id=1`; stable `stable_id`; name, headline, skills, experience and goals |
| `job_details` | Per-job UI and outcome details | Job foreign key; favorite, salary/currency, board stage and interview notes |
| `reminders` | User-created follow-up reminders | Job foreign key; due date, note and completion state |
| `hosted_sessions` | Optional Railway sign-in sessions | SHA-256 token hash and expiration; created by hosted mode only |

## Career-intelligence foundation tables

| Table | Purpose | Important fields |
|---|---|---|
| `skills` | Versioned canonical skills | Text `id`; canonical name; taxonomy version; category; source |
| `skill_aliases` | Alternate labels for a skill | Skill foreign key; alias; source |
| `skill_relations` | Typed taxonomy relationships | Source/target skill IDs; relation type (`related`, `parent`, `child`, `transferable`, `occupational`); source |
| `career_evidence` | User-provided evidence references | Text `id`; evidence type and description; source reference; provenance; evidence-quality confidence |
| `career_requirements` | A job or career requirement for analysis | Text `id`; requirement type, label and description; source reference |
| `analysis_findings` | Explainable analytical findings | Text `id`; finding type and explanation; source reference; confidence; algorithm version; creation time; correction status and note |
| `finding_evidence` | Ordered evidence supporting findings | Finding/evidence foreign keys and position |
| `feature_flags` | Independent module switches | Name; enabled state; description and update time |
| `schema_migrations` | Applied database schema versions | Version, migration name and application time |

## Invariants and privacy

- `analysis_findings.confidence` is one of `high`, `medium`, `low`, or
  `insufficient`; it describes evidence quality, not employment likelihood.
- `career_evidence.confidence` is one of `high`, `medium`, `low`, or
  `unassessed`.
- Finding correction status is `unreviewed`, `confirmed`, `corrected`, or
  `dismissed`. A correction note records the user's own interpretation.
- `finding_evidence` preserves the explicit connection between a finding and
  supporting evidence. Evidence cannot be deleted while referenced by an
  existing finding.
- All three unfinished product-module feature flags default to disabled.
- New career-intelligence tables are included in export and the explicit
  delete-all action. Deletion also resets feature flags to disabled.
- Evidence descriptions and resume-derived text can contain highly sensitive
  personal data; they must not be logged or sent to external services.
