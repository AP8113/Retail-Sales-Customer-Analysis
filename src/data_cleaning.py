"""Reusable, non-destructive data cleaning helpers.

Each transformation returns a new DataFrame (without mutating the input) so
cleaning steps remain reproducible and auditable against raw snapshots.
"""

from __future__ import annotations

import re
from collections.abc import Iterable
from typing import Any

import pandas as pd


def standardize_column_names(df: pd.DataFrame) -> pd.DataFrame:
    """Convert column headers to stripped ``snake_case`` identifiers."""
    cleaned = df.copy()
    new_names: list[str] = []
    seen: dict[str, int] = {}
    for col in cleaned.columns:
        normalized = str(col).strip().lower()
        normalized = re.sub(r"[^a-z0-9]+", "_", normalized).strip("_")
        if not normalized:
            normalized = "column"
        count = seen.get(normalized, 0)
        seen[normalized] = count + 1
        new_names.append(normalized if count == 0 else f"{normalized}_{count}")
    cleaned.columns = new_names
    return cleaned


def trim_and_normalize_text(
    df: pd.DataFrame,
    columns: Iterable[str],
    *,
    case: str | None = None,
) -> pd.DataFrame:
    """Collapse repeated whitespace and optionally normalize casing in text columns.

    Args:
        df: Source DataFrame.
        columns: Column names to normalize.
        case: Optional casing rule (``"title"``, ``"lower"``, ``"upper"``, or ``None``).
    """
    if case not in {None, "title", "lower", "upper"}:
        raise ValueError("case must be one of None, 'title', 'lower', or 'upper'")

    cleaned = df.copy()
    for col in columns:
        if col not in cleaned.columns:
            raise KeyError(f"Column not found: {col!r}")
        series = cleaned[col]
        mask = series.notna()
        normalized = (
            series.loc[mask]
            .astype(str)
            .str.strip()
            .str.replace(r"\s+", " ", regex=True)
        )
        if case == "title":
            normalized = normalized.str.title()
        elif case == "lower":
            normalized = normalized.str.lower()
        elif case == "upper":
            normalized = normalized.str.upper()
        updated = series.astype(object)
        updated.loc[mask] = normalized
        cleaned[col] = updated
    return cleaned


def parse_date_column(
    df: pd.DataFrame,
    column: str,
    *,
    date_format: str | None = None,
    dayfirst: bool = False,
) -> pd.DataFrame:
    """Parse a date column to datetime with unparseable values coerced to ``NaT``."""
    if column not in df.columns:
        raise KeyError(f"Column not found: {column!r}")
    cleaned = df.copy()
    cleaned[column] = pd.to_datetime(
        cleaned[column],
        format=date_format,
        errors="coerce",
        dayfirst=dayfirst,
    )
    return cleaned


def coerce_numeric_column(df: pd.DataFrame, column: str) -> pd.DataFrame:
    """Convert a column to numeric, coercing invalid entries to ``NaN``."""
    if column not in df.columns:
        raise KeyError(f"Column not found: {column!r}")
    cleaned = df.copy()
    cleaned[column] = pd.to_numeric(cleaned[column], errors="coerce")
    return cleaned


def remove_exact_duplicates(
    df: pd.DataFrame,
    *,
    subset: list[str] | None = None,
    keep: str | bool = "first",
) -> tuple[pd.DataFrame, int]:
    """Drop confirmed duplicate rows and return ``(cleaned_df, removed_count)``."""
    cleaned = df.drop_duplicates(subset=subset, keep=keep).copy()
    removed = int(len(df) - len(cleaned))
    return cleaned, removed


def build_cleaning_summary(
    before_df: pd.DataFrame,
    after_df: pd.DataFrame,
    *,
    metric_columns: Iterable[str] = (),
) -> dict[str, Any]:
    """Compare row counts, null counts, and selected totals before vs. after cleaning."""
    metric_diffs: dict[str, dict[str, float | None]] = {}
    for col in metric_columns:
        before_val = (
            float(pd.to_numeric(before_df[col], errors="coerce").sum())
            if col in before_df.columns
            else None
        )
        after_val = (
            float(pd.to_numeric(after_df[col], errors="coerce").sum())
            if col in after_df.columns
            else None
        )
        diff = (
            after_val - before_val
            if before_val is not None and after_val is not None
            else None
        )
        metric_diffs[col] = {
            "before": before_val,
            "after": after_val,
            "difference": diff,
        }

    return {
        "rows_before": int(len(before_df)),
        "rows_after": int(len(after_df)),
        "rows_delta": int(len(after_df) - len(before_df)),
        "columns_before": int(before_df.shape[1]),
        "columns_after": int(after_df.shape[1]),
        "missing_cells_before": int(before_df.isna().sum().sum()),
        "missing_cells_after": int(after_df.isna().sum().sum()),
        "metric_totals": metric_diffs,
    }
