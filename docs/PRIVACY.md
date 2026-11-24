# Privacy

## Where data is stored

In local mode, profile data, imported resume text, jobs, application drafts,
evidence records, and outcomes are stored in the local SQLite database under
`~/.jobcat/` by default. `JOBCAT_HOME` can select another directory. On POSIX
systems, the directory and database are created with restrictive permissions.

Railway mode is optional and stores data on the configured Railway volume.
It is a separately authenticated, single-user deployment, not end-to-end
encrypted storage. Project operators and backups remain within the hosting
trust boundary.

## External communication

Jobcat performs no mandatory AI or career-data service calls. When a user
configures or refreshes an authorized job feed, the feed provider receives the
request and ordinary network metadata; resumes and career profile contents are
not sent. Railway sign-in contacts GitHub OAuth and user APIs.

## Export and deletion

The dashboard's JSON export includes existing workflow records and the new
career-intelligence records. The explicit delete-all action removes database
records, resets feature switches, and uses SQLite secure deletion for that
operation. It cannot remove original resume files, prior exports, filesystem
copies, backups, or storage snapshots. Keep those copies private and delete
them separately when appropriate.

## Limits

Local mode is intended for a trusted machine. Other local accounts, malware,
browser extensions, process memory, and machine backups are outside Jobcat's
protection boundary. Do not store employer passwords, confidential customer
data, or proprietary workplace materials. Use synthetic data for demos and
automated tests.
