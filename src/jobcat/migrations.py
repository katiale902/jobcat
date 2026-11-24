"""Versioned, additive SQLite schema migrations.

Migration history:
    1 — Core application schema
    2 — Career intelligence foundation
    3 — Job Detective investigations
    4 — Career preferences
"""

import sqlite3
from collections.abc import Callable


Migration = Callable[[sqlite3.Connection, str], None]


# =========================================
# SCHEMA UTILITIES
# =========================================

def _column_names(
    connection: sqlite3.Connection,
    table: str,
) -> set[str]:

    return {
        row[1]
        for row in connection.execute(
            f"PRAGMA table_info({table})"
        )
    }


def _add_column(
    connection: sqlite3.Connection,
    table: str,
    column: str,
    definition: str,
) -> None:

    if column not in _column_names(connection, table):

        connection.execute(
            f"ALTER TABLE {table} "
            f"ADD COLUMN {column} {definition}"
        )


# =========================================
# MIGRATION 1 — CORE APPLICATION
# =========================================

def _core_schema(
    connection: sqlite3.Connection,
    schema: str,
) -> None:

    for statement in schema.split(";"):

        if statement.strip():
            connection.execute(statement)

    _add_column(
        connection,
        "jobs",
        "source_url",
        "TEXT NOT NULL DEFAULT ''",
    )

    _add_column(
        connection,
        "jobs",
        "stable_id",
        "TEXT",
    )

    _add_column(
        connection,
        "career_profile",
        "stable_id",
        "TEXT",
    )

    connection.execute(
        """
        UPDATE jobs
        SET stable_id = lower(hex(randomblob(16)))
        WHERE stable_id IS NULL
           OR stable_id = ''
        """
    )

    connection.execute(
        """
        UPDATE career_profile
        SET stable_id = lower(hex(randomblob(16)))
        WHERE stable_id IS NULL
           OR stable_id = ''
        """
    )

    connection.execute(
        """
        CREATE UNIQUE INDEX IF NOT EXISTS
            jobs_stable_id
        ON jobs(stable_id)
        """
    )

    connection.execute(
        """
        CREATE UNIQUE INDEX IF NOT EXISTS
            career_profile_stable_id
        ON career_profile(stable_id)
        """
    )

    connection.execute(
        """
        CREATE TRIGGER IF NOT EXISTS
            jobs_assign_stable_id

        AFTER INSERT ON jobs

        WHEN NEW.stable_id IS NULL
          OR NEW.stable_id = ''

        BEGIN

            UPDATE jobs
            SET stable_id = lower(hex(randomblob(16)))
            WHERE id = NEW.id;

        END
        """
    )

    connection.execute(
        """
        CREATE TRIGGER IF NOT EXISTS
            career_profile_assign_stable_id

        AFTER INSERT ON career_profile

        WHEN NEW.stable_id IS NULL
          OR NEW.stable_id = ''

        BEGIN

            UPDATE career_profile
            SET stable_id = lower(hex(randomblob(16)))
            WHERE id = NEW.id;

        END
        """
    )




# =========================================
# MIGRATION 2 — CAREER INTELLIGENCE
# =========================================

def _career_foundation(
    connection: sqlite3.Connection,
    _schema: str,
) -> None:

    # -------------------------------------
    # SKILL TAXONOMY
    # -------------------------------------

    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS skills (

            id TEXT PRIMARY KEY NOT NULL,

            canonical_name TEXT NOT NULL,

            taxonomy_version TEXT NOT NULL,

            category TEXT NOT NULL DEFAULT '',

            source TEXT NOT NULL DEFAULT 'user',

            created_at TEXT NOT NULL
                DEFAULT CURRENT_TIMESTAMP,

            UNIQUE(
                canonical_name,
                taxonomy_version
            )

        )
        """
    )

    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS skill_aliases (

            skill_id TEXT NOT NULL
                REFERENCES skills(id)
                ON DELETE CASCADE,

            alias TEXT NOT NULL,

            source TEXT NOT NULL DEFAULT 'user',

            PRIMARY KEY(
                skill_id,
                alias
            )

        )
        """
    )

    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS skill_relations (

            from_skill_id TEXT NOT NULL
                REFERENCES skills(id)
                ON DELETE CASCADE,

            to_skill_id TEXT NOT NULL
                REFERENCES skills(id)
                ON DELETE CASCADE,

            relation_type TEXT NOT NULL
                CHECK(
                    relation_type IN (
                        'related',
                        'parent',
                        'child',
                        'transferable',
                        'occupational'
                    )
                ),

            source TEXT NOT NULL DEFAULT 'user',

            PRIMARY KEY(
                from_skill_id,
                to_skill_id,
                relation_type
            ),

            CHECK(
                from_skill_id != to_skill_id
            )

        )
        """
    )

    # -------------------------------------
    # EVIDENCE VAULT
    # -------------------------------------

    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS career_evidence (

            id TEXT PRIMARY KEY NOT NULL,

            evidence_type TEXT NOT NULL,

            description TEXT NOT NULL,

            source_reference TEXT NOT NULL
                DEFAULT '',

            provenance TEXT NOT NULL
                DEFAULT 'user',

            confidence TEXT NOT NULL
                DEFAULT 'unassessed'
                CHECK(
                    confidence IN (
                        'high',
                        'medium',
                        'low',
                        'unassessed'
                    )
                ),

            created_at TEXT NOT NULL
                DEFAULT CURRENT_TIMESTAMP

        )
        """
    )

    # -------------------------------------
    # CAREER REQUIREMENTS
    # -------------------------------------

    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS career_requirements (

            id TEXT PRIMARY KEY NOT NULL,

            requirement_type TEXT NOT NULL,

            label TEXT NOT NULL,

            description TEXT NOT NULL
                DEFAULT '',

            source_reference TEXT NOT NULL
                DEFAULT '',

            created_at TEXT NOT NULL
                DEFAULT CURRENT_TIMESTAMP

        )
        """
    )

    # -------------------------------------
    # ANALYTICAL FINDINGS
    # -------------------------------------

    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS analysis_findings (

            id TEXT PRIMARY KEY NOT NULL,

            finding_type TEXT NOT NULL,

            explanation TEXT NOT NULL,

            source_reference TEXT NOT NULL
                DEFAULT '',

            confidence TEXT NOT NULL
                CHECK(
                    confidence IN (
                        'high',
                        'medium',
                        'low',
                        'insufficient'
                    )
                ),

            algorithm_version TEXT NOT NULL,

            created_at TEXT NOT NULL
                DEFAULT CURRENT_TIMESTAMP,

            correction_status TEXT NOT NULL
                DEFAULT 'unreviewed'
                CHECK(
                    correction_status IN (
                        'unreviewed',
                        'confirmed',
                        'corrected',
                        'dismissed'
                    )
                ),

            correction_note TEXT NOT NULL
                DEFAULT ''

        )
        """
    )

    # -------------------------------------
    # EVIDENCE RELATIONSHIPS
    # -------------------------------------

    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS finding_evidence (

            finding_id TEXT NOT NULL
                REFERENCES analysis_findings(id)
                ON DELETE CASCADE,

            evidence_id TEXT NOT NULL
                REFERENCES career_evidence(id)
                ON DELETE RESTRICT,

            position INTEGER NOT NULL
                DEFAULT 0
                CHECK(position >= 0),

            PRIMARY KEY(
                finding_id,
                evidence_id
            )

        )
        """
    )

    # -------------------------------------
    # FEATURE FLAGS
    # -------------------------------------

    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS feature_flags (

            name TEXT PRIMARY KEY NOT NULL,

            enabled INTEGER NOT NULL
                DEFAULT 0
                CHECK(enabled IN (0, 1)),

            description TEXT NOT NULL
                DEFAULT '',

            updated_at TEXT NOT NULL
                DEFAULT CURRENT_TIMESTAMP

        )
        """
    )

    connection.executemany(
        """
        INSERT OR IGNORE INTO feature_flags (
            name,
            enabled,
            description
        )
        VALUES (?, 0, ?)
        """,
        (
            (
                "career_dna",
                "Career DNA profile and skill taxonomy",
            ),
            (
                "evidence_analysis",
                "Evidence-linked analytical findings",
            ),
            (
                "opportunity_discovery",
                "Transferable-skill opportunity discovery",
            ),
        ),
    )


# =========================================
# MIGRATION 3 — JOB DETECTIVE
# =========================================

def _detective_foundation(
    connection: sqlite3.Connection,
    _schema: str,
) -> None:

    # -------------------------------------
    # INVESTIGATION SNAPSHOTS
    # -------------------------------------

    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS job_investigations (

            id TEXT PRIMARY KEY NOT NULL,

            job_id INTEGER NOT NULL
                REFERENCES jobs(id)
                ON DELETE CASCADE,

            source_hash TEXT NOT NULL,

            rules_version TEXT NOT NULL,

            report_json TEXT NOT NULL,

            created_at TEXT NOT NULL
                DEFAULT CURRENT_TIMESTAMP,

            UNIQUE(
                job_id,
                source_hash,
                rules_version
            )

        )
        """
    )

    # -------------------------------------
    # HUMAN REVIEW AND NOTES
    # -------------------------------------

    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS investigation_reviews (

            investigation_id TEXT NOT NULL
                REFERENCES job_investigations(id)
                ON DELETE CASCADE,

            rule_id TEXT NOT NULL,

            status TEXT NOT NULL
                DEFAULT 'unreviewed'
                CHECK(
                    status IN (
                        'unreviewed',
                        'confirmed',
                        'dismissed'
                    )
                ),

            note TEXT NOT NULL
                DEFAULT '',

            updated_at TEXT NOT NULL
                DEFAULT CURRENT_TIMESTAMP,

            PRIMARY KEY(
                investigation_id,
                rule_id
            )

        )
        """
    )

    # -------------------------------------
    # INVESTIGATION INDEXES
    # -------------------------------------

    connection.execute(
        """
        CREATE INDEX IF NOT EXISTS
            idx_investigations_job

        ON job_investigations(
            job_id,
            created_at
        )
        """
    )

    connection.execute(
        """
        CREATE INDEX IF NOT EXISTS
            idx_investigations_created_at

        ON job_investigations(
            created_at
        )
        """
    )


# =========================================
# MIGRATION 4 — CAREER PREFERENCES
# =========================================

def _career_preference_foundation(
    connection: sqlite3.Connection,
    _schema: str,
) -> None:

    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS career_preferences (
            id INTEGER PRIMARY KEY CHECK (id = 1),
            preferences_json TEXT NOT NULL,
            schema_version TEXT NOT NULL,
            updated_at TEXT NOT NULL
                DEFAULT CURRENT_TIMESTAMP
        )
        """
    )


# =========================================
# MIGRATION REGISTRY
# =========================================

MIGRATIONS: tuple[tuple[int, str, Migration], ...] = (

    (
        1,
        "core_schema",
        _core_schema,
    ),

    (
        2,
        "career_intelligence_foundation",
        _career_foundation,
    ),

    (
        3,
        "job_detective_foundation",
        _detective_foundation,
    ),

    (
        4,
        "career_preference_foundation",
        _career_preference_foundation,
    ),

)


LATEST_SCHEMA_VERSION = MIGRATIONS[-1][0]


# =========================================
# REQUIRED DATABASE STRUCTURE
# =========================================

REQUIRED_COLUMNS = {

    # Core application

    "jobs": {
        "id",
        "url",
        "source_url",
        "stable_id",
    },

    "sources": {
        "id",
        "url",
    },

    "resumes": {
        "id",
        "name",
        "content",
    },

    "applications": {
        "id",
        "job_id",
        "resume_id",
        "status",
    },

    "career_profile": {
        "id",
        "stable_id",
    },

    "job_details": {
        "job_id",
        "stage",
    },

    "reminders": {
        "id",
        "job_id",
        "due_date",
    },

    # Career intelligence

    "skills": {
        "id",
        "canonical_name",
        "taxonomy_version",
        "category",
        "source",
        "created_at",
    },

    "skill_aliases": {
        "skill_id",
        "alias",
        "source",
    },

    "skill_relations": {
        "from_skill_id",
        "to_skill_id",
        "relation_type",
        "source",
    },

    "career_evidence": {
        "id",
        "evidence_type",
        "description",
        "source_reference",
        "provenance",
        "confidence",
        "created_at",
    },

    "career_requirements": {
        "id",
        "requirement_type",
        "label",
        "description",
        "source_reference",
        "created_at",
    },

    "analysis_findings": {
        "id",
        "finding_type",
        "explanation",
        "source_reference",
        "confidence",
        "algorithm_version",
        "created_at",
        "correction_status",
        "correction_note",
    },

    "finding_evidence": {
        "finding_id",
        "evidence_id",
        "position",
    },

    "feature_flags": {
        "name",
        "enabled",
        "description",
        "updated_at",
    },

    # Job Detective

    "job_investigations": {
        "id",
        "job_id",
        "source_hash",
        "rules_version",
        "report_json",
        "created_at",
    },

    "investigation_reviews": {
        "investigation_id",
        "rule_id",
        "status",
        "note",
        "updated_at",
    },

    # Career preferences

    "career_preferences": {
        "id",
        "preferences_json",
        "schema_version",
        "updated_at",
    },

    # Migration metadata

    "schema_migrations": {
        "version",
        "name",
        "applied_at",
    },

}


# =========================================
# MIGRATION HISTORY
# =========================================

def _create_migration_registry(
    connection: sqlite3.Connection,
) -> None:

    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS schema_migrations (

            version INTEGER PRIMARY KEY,

            name TEXT NOT NULL,

            applied_at TEXT NOT NULL
                DEFAULT CURRENT_TIMESTAMP

        )
        """
    )


def get_schema_version(
    connection: sqlite3.Connection,
) -> int:

    row = connection.execute(
        """
        SELECT COALESCE(MAX(version), 0)
        FROM schema_migrations
        """
    ).fetchone()

    return int(row[0])


def get_migration_history(
    connection: sqlite3.Connection,
) -> list[dict]:

    rows = connection.execute(
        """
        SELECT
            version,
            name,
            applied_at

        FROM schema_migrations

        ORDER BY version
        """
    ).fetchall()

    return [
        {
            "version": row[0],
            "name": row[1],
            "applied_at": row[2],
        }
        for row in rows
    ]


def _validate_migration_history(
    connection: sqlite3.Connection,
) -> None:

    history = get_migration_history(connection)

    expected = [
        (version, name)
        for version, name, _ in MIGRATIONS
    ]

    actual = [
        (record["version"], record["name"])
        for record in history
    ]

    if actual != expected[:len(actual)]:

        raise RuntimeError(
            "Database migration history is inconsistent "
            "with the supported Jobcat schema."
        )


# =========================================
# MIGRATION ENGINE
# =========================================

def migrate(
    connection: sqlite3.Connection,
    schema: str,
) -> None:
    """Apply pending migrations in a protected transaction."""

    if connection.in_transaction:

        raise RuntimeError(
            "Database migrations require a connection "
            "without an active transaction."
        )

    connection.execute("BEGIN IMMEDIATE")

    try:

        _create_migration_registry(connection)

        current = get_schema_version(connection)

        if current > LATEST_SCHEMA_VERSION:

            raise RuntimeError(
                f"Database schema version {current} "
                f"is newer than supported version "
                f"{LATEST_SCHEMA_VERSION}."
            )

        _validate_migration_history(connection)

        for version, name, apply in MIGRATIONS:

            if version <= current:
                continue

            apply(
                connection,
                schema,
            )

            connection.execute(
                """
                INSERT INTO schema_migrations (
                    version,
                    name
                )
                VALUES (?, ?)
                """,
                (
                    version,
                    name,
                ),
            )

        validate_schema(connection)

        connection.commit()

    except BaseException:

        connection.rollback()

        raise


# =========================================
# SCHEMA VALIDATION
# =========================================

def validate_schema(
    connection: sqlite3.Connection,
) -> None:
    """Reject databases missing required tables or columns."""

    errors = []

    for table, expected_columns in REQUIRED_COLUMNS.items():

        present = _column_names(
            connection,
            table,
        )

        missing = expected_columns - present

        if missing:

            names = ", ".join(
                sorted(missing)
            )

            errors.append(
                f"{table} is missing: {names}"
            )

    if errors:

        details = "; ".join(errors)

        raise RuntimeError(
            f"Database schema is invalid: {details}."
        )
