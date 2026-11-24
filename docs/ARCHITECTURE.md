# Architecture

## Current system

Jobcat is a Python package with a Flask browser dashboard, a command-line
interface, and SQLite persistence. It runs locally by default. An optional
Railway mode is separately authenticated for one configured GitHub account;
it is not a multi-user deployment.

```text
CLI (cli.py) ───────────┐
                       ├── domain/service modules ── database.py ── SQLite
Flask dashboard (web.py)┘
       │                       │
       ├── Jinja templates     ├── local resume extraction
       └── static CSS          └── authorized JSON feeds (user configured)
```

### Responsibilities

- `cli.py`: command parsing, output sanitization, and user-confirmed approval
  and submission workflow.
- `web.py`: dashboard routes, request security controls, templates, export,
  and deletion.
- `jobs.py`: job and authorized-feed operations, URL validation, and bounded
  feed retrieval.
- `database.py` and `migrations.py`: SQLite connections, foreign-key setup,
  versioned migrations, and schema validation.
- `resume.py` and `documents.py`: local text import, bounded PDF/DOCX
  extraction, and fact-preserving draft ordering.
- `matching.py`: deterministic keyword coverage with configurable, versioned
  stop-word rules. The result is an estimate, never a hiring probability.
- `applications.py`, `approval.py`, `tracker.py`, and `cover_letter.py`:
  local drafts, explicit approval, user-confirmed submissions, and outcome
  tracking.
- `hosted.py`: optional Railway configuration, GitHub OAuth, and revocable
  server-side sessions.

Current SQL access is colocated with feature services rather than split into a
separate repository layer. This is retained to avoid a broad rewrite. New
modules should introduce a repository/service boundary only where it reduces
duplication or gives a concrete testability benefit.

## Persistence and migrations

SQLite remains the source of truth. `connect()` applies pending migrations
before returning a connection and validates the presence of required
foundation columns. Pending migrations run together in one immediate
transaction and are recorded in `schema_migrations`. Concurrent first opens
serialize and recheck migration history after acquiring the write lock; a
failed migration or schema validation rolls back the pending batch.
Migrations are additive; existing integer
primary keys and external CLI job IDs remain unchanged.

Stable text IDs are added alongside the existing integer IDs for jobs and the
singleton career profile. New taxonomy, evidence, requirement, and finding
records use text IDs. IDs are opaque and are not a source of identity or
authorization.

## Career-intelligence foundation

The schema now has tables for skills and taxonomy relations, evidence,
requirements, findings, evidence links, and feature flags. Typed domain
records are in `domain.py`. Findings preserve a human explanation,
source-reference, supporting evidence references, an evidence-quality
classification, algorithm version, creation time, and user correction state.
Confidence is not a hiring likelihood.

Flags for `career_dna`, `evidence_analysis`, and `opportunity_discovery` are
inserted disabled. The current UI and CLI do not expose incomplete features.
The existing keyword matcher remains enabled and retains its prior default
results.

## Data flow and privacy

Resumes and profiles are imported or edited locally and stored in SQLite.
Matching and draft generation run locally. Configured JSON feed requests
receive feed URLs and normal HTTP metadata, not resumes or profile content.
No mandatory AI service or external career-data service is part of the
runtime.

The dashboard offers JSON export and explicit record deletion. Exported JSON,
database files, original resume files, volume backups, and snapshots are
separate copies; deleting one does not erase the others.

## Runtime boundaries

- Local dashboard binding is `127.0.0.1`; Host and Origin checks and CSRF
  tokens guard requests.
- Railway mode is enabled explicitly, validates the configured HTTPS host,
  and restricts access to one configured GitHub user ID.
- Feed URLs are outbound requests to user-configured sources; size and timeout
  limits and HTTPS-only feed configuration apply.
- Resume parsing is local, with byte, page, archive-expansion, and extracted
  text limits.
- Job and profile text is untrusted. Templates use autoescaping, and CLI
  output strips terminal control sequences.

## Known limitations

- The Flask route module is broad and combines request handling with some SQL;
  it remains unchanged except for the new export/deletion records.
- The career profile is still largely free-form; the Career DNA workflow and
  structured evidence capture are not implemented.
- The new tables are an additive foundation, not a claim that the Career DNA
  engine or opportunity-discovery module is complete.
- No migration rollback is provided. Migrations must remain additive and
  preserve existing data.
