
# Jobcat Encryption Architecture

## Objective

Jobcat aims to provide a local-first personal career
intelligence environment in which users retain control
of their professional information and encryption keys.

## Security Status

Active development.

The existing SQLite database is not encrypted at the
application level.

The security policy and key derivation infrastructure
do not, by themselves, encrypt existing databases.

## Privacy Modes

### Private Vault

Target behavior:

- Encrypted local database.
- User-controlled encryption keys.
- Local processing of professional information.
- No automatic cloud storage.
- No external AI processing by default.
- Automatic locking after inactivity.
- Encrypted backups and exports.

### Ghost Mode

Target behavior:

- Temporary in-memory database.
- No intentional persistent personal record storage.
- No automatic exports.
- No external transmission of personal information.
- Session records discarded when the session closes.

Operating system swap files, crash dumps, browser
behavior and other software may retain information.

Ghost Mode cannot guarantee forensic invisibility.

## Cryptographic Design

### Database Encryption

Planned technology: SQLCipher.

Database encryption must protect database contents
and associated journal or WAL data.

Plaintext fallback is prohibited.

### Password-Based Key Derivation

Algorithm: Argon2id.

Initial parameters:

- Memory cost: 65536 KiB
- Time cost: 3
- Parallelism: 4
- Salt length: 32 bytes
- Derived key length: 32 bytes
- Configuration version: argon2id-v1

Parameters must be reviewed against supported hardware
and versioned when changed.

### Key Ownership

Vault passwords and derived encryption keys must not
be transmitted to remote Jobcat servers.

Encryption keys must not be written to logs, source
control, plaintext configuration files or browser
local storage.

Passwords must never be stored in plaintext.

### Encrypted Exports

Planned technology: AES-256-GCM authenticated encryption.

Export encryption requires an independently reviewed
format, unique nonces and appropriate key separation.

## Existing Database Migration

Existing plaintext databases must not be silently
overwritten or automatically deleted.

The migration workflow must:

1. Require explicit user authorization.
2. Detect the existing database format.
3. Create a separate encrypted database.
4. Transfer records using a supported migration method.
5. Verify database integrity and record completeness.
6. Verify that the encrypted database can be reopened.
7. Preserve the original until the user authorizes removal.

Removing a plaintext database does not guarantee
physical erasure from SSDs, backups or snapshots.

## Hosted Deployment

The existing Railway pilot is not a zero-knowledge
deployment.

Private Vault processing must occur on the user's
device.

A remote server must not receive vault passwords,
decryption keys or readable professional records.

Future encrypted synchronization is a separate,
unimplemented feature.

## Threat Model

The design aims to protect against:

- Unauthorized access to stored database files.
- Accidental disclosure of database backups.
- Unauthorized remote access.
- Accidental plaintext exports.
- Sensitive information appearing in logs.
- Silent fallback to unencrypted storage.

The design cannot guarantee protection against:

- Malware on an unlocked device.
- Compromised operating systems.
- Malicious browser extensions.
- Keyloggers.
- Physical access to an unlocked session.
- Compromised application dependencies or updates.
- User-authorized disclosure.

## Recovery

Jobcat must not maintain an administrative decryption
backdoor.

Recovery mechanisms must be controlled by the user.

Losing the password and any configured recovery
material may result in permanent data loss.

## Release Requirements

Before claiming encrypted storage or zero-knowledge
privacy, Jobcat must verify:

- Encryption at rest.
- Incorrect password rejection.
- No plaintext database fallback.
- Database migration integrity.
- Key handling.
- Session locking.
- Journal and WAL protection.
- Encrypted export and restoration.
- Logging restrictions.
- Network isolation.
- Dependency security.
- Backup behavior.
- Data deletion limitations.

Security claims must reflect implemented and verified
behavior rather than planned functionality.
