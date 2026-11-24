
"""Persistent storage for personal career preferences."""

import json

from .database import database
from .jobs import JobcatError

from .career_preferences import (
    default_preferences,
    validate_preferences,
)

from .preference_catalog import PREFERENCE_VERSION


def load_preferences():

    with database() as conn:

        row = conn.execute(
            """
            SELECT preferences_json, schema_version
            FROM career_preferences
            WHERE id = 1
            """
        ).fetchone()

    if row is None:
        return default_preferences()

    if row["schema_version"] != PREFERENCE_VERSION:
        raise JobcatError(
            "Unsupported career preference version."
        )

    try:

        preferences = json.loads(
            row["preferences_json"]
        )

    except (TypeError, json.JSONDecodeError) as error:

        raise JobcatError(
            "Stored career preferences could not be read."
        ) from error

    return validate_preferences(preferences)


def save_preferences(preferences):

    validated = validate_preferences(preferences)

    payload = json.dumps(
        validated,
        ensure_ascii=False,
        sort_keys=True,
    )

    with database() as conn:

        conn.execute(
            """
            INSERT INTO career_preferences (
                id,
                preferences_json,
                schema_version,
                updated_at
            )
            VALUES (1, ?, ?, CURRENT_TIMESTAMP)

            ON CONFLICT(id) DO UPDATE SET
                preferences_json=excluded.preferences_json,
                schema_version=excluded.schema_version,
                updated_at=CURRENT_TIMESTAMP
            """,
            (
                payload,
                PREFERENCE_VERSION,
            ),
        )

    return validated


def reset_preferences():

    with database() as conn:

        conn.execute(
            """
            DELETE FROM career_preferences
            WHERE id = 1
            """
        )

    return default_preferences()


def get_preference_metadata():

    with database() as conn:

        row = conn.execute(
            """
            SELECT schema_version, updated_at
            FROM career_preferences
            WHERE id = 1
            """
        ).fetchone()

    return dict(row) if row else None
