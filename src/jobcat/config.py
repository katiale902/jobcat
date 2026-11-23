"""Local configuration and data paths."""

import os
from pathlib import Path


def data_dir() -> Path:
    """Return Jobcat's private local data directory."""
    configured = os.environ.get("JOBCAT_HOME")
    return Path(configured).expanduser() if configured else Path.home() / ".jobcat"


def database_path() -> Path:
    return data_dir() / "jobcat.sqlite3"
