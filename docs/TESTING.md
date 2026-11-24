# Testing

## Local checks

Create an isolated environment and install the project test dependencies:

```console
python -m venv .venv
.venv/bin/python -m pip install -e '.[test,hosted]'
.venv/bin/python -m pytest
```

The CI workflow runs the test suite on Python 3.11, 3.12, and 3.13. It also
runs `pip-audit` and Bandit. Security tooling is installed by the workflow and
is not a runtime dependency.

## Test data and coverage

Automated tests use temporary SQLite databases, fictional employers and
synthetic resume text. They cover CLI and dashboard behavior, explicit
application approval, CSRF/Host/Origin checks, hosted authentication, document
limits, matching semantics, migrations, data export, and deletion.
Migration tests cover existing records, separate process restarts, concurrent
first opens, failure and schema-validation rollback, history validation, and
foreign-key integrity.

The Career DNA, Evidence Vault, and later intelligence workflows are not yet
implemented, so there are no end-to-end tests for those planned features.
Accessibility and cross-browser verification are also future work because
this Stage 1 change does not add a new interface.

## Reporting

Report the exact interpreter, test command, pass/fail counts, and security-tool
results. A dependency audit that skips a local editable package must identify
that limitation and still report the third-party dependency result separately.
