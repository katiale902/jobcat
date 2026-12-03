# Changelog

## Unreleased

### Added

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

- Serialize first-time database migration and roll back all pending changes if
  a migration or schema validation fails.
- Require pypdf 6.21.4 or newer within the existing upper major bound to avoid
  known vulnerabilities in older document-parser versions.
