"""KPI calculation functions aligned with PRD Section 7.

Important:
    Always confirm transaction grain before aggregating. When one row is an
    order line, ``count_distinct_orders`` must use the order identifier column
    rather than counting rows.
"""

from __future__ import annotations

import pandas as pd


def _require_columns(df: pd.DataFrame, columns: list[str]) -> None:
    missing = [col for col in columns if col not in df.columns]
    if missing:
        raise ValueError(f"Missing required column(s): {missing}")


def compute_total_revenue(df: pd.DataFrame, revenue_col: str) -> float:
    """Sum valid numeric revenue values."""
    _require_columns(df, [revenue_col])
    return float(pd.to_numeric(df[revenue_col], errors="coerce").sum(min_count=0))


def count_distinct_orders(df: pd.DataFrame, order_id_col: str) -> int:
    """Count distinct non-null order identifiers (never raw row count)."""
    _require_columns(df, [order_id_col])
    return int(df[order_id_col].dropna().nunique())


def compute_average_order_value(
    df: pd.DataFrame,
    revenue_col: str,
    order_id_col: str,
) -> float | None:
    """Calculate AOV = Total Revenue / Distinct Valid Orders.

    Returns ``None`` when there are zero distinct valid orders to avoid
    misleading zeros or division-by-zero errors.
    """
    distinct_orders = count_distinct_orders(df, order_id_col)
    if distinct_orders == 0:
        return None
    total_revenue = compute_total_revenue(df, revenue_col)
    return float(total_revenue / distinct_orders)


def compute_total_units_sold(df: pd.DataFrame, quantity_col: str) -> float:
    """Sum valid numeric unit quantities."""
    _require_columns(df, [quantity_col])
    return float(pd.to_numeric(df[quantity_col], errors="coerce").sum(min_count=0))


def compute_core_kpis(
    df: pd.DataFrame,
    *,
    revenue_col: str,
    order_id_col: str,
    quantity_col: str | None = None,
) -> dict[str, float | int | None]:
    """Compute core executive KPIs consistently for cross-tool reconciliation."""
    total_revenue = compute_total_revenue(df, revenue_col)
    order_count = count_distinct_orders(df, order_id_col)
    aov = float(total_revenue / order_count) if order_count > 0 else None
    units = (
        compute_total_units_sold(df, quantity_col)
        if quantity_col is not None
        else None
    )
    return {
        "total_revenue": total_revenue,
        "order_count": order_count,
        "average_order_value": aov,
        "total_units_sold": units,
    }


def add_time_dimensions(df: pd.DataFrame, date_col: str) -> pd.DataFrame:
    """Derive calendar year, month, quarter, and period label columns."""
    _require_columns(df, [date_col])
    enriched = df.copy()
    dates = pd.to_datetime(enriched[date_col], errors="coerce")
    enriched["order_year"] = dates.dt.year
    enriched["order_month"] = dates.dt.month
    enriched["order_quarter"] = dates.dt.quarter
    enriched["year_month"] = dates.dt.to_period("M").astype("string")
    enriched["year_quarter"] = dates.dt.to_period("Q").astype("string")
    return enriched


def compute_group_summary(
    df: pd.DataFrame,
    group_col: str,
    *,
    revenue_col: str,
    order_id_col: str,
    quantity_col: str | None = None,
) -> pd.DataFrame:
    """Aggregate revenue, distinct orders, AOV, and optional units by a dimension."""
    required = [group_col, revenue_col, order_id_col]
    if quantity_col is not None:
        required.append(quantity_col)
    _require_columns(df, required)

    work = df.copy()
    work[revenue_col] = pd.to_numeric(work[revenue_col], errors="coerce")
    agg_spec: dict[str, tuple[str, str]] = {
        "total_revenue": (revenue_col, "sum"),
        "order_count": (order_id_col, "nunique"),
    }
    if quantity_col is not None:
        work[quantity_col] = pd.to_numeric(work[quantity_col], errors="coerce")
        agg_spec["total_units_sold"] = (quantity_col, "sum")

    summary = work.groupby(group_col, dropna=False).agg(**agg_spec).reset_index()
    summary["average_order_value"] = summary.apply(
        lambda row: (
            float(row["total_revenue"] / row["order_count"])
            if row["order_count"] > 0
            else pd.NA
        ),
        axis=1,
    )
    total_rev = summary["total_revenue"].sum()
    summary["revenue_share_pct"] = (
        (summary["total_revenue"] / total_rev * 100.0).round(2)
        if total_rev != 0
        else pd.NA
    )
    return summary.sort_values("total_revenue", ascending=False).reset_index(drop=True)


def compute_customer_summary(
    df: pd.DataFrame,
    *,
    customer_id_col: str,
    order_id_col: str,
    revenue_col: str,
    min_orders_for_repeat: int = 2,
) -> pd.DataFrame:
    """Calculate customer purchase total, distinct order count, AOV, and repeat flag.

    Rows with missing customer IDs are excluded from customer-level grouping
    and must be documented separately during analysis.
    """
    if min_orders_for_repeat < 2:
        raise ValueError("min_orders_for_repeat must be >= 2")
    _require_columns(df, [customer_id_col, order_id_col, revenue_col])

    work = df.dropna(subset=[customer_id_col]).copy()
    work[revenue_col] = pd.to_numeric(work[revenue_col], errors="coerce")
    summary = (
        work.groupby(customer_id_col)
        .agg(
            total_revenue=(revenue_col, "sum"),
            order_count=(order_id_col, "nunique"),
        )
        .reset_index()
    )
    summary["average_order_value"] = summary.apply(
        lambda row: (
            float(row["total_revenue"] / row["order_count"])
            if row["order_count"] > 0
            else pd.NA
        ),
        axis=1,
    )
    summary["is_repeat_customer"] = summary["order_count"] >= min_orders_for_repeat
    return summary.sort_values("total_revenue", ascending=False).reset_index(drop=True)
