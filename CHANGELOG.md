# Changelog

## Unreleased

### Added

- Job Detective rules 1.2.0: rules carry a `kind`, either `scam` or
  `workplace`, so fraud warning signs are no longer mixed with legitimate-job
  concerns. New posting-stage scam signs found in the EMSCAD dataset:
  home-based clerical roles, "earn $X daily" pay claims and urgent hiring
  language.
- `scripts/benchmark_emscad.py` measures Job Detective on the 17,880-posting
  EMSCAD dataset: 11.8% of fake postings get a scam warning, against 0.08% of
  real ones.
- Job Detective rules 1.1.0: new warnings for chat-app interviews
  (Telegram, WhatsApp), gift card requests, cryptocurrency pay, package
  reshipping, personal email recruiters, unpaid trial work and mandatory
  overtime. Existing payment, transfer, sensitive-data, income and urgency
  rules now match common real-world wording.
- Regression corpus for Job Detective (`tests/test_job_detective.py`):
  scam wording that must be flagged and legitimate listings that must not be.
- Static asset tests that fail if a template loads a missing file or a
  script is not valid JavaScript.
- Quick capture script (`static/capture.js`) and styles, so "+ Save job"
  opens the capture dialog from any page.

- Added versioned, additive SQLite migrations, schema validation, and stable
  text identifiers for jobs and career profiles.
- Added career-intelligence foundation tables, typed domain records, and
  disabled-by-default feature flags.
- Added configurable versions for the existing deterministic keyword matching
  rules.
- Included new career-intelligence records in JSON export and delete-all.
- Added architecture, implementation, data, analysis, data-source, privacy,
  threat-model, testing, and decision documentation.

### Preserved

- Existing CLI and dashboard workflows, integer database IDs, local-first
  storage, manual application approval, and submission confirmation.

### Fixed

- `workspace.js` began with a stray copy of the command palette HTML, so it
  failed to load and Focus Mode and Energy Mode never worked.
- Negation now applies only in the same clause and near the match:
  "No interview needed, just pay a training fee" is flagged again.
- The "Unpaid trial work" and "Mandatory overtime" dealbreakers had no
  detection rule and could never be triggered.
- Removed an empty stray `job_sources` file from the repository root.

- Serialize first-time database migration and roll back all pending changes if
  a migration or schema validation fails.
- Require pypdf 6.21.4 or newer within the existing upper major bound to avoid
  known vulnerabilities in older document-parser versions.
