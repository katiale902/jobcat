# Jobcat implementation plan

## Product direction

Jobcat is evolving from a local job-search organizer into a personal career
intelligence platform. Its differentiators are capability-based career context,
unconventional opportunity discovery, candidate-centered job evaluation, and
traceable evidence. All analytical output remains explainable, uncertain where
appropriate, and subject to user review.

The verified starting point is the existing Python 3.11+ Flask dashboard,
`jobcat` CLI, and local SQLite store. The implementation is intentionally
incremental; existing workflows and records take precedence over a rewrite.

## Baseline assessment

- The README, contribution guide, `pyproject.toml`, source, templates, CI
  workflow, and test suite were inspected.
- Baseline: **27 tests passed** using the declared dependencies in an isolated
  virtual environment.
- Existing records are stored in SQLite tables for jobs, sources, resumes,
  applications, career profile, job details, reminders, and (in hosted mode)
  revocable sessions. The schema was initialized on connection with
  `CREATE TABLE IF NOT EXISTS` plus one ad hoc `source_url` column upgrade.
- The dashboard is a Flask app; CLI commands live in `src/jobcat/cli.py`.
  Existing matching is deterministic keyword coverage, not a hiring
  prediction. Resume extraction is local and bounded. Application submission
  remains explicitly manual.
- The project has no prior architecture, data dictionary, threat model, or
  decision-log documents. README feature descriptions mostly describe the
  implemented job-search workflow; planned career-intelligence features are
  not yet implemented.
- A read-only security review found **no actionable vulnerabilities** in the
  reviewed repository. Existing controls and residual risks are documented in
  [the threat model](THREAT_MODEL.md).
- `pip-audit` found no known vulnerabilities in resolved third-party
  dependencies. The editable local `jobcat` package is skipped because it is
  not a PyPI distribution. The installed `pypdf` 6.21.4 and optional `gunicorn`
  23.0.0 are behind the latest listed versions (7.1.1 and 27.0.1 respectively),
  but the project intentionally caps them below those major versions. Keep
  those compatibility bounds until the newer majors are reviewed and tested.

## Stage 1 — Architecture, security, and data foundation

### Completed in this change

- Added atomic, versioned SQLite migrations. The migration path adds stable
  opaque IDs without replacing existing integer IDs or deleting records.
- Added schema validation for required foundation tables and columns.
- Added typed domain records for profiles, jobs, skills, evidence,
  requirements, and findings. Finding records include provenance, evidence
  references, an evidence-quality confidence class, algorithm version, time,
  and user correction state.
- Added storage for versioned skills, aliases, skill relationships, evidence,
  requirements, findings, and feature flags. New analytical features default
  off and can be toggled independently in code.
- Made the existing matching algorithm accept explicit versioned rules while
  preserving its default behavior and estimate-only semantics.
- Extended JSON export and confirmed deletion to include new user records.
- Added focused migration, stable-ID, feature-flag, rule-version, export, and
  deletion tests.
- Added architecture, data dictionary, threat model, and decision log docs.

### Follow-up work

- Add repositories/services around the new tables when a consuming feature is
  introduced; do not build unused abstraction layers.
- Add migration backups/restore guidance and broader failure-injection tests
  before introducing more complex migrations.
- Add accessible reusable UI components as new dashboard workflows are built.
- Keep any future feed configuration behind SSRF protections and explicit
  authorization; do not expand feed access by default.

## Stage 2 — Career DNA engine (planned)

The repository currently has a single free-form career-profile row and
resume-based keyword matching. It does **not** yet model employment history,
responsibilities, accomplishments, education, interests, preferences,
user-confirmed experience duration, or supporting evidence as structured
Career DNA.

Planned work, only after confirming complete requirements:

- Build a user-editable career profile from employment, projects, education,
  training, skills, goals, and preferences. Do not infer facts without review.
- Add a versioned skill taxonomy with aliases, categories, parent/child,
  related, transferable, and occupational relations.
- Link any derived capability or requirement to user-provided evidence and
  source provenance. Separate an absent resume mention from absent
  qualification.
- Add user-visible confirmation/correction flows and explainable rules.
- Evaluate O*NET and ESCO before importing data. Current public license
  summaries suggest both may be usable, but permissions differ by dataset,
  API, and third-party content. Preserve source, version, attribution, and
  applicable license for every imported taxonomy record; do not redistribute
  data until the exact source terms are checked.

### Occupational data-source review (checked 2026-11-24)

| Source | Access and license findings | Implementation decision |
|---|---|---|
| [O*NET Database](https://www.onetcenter.org/database.html) | The downloadable O*NET 31.0 database is published under CC BY 4.0, with license exceptions for some third-party material. The [O*NET Web Services data license](https://services.onetcenter.org/help/license_data) separately applies to API data and requires a registered account; API rights are not transferable or sublicensable. | Suitable for a future, versioned import only after selecting the exact files and checking their exception/attribution notices. Do not treat API data as freely redistributable. |
| [ESCO data](https://esco.ec.europa.eu/en/use-esco) | The classification is available as downloads and through an API. The [copyright notice](https://esco.ec.europa.eu/en/copyright-notice-esco-skills-competences) says EU-owned content is generally CC BY 4.0 unless otherwise indicated; attribute the source and indicate changes. The [API page](https://esco.ec.europa.eu/en/use-esco/use-esco-services-api) describes the API software license as EUPL 1.2, which is distinct from the classification data license. | Suitable for a future taxonomy evaluation. Check current API access/rate limits and per-dataset notices before automated access or redistribution. |

This is a preliminary source review, not legal advice. No external taxonomy was
downloaded or bundled. Re-check the live license and access terms at the time
of any import or release.

## Later platform modules

The supplied specification ends during the external-data-source requirement;
no later-stage acceptance criteria were provided. Opportunity discovery,
candidate-centered job evaluation, qualification-gap guidance, outcome
learning, and additional modules remain unimplemented and are not represented
as completed work.

## Compatibility and rollout

- Keep supported Python at 3.11 or newer and avoid mandatory external APIs.
- Keep local SQLite as the default store and preserve all current CLI commands,
  dashboard workflows, and application approval gates.
- Apply only additive migrations; never drop or rewrite user records.
- Keep the dashboard loopback-only by default. Hosted mode remains a separate,
  explicit single-user deployment.
- Use synthetic data in tests. Do not transmit private career data to third
  parties.
