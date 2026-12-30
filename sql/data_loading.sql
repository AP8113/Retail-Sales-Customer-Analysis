-- =============================================================================
-- Retail Sales & Customer Performance Analysis — Data Loading & Verification
-- =============================================================================
-- Reproducible loading method (recommended):
--   Execute from the repository root after running Notebooks 03 and 04:
--     .\.venv\Scripts\python.exe -m src.build_sqlite_db
--
--   That script applies `sql/schema.sql`, enforces `PRAGMA foreign_keys = ON`,
--   loads all 8 normalized cleaned CSV tables plus `retail_transactions` from
--   `data/processed/`, checks row counts, and reconciles SQLite KPI totals
--   against Pandas.
--
-- Post-load verification SQL (safe to run against any populated or empty DB):
-- =============================================================================

SELECT 'customers'           AS table_name, COUNT(*) AS row_count FROM customers
UNION ALL SELECT 'sellers',              COUNT(*) FROM sellers
UNION ALL SELECT 'products',             COUNT(*) FROM products
UNION ALL SELECT 'orders',               COUNT(*) FROM orders
UNION ALL SELECT 'order_items',          COUNT(*) FROM order_items
UNION ALL SELECT 'payments',             COUNT(*) FROM payments
UNION ALL SELECT 'reviews',              COUNT(*) FROM reviews
UNION ALL SELECT 'geolocation_zip',      COUNT(*) FROM geolocation_zip
UNION ALL SELECT 'retail_transactions',  COUNT(*) FROM retail_transactions;

SELECT
    COUNT(*)                        AS delivered_item_rows,
    COUNT(DISTINCT order_id)        AS distinct_delivered_orders,
    COUNT(DISTINCT customer_unique_id) AS distinct_customers,
    MIN(order_date_only)            AS min_order_date,
    MAX(order_date_only)            AS max_order_date,
    ROUND(COALESCE(SUM(revenue), 0.0), 2)       AS total_revenue_brl,
    ROUND(COALESCE(SUM(freight_value), 0.0), 2) AS total_freight_brl,
    ROUND(COALESCE(SUM(gross_value), 0.0), 2)   AS total_gross_brl
FROM retail_transactions;
