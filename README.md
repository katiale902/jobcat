
# 🐈 Jobcat

**See beyond your resume.**

Jobcat is a local-first personal career intelligence platform built around a simple idea: your next career should be informed by evidence, not limited by your last job title.

The browser workspace and command-line assistant combine job-search organization, professional evidence, opportunity analysis, career discovery, and human-controlled application preparation.

> Evidence before inference. Privacy by design. Human agency by default.

---

## About Jobcat

Traditional job platforms focus on matching candidates to vacancies.

Jobcat takes a different approach.

It is designed to help individuals understand their professional capabilities, uncover alternative career pathways, investigate employment opportunities, identify development areas, and make informed career decisions.

Jobcat is not designed to replace human judgment. It is designed to strengthen it.

---

## Core Features

- Personal career dashboard
- Professional profile management
- PDF, DOCX, and text resume imports
- Manual job capture
- Authorized job-feed integration
- Transparent resume-to-job matching
- Editable resume and cover-letter drafts
- Application tracking
- Interview preparation
- Follow-up reminders
- Favorite opportunities
- Light and dark appearance
- Local SQLite storage
- Personal data export and deletion
- Explicit human approval before application submission

Jobcat never submits applications automatically.

Users review and approve their application materials before submitting them independently through the employer's official website.

---

## Career Intelligence Workspace

These modules are available in the development dashboard. Automated tests
exercise adding and deleting vault evidence, reviewing a Career DNA finding,
opening Career Discovery, saving and viewing a Job Detective investigation,
and comparing saved opportunities. This is not full browser or deployment
verification. Reverse Job Matching is not yet a dashboard feature.

### 🧬 Career DNA

Discover the capabilities hidden within your professional experience.

- Professional skill extraction
- Cross-industry capability mapping
- Transferable skill suggestions
- Professional evidence excerpts
- User-confirmed skill reviews
- Skill correction and dismissal
- Explainable capability analysis

Career DNA distinguishes detected skills from user-confirmed capabilities.

### ◈ Evidence Vault

Build a structured collection of professional evidence.

- Employment experience
- Educational achievements
- Certifications
- Professional projects
- Training
- Volunteer experience
- Work samples
- Professional accomplishments
- Suggested skill connections

Professional claims should be supported by evidence rather than assumptions.

### ⊙ Job Detective

Investigate opportunities before committing to them.

- Potential recruitment warning signs
- Compensation transparency
- Employment information gaps
- Workplace expectation indicators
- Positive employment signals
- Supporting listing excerpts
- Suggested employer questions
- Persistent investigation records
- Human review of detected concerns

Job Detective identifies language patterns and potential concerns. It does not independently determine whether an employer is fraudulent.

Warnings come in two kinds. **Scam warning signs** (upfront fees, early requests for an SSN or bank details, chat-app interviews, gift cards, reshipping, home-based clerical bait) suggest recruitment fraud. **Workplace concerns** (commission-only pay, constant availability, mandatory overtime) are worth clarifying but appear on many genuine jobs.

#### Measured accuracy

Against [EMSCAD](https://www.kaggle.com/datasets/shivamb/real-or-fake-fake-jobposting-prediction), 17,880 real job ads from 2012 to 2014 with 866 labelled fraudulent, rules 1.2.0 give:

| Measure | Result |
| --- | --- |
| Fake postings with a scam warning | 102 of 866 (11.8%) |
| Real postings with a scam warning | 13 of 17,014 (0.08%) |
| Scam warnings that were on fake postings | 88.7% |

Most fake postings in this dataset look like ordinary job ads; the requests for money or personal data come later, in messages. Job Detective is strongest on that later stage, which the regression corpus in `tests/test_job_detective.py` covers. Three rules added in 1.2.0 were tuned on half of the dataset and checked on the other half (12.9% of held-out fakes caught, 3 of 8,536 real postings warned). Reproduce with `python scripts/benchmark_emscad.py`, which downloads the CC0 dataset once into a cache folder. The dataset is not stored in this repository.

### ◫ Opportunity Comparison

Compare employment opportunities side by side.

- Compare two to four saved opportunities
- Compensation comparison
- Work arrangement comparison
- Employment benefit indicators
- Listing transparency
- Recruitment concerns
- Reviewed investigation findings
- Unanswered employer questions
- Decision considerations

Unknown information remains unknown rather than being automatically classified as negative.

### ✳ Hidden Career Discovery

Explore professional possibilities beyond your current job title.

- Curated career pathways
- Cross-industry career exploration
- Confirmed skill connections
- Unreviewed professional capabilities
- Core evidence gaps
- Suggested development roadmaps
- Portfolio project recommendations
- Alternative job-search titles

The initial catalog contains 15 illustrative career pathways.

Career discovery uses professional evidence rather than hiring probabilities or independently verified occupational qualifications.

### ⇄ Reverse Job Matching

Evaluate whether an employer meets your expectations.

- Minimum compensation preferences
- Preferred work arrangements
- Maximum weekly working hours
- Employment type preferences
- Professional priorities
- Required versus preferred conditions
- Personal deal-breakers
- Compatibility explanations
- Suggested employer questions

Professional qualifications and personal compatibility are evaluated independently.

**Status:** Engine code prepared. Preference persistence, structured job conditions, and browser integration remain under development.

---

## Productivity Workspace

### Focus Mode

Designed to reduce unnecessary distractions and support focused career development.

### Energy Mode

Suggests career-related tasks based on available time and selected energy levels.

### Command Palette

Provides keyboard-driven navigation across the workspace.

### Quick Capture

Allows users to save opportunities without interrupting their current workflow.

These workspace enhancements are pending integration verification.

---

## Technology Stack

| Technology | Purpose |
| --- | --- |
| Python | Backend and analysis engines |
| Flask | Browser application |
| SQLite | Local database |
| Jinja | Server-rendered templates |
| HTML | Interface structure |
| CSS | Responsive visual design |
| JavaScript | Browser interactions |
| GitHub | Source control |
| Railway | Optional private hosting |
| GitHub OAuth | Hosted authentication |
| Pytest | Automated testing |

The current intelligence modules do not require an external AI service.

---

## Architecture

```mermaid
flowchart TD
    A[Jobcat Workspace] --> B[Flask Application]
    C[Command Line Interface] --> D[Application Services]
    B --> D
    D --> E[(SQLite Database)]
    D --> F[Professional Intelligence]
    D --> G[Opportunity Intelligence]

    F --> H[Career DNA]
    F --> I[Evidence Vault]
    F --> J[Career Discovery]

    G --> K[Job Detective]
    G --> L[Opportunity Comparison]
    G -. In Development .-> M[Reverse Matching]

    J -. Planned .-> N[Proof of Skill]
    D -. Planned .-> O[Career Simulator]
    D -. Planned .-> P[Rejection Lab]
    D -. Planned .-> Q[Market Radar]
    D -. Planned .-> R[Application ROI]
```

The diagram represents the intended architecture rather than a verified deployment topology.

Persistent evidence relationships across all analysis findings remain under development.

---

## Design Principles

### Evidence Before Inference

Professional recommendations should be grounded in available information.

### Explainable Intelligence

Analysis should provide supporting evidence, transparent rules, and understandable limitations.

### Human Agency

The user remains responsible for every career decision and application submission.

### Privacy by Design

Professional information should remain within the user's configured Jobcat environment.

### Unknown Is Not Negative

Missing evidence does not establish that a skill, benefit, or employment condition is absent.

### No Fabricated Qualifications

Jobcat must never invent professional experience, education, certifications, or achievements.

### Accessible Productivity

The workspace is designed around clarity, reduced cognitive overload, responsive layouts, and keyboard navigation.

---

## Installation

Requires Python 3.11 or newer.

```console
python -m pip install .
jobcat setup
jobcat-web
```

Open:

```text
http://127.0.0.1:8765
```

The default browser dashboard binds only to loopback and is designed for one trusted local user.

Do not expose the local dashboard through a public interface, proxy, or tunnel.

---

## Getting Started

1. Create your professional profile.
2. Import your resume.
3. Save an employment opportunity.
4. Review the job description.
5. Compare the opportunity against your resume.
6. Prepare and edit your application materials.
7. Review every detail.
8. Type `APPROVE` to approve the draft.
9. Submit the application yourself.
10. Type `SUBMITTED` after completing the submission.
11. Track the outcome in your application board.

Application approval is not application submission.

---

## Application Board

Jobcat organizes opportunities into six stages:

| Stage | Description |
| --- | --- |
| Saved | Opportunity collected for review |
| Drafting | Application materials being prepared |
| Applied | User-confirmed submission |
| Interviewing | Interview process underway |
| Offer | Employment offer received |
| Rejected | Opportunity marked unsuccessful |

Follow-up reminders appear within the dashboard.

External reminder notifications are not currently supported.

The career profile is stored independently and does not automatically modify imported resumes or generated application materials.

---

## Command Line Interface

Jobcat includes a command-line interface for managing professional information and employment opportunities.

### Save an opportunity

```console
jobcat jobs add --title "Python Engineer" --company "Example Co" --url "https://employer.example/jobs/123" --description "Python, SQL, APIs" --remote --country Canada --experience mid --employment-type full-time
```

### Import a resume

```console
jobcat resume import ./my-resume.txt
```

### Compare an opportunity

```console
jobcat match 1
```

### Prepare an application

```console
jobcat prepare 1
```

### Prepare an application with an answer

```console
jobcat prepare 1 --answer "Why this role?=Add your own truthful answer"
```

### Review application materials

```console
jobcat review 1
```

### Open an approved application

```console
jobcat apply 1
```

The user must submit the application independently.

### Confirm manual submission

```console
jobcat track confirm-submitted 1
```

### Track application outcomes

```console
jobcat track update 1 --status interview --follow-up-date 2026-12-01
jobcat track list
jobcat stats
```

---

## Available Commands

Run `jobcat --help` or the relevant command with `--help` for additional options.

| Command | Purpose |
| --- | --- |
| `setup` | Initialize the local database |
| `search` | Search configured authorized feeds |
| `jobs add` | Save an opportunity |
| `jobs list` | List saved opportunities |
| `jobs show` | Inspect an opportunity |
| `jobs delete` | Delete an opportunity |
| `resume import` | Import a resume |
| `resume list` | List imported resumes |
| `resume show` | Inspect resume information |
| `resume draft` | Prepare a resume draft |
| `match` | Compare a resume with a job |
| `cover-letter` | Generate a cover-letter draft |
| `prepare` | Prepare application materials |
| `review` | Review and approve materials |
| `apply` | Open an approved opportunity |
| `track list` | View tracked applications |
| `track show` | Inspect a tracked application |
| `track update` | Update application status |
| `track delete` | Delete a tracking record |
| `track confirm-submitted` | Confirm manual submission |
| `stats` | View application statistics |

---

## Authorized Job Feeds

Jobcat does not scrape websites or bypass platform restrictions.

Only configure public APIs or JSON feeds that you are authorized to use.

### Remote OK

```console
jobcat sources add remoteok
jobcat search "engineer" --remote
jobcat sources list
```

The Remote OK adapter imports listings through its public API.

Jobcat preserves source attribution and distinguishes the source listing URL from the application URL.

Users are responsible for complying with applicable API terms and verifying application destinations.

### Custom JSON Feeds

Authorized feeds may return a JSON list or an object containing a `jobs` list.

Supported fields include:

- `title`
- `company`
- `company_name`
- `url`
- `application_url`
- `apply_url`
- `id`
- `description`
- `location`
- `remote`
- `country`
- `experience`
- `experience_level`
- `employment_type`
- `job_type`

Listings are deduplicated using their application URL and, when available, source-specific external identifiers.

No job feed is configured by default.

---

## Application Draft Editing

Export application drafts:

```console
jobcat prepare 1 --export-dir ./private-drafts
```

After editing the exported files, save them back into Jobcat:

```console
jobcat prepare 1 --resume-draft ./private-drafts/jobcat-1-resume.txt --cover-letter-draft ./private-drafts/jobcat-1-cover-letter.txt
```

Application answers must be supplied by the user.

Jobcat does not fabricate qualifications or application responses.

---

## Local Storage

By default, Jobcat stores private information in:

```text
~/.jobcat/
```

The storage location can be changed using:

```text
JOBCAT_HOME
```

The database may contain:

- Career profiles
- Imported resumes
- Professional evidence
- Skill reviews
- Saved opportunities
- Application drafts
- Investigation records
- Application outcomes
- Follow-up reminders
- Feature settings

Keep the database directory private.

Do not commit personal records, resumes, application drafts, database files, or credentials to GitHub.

---

## Private Railway Deployment

Jobcat supports an explicitly configured private, single-user Railway pilot.

This deployment mode is intended for one trusted GitHub account.

Multi-user deployment is not supported.

### Deployment Requirements

- Railway service
- Persistent Railway volume
- HTTPS Railway domain
- GitHub OAuth application
- Authorized numeric GitHub account ID
- Cryptographically random application secret

### Persistent Volume

Attach a Railway volume mounted at:

```text
/data
```

Configure the Jobcat data directory as:

```text
/data/jobcat
```

### GitHub OAuth

Create a GitHub OAuth application.

Set its homepage URL to your Railway HTTPS domain.

Set its authorization callback URL to:

```text
https://YOUR-DOMAIN/auth/github/callback
```

### Environment Variables

Configure these variables through Railway's environment settings.

| Variable | Value |
| --- | --- |
| `JOBCAT_MODE` | `railway` |
| `JOBCAT_PUBLIC_URL` | Your exact HTTPS origin |
| `JOBCAT_HOME` | `/data/jobcat` |
| `JOBCAT_GITHUB_CLIENT_ID` | GitHub OAuth client ID |
| `JOBCAT_GITHUB_CLIENT_SECRET` | GitHub OAuth client secret |
| `JOBCAT_GITHUB_USER_ID` | Authorized numeric GitHub account ID |
| `JOBCAT_SECRET_KEY` | Unique random secret of at least 32 characters |

Do not store real credentials in this repository.

Railway supplies `RAILWAY_VOLUME_MOUNT_PATH` automatically.

The application refuses to start when its required hosted configuration or persistent storage requirements are not satisfied.

### Hosted Authentication

The hosted authentication design includes:

- GitHub OAuth
- OAuth state validation
- PKCE
- Numeric account authorization
- Signed session cookies
- Server-side session revocation
- Twelve-hour session expiration
- HTTPS origin validation

GitHub access tokens are not retained.

Railway terminates HTTPS through its public proxy.

Do not allow untrusted services within the Railway private network to access the application port directly.

Use a single application instance with the provided `railway.toml`.

Keep the application secret stable across restarts. Rotate it when existing sessions need to be invalidated.

Enable two-factor authentication on the authorized GitHub account and restrict Railway project access.

### Backups

Configure Railway volume backups through the service settings.

Review the current Railway documentation for backup availability, retention, pricing, and restoration:

https://docs.railway.com/volumes/backups

Volume snapshots are crash-consistent and are not coordinated with individual application writes.

After restoring a backup:

- Verify database integrity.
- Verify application functionality.
- Rotate the application secret.
- Confirm authentication behavior.
- Review restored professional information.

Test recovery using synthetic information before relying on backups.

JSON exports are sensitive additional copies, not automatic database restoration mechanisms.

Railway manages hosted storage and encryption keys. This is not end-to-end encryption.

Anyone with sufficient Railway project access may be able to access stored information or configuration.

---

## Privacy and Security

Jobcat is designed around user-controlled professional information.

Security mechanisms include:

- Local-only binding by default
- Host header validation
- Origin validation
- CSRF protection
- Signed session cookies
- Content Security Policy
- Response cache restrictions
- Clickjacking protection
- Parameterized database queries
- Explicit application approval
- User-controlled data export
- User-controlled record deletion

Hosted deployments additionally use configured authentication and HTTPS protections.

### Privacy Commitments

Jobcat does not intentionally:

- Sell professional information
- Send resumes to job-feed providers
- Send application materials to external AI services
- Store employer passwords
- Store employer browser cookies
- Automatically submit applications
- Bypass CAPTCHAs
- Bypass website authentication
- Circumvent anti-bot protections
- Fabricate professional qualifications

Jobcat may communicate with authorized job-feed providers and GitHub authentication services when those features are configured.

Professional evidence and analysis records may contain sensitive information.

New module export and deletion coverage must be verified before production use.

Deleting database records does not delete:

- Original uploaded files
- Previously exported information
- External backups
- Storage snapshots
- Copies stored outside Jobcat

Local mode is intended for a trusted machine. Other users with access to that machine may be able to access the local dashboard.

---

## Analysis Methodology

Jobcat prioritizes transparent, versioned analysis rather than unexplained predictions.

### Resume Matching

The original resume-matching engine estimates keyword overlap between a resume and a job description.

A matching score is not a hiring probability.

Missing keywords do not establish that a candidate lacks a qualification.

### Career Intelligence

Professional capabilities are classified according to available evidence and user review.

Detected capabilities are not independently verified qualifications.

### Career Discovery

Career pathways are evaluated against a manually curated occupational catalog.

Career discovery does not establish:

- Eligibility for employment
- Professional licensing
- Current labor-market demand
- Expected compensation
- Probability of receiving an offer

### Recruitment Intelligence

Job Detective analyzes listing language and identifies potential concerns.

A detected warning sign is not proof of fraud or misconduct.

### Reverse Matching

Personal compatibility is evaluated independently from professional qualifications.

Unknown compensation, benefits, working conditions, or employment arrangements remain unknown until clarified.

---

## Document Support

| Format | Support |
| --- | --- |
| TXT | Supported |
| DOCX | Browser import |
| Text-based PDF | Browser import |
| Scanned PDF | Requires external OCR |

The CLI accepts UTF-8 plain-text resumes up to 1 MiB.

Browser uploads support files up to 5 MiB, with extracted text limited to 1 MiB.

Original imported files are not modified.

Generated materials must be reviewed and edited for accuracy.

---

## Development

Install development dependencies:

```console
python -m pip install -e ".[test,hosted]"
```

Run automated tests:

```console
pytest
```

Start the local dashboard:

```console
jobcat-web
```

### Development Principles

- Prefer explainable analysis.
- Maintain backward-compatible database migrations.
- Use synthetic information during development.
- Avoid unnecessary external dependencies.
- Preserve explicit user approval.
- Protect sensitive professional information.
- Document architectural decisions.
- Keep feature development modular.
- Verify security boundaries before deployment.

---

## Development Roadmap

### Foundation

- [x] Local application architecture
- [x] SQLite storage
- [x] Browser dashboard
- [x] Command-line interface
- [x] Resume import
- [x] Manual opportunity management
- [x] Application preparation
- [x] Human approval workflow
- [x] Application tracking
- [x] Private hosted authentication

### Career Intelligence

These modules are implemented in the development dashboard. See the
[testing guide](docs/TESTING.md) for what has been verified.

- [x] Career DNA
- [x] Evidence Vault
- [x] Unified Career Intelligence
- [x] Job Detective
- [x] Persistent Investigations
- [x] Opportunity Comparison
- [x] Hidden Career Discovery
- [ ] Reverse Job Matching

### Future Intelligence

- [ ] Proof of Skill Generator
- [ ] Rejection Lab
- [ ] Career Simulator
- [ ] Market Radar
- [ ] Application ROI Engine
- [ ] Browser Extension
- [ ] Intelligent Career Assistant

### Reliability and Security

- [ ] Complete integration verification
- [ ] Database migration verification
- [ ] Persistent evidence relationship improvements
- [ ] Feature flag consistency
- [ ] Complete privacy export verification
- [ ] Complete data deletion verification
- [ ] Accessibility review
- [ ] Mobile interface verification
- [ ] Authentication verification
- [ ] Security regression testing
- [ ] Backup and recovery verification
- [ ] Production readiness review

Checked development items indicate existing foundation features or prepared code, not independently verified production readiness.

---

## Future Vision

### Proof of Skill Generator

Generate practical portfolio project briefs based on professional capabilities and career development goals.

### Rejection Lab

Explore recorded application outcomes and identify descriptive patterns without inventing employer motivations.

### Career Simulator

Explore hypothetical professional transitions, development requirements, and alternative career scenarios.

### Market Radar

Analyze authorized occupational information and job feeds to understand employment trends.

### Application ROI

Help prioritize opportunities using transparent considerations such as preparation effort, professional evidence, and personal preferences.

### Browser Extension

Enable user-initiated capture of selected employment information.

### Intelligent Career Assistant

Provide optional, privacy-conscious assistance with professional development, opportunity analysis, and career planning.

These capabilities are planned and are not currently available features.

---

## Project Philosophy

A resume is a record of where someone has been.

It is not a complete account of what they are capable of becoming.

Jobcat is being built to connect professional evidence with future possibilities, while keeping the individual in control of their information, decisions, and career direction.

---

## Documentation

- [Architecture](docs/ARCHITECTURE.md)
- [Implementation Plan](docs/IMPLEMENTATION_PLAN.md)
- [Data Dictionary](docs/DATA_DICTIONARY.md)
- [Threat Model](docs/THREAT_MODEL.md)
- [Decision Log](docs/DECISION_LOG.md)
- [Analysis Methodology](docs/ANALYSIS_METHODOLOGY.md)
- [Data Sources](docs/DATA_SOURCES.md)
- [Privacy](docs/PRIVACY.md)
- [Testing](docs/TESTING.md)

---

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for development guidelines and project principles.

All contributors are expected to follow the [Code of Conduct](CODE_OF_CONDUCT.md).

---

## Project Status

**Active development**

Jobcat is an evolving personal career intelligence platform.

New intelligence modules are being developed incrementally. Integration, runtime, security, and deployment verification remain necessary before production use.

---

## License

Released under the MIT License.

See [LICENSE](LICENSE) for details.

---

<p align="center">
  <strong>🐈 JOBCAT</strong>
  <br>
  See beyond your resume.
  <br><br>
  Understand your experience.
  <br>
  Question the opportunity.
  <br>
  Discover what comes next.
</p>

## Jobcat Lens handoff

Paste the exported `jobcat-lens-handoff-v1` JSON in Jobs → Import from Jobcat Lens. Preview and explicitly confirm the job details before saving. The optional unverified assessment is review-only, not stored as original listing evidence. No URL is fetched and no application is submitted. The existing login and CSRF controls apply.

## Posting integrity

Job Detective displays separate advisory text-integrity indicators for saved descriptions, including possible assistant-directed instructions, invisible characters and mixed alphabets. No changes to fraud scoring or archived investigations. Plain text cannot establish hidden HTML. Independent implementation inspired by [AI Job Search posting guard](https://github.com/ai-job-search-dev/ai-job-search/blob/master/tools/posting_guard.py), Copyright (c) 2026 Mads Lorentzen (MIT); no upstream code copied. No AI subscription or network requests required.

## Preference-aware ranking and draft review

Optional ranking of the first 200 filtered saved jobs uses required conflicts, warnings requiring review, unknown required conditions, then resume keyword coverage. No automatic rejection; pay period, remote eligibility and hours remain unknown unless independently confirmed. The individual job view shows preference clues and draft text quality checks against its original resume, including placeholders, new terms and contact-text indicators. These are not ATS certification, PDF layout inspection or claim verification. Human approval is unchanged. Inspired by AI Job Search's fit and reviewer workflow; independent implementation.

## US employment market

English and US jobs are the initial scope. The jobs browser defaults to explicitly US-labeled records; a separate review filter preserves unknown and outside-market records. No geographic risk penalty. Job Detective includes descriptive contact and link indicators inspired by ScamShield. See [US market and ML research gates](docs/US_MARKET_ML.md).

## Recruiter phone intelligence

Local masked North American phone-format clues in Job Detective, explicit US eligibility confirmation for manual capture and city/state abbreviation recognition. Phone format does not verify assignment, identity, location or reputation. No external lookups. Existing non-US/unknown records remain accessible in the review filter. Independent implementation inspired by PhoneInfoga; no GPL source copied.

### Dataset audit tooling

Offline `python scripts/audit_us_dataset.py /path/to/raw_emscad.csv` reports US-labeled rows, exact duplicates, label conflicts and unique class counts. No training dataset or model bundled; real-data evaluation remains pending.

### Experimental US text classifier

Run `python scripts/train_us_model.py /path/to/raw_emscad.csv` after dataset licensing and audit. Offline standard-library baseline with deterministic grouped train/validation/test splits, validation-only threshold selection, and held-out rules/model/combined metrics. Not deployed; no model artifact or private dataset bundled. See [ML research gates](docs/US_MARKET_ML.md).

## Optional support packet
After installing Jobcat, run `python -m jobcat.support_packet technical` (or `feedback`). Copy the JSON into a private file for manual GhostOffice import. The tool reads no resume, listing, URL, application or account data, and sends nothing.

## Design standard

See [DESIGN.md](DESIGN.md) for the project-specific visual contract and [portfolio UI/UX workflow](.agents/skills/portfolio-ui-ux/SKILL.md) for interface changes and review.
