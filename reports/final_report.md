# Final Report — Retail Sales & Customer Performance Analysis

**Author / GitHub:** `AP8113` · **Branch:** `main` · **Date:** `2026-12-30`  
**Dataset:** Brazilian E-Commerce Public Dataset by Olist (`2016-09-15` to `2018-08-29`, BRL / R$)  
**Length Target:** Concise portfolio report (<= 10 pages equivalent, PRD Section 3.2 & FR-15)

---

## 1. Executive Summary

This project analyzes two years of real commercial transactions from Brazil's **Olist** online marketplace to establish trusted KPIs, evaluate growth and assortment concentration, examine customer retention and regional logistics, and propose prioritized business actions.

Across **`96,478` distinct delivered orders (`110,197` units sold)** from **`93,358` unique customers**, Olist generated **`R$ 13,221,498.11`** in merchandise revenue (excluding **`R$ 2,202,965.54`** in freight) at an Average Order Value (**AOV**) of **`R$ 137.04`**. All core KPIs reconcile exactly between **Python/Pandas** and **SQLite** (`18/18` automated tests passed; `0` FK violations), while a **5-page Power BI star-schema package** (7 validated CSV exports + 42 DAX measures) stands ready for final Desktop `.pbix` assembly.

Three strategic themes define the business: **(1)** strong 2017 scale-up plateaued at `R$ 826k–978k/mo` in 2018, with peak events driven by volume rather than basket size; **(2)** extreme São Paulo seller concentration (`64.36%` of supply revenue) drives high freight ratios and longer inter-state lead times in North/Northeast; and **(3)** repeat purchasing is only **`3.00%`** (nearly 30% same-day splits), while deliveries slipping **`> 3 days` late** sharply erode review scores (`4.29 -> 2.32`).

---

## 2. Business Problem and Objectives

A retail marketplace generating multi-table operational records requires a reconciled, auditable analytical layer to answer prioritized stakeholder questions without fabricating unsupported metrics or causal claims:

1. How do revenue, orders, and AOV evolve over day, month, and quarter?
2. Which categories and product SKUs drive the majority of revenue and volume?
3. How much do customers spend, and what share return for repeat orders?
4. How do demand, seller supply, and freight burden differ across Brazilian regions and states?
5. What statistical patterns are associated with Black Friday spikes, regional freight gaps, and low review scores?

---

## 3. Dataset Overview

Downloaded unchanged on **`2026-12-29`** from Olist's official GitHub repository (`olist/work-at-olist-data/datasets`, MIT License; companion Kaggle listing `olistbr/brazilian-ecommerce` notes **CC BY-NC-SA 4.0**). All 9 raw CSV files passed exact byte-length verification (~`119.36 MB`).

- **Tables:** `orders` (`99,441`), `order_items` (`112,650`), `customers` (`99,441`), `products` (`32,951`), `sellers` (`3,095`), `payments` (`103,886`), `reviews` (`99,224`), `category_translation` (`71`), `geolocation` (`1,000,163`).
- **Grain & Key Distinctions:** One row in `order_items` equals **1 item unit sold** (composite PK `(order_id, order_item_id)`, no `quantity` column). `customer_id` is 1:1 with orders; **`customer_unique_id`** (`96,096` raw; `93,358` delivered) is required for person-level customer analysis.
- **Full Schema:** [`docs/data_dictionary.md`](../docs/data_dictionary.md) and [`data/README.md`](../data/README.md).

---

## 4. Data Cleaning and Quality

Audited read-only in [`notebooks/02_data_quality_audit.ipynb`](../notebooks/02_data_quality_audit.ipynb) and cleaned non-destructively in [`notebooks/03_data_cleaning.ipynb`](../notebooks/03_data_cleaning.ipynb) (full details in [`reports/data_quality_audit.md`](./data_quality_audit.md)):

- **Confirmed duplicates removed:** `261,831` exact duplicate rows in `geolocation` (plus `31` post-dedup out-of-Brazil GPS pings), aggregated to `19,010` zip-prefix centroids.
- **False duplicate trap preserved:** `10,225` repeated `(order_id, product_id, seller_id, price, freight_value)` rows in `order_items` carry distinct `order_item_id` values — valid multi-unit orders, **retained**.
- **Standardizations:** Fixed `products` column typos (`product_name_lenght`, `product_description_lenght`); mapped 2 missing PT categories (`pc_gamer`, `portable_kitchen_food_processors`); imputed `610` null-category products (`1,537` delivered items) to `'unknown'`; zero-padded zip prefixes to 5 chars; cleaned `31` dirty `seller_city` strings (`611 -> 587` unique); derived standard IBGE 5-region labels.
- **Before vs. After Reconciliation:** All-status cleaned data matches raw `order_items` identically (`112,650` rows, `R$ 13,591,643.70` merchandise revenue). Filtering realized sales to `order_status = 'delivered'` yields **`110,197` rows (`96,478` orders, `R$ 13,221,498.11`)**, keeping `-2,453` non-delivered rows (`R$ 370,145.59`) preserved in `data/interim/` and SQLite's normalized tables.
- **Flagged (not deleted):** `381` free-shipping delivered items, `1,600` delivered items on date-anomaly orders, `4` future `shipping_limit_date` rows, `4` zero-weight products, `11` payment anomalies, `366` payment-vs-item diffs (`> R$ 0.01`), `1` delivered order without payment, and duplicate `review_id`/`order_id` rows.

---

## 5. Tools and Technologies

| Layer | Tools Used |
| :--- | :--- |
| Runtime & Data | Python `3.14.6`, `pandas 3.0.3`, `numpy 2.4.6`, `openpyxl 3.1.5`, `pyarrow 23.0.1` |
| Visualization & Stats | `matplotlib 3.11.0`, `seaborn 0.13.2`, `scipy 1.18.0`, `statsmodels 0.14.6` |
| Database & SQL | SQLite (`data/processed/retail_sales.db`, 202.14 MB, 9 tables, 0 FK violations), `SQLAlchemy 2.0.51` |
| BI & Quality | Power BI Desktop `2.161.851.0` (star-schema export + 42 DAX measures), `pytest 9.0.3`, `nbformat 5.10.4` |
| Notebooks & VCS | Jupyter (`01`–`09`, `61/61` code cells executed, 0 errors), local Git (`main` branch) |

---

## 6. Analytical Methodology

1. **Preserve & Audit First:** Immutable `data/raw/`, read-only audit before any cleaning decision.
2. **Dual-Layer Modeling:** Normalized 8-table relational SQLite schema + star-schema fact table (`retail_transactions` / `FactSales`) + order-grain diagnostic table (`FactOrders`) to avoid double-counting multi-item orders.
3. **Cross-Tool Reconciliation:** Automated `pytest` verifies Python/Pandas vs. SQLite across core KPIs, all `23` months, and all `74` categories within `<= 0.01` BRL. SQL evidence archived in [`reports/sql_query_evidence.md`](./sql_query_evidence.md).
4. **Distribution-Appropriate Diagnostics:** Non-parametric tests (`Mann-Whitney U`, `Kruskal-Wallis`, `Spearman ρ`, Bonferroni corrections) paired with **effect sizes** (`Cliff's δ`, `ε²`) and explicit confounding/causation caveats.

---

## 7. Key Performance Indicators (Delivered Realized Sales)

| KPI | Verified Value | Definition / Formula | Python = SQLite |
| :--- | ---: | :--- | :---: |
| Total Revenue | **R$ 13,221,498.11** | `SUM(revenue)` (merch. `price`, excl. freight) | YES (`0.0000` diff) |
| Total Orders | **96,478** | `COUNT(DISTINCT order_id)` | YES |
| Average Order Value (AOV) | **R$ 137.04** | `Total Revenue / Total Orders` | YES |
| Total Units Sold | **110,197** | `SUM(quantity)` (`1.1422` items/order) | YES |
| Delivered Freight / Gross Value | **R$ 2,202,965.54 / R$ 15,424,463.65** | Sensitivity metrics (`14.28%` freight share of gross) | YES |
| Unique Customers | **93,358** | `COUNT(DISTINCT customer_unique_id)` | YES |
| Repeat Customer Rate | **3.00%** (`2,801`) | Customers with `>= 2` delivered orders | YES |

*(Full 11-KPI catalog in [`docs/kpi_dictionary.md`](../docs/kpi_dictionary.md).)*

---

## 8. Sales and Product Analysis

- **Sales Trends (`05_sales_trend_analysis.ipynb`, [`nb05_monthly_revenue_orders_aov.png`](./figures/nb05_monthly_revenue_orders_aov.png)):** Full-quarter YoY growth jumped **`+283.5%` in Q1** (`2017Q1 -> 2018Q1`) and **`+124.2%` in Q2** (`2017Q2 -> 2018Q2`), then plateaued at **`R$ 826k–978k/mo`** during Jan–Aug 2018. Peak month was **`2017-11`** (`R$ 987,765.37`, `7,289` orders), anchored by Black Friday **`2017-11-24`** (`R$ 149,916.58`, `1,147` orders). Weekdays (Mon–Fri) contribute **`77.23%`** of revenue.
- **Product & Category (`06_product_category_analysis.ipynb`, [`nb06_category_pareto_top20.png`](./figures/nb06_category_pareto_top20.png)):** **`18` of `74` categories (`24.3%`)** generate **80%+** of revenue (Top 10 = **`62.43%`**). `health_beauty` leads revenue (`R$ 1.23M`, `9.33%`), `watches_gifts` is #2 (`R$ 1.17M`, avg `R$ 199.04`), while `bed_bath_table` leads units (`10,953`, avg `R$ 93.44`). Individual SKUs are fragmented: **`8,352` of `32,216` SKUs (`25.93%`)** form 80% of revenue; **`17,716` (`54.99%`)** sold once; Top 10 SKUs represent **`3.35%`**.

---

## 9. Customer and Regional Analysis

- **Customers (`07_customer_performance_analysis.ipynb`, [`nb07_customer_spend_and_repeat.png`](./figures/nb07_customer_spend_and_repeat.png), [`nb07_repeat_order_gaps.png`](./figures/nb07_repeat_order_gaps.png)):** Only **`2,801` (`3.00%`)** of customers placed `2+` orders, contributing **`5.51%`** of revenue (`R$ 728,408.75`, avg `R$ 260.05` vs. `R$ 137.96` one-time). Crucially, **`922` of `3,120` subsequent repeat orders (`29.55%`)** occurred `< 1 day` apart (split/follow-up checkouts; median gap `29.5` days). Customer spend is right-skewed (median **`R$ 89.73`**, mean **`R$ 141.62`**); `3.87%` spending `> R$ 500` drive **`25.44%`** of revenue.
- **Regional & Supply (`08_regional_segment_analysis.ipynb`, [`nb08_regional_revenue_and_freight.png`](./figures/nb08_regional_revenue_and_freight.png), [`nb08_supply_vs_demand_states.png`](./figures/nb08_supply_vs_demand_states.png)):** `Southeast` drives **`65.41%`** of demand (`R$ 8.65M`); **`SP` sellers alone supply `64.36%` of revenue (`1,769 / 2,970` sellers)**. Inter-state shipments (`63.8%` of units) average **`R$ 23.68` freight** and **`15.05` days** vs. intra-state **`R$ 13.49`** and **`7.93` days**. `North` (`22.71%` freight share, AOV `R$ 182.11`) and `Northeast` (`21.79%`, AOV `R$ 165.53`) face ~50% higher freight ratios than `Southeast` (`15.22%`, AOV `R$ 130.64`).

---

## 10. Diagnostic Analysis (`09_diagnostic_analysis.ipynb`)

| Hypothesis | Test & Key Result | Effect Size | Interpretation & Nuance |
| :--- | :--- | :--- | :--- |
| **H1: Late delivery vs. review score** (`n = 95,824`) | On-time mean `4.294` vs. late `2.567` (`7.99%` late); Mann-Whitney `p < 1e-300`, `ρ = -0.1757` | **Cliff's δ = `0.5538`** (large) | Sharp cliff past **3 days late** (`3.77 -> 2.32 -> 1.75`). Yet `34.6%` of late orders still scored 4–5 stars; `9.2%` of on-time scored 1–2 stars. *(See [`nb09_h1_delay_vs_review.png`](./figures/nb09_h1_delay_vs_review.png).)* |
| **H2: Freight ratio by region** (`n = 96,478`) | Kruskal-Wallis **`H = 2,773.91`**, `p < 1e-300`; medians `0.357` (N), `0.315` (NE) vs `0.206` (SE) | `ε² = 0.0287` (small–mod.) | Confounded by **`100.0%` North / `98.5%` NE** inter-state share vs `49.8%` SE. *(See [`nb09_h2_freight_ratio_by_region.png`](./figures/nb09_h2_freight_ratio_by_region.png).)* |
| **H3: Nov 2017 spike — AOV vs. volume** | Rev `+52.37%`, Orders `+62.77%`, Mean AOV `-6.39%` (`R$ 144.76 -> R$ 135.51`), `p = 0.0653` | Cliff's δ = `-0.0202` | **Higher-AOV hypothesis NOT supported** — spike was volume-driven (`items/order` flat at `1.163`). *(See [`nb09_h3_nov2017_aov_vs_volume.png`](./figures/nb09_h3_nov2017_aov_vs_volume.png).)* |

---

## 11. Key Business Insights

Summarized from [`reports/business_insights.md`](./business_insights.md):
1. Rapid 2017 growth plateaued in Jan–Aug 2018 (`R$ 826k–978k/mo`).
2. November 2017 Black Friday peak (`R$ 149.9k` on `2017-11-24`) was strictly volume-driven.
3. Revenue concentrates at the **category** level (`18/74` = 80%+), not in hero SKUs (`54.99%` sold once).
4. Low **`3.00%`** repeat rate is further overstated by **`29.55%`** same-day split checkouts.
5. `SP` seller dominance (`64.36%`) creates heavy cross-state delivery latency (`15.05d` vs `7.93d`).
6. `North`/`Northeast` pay ~50% higher freight ratios alongside higher AOVs (discouraging small tickets).
7. Late deliveries beyond 3 days trigger a steep satisfaction collapse (`4.29 -> 2.32`, NE late rate `14.33%`).

---

## 12. Recommendations

Detailed action plans and measurement methods in [`reports/recommendations.md`](./recommendations.md):
1. **[High]** Target `> 3-day` delivery delays & calibrate ETAs in `Northeast` / `North` lanes (*Metric: late rate & review score*).
2. **[High]** Recruit regional sellers & test cross-dock hubs outside `SP` (*Metric: inter-state share & median freight ratio*).
3. **[High]** Launch cart bundling & day-15–45 post-delivery retention, tracking `> 7d` repeats separately from same-day splits (*Metric: true repeat rate & items/order*).
4. **[Medium]** Prioritize peak-event fulfillment readiness & bundling across the Top 10–18 Pareto categories (*Metric: peak on-time % & AOV*).
5. **[Low]** Enforce mandatory category/weight onboarding checks & reconcile the `366` payment-mismatch orders (*Metric: % valid category & payment match rate*).

---

## 13. Dashboard Overview (Power BI Star Schema)

Prepared in `powerbi/` — **binary `.pbix` not yet assembled**:
- **Model:** Star schema exported via [`src/export_powerbi_data.py`](../src/export_powerbi_data.py) into `powerbi/exports/` (`FactSales`, `FactOrders`, `DimDate`, `DimProduct`, `DimCustomer`, `DimGeography`, plus flat dataset). `FactSales` reconciles to SQLite with **`diff = 0.000000`**.
- **Design & Measures:** 5-page specification in [`powerbi/dashboard_design.md`](../powerbi/dashboard_design.md) and **42 DAX measures** in [`powerbi/dax_measures.dax`](../powerbi/dax_measures.dax).
- **Validation Status:** Python = SQLite **complete**; Power BI card checks remain **pending PBIX build** in [`powerbi/reconciliation_checklist.md`](../powerbi/reconciliation_checklist.md).

---

## 14. Limitations

- **Missing business fields:** No COGS/profit/margin, no seller commissions, no marketing spend/discount rates, no `product_name`, no `customer_segment`, and no explicit return indicator.
- **Temporal caveats:** Sparse boundary months (`2016-09`, `2016-12`), incomplete `2018Q3`, and right-censoring on repeat-purchase windows for mid-2018 cohorts.
- **Causal caution:** Observational associations (e.g., delay vs. review score, freight ratio vs. AOV) do not establish sole causation.
- **Upstream quirks preserved:** Minor English category translation typos (`home_confort`, `fashio_female_clothing`, `costruction_tools_*`) retained verbatim for public benchmark comparability.

---

## 15. Conclusion

This project delivers a fully audited, non-destructively cleaned, SQLite- and Python-reconciled e-commerce analytics foundation backed by `9` executed notebooks, `15` charts, `10` SQL evidence exports, `18/18` passing automated tests, actionable stakeholder insights, a 7-slide presentation outline, and a turnkey Power BI star-schema package. Completing the manual click-through build of `powerbi/dashboard.pbix` and updating `powerbi/reconciliation_checklist.md` finishes the final interactive visualization milestone; adding cost/margin and marketing telemetry in future iterations would unlock full profitability and ROI analysis.
