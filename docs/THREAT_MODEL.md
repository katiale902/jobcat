# Threat model

## Scope and security review

This model covers the local Flask dashboard and CLI, SQLite records, imported
resume documents, configured JSON feeds, and the optional single-user Railway
deployment. A read-only review of the repository on 2026-11-24 found **no
actionable vulnerabilities** in the reviewed code. It verified the protections
listed below; this is not a guarantee of security or a replacement for
continuous dependency and runtime review.

## Assets

- Resume text, career profile, skills, evidence, drafts, application answers,
  interview notes, and job-search history.
- Local database and exports, plus any Railway volume backups or snapshots.
- Hosted OAuth client secret, session-signing key, and revocable session
  records.
- Integrity of findings, evidence provenance, approval state, and
  user-confirmed outcomes.

## Trust boundaries and threats

| Boundary / input | Threats | Current controls |
|---|---|---|
| Browser to local dashboard | Cross-site requests, hostile Host headers, remote-network exposure | Loopback binding; Host and Origin validation; session CSRF token for non-GET requests; no-store and defensive response headers |
| Browser to hosted dashboard | Account takeover, forged OAuth responses, session theft, proxy-host confusion | Exact HTTPS host/proxy checks; OAuth state and PKCE; configured numeric GitHub user ID; secure HttpOnly cookie; hashed server-side expiring/revocable session; single-worker deployment guidance |
| User/feed data to SQL and HTML | SQL injection, stored XSS, terminal escape injection | Bound SQL parameters; Jinja autoescaping and CSP; CLI output removes terminal control sequences |
| Resume upload to parsers | Oversized files, parser abuse, path traversal, archive bombs | Upload byte limit; filenames are not used as filesystem paths; PDF page and text caps; DOCX entry/expanded-size caps; local extraction only |
| Configured feed to network client | SSRF, unsafe URL schemes, redirects to non-HTTPS targets, oversized or stalled responses | HTTPS required for feeds; HTTP(S) URL validation and credential rejection; HTTPS redirect handler; timeout and response-size caps |
| Local storage and logs | Private records in Git or accidental logging | Private data patterns excluded by `.gitignore`; request logging is quiet in local server; hosted OAuth failures log a generic warning |
| Application workflow | False submission state or unsupported qualification claims | Explicit draft review and `APPROVE`; explicit user `SUBMITTED` confirmation; fact-preserving local templates; estimate-only keyword matching |

## Residual risks

- Local mode is intended for a trusted machine. Other local users, malware,
  browser extensions, filesystem backups, and process memory are outside its
  isolation boundary.
- A configured feed is contacted by the machine running Jobcat. Hostname
  validation does not prevent DNS rebinding or all private-address SSRF cases.
  Only add feeds the user is authorized to access and trusts; future feed
  expansion should add explicit address/redirect restrictions.
- PDF/DOCX libraries process untrusted files. Resource limits reduce exposure
  but do not eliminate parser vulnerabilities. Keep dependencies patched and
  use synthetic samples for automated tests. Jobcat requires pypdf 6.21.4 or
  newer within the 6.x series; older permitted versions included known
  resource-exhaustion vulnerabilities such as
  [GHSA-cggf-277g-3q54](https://github.com/advisories/GHSA-cggf-277g-3q54).
- The optional hosted Gunicorn 23.0.0 had no matching advisory in the GitHub
  advisory query at review time. It serves WSGI, not the ASGI parser affected
  by [CVE-2026-134820](https://nvd.nist.gov/vuln/detail/CVE-2026-134820)
  (Gunicorn 25.2.0 through versions before 27.0.0). Maintain the current major
  constraint pending separate compatibility and deployment review.
- Railway stores private records outside the user's device. Host-level or
  project-level administrators and backups remain within the hosting provider's
  trust boundary; this is not end-to-end encryption.
- The default local signing key is ephemeral, so local sessions reset after
  restart. Railway signing credentials must be protected and rotated if
  exposed.
- JSON exports and user-created resume files are outside database deletion.

## Ongoing verification

- Run the test suite on each supported Python version.
- Run `pip-audit` and Bandit as in `.github/workflows/tests.yml`.
- Add focused regression tests for any security-sensitive code changes.
- Keep network access, logging, and data retention minimal; do not transmit
  career data to optional services without a separate, explicit user decision.
