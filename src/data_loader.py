"""Dataset-agnostic loading and safe saving utilities.

Raw files inside ``data/raw/`` are treated as immutable source artifacts:
saving helpers explicitly refuse to write inside ``RAW_DATA_DIR``.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pandas as pd

from src.config import RAW_DATA_DIR, RAW_DATASET_FILENAME

SUPPORTED_EXTENSIONS = {".csv", ".tsv", ".xlsx", ".xls", ".parquet", ".json"}


def load_tabular_file(
    file_path: str | Path,
    *,
    sheet_name: str | int = 0,
    encoding: str | None = None,
    **kwargs: Any,
) -> pd.DataFrame:
    """Load a tabular dataset from CSV, TSV, Excel, Parquet, or JSON."""
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"Dataset file not found: {path}")

    suffix = path.suffix.lower()
    if suffix not in SUPPORTED_EXTENSIONS:
        raise ValueError(
            f"Unsupported file extension {suffix!r}. "
            f"Supported formats: {sorted(SUPPORTED_EXTENSIONS)}"
        )

    if suffix == ".csv":
        return pd.read_csv(path, encoding=encoding, **kwargs)
    if suffix == ".tsv":
        return pd.read_csv(path, sep="\t", encoding=encoding, **kwargs)
    if suffix in {".xlsx", ".xls"}:
        return pd.read_excel(path, sheet_name=sheet_name, **kwargs)
    if suffix == ".parquet":
        return pd.read_parquet(path, **kwargs)
    return pd.read_json(path, **kwargs)


def load_raw_dataset(filename: str | None = None, **kwargs: Any) -> pd.DataFrame:
    """Load the immutable raw dataset from ``data/raw/``."""
    target_name = (filename if filename is not None else RAW_DATASET_FILENAME).strip()
    if not target_name:
        raise ValueError(
            "No raw dataset filename provided. Select a dataset, place it in "
            "`data/raw/`, and set RAW_DATASET_FILENAME in `.env` or pass `filename`."
        )
    return load_tabular_file(RAW_DATA_DIR / target_name, **kwargs)


def save_dataframe(
    df: pd.DataFrame,
    output_path: str | Path,
    *,
    index: bool = False,
    **kwargs: Any,
) -> Path:
    """Persist a derived DataFrame outside ``data/raw/``."""
    path = Path(output_path).resolve()
    raw_root = RAW_DATA_DIR.resolve()
    if path == raw_root or raw_root in path.parents:
        raise PermissionError(
            f"Refusing to write inside raw data directory: {path}. "
            "Save derived outputs to `data/interim/` or `data/processed/`."
        )

    path.parent.mkdir(parents=True, exist_ok=True)
    suffix = path.suffix.lower()
    if suffix == ".csv":
        df.to_csv(path, index=index, **kwargs)
    elif suffix in {".xlsx", ".xls"}:
        df.to_excel(path, index=index, **kwargs)
    elif suffix == ".parquet":
        df.to_parquet(path, index=index, **kwargs)
    else:
        raise ValueError(
            f"Unsupported output extension {suffix!r}. Use .csv, .xlsx, or .parquet."
        )
    return path


def get_dataset_overview(df: pd.DataFrame) -> dict[str, Any]:
    """Return a concise structural summary of a DataFrame."""
    return {
        "row_count": int(df.shape[0]),
        "column_count": int(df.shape[1]),
        "columns": list(df.columns),
        "dtypes": {col: str(dtype) for col, dtype in df.dtypes.items()},
        "memory_bytes": int(df.memory_usage(deep=True).sum()),
        "total_missing_cells": int(df.isna().sum().sum()),
        "exact_duplicate_rows": int(df.duplicated().sum()),
    }
