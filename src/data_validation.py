"""Data quality audit and reconciliation helpers aligned with PRD Section 11.

All checks are read-only and flag issues for human review instead of deleting
rows or modifying source data.
"""

from __future__ import annotations

from collections.abc import Iterable
from typing import Any

import pandas as pd


def check_required_columns(df: pd.DataFrame, required_columns: Iterable[str]) -> list[str]:
    """Return any required column names missing from ``df``."""
    return [col for col in required_columns if col not in df.columns]


def missing_value_report(df: pd.DataFrame) -> pd.DataFrame:
    """Summarize missing counts and percentages per column."""
    row_count = len(df)
    missing_counts = df.isna().sum()
    missing_pct = (
        (missing_counts / row_count * 100.0).round(2)
        if row_count > 0
        else pd.Series(0.0, index=df.columns)
    )
    report = pd.DataFrame(
        {
            "column": df.columns,
            "dtype": [str(dtype) for dtype in df.dtypes],
            "missing_count": missing_counts.values,
            "missing_pct": missing_pct.values,
        }
    )
    return report.sort_values(
        by=["missing_count", "column"], ascending=[False, True]
    ).reset_index(drop=True)


def exact_duplicate_report(
    df: pd.DataFrame,
    *,
    subset: list[str] | None = None,
) -> dict[str, Any]:
    """Measure exact duplicates or duplicates across a candidate business key."""
    dup_mask = df.duplicated(subset=subset, keep="first")
    dup_all_mask = df.duplicated(subset=subset, keep=False)
    row_count = len(df)
    dup_count = int(dup_mask.sum())
    return {
        "subset": subset,
        "total_rows": int(row_count),
        "duplicate_rows_to_drop": dup_count,
        "rows_in_duplicate_groups": int(dup_all_mask.sum()),
        "duplicate_pct": round(dup_count / row_count * 100.0, 2) if row_count else 0.0,
    }


def date_parse_report(
    series: pd.Series,
    *,
    date_format: str | None = None,
    dayfirst: bool = False,
) -> dict[str, Any]:
    """Audit date parsing success and coverage without altering the input series."""
    non_null_mask = series.notna()
    parsed = pd.to_datetime(
        series, format=date_format, errors="coerce", dayfirst=dayfirst
    )
    invalid_mask = non_null_mask & parsed.isna()
    valid_parsed = parsed.dropna()
    return {
        "total_rows": int(len(series)),
        "missing_count": int((~non_null_mask).sum()),
        "invalid_count": int(invalid_mask.sum()),
        "valid_count": int(valid_parsed.shape[0]),
        "min_date": valid_parsed.min().isoformat() if not valid_parsed.empty else None,
        "max_date": valid_parsed.max().isoformat() if not valid_parsed.empty else None,
    }


def numeric_anomaly_report(
    series: pd.Series,
    *,
    iqr_multiplier: float = 1.5,
) -> dict[str, Any]:
    """Inspect numeric columns for non-numeric entries, zero/negative values, and IQR outliers."""
    non_null_mask = series.notna()
    numeric = pd.to_numeric(series, errors="coerce")
    non_numeric_count = int((non_null_mask & numeric.isna()).sum())
    valid = numeric.dropna()

    if valid.empty:
        return {
            "valid_count": 0,
            "missing_count": int((~non_null_mask).sum()),
            "non_numeric_count": non_numeric_count,
            "negative_count": 0,
            "zero_count": 0,
            "iqr_lower_bound": None,
            "iqr_upper_bound": None,
            "iqr_outlier_count": 0,
            "min": None,
            "max": None,
        }

    q1 = float(valid.quantile(0.25))
    q3 = float(valid.quantile(0.75))
    iqr = q3 - q1
    lower = q1 - iqr_multiplier * iqr
    upper = q3 + iqr_multiplier * iqr
    outlier_count = int(((valid < lower) | (valid > upper)).sum())

    return {
        "valid_count": int(valid.shape[0]),
        "missing_count": int((~non_null_mask).sum()),
        "non_numeric_count": non_numeric_count,
        "negative_count": int((valid < 0).sum()),
        "zero_count": int((valid == 0).sum()),
        "iqr_lower_bound": round(lower, 4),
        "iqr_upper_bound": round(upper, 4),
        "iqr_outlier_count": outlier_count,
        "min": float(valid.min()),
        "max": float(valid.max()),
    }


def categorical_consistency_report(series: pd.Series) -> dict[str, Any]:
    """Detect whitespace or casing variants across distinct non-null text values."""
    non_null = series.dropna().astype(str)
    raw_unique = set(non_null.unique())
    canonical_map: dict[str, set[str]] = {}
    for value in raw_unique:
        key = " ".join(value.strip().lower().split())
        canonical_map.setdefault(key, set()).add(value)
    conflicts = {k: sorted(v) for k, v in canonical_map.items() if len(v) > 1}
    return {
        "raw_unique_count": len(raw_unique),
        "normalized_unique_count": len(canonical_map),
        "variant_group_count": len(conflicts),
        "variant_examples": conflicts,
    }


def reconcile_totals(
    reference_value: float,
    candidate_value: float,
    *,
    tolerance: float = 1e-2,
) -> dict[str, Any]:
    """Compare two KPI totals (e.g., Python vs. SQL vs. Power BI) within a tolerance."""
    diff = float(candidate_value) - float(reference_value)
    abs_diff = abs(diff)
    return {
        "reference_value": float(reference_value),
        "candidate_value": float(candidate_value),
        "difference": diff,
        "abs_difference": abs_diff,
        "tolerance": float(tolerance),
        "matched": abs_diff <= tolerance,
    }
