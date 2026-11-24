"""Independent, disabled-by-default feature switches."""

from .jobs import JobcatError

FEATURES = {
    "career_dna",
    "evidence_analysis",
    "opportunity_discovery",
}


def is_enabled(name: str) -> bool:
    if name not in FEATURES:
        raise JobcatError(f"Unknown feature flag: {name}")
    from .database import database

    with database() as connection:
        row = connection.execute(
            "SELECT enabled FROM feature_flags WHERE name = ?", (name,)
        ).fetchone()
    return bool(row and row["enabled"])


def set_enabled(name: str, enabled: bool) -> None:
    if name not in FEATURES:
        raise JobcatError(f"Unknown feature flag: {name}")
    from .database import database

    with database() as connection:
        cursor = connection.execute(
            """UPDATE feature_flags
               SET enabled = ?, updated_at = CURRENT_TIMESTAMP
               WHERE name = ?""",
            (int(enabled), name),
        )
        if cursor.rowcount != 1:
            raise RuntimeError(f"Feature flag {name} is missing from the database.")
