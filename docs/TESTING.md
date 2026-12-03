# Testing

## Local checks

Create an isolated environment and install the project test dependencies:

```console
python -m venv .venv
.venv/bin/python -m pip install -e '.[test,hosted]'
.venv/bin/python -m pytest
```

The CI workflow runs the test suite on Python 3.11, 3.12, and 3.13. It also
runs `pip-audit` and Bandit. The security job upgrades runner-provided
setuptools before auditing the installed environment, without ignoring
advisories. Security tooling is not a runtime dependency.

## Test data and coverage

Automated tests use temporary SQLite databases, fictional employers and
synthetic resume text. They cover CLI and dashboard behavior, explicit
application approval, CSRF/Host/Origin checks, hosted authentication, document
limits, matching semantics, migrations, data export, and deletion.
Migration tests cover existing records, separate process restarts, concurrent
first opens, failure and schema-validation rollback, history validation, and
foreign-key integrity.

Flask integration tests cover adding and deleting Evidence Vault records,
explicitly enabling Career DNA and reviewing an evidence-backed skill,
opening Career Discovery, saving a Job Detective investigation and viewing
its history, and rendering an opportunity comparison with its static script.
These tests do not execute JavaScript or verify accessibility, cross-browser
behavior, or deployment.

## Reporting

Report the exact interpreter, test command, pass/fail counts, and security-tool
results. A dependency audit that skips a local editable package must identify
that limitation and still report the third-party dependency result separately.
