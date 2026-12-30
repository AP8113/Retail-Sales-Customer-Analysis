# Data Dictionary — Olist Brazilian E-Commerce Dataset

**Status:** Complete baseline dictionary verified directly from executed [`notebooks/01_data_understanding.ipynb`](../notebooks/01_data_understanding.ipynb) through [`04_kpi_development.ipynb`](../notebooks/04_kpi_development.ipynb).  
**Source:** Official Olist GitHub repository (`olist/work-at-olist-data`, downloaded `2026-12-29`).  
**Currency:** Brazilian Real (`BRL`, R$).

---

## 1. Confirmed Transaction Grain & Key Architecture

| Layer / Table | Grain (1 Row Represents) | Natural / Primary Key | Key Analytical Warning |
| :--- | :--- | :--- | :--- |
| `orders` (99,441 rows) | One customer order | `order_id` | 775 orders have zero rows in `order_items` (mostly `unavailable`/`canceled`). |
| `order_items` (112,650 rows) | **One item unit sold** | `(order_id, order_item_id)` | **No `quantity` column.** 10,225 repeated `(order_id, product_id, seller_id, price, freight_value)` tuples are legitimate multi-unit purchases, NOT duplicates. |
| `customers` (99,441 rows) | One order-scoped customer token | `customer_id` | **`customer_id` is 1:1 with `orders`.** Always use **`customer_unique_id`** (96,096 unique) for customer KPIs & repeat rates. |
| `products` (32,951 rows) | One catalog SKU | `product_id` | No human-readable `product_name`; source contains spelling typos (`product_name_lenght`, `product_description_lenght`). |
| `sellers` (3,095 rows) | One marketplace seller | `seller_id` | Raw `seller_city` contains state suffixes, accents, punctuation, and 1 email string. |
| `payments` (103,886 rows) | One payment instrument entry | `(order_id, payment_sequential)` | One order (`bfbd0f9b...`) has no payment record. |
| `reviews` (99,224 rows) | One customer review entry | *(non-unique `review_id`)* | 814 duplicate `review_id` values (1,603 rows); 551 duplicate `order_id` values (1,098 rows). |
| `category_translation` (71 rows) | One PT -> EN category mapping | `product_category_name` | Missing 2 PT categories present in `products` (`pc_gamer`, `portateis_cozinha_e_preparadores_de_alimentos`). |
| `geolocation` (1,000,163 raw -> 19,010 zip) | Raw coordinate ping -> aggregated CEP centroid | `geolocation_zip_code_prefix` | Raw file has 261,831 exact duplicates and 40 out-of-Brazil pings (31 unique post-dedup). |
| **`retail_sales_analysis_ready.csv` / `retail_transactions` (110,197 rows)** | **One delivered item unit sold** | `(order_id, order_item_id)` | Primary realized-sales fact table (`order_status = 'delivered'`). Use `COUNT(DISTINCT order_id)` for orders (96,478), never `COUNT(*)`. |

---

## 2. Raw Table Column Dictionary (All 52 Raw Columns)

### `olist_orders_dataset.csv` (99,441 rows x 8 cols)
| Column | Business Meaning | Raw Type | Missing Count (%) | Cleaning / Transformation Notes |
| :--- | :--- | :--- | :--- | :--- |
| `order_id` | Unique order identifier | `str` | 0 (0.00%) | Trimmed, lowercased |
| `customer_id` | Order-scoped customer token (FK -> `customers`) | `str` | 0 (0.00%) | Trimmed, lowercased; not person-level |
| `order_status` | Lifecycle status (`delivered`, `shipped`, `canceled`, `unavailable`, `invoiced`, `processing`, `created`, `approved`) | `str` | 0 (0.00%) | Retained in relational DB; filtered to `delivered` for primary fact table |
| `order_purchase_timestamp` | Timestamp when order was placed | `str` | 0 (0.00%) | Parsed to ISO-8601 datetime (`order_date` in fact table) |
| `order_approved_at` | Payment approval timestamp | `str` | 160 (0.16%) | Parsed to datetime; 15 nulls remain in delivered fact rows |
| `order_delivered_carrier_date` | Carrier hand-off timestamp | `str` | 1,783 (1.79%) | Parsed; chronology anomalies flagged (`is_date_anomaly`) |
| `order_delivered_customer_date` | Actual delivery timestamp | `str` | 2,965 (2.98%) | Parsed; 8 `delivered` orders lack timestamp (flagged) |
| `order_estimated_delivery_date` | Estimated delivery date at checkout | `str` | 0 (0.00%) | Parsed to datetime |

### `olist_order_items_dataset.csv` (112,650 rows x 7 cols)
| Column | Business Meaning | Raw Type | Missing Count (%) | Cleaning / Transformation Notes |
| :--- | :--- | :--- | :--- | :--- |
| `order_id` | Order identifier (FK -> `orders`) | `str` | 0 (0.00%) | Part of composite PK `(order_id, order_item_id)` |
| `order_item_id` | Sequential unit index within order (1..21) | `int64` | 0 (0.00%) | Part of composite PK; confirms 1 row = 1 unit |
| `product_id` | Product SKU (FK -> `products`) | `str` | 0 (0.00%) | Trimmed, lowercased |
| `seller_id` | Seller ID (FK -> `sellers`) | `str` | 0 (0.00%) | Trimmed, lowercased |
| `shipping_limit_date` | Seller shipping deadline | `str` | 0 (0.00%) | Parsed; 4 rows > `2019-01-01` flagged (`is_shipping_limit_outlier`) |
| `price` | Item merchandise price (BRL, excl. freight) | `float64` | 0 (0.00%) | Mapped to `unit_price` and `revenue` (min `0.85`, max `6,735.00`) |
| `freight_value` | Item shipping fee (BRL) | `float64` | 0 (0.00%) | 383 zero-freight rows flagged (`is_free_shipping`); tracked separately |

### `olist_customers_dataset.csv` (99,441 rows x 5 cols)
| Column | Business Meaning | Raw Type | Missing Count (%) | Cleaning / Transformation Notes |
| :--- | :--- | :--- | :--- | :--- |
| `customer_id` | Order-scoped customer token (PK) | `str` | 0 (0.00%) | 1:1 with `orders` |
| `customer_unique_id` | Anonymized person/account ID | `str` | 0 (0.00%) | Primary customer grouping key (96,096 unique raw; 93,358 delivered) |
| `customer_zip_code_prefix` | First 5 digits of Brazilian CEP | `int64` | 0 (0.00%) | Converted to 5-char zero-padded string (`zfill(5)`) |
| `customer_city` | Customer city name | `str` | 0 (0.00%) | Accent-stripped, trimmed, lowercased |
| `customer_state` | 2-letter Brazilian UF state code (27 values) | `str` | 0 (0.00%) | Uppercased; mapped to IBGE `customer_region` |

### `olist_products_dataset.csv` (32,951 rows x 9 cols)
| Column | Business Meaning | Raw Type | Missing Count (%) | Cleaning / Transformation Notes |
| :--- | :--- | :--- | :--- | :--- |
| `product_id` | Product SKU (PK) | `str` | 0 (0.00%) | Trimmed, lowercased |
| `product_category_name` | Portuguese category name | `str` | 610 (1.85%) | Preserved as `category_pt`; mapped to English `category` (`'unknown'` if null) |
| `product_name_lenght` | Character length of product title *(source typo)* | `float64` | 610 (1.85%) | Renamed to `product_name_length` |
| `product_description_lenght` | Character length of description *(source typo)* | `float64` | 610 (1.85%) | Renamed to `product_description_length` |
| `product_photos_qty` | Count of product photos | `float64` | 610 (1.85%) | Coerced numeric |
| `product_weight_g` | Product weight (grams) | `float64` | 2 (0.01%) | 4 zero-weight + 2 null flagged (`is_weight_anomaly`) |
| `product_length_cm` / `height_cm` / `width_cm` | Package dimensions (cm) | `float64` | 2 (0.01%) each | 2 missing flagged (`is_dimension_missing`) |

### `olist_sellers_dataset.csv` (3,095 rows x 4 cols)
| Column | Business Meaning | Raw Type | Missing Count (%) | Cleaning / Transformation Notes |
| :--- | :--- | :--- | :--- | :--- |
| `seller_id` | Seller ID (PK) | `str` | 0 (0.00%) | Trimmed, lowercased |
| `seller_zip_code_prefix` | First 5 digits of CEP | `int64` | 0 (0.00%) | Zero-padded 5-char string |
| `seller_city` | Seller city name | `str` | 0 (0.00%) | 31 values cleaned (accents, `/sp`, email -> `'unknown'`); raw preserved as `seller_city_raw` |
| `seller_state` | 2-letter UF code (23 states) | `str` | 0 (0.00%) | Uppercased; mapped to IBGE `seller_region` |

### `olist_order_payments_dataset.csv` (103,886 rows x 5 cols)
| Column | Business Meaning | Raw Type | Missing Count (%) | Cleaning / Transformation Notes |
| :--- | :--- | :--- | :--- | :--- |
| `order_id` | Order ID (FK -> `orders`) | `str` | 0 (0.00%) | Part of composite PK |
| `payment_sequential` | Payment sequence number per order | `int64` | 0 (0.00%) | Part of composite PK |
| `payment_type` | `credit_card`, `boleto`, `voucher`, `debit_card`, `not_defined` | `str` | 0 (0.00%) | 3 `not_defined` flagged (`is_payment_anomaly`) |
| `payment_installments` | Number of installments | `int64` | 0 (0.00%) | 2 zero-installment rows flagged |
| `payment_value` | Payment amount (BRL) | `float64` | 0 (0.00%) | 9 zero-value rows flagged |

### `olist_order_reviews_dataset.csv` (99,224 rows x 7 cols)
| Column | Business Meaning | Raw Type | Missing Count (%) | Cleaning / Transformation Notes |
| :--- | :--- | :--- | :--- | :--- |
| `review_id` | Review ID *(non-unique)* | `str` | 0 (0.00%) | 1,603 rows share duplicate `review_id` (`is_duplicate_review_id`) |
| `order_id` | Order ID (FK -> `orders`) | `str` | 0 (0.00%) | 1,098 rows share duplicate `order_id` (`is_duplicate_order_id`) |
| `review_score` | Satisfaction rating (1–5) | `int64` | 0 (0.00%) | Valid range 1–5 verified |
| `review_comment_title` | Optional review title | `str` | 87,656 (88.34%) | Retained as nullable text |
| `review_comment_message` | Optional review message (Portuguese; contains embedded newlines) | `str` | 58,247 (58.70%) | Retained as nullable text |
| `review_creation_date` | Survey sent date | `str` | 0 (0.00%) | Parsed to datetime |
| `review_answer_timestamp` | Survey response timestamp | `str` | 0 (0.00%) | Parsed to datetime |

### `olist_geolocation_dataset.csv` (1,000,163 raw rows x 5 cols) & `product_category_name_translation.csv` (71 rows x 2 cols)
- **`geolocation`**: `geolocation_zip_code_prefix` (`int64` -> 5-char `str`), `geolocation_lat` (`float64`), `geolocation_lng` (`float64`), `geolocation_city` (`str`), `geolocation_state` (`str`). Cleaned by dropping 261,831 exact duplicates and 31 remaining out-of-Brazil pings, then aggregating median lat/lng per zip prefix (19,010 rows).
- **`category_translation`**: `product_category_name` (`str`), `product_category_name_english` (`str`). Extended with 2 documented manual mappings (`pc_gamer`, `portable_kitchen_food_processors`).

---

## 3. Analysis-Ready Fact Table (`retail_sales_analysis_ready.csv`, 110,197 rows x 38 cols)

All derived and audit columns added in Notebooks `03` and `04`:

| Column | Derivation / Meaning | Type | Missing in Fact Table | Used in KPIs / Analysis |
| :--- | :--- | :--- | ---: | :--- |
| `order_date` / `order_date_only` | ISO-8601 purchase timestamp / `YYYY-MM-DD` date | `TEXT` | 0 | Trend filtering & SQL joins |
| `order_year`, `order_month`, `order_quarter` | Calendar components from `order_date` | `INTEGER` | 0 | Seasonality & filtering |
| `year_month`, `year_quarter` | Period strings (`YYYY-MM`, `YYYYQ#`) | `TEXT` | 0 | Monthly & Quarterly Revenue |
| `quantity` | Constant `1` (1 row = 1 item unit in Olist) | `INTEGER` | 0 | Total Units Sold |
| `unit_price`, `revenue` | Merchandise item `price` (BRL, excl. freight) | `REAL` | 0 | Total Revenue, AOV, Product/Category/Customer KPIs |
| `gross_value` | `price + freight_value` (BRL) | `REAL` | 0 | Sensitivity & payment reconciliation |
| `category` | English category (`product_category_name_english`, 2 mapped, null -> `'unknown'`) | `TEXT` | 0 | Category Revenue & Share (74 values) |
| `category_pt` | Original Portuguese category name | `TEXT` | 1,537 | Source traceability |
| `customer_region`, `seller_region` | Standard IBGE 5-region (`North`, `Northeast`, `Central-West`, `Southeast`, `South`) | `TEXT` | 0 | Regional Analysis |
| `is_missing_category_raw` | `1` if raw `product_category_name` was null | `INTEGER (0/1)` | 0 | Quality audit flag (1,537 delivered items) |
| `is_free_shipping` | `1` if `freight_value == 0` | `INTEGER (0/1)` | 0 | Audit flag (381 delivered items) |
| `is_partial_month` | `1` if `year_month` in `{2016-09, 2016-12, 2018-09, 2018-10}` | `INTEGER (0/1)` | 0 | Trend caveat flag (4 delivered items; 25 all-status orders) |
| `is_date_anomaly` | `1` if timestamp chronology violation or delivered missing delivery date | `INTEGER (0/1)` | 0 | Audit flag (1,600 delivered items; 1,396 all-status orders) |

*(Remaining nullable timestamp columns in `retail_sales_analysis_ready.csv`: `order_approved_at` = 15 nulls, `order_delivered_carrier_date` = 2 nulls, `order_delivered_customer_date` = 8 nulls.)*

## 4. Upstream Translation Spelling Caveat

Olist's official `product_category_name_translation.csv` contains minor English spelling quirks (`home_confort` alongside `home_comfort_2`, `fashio_female_clothing`, `costruction_tools_garden`, `costruction_tools_tools`). These were preserved verbatim so categories remain directly comparable to public Olist benchmarks and can be harmonized explicitly if desired during Power BI presentation.

---

## 5. Power BI Export Layer & Final Status (`powerbi/exports/`)

Exported reproducibly via [`src/export_powerbi_data.py`](../src/export_powerbi_data.py) (gitignored, zero PII/raw hashes exposed in dimensions):

| Export File | Rows x Cols | Grain & Primary Key | Role in Star Schema |
| :--- | :---: | :--- | :--- |
| `DimDate.csv` | `730 x 15` | Calendar day (`2016-09-01`–`2018-08-31`), PK `date_key` | Date Table (Time Intelligence) |
| `DimProduct.csv` | `32,216 x 11` | Delivered SKU, PK `product_key` | Product & Category Dimension |
| `DimCustomer.csv` | `93,358 x 12` | Person-level customer (masked ID), PK `customer_key` | Customer Dimension |
| `DimGeography.csv` | `4,272 x 5` | Unique `(region, state, city)`, PK `geography_key` | Geography Dimension |
| `FactSales.csv` | `110,197 x 20` | Delivered item unit, PK `sales_line_key` | Primary Revenue/Orders/Units Fact |
| `FactOrders.csv` | `96,478 x 19` | Delivered order, PK `order_id` | Order-Grain Delivery & Review Diagnostics |
| `retail_sales_powerbi_flat.csv` | `110,197 x 29` | Delivered item unit | Standalone flat reporting table |

**Final Status:** All schema layers verified (`0` SQLite FK violations, `0` Power BI FK orphans, `0` nulls in required keys).
