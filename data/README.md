# Data Directory Guide

> **Status:** Official **Brazilian E-Commerce Public Dataset by Olist** (9 CSV files) downloaded unchanged into `data/raw/` on **2026-12-29**. All files are kept immutable and excluded from Git by `.gitignore` until sharing permissions are reviewed before publishing.

## Folder Organization

| Folder | Purpose | Git Policy |
| :--- | :--- | :--- |
| `raw/` | Immutable original source CSV files exactly as downloaded from Olist. **Never overwrite or edit in place.** | Ignored by `.gitignore` |
| `interim/` | Intermediate cleaned multi-status snapshot (`olist_order_items_all_statuses.csv`). | Ignored by `.gitignore` |
| `processed/` | Cleaned relational CSVs, analysis-ready fact dataset (`retail_sales_analysis_ready.csv`), and SQLite DB (`retail_sales.db`). | Ignored by `.gitignore` |

## Dataset Source Metadata Log

| Field | Value |
| :--- | :--- |
| **Dataset Name** | Brazilian E-Commerce Public Dataset by Olist |
| **Primary Source URL** | `https://github.com/olist/work-at-olist-data/tree/master/datasets` *(official Olist repository)* |
| **Companion Listing** | `https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce` |
| **Access / Download Date** | `2026-12-29` |
| **File Format** | 9 relational UTF-8 CSV files (~119.36 MB total raw) |
| **License / Attribution** | Official GitHub repo `olist/work-at-olist-data` ships under **MIT License** (`Copyright (c) 2019 @olist`). Companion Kaggle release `olistbr/brazilian-ecommerce` specifies **CC BY-NC-SA 4.0** (NonCommercial-ShareAlike). Safe for non-commercial portfolio analysis with attribution. |
| **Public GitHub Sharing Allowed?** | Keep `data/raw/*` gitignored by default to respect the more restrictive companion CC BY-NC-SA 4.0 notice and keep repo size lean; link users to the official source URL to reproduce locally. |
| **Date Range Covered** | Order purchases: `2016-09-04 21:15:19` to `2018-10-17 17:30:18` (sparse boundary months: `2016-09`, `2016-12`, `2018-09`, `2018-10`) |
| **Currency** | Brazilian Real (`BRL`, R$) |
| **Transaction Grain** | `olist_order_items_dataset.csv`: 1 row = 1 item unit sold, keyed by `(order_id, order_item_id)`. **No explicit `quantity` column.** |
| **Customer Grain** | `customer_id` is unique **per order**; **`customer_unique_id`** identifies the underlying **person/account** (use for customer KPIs & repeat rate). |
| **Known Limitations** | No `product_name` (only `product_id` + category), no `customer_segment`, no `cost`/`profit` (margin omitted), no explicit return flag (`canceled`/`unavailable` tracked in `order_status`). |

## Raw File Inventory (Verified Exact Byte Sizes)

| Filename | Bytes | Size (MB) | Verification |
| :--- | ---: | ---: | :---: |
| `olist_customers_dataset.csv` | 8,562,270 | 8.17 | Exact match |
| `olist_geolocation_dataset.csv` | 61,273,883 | 58.44 | Exact match |
| `olist_order_items_dataset.csv` | 15,007,623 | 14.31 | Exact match |
| `olist_order_payments_dataset.csv` | 5,647,783 | 5.39 | Exact match |
| `olist_order_reviews_dataset.csv` | 14,451,670 | 13.78 | Exact match |
| `olist_orders_dataset.csv` | 17,654,914 | 16.84 | Exact match |
| `olist_products_dataset.csv` | 2,379,446 | 2.27 | Exact match |
| `olist_sellers_dataset.csv` | 163,589 | 0.16 | Exact match |
| `product_category_name_translation.csv` | 2,613 | 0.00 | Exact match |

## Privacy Note (PRD Section 6.4)

Olist hashes/anonymizes customer and order identifiers (`customer_unique_id`, `customer_id`, `order_id`). No customer names, emails, or street addresses exist in the transaction tables. Even so, customer-level tables in reports and notebooks display truncated ID prefixes (`xxxxxxxx...`) or aggregated summaries only.
