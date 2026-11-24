
# Contributing to Jobcat

Thanks for helping make Jobcat a useful, privacy-first job-search tool.

## Development

- Python 3.11 or newer is required.
- Install the project and test tools with `python -m pip install -e '.[test,hosted]'`.
- Run the test suite with `pytest`.
- Run the local dashboard with `jobcat-web`; it must not be exposed as a network
  service. Railway mode is separately configured as described in the README.
- Keep runtime dependencies minimal and personal resumes, application drafts,
  database files, and credentials out of commits.

## Project principles

- Keep all application submission manual and explicitly user-approved.
- Do not scrape job sites or bypass their terms, authentication, CAPTCHAs, or
  anti-bot controls. Only use public APIs or feeds the user is authorized to use.
- Do not invent qualifications or send personal information to external services.
- Add focused tests for behavior and document user-visible commands.

Please open a pull request with a concise description of the change and its tests.
