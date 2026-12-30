"""Export validated star-schema and flat CSV files for Power BI Desktop.

Reads the validated outputs in `data/processed/` (reconciled 1:1 with SQLite
`retail_sales.db`) and generates inside `powerbi/exports/`:
  - `DimDate.csv`                   (continuous calendar 2016-09-01..2018-08-31)
  - `DimProduct.csv`                (delivered SKUs)
  - `DimCustomer.csv`               (delivered person-level customers, masked IDs)
  - `DimGeography.csv`              (unique region/state/city combinations)
  - `FactSales.csv`                 (110,197 delivered order-item rows)
  - `FactOrders.csv`                (96,478 delivered order-grain diagnostic rows)
  - `retail_sales_powerbi_flat.csv` (110,197 flat single-table reporting dataset)

Usage (from repository root):
    .\\.venv\\Scripts\\python.exe -m src.export_powerbi_data
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from src.config import POWERBI_EXPORTS_DIR, PROCESSED_DATA_DIR


def export_powerbi_star_schema(
    *,
    processed_dir: Path = PROCESSED_DATA_DIR,
    exports_dir: Path = POWERBI_EXPORTS_DIR,
) -> dict[str, tuple[int, int, float]]:
    exports_dir.mkdir(parents=True, exist_ok=True)

    tx = pd.read_csv(
        processed_dir / "retail_sales_analysis_ready.csv",
        dtype={"customer_zip_code_prefix": str, "seller_zip_code_prefix": str},
        low_memory=False,
    )
    prod_meta = pd.read_csv(
        processed_dir / "products_cleaned.csv",
        usecols=[
            "product_id",
            "product_weight_g",
            "product_length_cm",
            "product_height_cm",
            "product_width_cm",
            "product_photos_qty",
        ],
        low_memory=False,
    )
    payments = pd.read_csv(
        processed_dir / "payments_cleaned.csv",
        usecols=["order_id", "payment_type"],
        low_memory=False,
    )
    reviews = pd.read_csv(
        processed_dir / "reviews_cleaned.csv",
        usecols=["order_id", "review_score"],
        low_memory=False,
    )

    # Vectorized order-level payment_type summary (1:1 per order, no fan-out)
    pay_uniq = payments.drop_duplicates(["order_id", "payment_type"])
    pay_counts = pay_uniq.groupby("order_id")["payment_type"].size()
    single_ids = pay_counts[pay_counts == 1].index
    pay_single = pay_uniq[pay_uniq["order_id"].isin(single_ids)][["order_id", "payment_type"]]
    pay_multi = pd.DataFrame(
        {"order_id": pay_counts[pay_counts > 1].index, "payment_type": "multiple"}
    )
    pay_ord = pd.concat([pay_single, pay_multi], ignore_index=True)

    rev_ord = (
        reviews.groupby("order_id", as_index=False)
        .agg(review_score=("review_score", "mean"), review_count=("review_score", "size"))
    )
    rev_ord["review_score"] = rev_ord["review_score"].round(4)

    tx["order_dt"] = pd.to_datetime(tx["order_date"])
    tx["deliv_dt"] = pd.to_datetime(tx["order_delivered_customer_date"])
    tx["est_dt"] = pd.to_datetime(tx["order_estimated_delivery_date"])
    tx = tx.merge(pay_ord, on="order_id", how="left")
    tx["payment_type"] = tx["payment_type"].fillna("unknown")
    tx["is_interstate"] = (tx["customer_state"] != tx["seller_state"]).astype(int)

    # 1. DimDate — contiguous 2-year calendar covering all delivered order dates
    date_range = pd.date_range("2016-09-01", "2018-08-31", freq="D")
    dim_date = pd.DataFrame({"date": date_range})
    dim_date["date_key"] = dim_date["date"].dt.strftime("%Y%m%d").astype(int)
    dim_date["date_iso"] = dim_date["date"].dt.strftime("%Y-%m-%d")
    dim_date["year"] = dim_date["date"].dt.year
    dim_date["quarter"] = dim_date["date"].dt.quarter
    dim_date["year_quarter"] = dim_date["date"].dt.to_period("Q").astype(str)
    dim_date["month_num"] = dim_date["date"].dt.month
    dim_date["month_name"] = dim_date["date"].dt.strftime("%B")
    dim_date["month_short"] = dim_date["date"].dt.strftime("%b")
    dim_date["year_month"] = dim_date["date"].dt.strftime("%Y-%m")
    dim_date["year_month_sort"] = dim_date["date"].dt.strftime("%Y%m").astype(int)
    dim_date["day_of_month"] = dim_date["date"].dt.day
    dim_date["day_of_week_num"] = dim_date["date"].dt.dayofweek + 1  # Mon=1..Sun=7
    dim_date["day_of_week_name"] = dim_date["date"].dt.day_name()
    dim_date["is_weekend"] = (dim_date["day_of_week_num"] >= 6).astype(int)
    dim_date["is_partial_month"] = (
        dim_date["year_month"].isin({"2016-09", "2016-12"})
    ).astype(int)
    dim_date = dim_date.drop(columns=["date"])

    # 2. DimProduct — 1 row per delivered SKU
    dim_product = (
        tx[["product_id", "category", "category_pt", "is_missing_category_raw"]]
        .drop_duplicates(subset=["product_id"])
        .sort_values("product_id")
        .reset_index(drop=True)
    )
    dim_product = dim_product.merge(prod_meta, on="product_id", how="left")
    dim_product.insert(0, "product_key", np.arange(1, len(dim_product) + 1))
    dim_product["product_label"] = (
        dim_product["product_id"].str[:8] + " (" + dim_product["category"] + ")"
    )
    dim_product["category_pt"] = dim_product["category_pt"].fillna("unknown")

    # 3. DimGeography — 1 row per unique customer (region, state, city)
    dim_geo = (
        tx[["customer_region", "customer_state", "customer_city"]]
        .drop_duplicates()
        .sort_values(["customer_region", "customer_state", "customer_city"])
        .reset_index(drop=True)
    )
    dim_geo.insert(0, "geography_key", np.arange(1, len(dim_geo) + 1))
    dim_geo["country"] = "Brazil"

    # 4. DimCustomer — 1 row per delivered `customer_unique_id` (masked display ID)
    cust_agg = (
        tx.groupby("customer_unique_id", as_index=False)
        .agg(
            lifetime_orders=("order_id", "nunique"),
            lifetime_revenue=("revenue", "sum"),
            first_order_date=("order_date_only", "min"),
            last_order_date=("order_date_only", "max"),
        )
        .sort_values("customer_unique_id")
        .reset_index(drop=True)
    )
    cust_loc = (
        tx.groupby(
            ["customer_unique_id", "customer_region", "customer_state", "customer_city"],
            as_index=False,
        )
        .size()
        .sort_values(
            ["customer_unique_id", "size", "customer_region", "customer_state", "customer_city"],
            ascending=[True, False, True, True, True],
        )
        .drop_duplicates(subset=["customer_unique_id"], keep="first")
        .drop(columns=["size"])
    )
    cust_agg = cust_agg.merge(cust_loc, on="customer_unique_id", how="left")
    cust_agg["is_repeat_customer_overall"] = (cust_agg["lifetime_orders"] >= 2).astype(int)
    cust_agg["customer_type"] = np.where(
        cust_agg["lifetime_orders"] >= 2, "Repeat (2+ orders)", "One-Time (1 order)"
    )
    cust_agg["spend_tier"] = pd.cut(
        cust_agg["lifetime_revenue"],
        bins=[0, 50, 100, 200, 500, np.inf],
        labels=["<= R$ 50", "R$ 50-100", "R$ 100-200", "R$ 200-500", "> R$ 500"],
    ).astype(str)
    cust_agg["lifetime_revenue"] = cust_agg["lifetime_revenue"].round(2)
    cust_agg.insert(0, "customer_key", np.arange(1, len(cust_agg) + 1))
    cust_agg["customer_id_masked"] = cust_agg["customer_unique_id"].str[:8] + "..."
    cust_key_map = cust_agg[["customer_unique_id", "customer_key"]].copy()
    dim_customer = cust_agg[
        [
            "customer_key",
            "customer_id_masked",
            "customer_region",
            "customer_state",
            "customer_city",
            "lifetime_orders",
            "lifetime_revenue",
            "is_repeat_customer_overall",
            "customer_type",
            "spend_tier",
            "first_order_date",
            "last_order_date",
        ]
    ].copy()

    # 5. FactSales — 1 row per delivered order-item unit sold
    fact_sales = (
        tx.merge(dim_product[["product_id", "product_key"]], on="product_id", how="left")
        .merge(cust_key_map, on="customer_unique_id", how="left")
        .merge(
            dim_geo[["customer_region", "customer_state", "customer_city", "geography_key"]],
            on=["customer_region", "customer_state", "customer_city"],
            how="left",
        )
    )
    fact_sales["order_date_key"] = fact_sales["order_dt"].dt.strftime("%Y%m%d").astype(int)
    fact_sales.insert(0, "sales_line_key", np.arange(1, len(fact_sales) + 1))
    fact_sales = fact_sales[
        [
            "sales_line_key",
            "order_id",
            "order_item_id",
            "order_date_key",
            "product_key",
            "customer_key",
            "geography_key",
            "seller_id",
            "seller_state",
            "seller_region",
            "is_interstate",
            "payment_type",
            "quantity",
            "unit_price",
            "revenue",
            "freight_value",
            "gross_value",
            "is_free_shipping",
            "is_partial_month",
            "is_date_anomaly",
        ]
    ].copy()

    # 6. FactOrders — 1 row per delivered order (unbiased order-grain diagnostics)
    fact_orders = fact_sales.groupby("order_id", as_index=False).agg(
        order_date_key=("order_date_key", "first"),
        customer_key=("customer_key", "first"),
        geography_key=("geography_key", "first"),
        payment_type=("payment_type", "first"),
        is_interstate=("is_interstate", "max"),
        order_items_count=("quantity", "sum"),
        order_revenue=("revenue", "sum"),
        order_freight=("freight_value", "sum"),
        order_gross_value=("gross_value", "sum"),
        is_partial_month=("is_partial_month", "max"),
        is_date_anomaly=("is_date_anomaly", "max"),
    )
    ord_dates = tx.groupby("order_id", as_index=False).agg(
        order_dt=("order_dt", "min"),
        deliv_dt=("deliv_dt", "min"),
        est_dt=("est_dt", "min"),
    )
    fact_orders = fact_orders.merge(ord_dates, on="order_id", how="left").merge(
        rev_ord, on="order_id", how="left"
    )
    fact_orders["order_revenue"] = fact_orders["order_revenue"].round(2)
    fact_orders["order_freight"] = fact_orders["order_freight"].round(2)
    fact_orders["order_gross_value"] = fact_orders["order_gross_value"].round(2)
    fact_orders["freight_ratio"] = np.where(
        fact_orders["order_revenue"] > 0,
        (fact_orders["order_freight"] / fact_orders["order_revenue"]).round(4),
        np.nan,
    )
    fact_orders["actual_delivery_days"] = (
        (fact_orders["deliv_dt"] - fact_orders["order_dt"]).dt.total_seconds() / 86400.0
    ).round(2)
    fact_orders["delivery_delay_days"] = (
        (fact_orders["deliv_dt"] - fact_orders["est_dt"]).dt.total_seconds() / 86400.0
    ).round(2)
    fact_orders["is_late_delivery"] = np.where(
        fact_orders["delivery_delay_days"].notna(),
        (fact_orders["delivery_delay_days"] > 0).astype(int),
        np.nan,
    )
    fact_orders["has_review"] = fact_orders["review_score"].notna().astype(int)
    fact_orders = fact_orders.drop(columns=["order_dt", "deliv_dt", "est_dt"])

    # 7. Flat reporting table (no raw customer hash, no full zip codes)
    flat = tx.merge(
        dim_product[["product_id", "product_label"]], on="product_id", how="left"
    ).merge(cust_key_map, on="customer_unique_id", how="left")
    flat["customer_id_masked"] = flat["customer_unique_id"].str[:8] + "..."
    flat = flat[
        [
            "order_id",
            "order_item_id",
            "order_date_only",
            "order_year",
            "order_month",
            "order_quarter",
            "year_month",
            "year_quarter",
            "customer_key",
            "customer_id_masked",
            "customer_region",
            "customer_state",
            "customer_city",
            "product_id",
            "product_label",
            "category",
            "seller_id",
            "seller_region",
            "seller_state",
            "is_interstate",
            "payment_type",
            "quantity",
            "unit_price",
            "revenue",
            "freight_value",
            "gross_value",
            "is_free_shipping",
            "is_partial_month",
            "is_date_anomaly",
        ]
    ].copy()

    # Integrity assertions before saving
    assert dim_date["date_key"].is_unique
    assert dim_product["product_key"].is_unique
    assert dim_customer["customer_key"].is_unique
    assert dim_geo["geography_key"].is_unique
    assert fact_sales["sales_line_key"].is_unique
    assert fact_orders["order_id"].is_unique
    assert (
        fact_sales[["order_date_key", "product_key", "customer_key", "geography_key"]]
        .isna()
        .sum()
        .sum()
        == 0
    )
    assert set(fact_sales["order_date_key"]).issubset(set(dim_date["date_key"]))
    assert set(fact_sales["product_key"]).issubset(set(dim_product["product_key"]))
    assert set(fact_sales["customer_key"]).issubset(set(dim_customer["customer_key"]))
    assert set(fact_sales["geography_key"]).issubset(set(dim_geo["geography_key"]))
    assert set(fact_orders["order_date_key"]).issubset(set(dim_date["date_key"]))
    assert set(fact_orders["customer_key"]).issubset(set(dim_customer["customer_key"]))
    assert set(fact_orders["geography_key"]).issubset(set(dim_geo["geography_key"]))
    assert abs(fact_sales["revenue"].sum() - tx["revenue"].sum()) < 1e-6
    assert abs(fact_orders["order_revenue"].sum() - tx["revenue"].sum()) <= 0.05
    assert abs(flat["revenue"].sum() - tx["revenue"].sum()) < 1e-6
    assert fact_sales["order_id"].nunique() == len(fact_orders) == 96478
    assert len(fact_sales) == len(flat) == 110197

    outputs: dict[str, pd.DataFrame] = {
        "DimDate.csv": dim_date,
        "DimProduct.csv": dim_product,
        "DimCustomer.csv": dim_customer,
        "DimGeography.csv": dim_geo,
        "FactSales.csv": fact_sales,
        "FactOrders.csv": fact_orders,
        "retail_sales_powerbi_flat.csv": flat,
    }
    stats: dict[str, tuple[int, int, float]] = {}
    for fname, frame in outputs.items():
        path = exports_dir / fname
        frame.to_csv(path, index=False)
        stats[fname] = (
            len(frame),
            frame.shape[1],
            round(path.stat().st_size / (1024 ** 2), 2),
        )
    return stats


def main() -> None:
    stats = export_powerbi_star_schema()
    print(f"Exported Power BI CSVs to: {POWERBI_EXPORTS_DIR}")
    for fname, (nrows, ncols, size_mb) in stats.items():
        print(f"  - {fname:<30}: {nrows:>10,} rows x {ncols:>2} cols ({size_mb:.2f} MB)")


if __name__ == "__main__":
    main()
