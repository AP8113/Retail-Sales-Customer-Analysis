"""Unit and real-data integrity tests for validation and cleaning pipelines.

Synthetic inline DataFrames test helper logic unconditionally.
Real-dataset tests run automatically whenever `data/processed/` outputs exist.
"""

from __future__ import annotations

import sqlite3

import pandas as pd
import pytest

from src.config import DEFAULT_SQLITE_PATH, PROCESSED_DATA_DIR, RAW_DATA_DIR
from src.data_cleaning import standardize_column_names, trim_and_normalize_text
from src.data_validation import (
    categorical_consistency_report,
    check_required_columns,
    date_parse_report,
    exact_duplicate_report,
    missing_value_report,
    numeric_anomaly_report,
    reconcile_totals,
)

ANALYSIS_READY_PATH = PROCESSED_DATA_DIR / "retail_sales_analysis_ready.csv"


def test_check_required_columns() -> None:
    df = pd.DataFrame({"order_id": ["O1"], "sales": [10.0]})
    assert check_required_columns(df, ["order_id", "sales"]) == []
    assert check_required_columns(df, ["order_id", "customer_id"]) == ["customer_id"]


def test_missing_value_report_counts_and_percentages() -> None:
    df = pd.DataFrame({"a": [1.0, None, 3.0, None], "b": ["x", "y", "z", "w"]})
    report = missing_value_report(df)
    row_a = report.loc[report["column"] == "a"].iloc[0]
    row_b = report.loc[report["column"] == "b"].iloc[0]
    assert int(row_a["missing_count"]) == 2
    assert float(row_a["missing_pct"]) == pytest.approx(50.0)
    assert int(row_b["missing_count"]) == 0


def test_exact_duplicate_report_distinguishes_rows() -> None:
    df = pd.DataFrame(
        {
            "order_id": ["O1", "O1", "O2"],
            "product": ["P1", "P1", "P2"],
            "amount": [10.0, 10.0, 20.0],
        }
    )
    report = exact_duplicate_report(df)
    assert report["duplicate_rows_to_drop"] == 1
    assert report["rows_in_duplicate_groups"] == 2
    assert report["duplicate_pct"] == pytest.approx(33.33)


def test_date_parse_report_flags_invalid_dates() -> None:
    dates = pd.Series(["2024-01-15", "not-a-date", None, "2024-03-20"])
    report = date_parse_report(dates, date_format="%Y-%m-%d")
    assert report["valid_count"] == 2
    assert report["invalid_count"] == 1
    assert report["missing_count"] == 1
    assert report["min_date"].startswith("2024-01-15")
    assert report["max_date"].startswith("2024-03-20")


def test_numeric_anomaly_report_flags_negatives_zeros_and_outliers() -> None:
    values = pd.Series([10, 11, 12, 10, 11, 0, -5, 500, "bad", None])
    report = numeric_anomaly_report(values)
    assert report["non_numeric_count"] == 1
    assert report["missing_count"] == 1
    assert report["zero_count"] == 1
    assert report["negative_count"] == 1
    assert report["iqr_outlier_count"] >= 1


def test_categorical_consistency_report_detects_variants() -> None:
    series = pd.Series(["Retail", "retail ", "Online", "ONLINE", None])
    report = categorical_consistency_report(series)
    assert report["raw_unique_count"] == 4
    assert report["normalized_unique_count"] == 2
    assert report["variant_group_count"] == 2


def test_reconcile_totals() -> None:
    assert reconcile_totals(100.00, 100.005, tolerance=0.01)["matched"] is True
    assert reconcile_totals(100.00, 101.00, tolerance=0.01)["matched"] is False


def test_standardize_column_names_and_text_normalization() -> None:
    df = pd.DataFrame({"Order ID": ["O1"], "Customer  Name": ["  alice   smith "]})
    cleaned = standardize_column_names(df)
    assert list(cleaned.columns) == ["order_id", "customer_name"]
    normalized = trim_and_normalize_text(cleaned, ["customer_name"], case="title")
    assert normalized.loc[0, "customer_name"] == "Alice Smith"


# -----------------------------------------------------------------------------
# Integration Checks Against Processed Olist Outputs (When Present Locally)
# -----------------------------------------------------------------------------


@pytest.mark.skipif(
    not ANALYSIS_READY_PATH.exists(),
    reason="Processed Olist analysis-ready dataset not present locally.",
)
def test_analysis_ready_dataset_integrity() -> None:
    df = pd.read_csv(
        ANALYSIS_READY_PATH,
        dtype={"customer_zip_code_prefix": str, "seller_zip_code_prefix": str},
        low_memory=False,
    )
    required_no_null = [
        "order_id",
        "order_item_id",
        "order_date",
        "order_date_only",
        "order_year",
        "order_month",
        "order_quarter",
        "year_month",
        "year_quarter",
        "order_status",
        "customer_unique_id",
        "customer_id",
        "product_id",
        "category",
        "seller_id",
        "quantity",
        "unit_price",
        "revenue",
        "freight_value",
        "gross_value",
        "customer_city",
        "customer_state",
        "customer_region",
        "customer_zip_code_prefix",
        "seller_state",
        "seller_region",
        "seller_zip_code_prefix",
    ]
    assert check_required_columns(df, required_no_null) == []
    assert int(df[required_no_null].isna().sum().sum()) == 0
    assert int(df.duplicated(subset=["order_id", "order_item_id"]).sum()) == 0
    assert set(df["order_status"].unique()) == {"delivered"}
    assert (df["quantity"] == 1).all()
    assert (df["revenue"] >= 0).all()
    assert (df["freight_value"] >= 0).all()
    assert (df["customer_zip_code_prefix"].str.len() == 5).all()
    assert (df["seller_zip_code_prefix"].str.len() == 5).all()
    assert (df["order_month"].between(1, 12)).all()
    assert (df["order_quarter"].between(1, 4)).all()
    assert (df["gross_value"] - (df["revenue"] + df["freight_value"])).abs().max() <= 0.01

    # Verify raw CSVs are all still intact (9 files)
    assert len(list(RAW_DATA_DIR.glob("*.csv"))) == 9


@pytest.mark.skipif(
    not DEFAULT_SQLITE_PATH.exists(),
    reason="SQLite database `retail_sales.db` not built yet.",
)
def test_sqlite_foreign_keys_and_row_counts() -> None:
    expected_csv_map = {
        "customers": "customers_cleaned.csv",
        "sellers": "sellers_cleaned.csv",
        "products": "products_cleaned.csv",
        "orders": "orders_cleaned.csv",
        "order_items": "order_items_cleaned.csv",
        "payments": "payments_cleaned.csv",
        "reviews": "reviews_cleaned.csv",
        "geolocation_zip": "geolocation_cleaned.csv",
        "retail_transactions": "retail_sales_analysis_ready.csv",
    }
    with sqlite3.connect(DEFAULT_SQLITE_PATH) as conn:
        assert conn.execute("PRAGMA foreign_key_check;").fetchall() == []
        for table, csv_name in expected_csv_map.items():
            db_count = int(conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0])
            csv_rows = len(pd.read_csv(PROCESSED_DATA_DIR / csv_name, low_memory=False))
            assert db_count == csv_rows, f"Row count mismatch for {table}: db={db_count}, csv={csv_rows}"
