# KPI Dictionary & Baseline Reference

**Project:** Retail Sales & Customer Performance Analysis (`AP8113`)  
**Dataset:** Olist Brazilian E-Commerce — Delivered Realized Sales (`data/processed/retail_sales_analysis_ready.csv` & SQLite `retail_transactions`)  
**Executed Evidence:** [`notebooks/04_kpi_development.ipynb`](../notebooks/04_kpi_development.ipynb) & [`sql/business_analysis_queries.sql`](../sql/business_analysis_queries.sql)  
**Reconciliation Tolerance:** `<= 0.01` BRL — **all core, monthly, quarterly, and category totals verified exact match between Python/Pandas and SQLite.**

---

## 1. Global Calculation Rules & Grain Conventions

1. **Primary Revenue Basis:** Merchandise item `price` (`revenue` column, in **BRL / R$**) across **`order_status = 'delivered'`** orders (`2016-09-15` to `2018-08-29`). Freight (`freight_value`) and non-delivered orders are tracked separately for sensitivity checks.
2. **Order Grain:** One row = **one item unit sold** (`quantity = 1`). Never count rows as orders — always use **`COUNT(DISTINCT order_id)`**.
3. **Customer Grain:** Always group by **`customer_unique_id`** (person/account level), never `customer_id` (order-level token).
4. **Partial Months Flag:** Months `2016-09` (1 delivered order), `2016-12` (1 delivered order), `2018-09` (0 delivered), and `2018-10` (0 delivered) are sparse boundary periods flagged with `is_partial_month = 1`.

---

## 2. Defined KPIs (11 Core PRD Metrics)

| # | KPI Name | Business Definition | Formula (SQL / Python) | Business Importance | Verified Baseline Value |
| :---: | :--- | :--- | :--- | :--- | :--- |
| **1** | **Total Revenue** | Sum of merchandise item `price` across delivered orders (excl. freight) | `SUM(revenue)` | Primary top-line realized sales measure | **R$ 13,221,498.11** |
| **2** | **Total Orders** | Count of distinct delivered order IDs | `COUNT(DISTINCT order_id)` | Measures completed order volume without inflating multi-item baskets | **96,478** *(vs. 110,197 rows; 1.1422 items/order)* |
| **3** | **Average Order Value (AOV)** | Average merchandise revenue per delivered order | `SUM(revenue) / COUNT(DISTINCT order_id)` | Tracks basket value independent of order count | **R$ 137.04** |
| **4** | **Total Units Sold** | Count of delivered item-unit rows (`quantity = 1`) | `SUM(quantity)` | Physical unit throughput | **110,197** |
| **5** | **Revenue by Product** | Total merchandise revenue per SKU (`product_id`) | `SUM(revenue)` grouped by `product_id` | Identifies hero SKUs and long tail (no `product_name` in Olist) | **32,216** distinct SKUs; Top #1: `bb50f2e2...` (`health_beauty`) **R$ 63,560.00** (194 units) |
| **6** | **Revenue by Category** | Total merchandise revenue per translated English category | `SUM(revenue)` grouped by `category` | Guides assortment & inventory focus (74 categories incl. `'unknown'`) | Top #1: `health_beauty` **R$ 1,233,131.72** (9.33%); #2: `watches_gifts` **R$ 1,166,176.98** (8.82%); #3: `bed_bath_table` **R$ 1,023,434.76** (7.74%) |
| **7** | **Monthly Revenue** | Total merchandise revenue by purchase month (`YYYY-MM`) | `SUM(revenue)` grouped by `year_month` | Monitors growth, seasonality & Black Friday spikes | **23 active months**; Peak: **`2017-11`** **R$ 987,765.37** (7,289 orders) |
| **8** | **Quarterly Revenue** | Total merchandise revenue by calendar quarter (`YYYYQ#`) | `SUM(revenue)` grouped by `year_quarter` | Executive pacing & YoY benchmarking | **9 quarters**; Peak: **`2018Q2`** **R$ 2,807,156.64** (19,646 orders) |
| **9** | **Customer Purchase Total** | Lifetime merchandise spend per person within dataset window | `SUM(revenue)` grouped by `customer_unique_id` | Identifies high-value buyers (anonymized prefixes in outputs) | **93,358** customers; Top #1 masked (`0a0a9211...`): **R$ 13,440.00** |
| **10** | **Customer Order Count** | Distinct delivered orders placed per person | `COUNT(DISTINCT order_id)` grouped by `customer_unique_id` | Drives repeat-purchase & retention indicators | **2,801** repeat customers (`2+` orders, **3.00%**); **90,557** one-time (97.00%) |
| **11** | **Customer AOV** | Average merchandise spend per order for each customer | `Customer Revenue / Customer Distinct Orders` | Separates high-frequency buyers from big-ticket one-time buyers | One-Time avg total: **R$ 137.96**; Repeat avg total: **R$ 260.05** |

---

## 3. Sensitivity & Reconciliation Reference

| Metric Variant | Value | Notes |
| :--- | ---: | :--- |
| Delivered Merchandise Revenue (`price`, **primary**) | R$ 13,221,498.11 | 96,478 orders, 110,197 units |
| Delivered Freight Value (`freight_value`) | R$ 2,202,965.54 | Shipping fee share of gross = 14.28% |
| Delivered Gross Value (`price + freight_value`) | R$ 15,424,463.65 | Gross AOV = R$ 159.88 |
| All-Status Merchandise Revenue (incl. `shipped`/`canceled`/etc.) | R$ 13,591,643.70 | 98,666 orders with items, 112,650 rows |
| Repeat Customer Share (Delivered vs. All Orders) | 3.00% vs. 3.12% | 2,801 / 93,358 delivered vs. 2,997 / 96,096 all orders |

### Python vs. SQLite Reconciliation Check
- Verified automatically by `tests/test_kpi_calculations.py::test_python_vs_sql_core_kpi_reconciliation` (**PASSED**): Total Revenue (`R$ 13,221,498.11`), Distinct Orders (`96,478`), AOV (`R$ 137.04`), Total Units (`110,197`), Distinct Customers (`93,358`), all 23 monthly buckets, and all 74 category buckets match within `<= 0.01`.
- SQL Query Q9 (normalized 4-table join of `order_items JOIN orders JOIN customers JOIN products`) independently matches `retail_transactions` exactly (`110,197` rows, `96,478` orders, `93,358` customers, `R$ 13,221,498.11` revenue, `R$ 2,202,965.54` freight).

---

## 4. Intentionally Omitted Metrics (PRD Section 4.3)

| Metric | Reason Omitted |
| :--- | :--- |
| **Profit / Gross Margin / ROI** | Olist does not provide COGS, unit cost, or marketplace commission rates. |
| **Explicit Returns Rate** | No return flag exists; `canceled` (625 orders) and `unavailable` (609 orders) are reported separately. |
| **Customer Segment (`B2B`/`B2C`)** | No customer segment label is supplied in Olist. |
| **Human-Readable Product Name** | Olist supplies `product_id` and category only. |

---

## 5. Final Project Status & Power BI DAX Alignment (Days 27–30)

- All 11 KPIs map 1:1 to measures in [`powerbi/dax_measures.dax`](../powerbi/dax_measures.dax) (**42 total measures**, including time-intelligence, Pareto cumulative share, dynamic repeat customers, freight share, and `FactOrders` review/late-delivery diagnostics).
- **Python vs. SQLite vs. Power BI CSV export (`FactSales.csv`):** Reconciled with **`diff = 0.000000`** on `Total Revenue` (`R$ 13,221,498.11`), exact match on `Total Orders` (`96,478`), `Total Units Sold` (`110,197`), and `Unique Customers` (`93,358`).
- **Power BI `.pbix` status:** Pending manual Desktop assembly and check-off inside [`powerbi/reconciliation_checklist.md`](../powerbi/reconciliation_checklist.md).
