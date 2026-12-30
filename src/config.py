"""Project paths and configuration loaded with repository-relative defaults.

Avoids machine-specific absolute paths. Optional local overrides can be placed
in a `.env` file copied from `.env.example`.
"""

from __future__ import annotations

import os
from pathlib import Path

try:
    from dotenv import load_dotenv
except ImportError:  # pragma: no cover - optional dependency fallback
    load_dotenv = None  # type: ignore[assignment]

PROJECT_ROOT: Path = Path(__file__).resolve().parent.parent

if load_dotenv is not None:
    env_file = PROJECT_ROOT / ".env"
    if env_file.exists():
        load_dotenv(env_file)


def _resolve_relative_path(env_var: str, default_relative: str) -> Path:
    """Resolve a path relative to ``PROJECT_ROOT`` unless an absolute override is set."""
    raw_value = os.getenv(env_var, default_relative).strip()
    candidate = Path(raw_value)
    if candidate.is_absolute():
        return candidate
    return (PROJECT_ROOT / candidate).resolve()


DATA_DIR: Path = PROJECT_ROOT / "data"
RAW_DATA_DIR: Path = _resolve_relative_path("RAW_DATA_DIR", "data/raw")
INTERIM_DATA_DIR: Path = _resolve_relative_path("INTERIM_DATA_DIR", "data/interim")
PROCESSED_DATA_DIR: Path = _resolve_relative_path("PROCESSED_DATA_DIR", "data/processed")

NOTEBOOKS_DIR: Path = PROJECT_ROOT / "notebooks"
SQL_DIR: Path = PROJECT_ROOT / "sql"
POWERBI_DIR: Path = PROJECT_ROOT / "powerbi"
POWERBI_EXPORTS_DIR: Path = _resolve_relative_path("POWERBI_EXPORTS_DIR", "powerbi/exports")
REPORTS_DIR: Path = _resolve_relative_path("REPORTS_DIR", "reports")
DOCS_DIR: Path = PROJECT_ROOT / "docs"

RAW_DATASET_FILENAME: str = os.getenv("RAW_DATASET_FILENAME", "").strip()
DEFAULT_SQLITE_PATH: Path = PROCESSED_DATA_DIR / "retail_sales.db"
DATABASE_URL: str = os.getenv(
    "DATABASE_URL",
    "sqlite:///data/processed/retail_sales.db",
).strip()
RANDOM_SEED: int = int(os.getenv("RANDOM_SEED", "42"))


def get_sqlite_path(database_url: str | None = None) -> Path:
    """Extract a resolved local file path from a ``sqlite:///`` URL."""
    url = (database_url or DATABASE_URL).strip()
    if not url.startswith("sqlite:///"):
        raise ValueError(
            f"Expected a SQLite URL starting with 'sqlite:///', got: {url!r}"
        )
    rel_or_abs = url[len("sqlite:///") :]
    if rel_or_abs == ":memory:":
        return Path(":memory:")
    candidate = Path(rel_or_abs)
    if candidate.is_absolute():
        return candidate
    return (PROJECT_ROOT / candidate).resolve()


def ensure_directories() -> None:
    """Ensure standard writable project directories exist."""
    for directory in (
        RAW_DATA_DIR,
        INTERIM_DATA_DIR,
        PROCESSED_DATA_DIR,
        POWERBI_EXPORTS_DIR,
        REPORTS_DIR,
        DOCS_DIR,
    ):
        directory.mkdir(parents=True, exist_ok=True)
