-- =============================================================================
-- Retail Sales & Customer Performance Analysis — Business Analysis Queries
-- =============================================================================
-- Dataset: Olist Brazilian E-Commerce (SQLite: data/processed/retail_sales.db)
-- Primary Table: `retail_transactions` (delivered order-items, BRL)
-- Grain: 1 row = 1 item unit sold (`quantity = 1`), PK = (order_id, order_item_id)
-- Key Rules:
--   * Always use COUNT(DISTINCT order_id) for order counts, never COUNT(*).
--   * Always use `customer_unique_id` for customer KPIs & repeat rates.
--   * Merchandise revenue = `revenue` (= `price`, excl. freight).
--   * Unsupported fields omitted: product_name, customer_segment, profit/margin.
-- =============================================================================

-- -----------------------------------------------------------------------------
-- 1. Executive KPI Summary (Total Revenue, Distinct Orders, AOV, Units Sold)
-- -----------------------------------------------------------------------------
SELECT
    ROUND(COALESCE(SUM(revenue), 0.0), 2)                               AS total_revenue,
    COUNT(DISTINCT order_id)                                            AS distinct_orders,
    CASE
        WHEN COUNT(DISTINCT order_id) > 0
            THEN ROUND(SUM(revenue) * 1.0 / COUNT(DISTINCT order_id), 2)
        ELSE NULL
    END                                                                 AS average_order_value,
    COALESCE(SUM(quantity), 0)                                          AS total_units_sold,
    ROUND(COALESCE(SUM(freight_value), 0.0), 2)                         AS total_freight_brl,
    ROUND(COALESCE(SUM(gross_value), 0.0), 2)                           AS total_gross_value_brl,
    COUNT(DISTINCT customer_unique_id)                                  AS distinct_customers,
    MIN(order_date_only)                                                AS min_order_date,
    MAX(order_date_only)                                                AS max_order_date
FROM retail_transactions;

-- -----------------------------------------------------------------------------
-- 2. Monthly Revenue, Orders, AOV, and Units Sold (BQ-1, BQ-2)
-- -----------------------------------------------------------------------------
SELECT
    year_month,
    MAX(is_partial_month)                                               AS is_partial_month,
    ROUND(SUM(revenue), 2)                                              AS monthly_revenue,
    COUNT(DISTINCT order_id)                                            AS monthly_orders,
    CASE
        WHEN COUNT(DISTINCT order_id) > 0
            THEN ROUND(SUM(revenue) * 1.0 / COUNT(DISTINCT order_id), 2)
        ELSE NULL
    END                                                                 AS monthly_aov,
    SUM(quantity)                                                       AS monthly_units
FROM retail_transactions
GROUP BY year_month
ORDER BY year_month ASC;

-- -----------------------------------------------------------------------------
-- 3. Quarterly Revenue, Orders, AOV, and Units Sold (BQ-1, BQ-2)
-- -----------------------------------------------------------------------------
SELECT
    year_quarter,
    ROUND(SUM(revenue), 2)                                              AS quarterly_revenue,
    COUNT(DISTINCT order_id)                                            AS quarterly_orders,
    CASE
        WHEN COUNT(DISTINCT order_id) > 0
            THEN ROUND(SUM(revenue) * 1.0 / COUNT(DISTINCT order_id), 2)
        ELSE NULL
    END                                                                 AS quarterly_aov,
    SUM(quantity)                                                       AS quarterly_units
FROM retail_transactions
GROUP BY year_quarter
ORDER BY year_quarter ASC;

-- -----------------------------------------------------------------------------
-- 4. Product Revenue Ranking — Top 15 Products (BQ-3; no product_name in Olist)
-- -----------------------------------------------------------------------------
WITH product_totals AS (
    SELECT
        product_id,
        MAX(category)                                                   AS category,
        ROUND(SUM(revenue), 2)                                          AS product_revenue,
        COUNT(DISTINCT order_id)                                        AS product_orders,
        SUM(quantity)                                                   AS units_sold
    FROM retail_transactions
    GROUP BY product_id
)
SELECT
    RANK() OVER (ORDER BY product_revenue DESC)                         AS revenue_rank,
    product_id,
    category,
    product_revenue,
    product_orders,
    units_sold
FROM product_totals
ORDER BY revenue_rank ASC, product_id ASC
LIMIT 15;

-- -----------------------------------------------------------------------------
-- 5. Category Performance & Revenue Share (BQ-4 — English category)
-- -----------------------------------------------------------------------------
WITH category_totals AS (
    SELECT
        category,
        SUM(revenue)                                                    AS category_revenue,
        COUNT(DISTINCT order_id)                                        AS category_orders,
        SUM(quantity)                                                   AS category_units
    FROM retail_transactions
    GROUP BY category
),
grand_total AS (
    SELECT SUM(category_revenue) AS total_revenue
    FROM category_totals
)
SELECT
    c.category,
    ROUND(c.category_revenue, 2)                                        AS category_revenue,
    c.category_orders,
    c.category_units,
    CASE
        WHEN g.total_revenue <> 0
            THEN ROUND(c.category_revenue * 100.0 / g.total_revenue, 2)
        ELSE NULL
    END                                                                 AS revenue_share_pct
FROM category_totals c
CROSS JOIN grand_total g
ORDER BY c.category_revenue DESC;

-- -----------------------------------------------------------------------------
-- 6. Customer Performance Summary — Top 20 Anonymized (BQ-5)
-- -----------------------------------------------------------------------------
SELECT
    SUBSTR(customer_unique_id, 1, 8) || '...'                           AS customer_unique_id_masked,
    ROUND(SUM(revenue), 2)                                              AS customer_total_revenue,
    COUNT(DISTINCT order_id)                                            AS customer_order_count,
    CASE
        WHEN COUNT(DISTINCT order_id) > 0
            THEN ROUND(SUM(revenue) * 1.0 / COUNT(DISTINCT order_id), 2)
        ELSE NULL
    END                                                                 AS customer_aov,
    CASE
        WHEN COUNT(DISTINCT order_id) >= 2 THEN 1
        ELSE 0
    END                                                                 AS is_repeat_customer
FROM retail_transactions
GROUP BY customer_unique_id
ORDER BY customer_total_revenue DESC
LIMIT 20;

-- -----------------------------------------------------------------------------
-- 7. Repeat vs. One-Time Customer Breakdown (BQ-6)
-- -----------------------------------------------------------------------------
WITH customer_orders AS (
    SELECT
        customer_unique_id,
        COUNT(DISTINCT order_id)                                        AS order_count,
        SUM(revenue)                                                    AS total_revenue
    FROM retail_transactions
    GROUP BY customer_unique_id
)
SELECT
    CASE
        WHEN order_count >= 2 THEN 'Repeat Customer (2+ orders)'
        ELSE 'One-Time Customer (1 order)'
    END                                                                 AS customer_type,
    COUNT(*)                                                            AS customer_count,
    ROUND(SUM(total_revenue), 2)                                        AS segment_revenue,
    ROUND(AVG(total_revenue), 2)                                        AS avg_revenue_per_customer
FROM customer_orders
GROUP BY customer_type
ORDER BY customer_count DESC;

-- -----------------------------------------------------------------------------
-- 8. Regional Performance (BQ-7 — IBGE 5-Region derived from customer_state)
-- -----------------------------------------------------------------------------
SELECT
    customer_region,
    ROUND(SUM(revenue), 2)                                              AS total_revenue,
    COUNT(DISTINCT order_id)                                            AS distinct_orders,
    CASE
        WHEN COUNT(DISTINCT order_id) > 0
            THEN ROUND(SUM(revenue) * 1.0 / COUNT(DISTINCT order_id), 2)
        ELSE NULL
    END                                                                 AS average_order_value,
    SUM(quantity)                                                       AS total_units_sold,
    COUNT(DISTINCT customer_unique_id)                                  AS distinct_customers
FROM retail_transactions
GROUP BY customer_region
ORDER BY total_revenue DESC;

-- -----------------------------------------------------------------------------
-- 9. Relational Multi-Table Join Verification (Normalized Tables vs. Fact)
-- -----------------------------------------------------------------------------
SELECT
    COUNT(*)                                                            AS joined_rows,
    COUNT(DISTINCT o.order_id)                                          AS joined_orders,
    COUNT(DISTINCT c.customer_unique_id)                                AS joined_customers,
    ROUND(SUM(oi.price), 2)                                             AS joined_revenue_brl,
    ROUND(SUM(oi.freight_value), 2)                                     AS joined_freight_brl
FROM order_items oi
JOIN orders o     ON oi.order_id = o.order_id
JOIN customers c  ON o.customer_id = c.customer_id
JOIN products p   ON oi.product_id = p.product_id
WHERE o.order_status = 'delivered';

-- -----------------------------------------------------------------------------
-- 10. Order Status Sensitivity Check (All Statuses in Normalized Tables)
-- -----------------------------------------------------------------------------
SELECT
    o.order_status,
    COUNT(DISTINCT o.order_id)                                          AS order_count,
    COUNT(oi.order_item_id)                                             AS item_rows,
    ROUND(COALESCE(SUM(oi.price), 0.0), 2)                              AS merchandise_revenue_brl,
    ROUND(COALESCE(SUM(oi.freight_value), 0.0), 2)                      AS freight_brl
FROM orders o
LEFT JOIN order_items oi ON o.order_id = oi.order_id
GROUP BY o.order_status
ORDER BY merchandise_revenue_brl DESC;
