"""Versioned, additive SQLite schema migrations."""

import sqlite3
from collections.abc import Callable


Migration = Callable[[sqlite3.Connection, str], None]


def _column_names(connection: sqlite3.Connection, table: str) -> set[str]:
    return {
        row["name"] for row in connection.execute(f"PRAGMA table_info({table})")
    }


def _core_schema(connection: sqlite3.Connection, schema: str) -> None:
    for statement in schema.split(";"):
        if statement.strip():
            connection.execute(statement)

    if "source_url" not in _column_names(connection, "jobs"):
        connection.execute(
            "ALTER TABLE jobs ADD COLUMN source_url TEXT NOT NULL DEFAULT ''"
        )

    if "stable_id" not in _column_names(connection, "jobs"):
        connection.execute("ALTER TABLE jobs ADD COLUMN stable_id TEXT")
    if "stable_id" not in _column_names(connection, "career_profile"):
        connection.execute("ALTER TABLE career_profile ADD COLUMN stable_id TEXT")

    connection.execute(
        """UPDATE jobs SET stable_id = lower(hex(randomblob(16)))
           WHERE stable_id IS NULL OR stable_id = ''"""
    )
    connection.execute(
        """UPDATE career_profile SET stable_id = lower(hex(randomblob(16)))
           WHERE stable_id IS NULL OR stable_id = ''"""
    )
    connection.execute(
        "CREATE UNIQUE INDEX IF NOT EXISTS jobs_stable_id ON jobs(stable_id)"
    )
    connection.execute(
        "CREATE UNIQUE INDEX IF NOT EXISTS career_profile_stable_id "
        "ON career_profile(stable_id)"
    )

    connection.execute(
        """CREATE TRIGGER IF NOT EXISTS jobs_assign_stable_id
           AFTER INSERT ON jobs
           WHEN NEW.stable_id IS NULL OR NEW.stable_id = ''
           BEGIN
               UPDATE jobs SET stable_id = lower(hex(randomblob(16)))
               WHERE id = NEW.id;
           END"""
    )
    connection.execute(
        """CREATE TRIGGER IF NOT EXISTS career_profile_assign_stable_id
           AFTER INSERT ON career_profile
           WHEN NEW.stable_id IS NULL OR NEW.stable_id = ''
           BEGIN
               UPDATE career_profile SET stable_id = lower(hex(randomblob(16)))
               WHERE id = NEW.id;
           END"""
    )


def _career_foundation(connection: sqlite3.Connection, _schema: str) -> None:
    connection.execute(
        """CREATE TABLE IF NOT EXISTS skills (
            id TEXT PRIMARY KEY NOT NULL,
            canonical_name TEXT NOT NULL,
            taxonomy_version TEXT NOT NULL,
            category TEXT NOT NULL DEFAULT '',
            source TEXT NOT NULL DEFAULT 'user',
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(canonical_name, taxonomy_version)
        )"""
    )
    connection.execute(
        """CREATE TABLE IF NOT EXISTS skill_aliases (
            skill_id TEXT NOT NULL REFERENCES skills(id) ON DELETE CASCADE,
            alias TEXT NOT NULL,
            source TEXT NOT NULL DEFAULT 'user',
            PRIMARY KEY(skill_id, alias)
        )"""
    )
    connection.execute(
        """CREATE TABLE IF NOT EXISTS skill_relations (
            from_skill_id TEXT NOT NULL REFERENCES skills(id) ON DELETE CASCADE,
            to_skill_id TEXT NOT NULL REFERENCES skills(id) ON DELETE CASCADE,
            relation_type TEXT NOT NULL CHECK(
                relation_type IN ('related', 'parent', 'child', 'transferable', 'occupational')
            ),
            source TEXT NOT NULL DEFAULT 'user',
            PRIMARY KEY(from_skill_id, to_skill_id, relation_type),
            CHECK(from_skill_id != to_skill_id)
        )"""
    )
    connection.execute(
        """CREATE TABLE IF NOT EXISTS career_evidence (
            id TEXT PRIMARY KEY NOT NULL,
            evidence_type TEXT NOT NULL,
            description TEXT NOT NULL,
            source_reference TEXT NOT NULL DEFAULT '',
            provenance TEXT NOT NULL DEFAULT 'user',
            confidence TEXT NOT NULL DEFAULT 'unassessed'
                CHECK(confidence IN ('high', 'medium', 'low', 'unassessed')),
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        )"""
    )
    connection.execute(
        """CREATE TABLE IF NOT EXISTS career_requirements (
            id TEXT PRIMARY KEY NOT NULL,
            requirement_type TEXT NOT NULL,
            label TEXT NOT NULL,
            description TEXT NOT NULL DEFAULT '',
            source_reference TEXT NOT NULL DEFAULT '',
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        )"""
    )
    connection.execute(
        """CREATE TABLE IF NOT EXISTS analysis_findings (
            id TEXT PRIMARY KEY NOT NULL,
            finding_type TEXT NOT NULL,
            explanation TEXT NOT NULL,
            source_reference TEXT NOT NULL DEFAULT '',
            confidence TEXT NOT NULL
                CHECK(confidence IN ('high', 'medium', 'low', 'insufficient')),
            algorithm_version TEXT NOT NULL,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            correction_status TEXT NOT NULL DEFAULT 'unreviewed'
                CHECK(correction_status IN ('unreviewed', 'confirmed', 'corrected', 'dismissed')),
            correction_note TEXT NOT NULL DEFAULT ''
        )"""
    )
    connection.execute(
        """CREATE TABLE IF NOT EXISTS finding_evidence (
            finding_id TEXT NOT NULL REFERENCES analysis_findings(id) ON DELETE CASCADE,
            evidence_id TEXT NOT NULL REFERENCES career_evidence(id) ON DELETE RESTRICT,
            position INTEGER NOT NULL DEFAULT 0 CHECK(position >= 0),
            PRIMARY KEY(finding_id, evidence_id)
        )"""
    )
    connection.execute(
        """CREATE TABLE IF NOT EXISTS feature_flags (
            name TEXT PRIMARY KEY NOT NULL,
            enabled INTEGER NOT NULL DEFAULT 0 CHECK(enabled IN (0, 1)),
            description TEXT NOT NULL DEFAULT '',
            updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        )"""
    )
    connection.executemany(
        """INSERT OR IGNORE INTO feature_flags (name, enabled, description)
           VALUES (?, 0, ?)""",
        (
            ("career_dna", "Career DNA profile and skill taxonomy"),
            ("evidence_analysis", "Evidence-linked analytical findings"),
            ("opportunity_discovery", "Transferable-skill opportunity discovery"),
        ),
    )


MIGRATIONS: tuple[tuple[int, str, Migration], ...] = (
    (1, "core_schema", _core_schema),
    (2, "career_intelligence_foundation", _career_foundation),
)

REQUIRED_COLUMNS = {
    "jobs": {"id", "url", "source_url", "stable_id"},
    "sources": {"id", "url"},
    "resumes": {"id", "name", "content"},
    "applications": {"id", "job_id", "resume_id", "status"},
    "career_profile": {"id", "stable_id"},
    "job_details": {"job_id", "stage"},
    "reminders": {"id", "job_id", "due_date"},
    "skills": {"id", "canonical_name", "taxonomy_version"},
    "skill_aliases": {"skill_id", "alias"},
    "skill_relations": {"from_skill_id", "to_skill_id", "relation_type"},
    "career_evidence": {"id", "evidence_type", "source_reference", "provenance"},
    "career_requirements": {"id", "requirement_type", "source_reference"},
    "analysis_findings": {
        "id", "finding_type", "explanation", "source_reference", "confidence",
        "algorithm_version", "correction_status",
    },
    "finding_evidence": {"finding_id", "evidence_id", "position"},
    "feature_flags": {"name", "enabled"},
    "schema_migrations": {"version", "name", "applied_at"},
}


def migrate(connection: sqlite3.Connection, schema: str) -> None:
    """Apply all pending migrations atomically under a serialized write lock."""
    has_ledger = connection.execute(
        "SELECT 1 FROM sqlite_master WHERE type='table' AND name='schema_migrations'"
    ).fetchone()
    if has_ledger and _check_history(connection) == len(MIGRATIONS):
        validate_schema(connection)
        return

    connection.execute("BEGIN IMMEDIATE")
    try:
        connection.execute(
            """CREATE TABLE IF NOT EXISTS schema_migrations (
                version INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                applied_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )"""
        )
        current = _check_history(connection)
        for version, name, apply in MIGRATIONS[current:]:
            apply(connection, schema)
            connection.execute(
                "INSERT INTO schema_migrations (version, name) VALUES (?, ?)",
                (version, name),
            )
        validate_schema(connection)
        connection.commit()
    except Exception:
        connection.rollback()
        raise


def _check_history(connection: sqlite3.Connection) -> int:
    applied = list(connection.execute(
        "SELECT version, name FROM schema_migrations ORDER BY version"
    ))
    expected = [(version, name) for version, name, _ in MIGRATIONS]
    if len(applied) > len(expected):
        raise RuntimeError("Database schema is newer than this version of Jobcat.")
    if [(row["version"], row["name"]) for row in applied] != expected[:len(applied)]:
        raise RuntimeError("Database migration history is invalid or unsupported.")
    return len(applied)


def validate_schema(connection: sqlite3.Connection) -> None:
    """Raise an explicit error if a required table or column is missing."""
    for table, expected_columns in REQUIRED_COLUMNS.items():
        present = _column_names(connection, table)
        missing = expected_columns - present
        if missing:
            names = ", ".join(sorted(missing))
            raise RuntimeError(f"Database schema is invalid: {table} is missing {names}.")
