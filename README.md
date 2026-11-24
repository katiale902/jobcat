# 🐈 Jobcat

**Find jobs. Prepare. Get hired.**

Jobcat is a local-first browser dashboard and command-line assistant for
organizing a job search, comparing saved roles with your real experience,
and preparing application drafts. **You stay in control of every application.**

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

Install on the computer where the data should remain, then run `jobcat-web`
and open the loopback address above. Jobcat is **not** a multi-user server and
has no account system or remote authentication. Do not bind it to a public
interface, publish port 8765, deploy it on a shared server, or expose it via a
reverse proxy/tunnel. Remote/multi-user deployment is not supported. The
dashboard uses a temporary signed session cookie for CSRF protection and
theme preference; restarting the server starts a new session.

For development and tests:

```console
python -m pip install -e '.[test]'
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
  local SQLite database unless you choose to copy/export them.
- Jobcat makes network requests only to feeds you configure; it does not send
  resumes or application materials to feed providers or AI services.
- No AI service, credentials, employer passwords, or employer browser cookies
  are used or stored. The local dashboard uses a signed session cookie.
- Database files, local resume directories, and exported draft files are
  excluded from Git by default. JSON exports contain private information;
  keep them and backups private. Deleting database records does not delete
  original files, exports, backups, or storage snapshots.
- The dashboard validates local Host and Origin headers, requires CSRF tokens
  on changes, and disables response caching. Other users on the same machine
  may still access the dashboard; use it only in a trusted local environment.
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

## License

MIT. See [LICENSE](LICENSE).
