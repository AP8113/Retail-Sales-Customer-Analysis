"""Unit and Python-vs-SQL reconciliation tests for KPI calculation functions.

Synthetic inline DataFrames verify formula logic unconditionally.
Reconciliation tests run automatically when `data/processed/` outputs and
`retail_sales.db` are present locally.
"""

from __future__ import annotations

import sqlite3

import pandas as pd
import pytest

from src.config import DEFAULT_SQLITE_PATH, PROCESSED_DATA_DIR, SQL_DIR
from src.data_validation import reconcile_totals
from src.kpi_calculations import (
    add_time_dimensions,
    compute_average_order_value,
    compute_core_kpis,
    compute_customer_summary,
    compute_group_summary,
    compute_total_revenue,
    compute_total_units_sold,
    count_distinct_orders,
)

ANALYSIS_READY_PATH = PROCESSED_DATA_DIR / "retail_sales_analysis_ready.csv"


def _sample_order_lines() -> pd.DataFrame:
    """Synthetic three-order, four-line fixture to verify order-line grain math."""
    return pd.DataFrame(
        {
            "order_id": ["O1", "O1", "O2", "O3"],
            "customer_id": ["C1", "C1", "C1", "C2"],
            "order_date": ["2024-01-10", "2024-01-10", "2024-02-05", "2024-04-12"],
            "category": ["CatA", "CatB", "CatA", "CatB"],
            "quantity": [2, 1, 3, 4],
            "revenue": [100.0, 50.0, 150.0, 200.0],
        }
    )


def test_core_kpis_use_distinct_orders_not_row_count() -> None:
    df = _sample_order_lines()
    assert compute_total_revenue(df, "revenue") == pytest.approx(500.0)
    assert count_distinct_orders(df, "order_id") == 3
    assert compute_average_order_value(df, "revenue", "order_id") == pytest.approx(
        500.0 / 3.0
    )
    assert compute_total_units_sold(df, "quantity") == pytest.approx(10.0)

    kpis = compute_core_kpis(
        df, revenue_col="revenue", order_id_col="order_id", quantity_col="quantity"
    )
    assert kpis["order_count"] == 3
    assert kpis["total_revenue"] == pytest.approx(500.0)


def test_aov_returns_none_when_no_valid_orders() -> None:
    df = pd.DataFrame({"order_id": [None, None], "revenue": [0.0, 0.0]})
    assert compute_average_order_value(df, "revenue", "order_id") is None


def test_add_time_dimensions_creates_month_and_quarter() -> None:
    df = _sample_order_lines()
    enriched = add_time_dimensions(df, "order_date")
    assert list(enriched["year_month"]) == ["2024-01", "2024-01", "2024-02", "2024-04"]
    assert list(enriched["year_quarter"]) == ["2024Q1", "2024Q1", "2024Q1", "2024Q2"]


def test_compute_group_summary_shares_and_distinct_orders() -> None:
    df = _sample_order_lines()
    summary = compute_group_summary(
        df,
        "category",
        revenue_col="revenue",
        order_id_col="order_id",
        quantity_col="quantity",
    )
    cat_a = summary.loc[summary["category"] == "CatA"].iloc[0]
    cat_b = summary.loc[summary["category"] == "CatB"].iloc[0]
    assert float(cat_a["total_revenue"]) == pytest.approx(250.0)
    assert int(cat_a["order_count"]) == 2
    assert float(cat_a["revenue_share_pct"]) == pytest.approx(50.0)
    assert float(cat_b["total_revenue"]) == pytest.approx(250.0)
    assert int(cat_b["order_count"]) == 2


def test_compute_customer_summary_repeat_flag_and_missing_id_exclusion() -> None:
    df = _sample_order_lines()
    df.loc[len(df)] = ["O4", None, "2024-05-01", "CatA", 1, 99.0]
    summary = compute_customer_summary(
        df,
        customer_id_col="customer_id",
        order_id_col="order_id",
        revenue_col="revenue",
        min_orders_for_repeat=2,
    )
    assert len(summary) == 2
    c1 = summary.loc[summary["customer_id"] == "C1"].iloc[0]
    c2 = summary.loc[summary["customer_id"] == "C2"].iloc[0]
    assert int(c1["order_count"]) == 2
    assert float(c1["total_revenue"]) == pytest.approx(300.0)
    assert float(c1["average_order_value"]) == pytest.approx(150.0)
    assert bool(c1["is_repeat_customer"]) is True
    assert int(c2["order_count"]) == 1
    assert bool(c2["is_repeat_customer"]) is False


def test_missing_column_raises_value_error() -> None:
    df = pd.DataFrame({"order_id": ["O1"]})
    with pytest.raises(ValueError, match="revenue"):
        compute_total_revenue(df, "revenue")


# -----------------------------------------------------------------------------
# Python vs. SQLite KPI Reconciliation Tests (When Built Locally)
# -----------------------------------------------------------------------------


@pytest.mark.skipif(
    not (ANALYSIS_READY_PATH.exists() and DEFAULT_SQLITE_PATH.exists()),
    reason="Processed Olist CSV or SQLite database not present locally.",
)
def test_python_vs_sql_core_kpi_reconciliation() -> None:
    df = pd.read_csv(ANALYSIS_READY_PATH, low_memory=False)
    py_kpis = compute_core_kpis(
        df, revenue_col="revenue", order_id_col="order_id", quantity_col="quantity"
    )
    py_cust = compute_customer_summary(
        df,
        customer_id_col="customer_unique_id",
        order_id_col="order_id",
        revenue_col="revenue",
    )

    with sqlite3.connect(DEFAULT_SQLITE_PATH) as conn:
        sql_row = conn.execute(
            """
            SELECT
                SUM(revenue),
                COUNT(DISTINCT order_id),
                SUM(revenue) * 1.0 / COUNT(DISTINCT order_id),
                SUM(quantity),
                COUNT(DISTINCT customer_unique_id)
            FROM retail_transactions
            """
        ).fetchone()

        assert reconcile_totals(py_kpis["total_revenue"], sql_row[0], tolerance=0.01)["matched"]
        assert int(py_kpis["order_count"]) == int(sql_row[1])
        assert reconcile_totals(py_kpis["average_order_value"], sql_row[2], tolerance=0.01)["matched"]
        assert int(py_kpis["total_units_sold"]) == int(sql_row[3])
        assert len(py_cust) == int(sql_row[4])

        # Monthly reconciliation
        py_monthly = compute_group_summary(
            df, "year_month", revenue_col="revenue", order_id_col="order_id", quantity_col="quantity"
        ).sort_values("year_month")
        sql_monthly = pd.read_sql_query(
            """
            SELECT year_month, SUM(revenue) AS total_revenue, COUNT(DISTINCT order_id) AS order_count
            FROM retail_transactions
            GROUP BY year_month
            ORDER BY year_month
            """,
            conn,
        )
        assert list(py_monthly["year_month"]) == list(sql_monthly["year_month"])
        assert (py_monthly["total_revenue"].values - sql_monthly["total_revenue"].values).__abs__().max() <= 0.01
        assert list(py_monthly["order_count"]) == list(sql_monthly["order_count"])

        # Category reconciliation
        py_cat = compute_group_summary(
            df, "category", revenue_col="revenue", order_id_col="order_id", quantity_col="quantity"
        ).sort_values("category")
        sql_cat = pd.read_sql_query(
            """
            SELECT category, SUM(revenue) AS total_revenue, COUNT(DISTINCT order_id) AS order_count
            FROM retail_transactions
            GROUP BY category
            ORDER BY category
            """,
            conn,
        )
        assert list(py_cat["category"]) == list(sql_cat["category"])
        assert (py_cat["total_revenue"].values - sql_cat["total_revenue"].values).__abs__().max() <= 0.01
        assert list(py_cat["order_count"]) == list(sql_cat["order_count"])


@pytest.mark.skipif(
    not DEFAULT_SQLITE_PATH.exists(),
    reason="SQLite database not present locally.",
)
def test_all_business_analysis_sql_queries_execute() -> None:
    sql_text = (SQL_DIR / "business_analysis_queries.sql").read_text(encoding="utf-8")
    no_comments = "\n".join(
        line for line in sql_text.splitlines() if not line.strip().startswith("--")
    )
    statements = [s.strip() for s in no_comments.split(";") if s.strip()]
    assert len(statements) == 10
    with sqlite3.connect(DEFAULT_SQLITE_PATH) as conn:
        for idx, stmt in enumerate(statements, start=1):
            rows = conn.execute(stmt).fetchall()
            assert len(rows) > 0, f"Query #{idx} returned 0 rows unexpectedly."
