# Data Quality Audit & Cleaning Report

**Project:** Retail Sales & Customer Performance Analysis (`AP8113`)  
**Dataset:** Brazilian E-Commerce Public Dataset by Olist (9 raw CSVs in `data/raw/`)  
**Executed Evidence:** [`notebooks/02_data_quality_audit.ipynb`](../notebooks/02_data_quality_audit.ipynb) & [`notebooks/03_data_cleaning.ipynb`](../notebooks/03_data_cleaning.ipynb)  
**Date:** `2026-12-29`

---

## 1. Dataset Snapshot

| Attribute | Raw Source Value |
| :--- | :--- |
| Source Repository | `olist/work-at-olist-data` (9 immutable CSV files, ~119.36 MB) |
| Core Transactional Tables | `orders` (99,441 rows), `order_items` (112,650 rows), `customers` (99,441 rows), `products` (32,951 rows) |
| Supporting Tables | `payments` (103,886), `reviews` (99,224), `sellers` (3,095), `category_translation` (71), `geolocation` (1,000,163) |
| Purchase Date Range | `2016-09-04 21:15:19` to `2018-10-17 17:30:18` (delivered: `2016-09-15` to `2018-08-29`) |
| Transaction Grain | 1 row in `order_items` = 1 item unit sold, PK = `(order_id, order_item_id)` |
| Currency | Brazilian Real (`BRL`, R$) |

---

## 2. Audit Check Summary (PRD Section 11)

| Check Area | Verified Finding & Frequency | Classification | Impact & Treatment Decision |
| :--- | :--- | :--- | :--- |
| **Missing values** | `orders`: `approved_at` (160), `carrier_date` (1,783), `delivered_customer_date` (2,965). `products`: `category` / name len / desc len / photos (610 each; affects **1,603** all-status / **1,537** delivered items), dims/weight (2). `reviews`: `comment_title` (87,656 / 88.34%), `comment_message` (58,247 / 58.70%). Zero nulls in `order_items`, `customers`, `sellers`, `payments`, `geolocation`, `category_translation`. | Mixed (structural vs. catalog gap) | **Impute/Flag:** Null categories mapped to `'unknown'` (`is_missing_category_raw=1`); optional review text & non-delivered timestamps left nullable. |
| **Exact duplicate rows** | `geolocation`: **261,831** exact duplicates (26.18%). All other 8 tables: **0** exact duplicates. | Confirmed issue (`geolocation`) | **Deduplicate** exact rows in `geolocation` only before aggregating zip centroids. |
| **Candidate duplicate business keys** | `order_items`: **10,225** repeated `(order_id, product_id, seller_id, price, freight_value)` tuples — **ALL have distinct `order_item_id`**. `reviews`: 814 duplicate `review_id` (1,603 rows), 551 duplicate `order_id` (1,098 rows). `customers`: 99,441 `customer_id` vs. 96,096 `customer_unique_id`. | Valid multi-unit lines / review quirks / grain trap | **Retain** all `order_items` (do NOT drop multi-unit purchases!). **Flag** duplicate reviews. Use `customer_unique_id` for customer KPIs. |
| **Data types & typos** | `*_zip_code_prefix` loaded as `int64` (drops leading zeros). `products` columns misspelled: `product_name_lenght`, `product_description_lenght`. No explicit `quantity` column in `order_items`. | Confirmed schema issue | **Correct:** Zero-pad zip prefixes to 5-char strings; rename typo columns to `*_length`; add explicit `quantity=1`. |
| **Invalid / anomalous dates** | `0` unparseable timestamp strings across all 8 date columns. Chronology issues: `carrier < approved` (1,359), `carrier < purchase` (166), `delivered < carrier` (23), `delivered` missing delivered date (8), non-delivered with delivered date (6). `shipping_limit_date > 2019-01-01` (4 items, max `2020-04-09`). Sparse boundary months (`2016-09`, `2016-12`, `2018-09`, `2018-10`: 25 orders total). | Needs investigation (retained) | **Retain + Flag:** `is_date_anomaly=1` (1,396 orders / 1,600 delivered items); `is_shipping_limit_outlier=1` (4 items); `is_partial_month=1` (25 orders / 4 delivered items). |
| **Negative or zero values** | **0 negative or zero `price`** (min R$ 0.85). **0 negative `freight_value`**; **383 zero-freight** items (`381` delivered). `products`: **4 zero-weight** items (all `cama_mesa_banho`). `payments`: **9 zero-value** rows (6 `voucher`, 3 `not_defined`), **2 zero-installment** credit card rows. | Valid promos & minor catalog quirks | **Retain + Flag:** `is_free_shipping=1`, `is_weight_anomaly=1`, `is_payment_anomaly=1` (11 payment rows). |
| **Extreme numeric outliers (IQR)** | `price` ranges R$ 0.85–6,735.00 (median R$ 74.99); `freight_value` ranges R$ 0.00–409.68 (median R$ 16.27). Geolocation has **40 raw** (**31 post-dedup**) coordinates outside Brazil (`lat [-35, 6]`, `lng [-75, -34]`). | High-ticket retail vs. GPS errors | **Retain** high-value retail orders. **Exclude** out-of-Brazil GPS pings before computing zip centroids (19,010 valid zip prefixes). |
| **Inconsistent text & categories** | `seller_city`: **31 rows normalized** (e.g., `/sp`, accents, email string -> `'unknown'`; unique cities reduced `611 -> 587`). **2 PT categories absent from translation table** (`pc_gamer`: 3 products / 9 items; `portateis_cozinha_e_preparadores_de_alimentos`: 10 products / 15 items). Upstream English typos preserved (`home_confort`, `fashio_female_clothing`, `costruction_tools_*`). `payments.payment_type`: 3 `not_defined`. | Confirmed minor text issues | **Correct:** Clean `seller_city` (raw preserved as `seller_city_raw`), map 2 missing PT categories, normalize `customer_city` accents. |
| **Referential integrity & reconciliation** | **0 orphan FKs** across `orders`, `order_items`, `customers`, `products`, `sellers`, `payments`, `reviews`. **775 orders** have zero `order_items` (mostly `unavailable`/`canceled`). **1 delivered order** (`bfbd0f9b...`, `2016-09-15`) has no payment record. Payment vs. (price + freight) matches within R$ 0.01 for **98,299 / 98,665** orders (99.63%); **366 orders differ** (max |diff| R$ 336.93; net diff `-R$ 1,819.51`). **279 customer zips** and **8 seller zips** absent from `geolocation`. | Documented limitations | **Retain & document.** SQLite enforces `PRAGMA foreign_keys = ON` with **0 FK violations**. |

---

## 3. Before vs. After Cleaning Reconciliation

> **Key Revenue Basis Note:** All-status cleaned data in `data/interim/olist_order_items_all_statuses.csv` preserves **100.00%** of raw `order_items` rows and revenue (`delta = R$ 0.00`). For primary realized-sales KPIs (`data/processed/retail_sales_analysis_ready.csv` and SQLite `retail_transactions`), non-delivered order statuses are **filtered out** (while remaining preserved in SQLite's normalized `orders` and `order_items` tables).

| Metric | Raw `order_items` (All Statuses) | Cleaned All Statuses (`interim/`) | Cleaned Delivered Primary (`processed/`) | Delta (Delivered vs. Raw) |
| :--- | ---: | ---: | ---: | ---: |
| Order-item rows (units sold) | 112,650 | 112,650 | **110,197** | -2,453 |
| Distinct order IDs | 98,666 | 98,666 | **96,478** | -2,188 |
| Merchandise Revenue (`price`, BRL) | R$ 13,591,643.70 | R$ 13,591,643.70 | **R$ 13,221,498.11** | -R$ 370,145.59 |
| Freight Value (`freight_value`, BRL) | R$ 2,256,599.44 | R$ 2,256,599.44 | **R$ 2,202,965.54** | -R$ 53,633.90 |
| Gross Value (`price + freight`, BRL) | R$ 15,848,243.14 | R$ 15,848,243.14 | **R$ 15,424,463.65** | -R$ 423,779.49 |

### Breakdown of Excluded Non-Delivered Order Items (Preserved in Normalized Tables)

| `order_status` | Orders (Total in `orders`) | Item Rows Excluded | Merchandise Revenue (BRL) | Freight (BRL) |
| :--- | ---: | ---: | ---: | ---: |
| `shipped` | 1,107 | 1,185 | R$ 150,727.44 | R$ 26,401.90 |
| `canceled` | 625 | 542 | R$ 95,235.27 | R$ 10,650.45 |
| `invoiced` | 314 | 359 | R$ 61,526.37 | R$ 7,462.38 |
| `processing` | 301 | 357 | R$ 60,439.22 | R$ 8,954.89 |
| `unavailable` | 609 | 7 | R$ 2,007.69 | R$ 132.80 |
| `approved` | 2 | 3 | R$ 209.60 | R$ 31.48 |
| `created` | 5 | 0 | R$ 0.00 | R$ 0.00 |
| **Total Non-Delivered** | **2,963** *(2,188 w/ items)* | **2,453** | **R$ 370,145.59** | **R$ 53,633.90** |

### Geolocation Cleaning Reconciliation
- Raw rows: `1,000,163` -> Exact duplicates removed: `-261,831` -> Out-of-Brazil coordinate pings removed: `-31` -> Aggregated median centroid per zip prefix: **`19,010`** rows.

---

## 4. Post-Cleaning Validation Status
- `tests/test_data_validation.py` + `tests/test_kpi_calculations.py`: **18/18 passed**.
- Zero nulls in all 27 required analytical columns of `retail_sales_analysis_ready.csv`.
- Zero PK duplicates on `(order_id, order_item_id)`, zero negative revenues/freight, zero 5-char zip-padding failures.
- SQLite `PRAGMA foreign_key_check;`: **0 violations**; exact CSV-to-SQLite row-count match across all 9 tables.
