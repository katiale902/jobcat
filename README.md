# 🐈 Jobcat

**See beyond your resume.**

Jobcat is a local-first personal career intelligence platform. Its current
browser dashboard and command-line assistant organize a job search, compare
saved roles with your experience, and prepare application drafts. **You stay in
control of every application.** Career DNA and evidence-linked opportunity
discovery are being built incrementally on this foundation. Jobcat also
supports an explicitly configured private, single-user Railway pilot.

> Jobcat never submits an application. You review and approve each draft, then
> submit it yourself on the employer's official website.

## Features

- Save jobs manually or import jobs from user-configured public/authorized
  JSON feeds; filter by keywords, remote availability, country, experience,
  and employment type.
- Import PDF, DOCX, and text resumes in the browser, and maintain a local
  career profile.
- Compare a job description with an imported resume using a transparent,
  estimate-only keyword score.
- Create editable resume and cover-letter drafts using only information from
  the job listing and your own resume.
- Store drafts, follow-ups, interviews, rejections, and user-confirmed
  submissions in a local SQLite database.
- Review the employer, official application link, resume, cover letter, and
  any answers before approving a draft.
- Use a responsive light/dark dashboard with a six-stage application board,
  favorites, interview notes, follow-up reminders, data export and deletion.

Jobcat does not scrape job boards, use paid AI, invent qualifications, or
submit applications automatically.

## Install

Requires Python 3.11 or newer.

```console
python -m pip install .
jobcat setup
jobcat-web
```

Open `http://127.0.0.1:8765` on the same machine. The browser dashboard binds
only to loopback and is designed for one trusted local user. In **Profile**,
upload a resume; in **Jobs**, refresh the authorized Remote OK feed or save a
job manually. Select a role, prepare and edit the draft, review the saved
materials, type `APPROVE`, then open the application page and submit it
yourself. Type `SUBMITTED` only after you have done so. Use **Board** for
later outcomes and **Your data** to export or delete local records.

The board stages are Saved, Drafting, Applied, Interviewing, Offer, and
Rejected. Reminders appear on the home page; they do not send notifications.
The profile is stored independently and does not automatically alter the
imported resume or generated materials. Filters work on saved jobs; salary
filtering uses the feed's numeric values without currency conversion, and
excludes listings without salary information.

### Running and deployment

The default dashboard is local-only: do not bind it to a public interface,
publish port 8765, or expose it through a proxy or tunnel. Its temporary signed
session cookie is reset when the server restarts. For an authenticated hosted
pilot, use the separate Railway mode described below. Multi-user deployment is
not supported.

### Private Railway pilot

This mode is for **one trusted GitHub account**, not a shared or multi-user
service. Railway terminates HTTPS; the app checks the configured public host and
the HTTPS protocol header set by Railway's public proxy. Do not allow untrusted
services in the same Railway private network to access the application port:
they could bypass that proxy. Run a single instance with the provided
`railway.toml`. GitHub sign-in uses OAuth state and PKCE, restricts access to
one numeric GitHub account ID, and stores no GitHub access token. The secure
session expires after 12 hours and sign-out revokes it on the server.

1. In Railway, create a service from this repository and attach a volume
   mounted at `/data`. Generate an HTTPS Railway domain. The service will not
   start in Railway without the settings below.
2. Register a GitHub **OAuth App** with its homepage set to the HTTPS Railway
   origin and its authorization callback URL set to
   `https://YOUR-DOMAIN/auth/github/callback`. Generate a client secret.
3. Set these Railway service variables (not in the repository):
   - `JOBCAT_MODE`: `railway`
   - `JOBCAT_PUBLIC_URL`: the exact HTTPS origin, e.g.
     `https://YOUR-DOMAIN`, with no trailing slash
   - `JOBCAT_HOME`: `/data/jobcat`
   - `JOBCAT_GITHUB_CLIENT_ID` and `JOBCAT_GITHUB_CLIENT_SECRET`: from the OAuth App
   - `JOBCAT_GITHUB_USER_ID`: the allowed account's numeric GitHub ID
     (`katiale902` is `180685457`); do not use a username
   - `JOBCAT_SECRET_KEY`: a unique cryptographically random secret of at
     least 32 characters, generated with a password manager; keep it private

   Railway supplies `RAILWAY_VOLUME_MOUNT_PATH` automatically. The application
   refuses to start unless its data directory is within that volume. Keep the
   secret stable across restarts; rotate it to invalidate all sessions.
4. In the service's **Backups** settings, enable the daily and weekly volume
   backup schedules and check that backups are being created. Backups have
   separate storage charges and remain in the same Railway project and
   environment. Railway currently retains daily backups for 6 days and weekly
   backups for 27 days; check its current
   [backup documentation](https://docs.railway.com/volumes/backups).
   Snapshots are crash-consistent, not coordinated with application writes.
   To restore, use Railway's backup restore flow, then verify the app and data;
   rotate `JOBCAT_SECRET_KEY` after restoring to invalidate restored sessions.
   Test recovery before relying on backups. Exported JSON is an additional
   sensitive copy, not an automatic restore mechanism.
5. Redeploy after configuring the variables and volume. Sign in with the allowed
   account, verify another account is rejected, and try the full workflow with
   non-sensitive sample data before importing a real resume. Enable two-factor
   authentication on the GitHub account and restrict Railway project access.

Railway stores the database and volume backups and manages their encryption
keys; this is not end-to-end encryption. The deployment and backups are not
created or enabled by the repository alone. Anyone with sufficient Railway
project access can access the data or configuration. The hosted app should
only be accessed through its configured HTTPS domain.

For development and tests:

```console
python -m pip install -e '.[test,hosted]'
pytest
```

By default, Jobcat stores its SQLite database and private records in
`~/.jobcat/`. Set `JOBCAT_HOME` to use another local directory (useful for
backups or a separate profile). This directory can contain sensitive
information and should not be shared.

## Quick start

```console
# Save a job using its official application link
jobcat jobs add --title "Python Engineer" --company "Example Co" \
  --url "https://employer.example/jobs/123" --description "Python, SQL, APIs" \
  --remote --country Canada --experience mid --employment-type full-time

# Import a UTF-8 plain-text resume. The source file is never modified.
jobcat resume import ./my-resume.txt

# Compare, prepare, and inspect drafts (all local)
jobcat match 1
jobcat prepare 1 --answer "Why this role?=Add your own truthful answer"
jobcat review 1

# After review displays all materials, explicitly approve by typing APPROVE.
# Then open the employer page and submit manually:
jobcat apply 1

# Track outcomes and follow-ups
jobcat track update 1 --status interview --follow-up-date 2026-12-01
jobcat track list
jobcat stats
```

`jobcat review` approval is not submission. `jobcat apply` requires an approved
draft, asks before opening the official URL, and records a submission only
after you type `SUBMITTED` to confirm that you submitted it yourself.
Alternatively, `jobcat track confirm-submitted <job-id>` records a submission
only after the same explicit confirmation and only for an approved draft.

### Job feeds

Jobcat does not scrape websites. Add only a public API or JSON feed you are
authorized to use:

```console
jobcat sources add remoteok
jobcat search "engineer" --remote --country Canada --experience mid \
  --employment-type full-time
jobcat sources list
```

A built-in Remote OK public API adapter imports real current listings without
an API key. Jobcat keeps the API-provided apply URL distinct from the Remote OK
listing URL and displays the source attribution with each saved job. Follow
Remote OK's API terms, which require a link back to its listing and source
credit; verify the destination before applying.

You can also configure another authorized feed. It must return either a JSON
list or an object containing a `jobs` list.
Each item should include `title`, `company` (or `company_name`), and the
application `url`, `application_url`, or `apply_url`. Optional fields include
`id`, `description`, `location`, `remote`, `country`,
`experience`/`experience_level`, and
`employment_type`/`job_type`. New jobs are deduplicated by official URL and,
when present, source plus external ID. No feed is configured by default;
`jobcat search` explains how to add one. Feed access and any applicable API
credentials or terms are the user's responsibility.

### Draft editing

`jobcat prepare <job-id> --export-dir ./private-drafts` writes resume and
cover-letter drafts without overwriting existing files. Edit them locally,
then save the edits back into Jobcat:

```console
jobcat prepare 1 --resume-draft ./private-drafts/jobcat-1-resume.txt \
  --cover-letter-draft ./private-drafts/jobcat-1-cover-letter.txt
```

Application answers are supplied by you with one or more
`--answer "question=answer"` options. Jobcat does not fabricate answers.

## Useful commands

Run `jobcat --help` or `<command> --help` for full options.

| Command | Purpose |
| --- | --- |
| `setup` | Initialize the local database |
| `search [query]` | Fetch configured feeds and filter jobs |
| `jobs add/list/show/delete` | Manage saved job listings |
| `match <job-id>` | Explain keyword overlap and gaps against a resume |
| `resume import/list/show/draft` | Manage local resumes and tailored drafts |
| `cover-letter <job-id>` | Generate a review-required letter draft |
| `prepare <job-id>` | Save/edit a complete application draft |
| `review <job-id>` | Display all materials and require explicit approval |
| `apply <job-id>` | Open an approved listing for manual submission |
| `track list/show/update/delete` | Track status, notes, and follow-up dates |
| `track confirm-submitted <job-id>` | Confirm a submission you completed |
| `stats` | Summarize local records |

## Matching limitations

The score is an **estimate**: the percentage of distinct terms extracted from
the job title and description that also occur in the resume. Matching terms,
missing terms, and relevant resume lines are shown for transparency. A missing
term is not proof that you lack a qualification, and the score is not a hiring
prediction. Review the job's actual requirements yourself.

The CLI resume import accepts UTF-8 plain-text files (up to 1 MiB). The browser
supports UTF-8 text, DOCX, and text-based PDF uploads (up to 5 MiB, with
extracted text limited to 1 MiB). Scanned PDFs require OCR before import.
Generated materials are local templates, not legal or career advice. Always
review and edit them for accuracy before use.

## Privacy and security

- Resume text, application drafts, job records, and tracking data stay in the
  SQLite database unless you choose to copy/export them. In Railway mode, that
  database and its backups are stored on Railway, not on your device.
- Jobcat requests configured feeds and, in Railway mode, GitHub's OAuth and user
  APIs for sign-in. It does not send resumes or application materials to feed
  providers or AI services.
- No AI service, employer passwords, or employer browser cookies are used or
  stored. The local dashboard uses a signed session cookie; Railway mode also
  uses GitHub OAuth credentials and a signed, revocable session.
- Database files, local resume directories, and exported draft files are
  excluded from Git by default. JSON exports contain private information;
  keep them and backups private. Deleting database records does not delete
  original files, exports, backups, or storage snapshots.
- The dashboard validates Host and Origin headers, requires CSRF tokens
  on changes, and disables response caching. Other users on the same machine
  may still access the local dashboard; use local mode only in a trusted environment.
- Applications are never automatically submitted, and the tool does not
  bypass CAPTCHAs, logins, or anti-bot protections.

## Roadmap

- More documented public API adapters and flexible authorized-feed mappings.
- Optional OCR and richer user-controlled resume editing workflows.
- Optional integrations only if privacy, consent, and explicit human approval
  remain enforced.

These are ideas, not implemented features.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for development and project principles.
All contributors are expected to follow the [Code of Conduct](CODE_OF_CONDUCT.md).

Architecture and implementation status are documented in
[docs/ARCHITECTURE.md](docs/ARCHITECTURE.md),
[docs/IMPLEMENTATION_PLAN.md](docs/IMPLEMENTATION_PLAN.md),
[docs/DATA_DICTIONARY.md](docs/DATA_DICTIONARY.md),
[docs/THREAT_MODEL.md](docs/THREAT_MODEL.md), and
[docs/DECISION_LOG.md](docs/DECISION_LOG.md),
[docs/ANALYSIS_METHODOLOGY.md](docs/ANALYSIS_METHODOLOGY.md),
[docs/DATA_SOURCES.md](docs/DATA_SOURCES.md),
[docs/PRIVACY.md](docs/PRIVACY.md), and
[docs/TESTING.md](docs/TESTING.md).

## License

MIT. See [LICENSE](LICENSE).
