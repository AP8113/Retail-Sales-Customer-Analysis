# SQL Query-Result Evidence (Day 21 — PRD FR-06)

**Executed:** `2026-12-29 09:09:41`  
**Database:** `data/processed/retail_sales.db` (202.14 MB, 0 FK violations)  
**Query Script:** [`sql/business_analysis_queries.sql`](../sql/business_analysis_queries.sql)  
**Reproducibility Command:** `.\.venv\Scripts\python.exe -m src.export_sql_evidence`

> All outputs below were executed directly against SQLite (`retail_transactions` = delivered order-items, BRL merchandise `price`, plus normalized tables in Queries 9–10). Customer IDs in Query 6 are masked to 8-character prefixes for privacy hygiene (PRD Section 6.4).

---

## 1. Executive KPI Summary

- **Rows returned:** `1`  
- **CSV export:** [`sql_outputs/q01_executive_kpi_summary.csv`](./sql_outputs/q01_executive_kpi_summary.csv)

| total_revenue | distinct_orders | average_order_value | total_units_sold | total_freight_brl | total_gross_value_brl | distinct_customers | min_order_date | max_order_date |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 13,221,498.11 | 96,478 | 137.04 | 110,197 | 2,202,965.54 | 15,424,463.65 | 93,358 | 2016-09-15 | 2018-08-29 |

---

## 2. Monthly Revenue, Orders, AOV & Units Sold

- **Rows returned:** `23`  
- **CSV export:** [`sql_outputs/q02_monthly_revenue_orders.csv`](./sql_outputs/q02_monthly_revenue_orders.csv)

| year_month | is_partial_month | monthly_revenue | monthly_orders | monthly_aov | monthly_units |
| --- | --- | --- | --- | --- | --- |
| 2016-09 | 1 | 134.97 | 1 | 134.97 | 3 |
| 2016-10 | 0 | 40,325.11 | 265 | 152.17 | 313 |
| 2016-12 | 1 | 10.90 | 1 | 10.90 | 1 |
| 2017-01 | 0 | 111,798.36 | 750 | 149.06 | 913 |
| 2017-02 | 0 | 234,223.40 | 1,653 | 141.70 | 1,858 |
| 2017-03 | 0 | 359,198.85 | 2,546 | 141.08 | 2,897 |
| 2017-04 | 0 | 340,669.68 | 2,303 | 147.92 | 2,569 |
| 2017-05 | 0 | 489,338.25 | 3,546 | 138.00 | 4,004 |
| 2017-06 | 0 | 421,923.37 | 3,135 | 134.58 | 3,489 |
| 2017-07 | 0 | 481,604.52 | 3,872 | 124.38 | 4,416 |
| 2017-08 | 0 | 554,699.70 | 4,193 | 132.29 | 4,797 |
| 2017-09 | 0 | 607,399.67 | 4,150 | 146.36 | 4,737 |
| 2017-10 | 0 | 648,247.65 | 4,478 | 144.76 | 5,214 |
| 2017-11 | 0 | 987,765.37 | 7,289 | 135.51 | 8,475 |
| 2017-12 | 0 | 726,033.19 | 5,513 | 131.69 | 6,187 |
| 2018-01 | 0 | 924,645.00 | 7,069 | 130.80 | 8,037 |
| 2018-02 | 0 | 826,437.13 | 6,555 | 126.08 | 7,518 |
| 2018-03 | 0 | 953,356.25 | 7,003 | 136.14 | 8,017 |
| 2018-04 | 0 | 973,534.09 | 6,798 | 143.21 | 7,827 |
| 2018-05 | 0 | 977,544.69 | 6,749 | 144.84 | 7,810 |
| 2018-06 | 0 | 856,077.86 | 6,099 | 140.36 | 7,010 |
| 2018-07 | 0 | 867,953.46 | 6,159 | 140.92 | 6,963 |
| 2018-08 | 0 | 838,576.64 | 6,351 | 132.04 | 7,142 |

---

## 3. Quarterly Revenue, Orders, AOV & Units Sold

- **Rows returned:** `9`  
- **CSV export:** [`sql_outputs/q03_quarterly_revenue_orders.csv`](./sql_outputs/q03_quarterly_revenue_orders.csv)

| year_quarter | quarterly_revenue | quarterly_orders | quarterly_aov | quarterly_units |
| --- | --- | --- | --- | --- |
| 2016Q3 | 134.97 | 1 | 134.97 | 3 |
| 2016Q4 | 40,336.01 | 266 | 151.64 | 314 |
| 2017Q1 | 705,220.61 | 4,949 | 142.50 | 5,668 |
| 2017Q2 | 1,251,931.30 | 8,984 | 139.35 | 10,062 |
| 2017Q3 | 1,643,703.89 | 12,215 | 134.56 | 13,950 |
| 2017Q4 | 2,362,046.21 | 17,280 | 136.69 | 19,876 |
| 2018Q1 | 2,704,438.38 | 20,627 | 131.11 | 23,572 |
| 2018Q2 | 2,807,156.64 | 19,646 | 142.89 | 22,647 |
| 2018Q3 | 1,706,530.10 | 12,510 | 136.41 | 14,105 |

---

## 4. Top 15 Products by Revenue

- **Rows returned:** `15`  
- **CSV export:** [`sql_outputs/q04_top15_products.csv`](./sql_outputs/q04_top15_products.csv)

| revenue_rank | product_id | category | product_revenue | product_orders | units_sold |
| --- | --- | --- | --- | --- | --- |
| 1 | bb50f2e236e5eea0100680137654686c | health_beauty | 63,560.00 | 186 | 194 |
| 2 | 6cdd53843498f92890544667809f1595 | health_beauty | 53,652.30 | 148 | 153 |
| 3 | d6160fb7873f184099d9bc95e30376af | computers | 45,949.35 | 33 | 33 |
| 4 | d1c427060a0f73f6b889a5c7c61f2ac4 | computers_accessories | 45,620.56 | 313 | 332 |
| 5 | 99a4788cb24856965c36a24e339b6058 | bed_bath_table | 42,049.66 | 456 | 477 |
| 6 | 3dd2a17168ec895c781a9191c1e95ad7 | computers_accessories | 40,782.80 | 253 | 272 |
| 7 | 25c38557cf793876c5abdd5931f922db | baby | 38,907.32 | 38 | 38 |
| 8 | 5f504b3a1c75b73d6151be81eb05bdc9 | cool_stuff | 37,733.90 | 63 | 63 |
| 9 | 53b36df67ebb7c41585e8d54d6772e08 | watches_gifts | 37,454.63 | 304 | 321 |
| 10 | aca2eb7d00ea1a7b8ebd4e68314663af | furniture_decor | 37,104.30 | 425 | 520 |
| 11 | e0d64dcfaa3b6db5c54ca298ae101d05 | watches_gifts | 31,621.82 | 193 | 193 |
| 12 | d285360f29ac7fd97640bf0baef03de0 | watches_gifts | 30,573.91 | 118 | 119 |
| 13 | 7a10781637204d8d10485c71a6108a2e | watches_gifts | 30,044.50 | 140 | 141 |
| 14 | f1c7f353075ce59d8a6f3cf58f419c9c | bed_bath_table | 29,792.36 | 149 | 153 |
| 15 | f819f0c84a64f02d3a5606ca95edd272 | watches_gifts | 28,451.58 | 44 | 44 |

---

## 5. Category Performance & Revenue Share (74 Categories)

- **Rows returned:** `74`  
- **CSV export:** [`sql_outputs/q05_category_performance.csv`](./sql_outputs/q05_category_performance.csv)

| category | category_revenue | category_orders | category_units | revenue_share_pct |
| --- | --- | --- | --- | --- |
| health_beauty | 1,233,131.72 | 8,647 | 9,465 | 9.33 |
| watches_gifts | 1,166,176.98 | 5,495 | 5,859 | 8.82 |
| bed_bath_table | 1,023,434.76 | 9,272 | 10,953 | 7.74 |
| sports_leisure | 954,852.55 | 7,530 | 8,431 | 7.22 |
| computers_accessories | 888,724.61 | 6,530 | 7,644 | 6.72 |
| furniture_decor | 711,927.69 | 6,307 | 8,160 | 5.38 |
| housewares | 615,628.69 | 5,743 | 6,795 | 4.66 |
| cool_stuff | 610,204.10 | 3,559 | 3,718 | 4.62 |
| auto | 578,966.65 | 3,810 | 4,140 | 4.38 |
| toys | 471,286.48 | 3,804 | 4,030 | 3.56 |
| garden_tools | 470,495.28 | 3,448 | 4,268 | 3.56 |
| baby | 400,421.84 | 2,809 | 2,982 | 3.03 |
| perfumery | 390,144.65 | 3,086 | 3,340 | 2.95 |
| telephony | 309,860.23 | 4,093 | 4,430 | 2.34 |
| office_furniture | 268,154.31 | 1,254 | 1,668 | 2.03 |
| stationery | 223,788.69 | 2,264 | 2,466 | 1.69 |
| computers | 218,684.14 | 177 | 199 | 1.65 |
| pet_shop | 211,695.64 | 1,688 | 1,924 | 1.60 |
| musical_instruments | 184,315.74 | 611 | 651 | 1.39 |
| small_appliances | 182,754.12 | 609 | 658 | 1.38 |

*Showing first 20 of 74 rows. Full result exported to CSV.*

---

## 6. Top 20 Customers by Total Spend (Anonymized)

- **Rows returned:** `20`  
- **CSV export:** [`sql_outputs/q06_top20_customers_masked.csv`](./sql_outputs/q06_top20_customers_masked.csv)

| customer_unique_id_masked | customer_total_revenue | customer_order_count | customer_aov | is_repeat_customer |
| --- | --- | --- | --- | --- |
| 0a0a9211... | 13,440.00 | 1 | 13,440.00 | 0 |
| da122df9... | 7,388.00 | 2 | 3,694.00 | 1 |
| 763c8b1c... | 7,160.00 | 1 | 7,160.00 | 0 |
| dc4802a7... | 6,735.00 | 1 | 6,735.00 | 0 |
| 459bef48... | 6,729.00 | 1 | 6,729.00 | 0 |
| ff4159b9... | 6,499.00 | 1 | 6,499.00 | 0 |
| 4007669d... | 5,934.60 | 1 | 5,934.60 | 0 |
| eebb5dda... | 4,690.00 | 1 | 4,690.00 | 0 |
| 48e1ac10... | 4,590.00 | 1 | 4,590.00 | 0 |
| a229eba7... | 4,400.00 | 1 | 4,400.00 | 0 |
| edde2314... | 4,399.87 | 1 | 4,399.87 | 0 |
| fa562ef2... | 4,099.99 | 1 | 4,099.99 | 0 |
| c8460e42... | 4,080.00 | 4 | 1,020.00 | 1 |
| ca27f3da... | 4,059.00 | 1 | 4,059.00 | 0 |
| 011875f0... | 3,999.90 | 1 | 3,999.90 | 0 |
| edf81e1f... | 3,999.00 | 1 | 3,999.00 | 0 |
| 5e713be0... | 3,980.00 | 1 | 3,980.00 | 0 |
| f0767ae7... | 3,930.00 | 1 | 3,930.00 | 0 |
| 58483a1c... | 3,899.00 | 1 | 3,899.00 | 0 |
| 3fec1a05... | 3,700.00 | 1 | 3,700.00 | 0 |

---

## 7. Repeat vs. One-Time Customer Breakdown

- **Rows returned:** `2`  
- **CSV export:** [`sql_outputs/q07_repeat_vs_onetime_customers.csv`](./sql_outputs/q07_repeat_vs_onetime_customers.csv)

| customer_type | customer_count | segment_revenue | avg_revenue_per_customer |
| --- | --- | --- | --- |
| One-Time Customer (1 order) | 90,557 | 12,493,089.36 | 137.96 |
| Repeat Customer (2+ orders) | 2,801 | 728,408.75 | 260.05 |

---

## 8. Regional Performance (IBGE 5-Region)

- **Rows returned:** `5`  
- **CSV export:** [`sql_outputs/q08_regional_performance.csv`](./sql_outputs/q08_regional_performance.csv)

| customer_region | total_revenue | distinct_orders | average_order_value | total_units_sold | distinct_customers |
| --- | --- | --- | --- | --- | --- |
| Southeast | 8,648,409.57 | 66,200 | 130.64 | 75,732 | 63,994 |
| South | 1,901,973.11 | 13,814 | 137.68 | 15,880 | 13,383 |
| Northeast | 1,497,083.78 | 9,044 | 165.53 | 10,087 | 8,813 |
| Central-West | 846,956.70 | 5,624 | 150.60 | 6,480 | 5,449 |
| North | 327,074.95 | 1,796 | 182.11 | 2,018 | 1,742 |

---

## 9. Normalized 4-Table Relational Join Verification

- **Rows returned:** `1`  
- **CSV export:** [`sql_outputs/q09_relational_join_verification.csv`](./sql_outputs/q09_relational_join_verification.csv)

| joined_rows | joined_orders | joined_customers | joined_revenue_brl | joined_freight_brl |
| --- | --- | --- | --- | --- |
| 110,197 | 96,478 | 93,358 | 13,221,498.11 | 2,202,965.54 |

---

## 10. Order Status Sensitivity (All 8 Statuses)

- **Rows returned:** `8`  
- **CSV export:** [`sql_outputs/q10_order_status_sensitivity.csv`](./sql_outputs/q10_order_status_sensitivity.csv)

| order_status | order_count | item_rows | merchandise_revenue_brl | freight_brl |
| --- | --- | --- | --- | --- |
| delivered | 96,478 | 110,197 | 13,221,498.11 | 2,202,965.54 |
| shipped | 1,107 | 1,185 | 150,727.44 | 26,401.90 |
| canceled | 625 | 542 | 95,235.27 | 10,650.45 |
| invoiced | 314 | 359 | 61,526.37 | 7,462.38 |
| processing | 301 | 357 | 60,439.22 | 8,954.89 |
| unavailable | 609 | 7 | 2,007.69 | 132.80 |
| approved | 2 | 3 | 209.60 | 31.48 |
| created | 5 | 0 | 0.00 | 0.00 |

---

## Relational Fact Reconciliation (Q1 vs. Q9)

| Metric | Fact Table (`retail_transactions`, Q1) | Normalized 4-Table Join (Q9) | Match? |
| :--- | ---: | ---: | :---: |
| Rows (units sold) | 110,197 | 110,197 | YES |
| Distinct orders | 96,478 | 96,478 | YES |
| Distinct customers | 93,358 | 93,358 | YES |
| Merchandise revenue (BRL) | 13,221,498.11 | 13,221,498.11 | YES |
| Freight value (BRL) | 2,202,965.54 | 2,202,965.54 | YES |

*Note: Full automated Python-vs-SQL reconciliation across core KPIs, all 23 months, and all 74 categories is also verified by `tests/test_kpi_calculations.py`.*
