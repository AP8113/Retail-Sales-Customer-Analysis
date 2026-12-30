# Business Insights Report (Day 29 — PRD FR-14)

**Project:** Retail Sales & Customer Performance Analysis (`AP8113`)  
**Dataset:** Olist Brazilian E-Commerce — Delivered Realized Sales (`2016-09-15` to `2018-08-29`, BRL / R$)  
**Source Evidence:** Executed Notebooks [`05`](../notebooks/05_sales_trend_analysis.ipynb)–[`09`](../notebooks/09_diagnostic_analysis.ipynb), [`reports/sql_query_evidence.md`](./sql_query_evidence.md), and `reports/figures/*.png`.

---

## Executive KPI Baseline (Python = SQLite Verified)

| KPI | Verified Value | Scope / Basis | Python = SQLite? | Power BI Status |
| :--- | ---: | :--- | :---: | :---: |
| Total Revenue | **R$ 13,221,498.11** | Delivered merchandise `price` (excl. freight) | YES (`<= 0.01`) | Pending PBIX build |
| Total Orders | **96,478** | Distinct `order_id` (`1.1422` items/order) | YES (exact) | Pending PBIX build |
| Average Order Value (AOV) | **R$ 137.04** | `Total Revenue / Total Orders` | YES (`<= 0.01`) | Pending PBIX build |
| Total Units Sold | **110,197** | Item-unit rows (`quantity = 1`) | YES (exact) | Pending PBIX build |
| Unique Customers | **93,358** | Person-level `customer_unique_id` | YES (exact) | Pending PBIX build |
| Repeat Customer Rate | **3.00%** | `2,801` customers with `2+` delivered orders | YES (exact) | Pending PBIX build |

*(Sensitivity context: Delivered freight = `R$ 2,202,965.54`; gross value incl. freight = `R$ 15,424,463.65`.)*

---

## Seven Evidence-Based Business Findings

### Finding 1 — Rapid 2017 Scale-Up Followed by a 2018 Monthly Revenue Plateau
- **Supporting Metrics:** Full-quarter YoY revenue jumped **`+283.5%`** in Q1 (`2017Q1 R$ 705,220.61 -> 2018Q1 R$ 2,704,438.38`) and **`+124.2%`** in Q2 (`2017Q2 R$ 1,251,931.30 -> 2018Q2 R$ 2,807,156.64`). Across `Jan–Aug 2018`, however, monthly revenue leveled off in a **`R$ 826,437.13 – R$ 977,544.69`** band (avg `R$ 902,265.64/mo`).
- **Evidence / Chart:** [`05_sales_trend_analysis.ipynb`](../notebooks/05_sales_trend_analysis.ipynb), [`nb05_monthly_revenue_orders_aov.png`](./figures/nb05_monthly_revenue_orders_aov.png), [`nb05_quarterly_revenue.png`](./figures/nb05_quarterly_revenue.png), SQL Q2 & Q3.
- **Business Interpretation:** Revenue expansion closely tracked **order-count growth** rather than rising basket size — monthly AOV remained narrow (`R$ 124.38–R$ 152.17` across full months). By early 2018, growth momentum flattened.
- **Why It Matters:** Sustaining further growth requires either expanding new-customer acquisition, unlocking higher repeat purchasing, or growing basket value (`1.14` items/order), since organic volume growth had plateaued inside the observed window.
- **Caveat:** Sparse boundary months (`2016-09`, `2016-12`) and incomplete `2018Q3` (ends `2018-08-29`) must not be misread as collapse or launch failure.

### Finding 2 — November 2017 Black Friday Spike Was Volume-Driven, Not Higher Basket Value
- **Supporting Metrics:** `2017-11` was the peak month (**`R$ 987,765.37`**, **`7,289` orders**), anchored by Black Friday **`2017-11-24`** (**`R$ 149,916.58`**, **`1,147` orders** — ~2.5x the #2 day `2017-11-25` at `R$ 59,928.51`). Month-over-month (`2017-10 -> 2017-11`), orders jumped **`+62.77%`** and revenue rose **`+52.37%`**, while mean AOV *declined* **`-6.39%`** (`R$ 144.76 -> R$ 135.51`; median `R$ 89.00 -> R$ 84.99`; Mann-Whitney `p = 0.0653`, Cliff's δ = `-0.0202`). Items/order stayed flat (`1.164 -> 1.163`).
- **Evidence / Chart:** [`05_sales_trend_analysis.ipynb`](../notebooks/05_sales_trend_analysis.ipynb), [`09_diagnostic_analysis.ipynb`](../notebooks/09_diagnostic_analysis.ipynb), [`nb05_daily_revenue_trend.png`](./figures/nb05_daily_revenue_trend.png), [`nb09_h3_nov2017_aov_vs_volume.png`](./figures/nb09_h3_nov2017_aov_vs_volume.png).
- **Business Interpretation:** Peak-event revenue depended entirely on transaction surge capacity rather than larger baskets. Category share gainers (`bed_bath_table +1.81 pp`, `furniture_decor +1.66 pp`, `health_beauty +1.65 pp`) scaled near +91% to +113% MoM in `2017-11`.
- **Why It Matters:** Operational planning for promotional peaks must prioritize fulfillment SLA capacity and seller stock readiness across core categories — plus bundle incentives if stakeholders want larger baskets during peak events.
- **Caveat:** Olist omits discount rates and marketing spend, so promotional discounting cannot be measured directly.

### Finding 3 — Strong Category Concentration Meets a Highly Fragmented SKU Long Tail
- **Supporting Metrics:** **`18` of `74` categories (`24.3%`)** generate **80%+** of delivered revenue (Top 10 = **`62.43%`**). `health_beauty` leads revenue (**`R$ 1,233,131.72`**, `9.33%`), followed by `watches_gifts` (**`R$ 1,166,176.98`**, `8.82%`, avg `R$ 199.04`) and `bed_bath_table` (**`R$ 1,023,434.76`**, `7.74%`, **#1 in units** at `10,953`, avg `R$ 93.44`). At the SKU level, **`8,352` of `32,216` SKUs (`25.93%`)** are needed for 80% of revenue; **`17,716` SKUs (`54.99%`)** sold only once; Top 10 SKUs represent just **`3.35%`**.
- **Evidence / Chart:** [`06_product_category_analysis.ipynb`](../notebooks/06_product_category_analysis.ipynb), [`nb06_category_pareto_top20.png`](./figures/nb06_category_pareto_top20.png), [`nb06_category_volume_vs_revenue.png`](./figures/nb06_category_volume_vs_revenue.png), [`nb06_top15_products_revenue.png`](./figures/nb06_top15_products_revenue.png), SQL Q4 & Q5.
- **Business Interpretation:** Revenue concentration sits at the **category** level, not in hero SKUs. Additionally, `1,537` delivered items (`R$ 170,726.63`, `1.29%`) lack a raw category label (`unknown`).
- **Why It Matters:** Assortment governance, seller SLAs, and conversion optimization yield highest leverage in the Top 10–18 categories, while missing category tags weaken merchandising searchability and reporting.
- **Caveat:** Without COGS or commission data, top-revenue categories are not guaranteed to be the highest-margin categories.

### Finding 4 — Very Low Repeat-Customer Rate (`3.00%`), Further Diluted by Same-Day Split Orders
- **Supporting Metrics:** Only **`2,801` of `93,358`** delivered customers placed `2+` orders (**`3.00%`**), generating **`5.51%`** of revenue (`R$ 728,408.75`, avg total spend `R$ 260.05` vs. `R$ 137.96` for one-time buyers). Critically, **`922` of `3,120` subsequent repeat orders (`29.55%`)** occurred **`< 1 day` apart** (median gap `29.5` days, mean `79.2` days). Customer spend is right-skewed: median **`R$ 89.73`**, mean **`R$ 141.62`**; **`3.87%`** spending `> R$ 500` generate **`25.44%`** of revenue.
- **Evidence / Chart:** [`07_customer_performance_analysis.ipynb`](../notebooks/07_customer_performance_analysis.ipynb), [`nb07_customer_spend_and_repeat.png`](./figures/nb07_customer_spend_and_repeat.png), [`nb07_repeat_order_gaps.png`](./figures/nb07_repeat_order_gaps.png), SQL Q6 & Q7.
- **Business Interpretation:** The business behaves primarily as an acquisition-driven marketplace rather than a high-retention store; nearly 30% of "repeat" orders look like split checkouts or forgotten add-ons rather than habitual multi-occasion returns.
- **Why It Matters:** Even a modest lift in genuine repeat purchasing (post-purchase remarketing, cart bundling) could reduce reliance on continuous new-customer acquisition to break out of the 2018 plateau.
- **Caveat:** Mid-2018 buyers are right-censored (shorter follow-up window than 2017 cohorts), and Olist connects customers to third-party stores where brand loyalty may reside with sellers rather than the platform.

### Finding 5 — Extreme Southeast Supply Concentration Drives Inter-State Shipping Dependence
- **Supporting Metrics:** `Southeast` drives **`65.41%`** of demand revenue (**`R$ 8,648,409.57`**, `66,200` orders), while **`SP` sellers alone represent `64.36%` of supply revenue (`R$ 8,509,511.46`)** and **`59.56%`** of active sellers (`1,769 / 2,970`). Inter-state shipments (`70,331` item lines, `63.8%` of units) average **`R$ 23.68` freight** (`18.33%` of price) and **`15.05` delivery days**, vs. intra-state **`R$ 13.49`** (`13.01%`) and **`7.93` days**.
- **Evidence / Chart:** [`08_regional_segment_analysis.ipynb`](../notebooks/08_regional_segment_analysis.ipynb), [`nb08_regional_revenue_and_freight.png`](./figures/nb08_regional_revenue_and_freight.png), [`nb08_supply_vs_demand_states.png`](./figures/nb08_supply_vs_demand_states.png), [`nb08_top15_states_revenue.png`](./figures/nb08_top15_states_revenue.png), SQL Q8.
- **Business Interpretation:** Fulfilling nationwide demand from SP-centric sellers structurally lengthens shipping times and raises freight cost outside the Southeast (`100.0%` of `North` and `98.5%` of `Northeast` orders cross state lines vs. `49.8%` in `Southeast`).
- **Why It Matters:** Supply-side concentration creates regional service-level inequality and exposes the marketplace to freight cost shocks and carrier bottlenecks.

### Finding 6 — North & Northeast Face ~50% Higher Freight Burden Alongside Higher AOV
- **Supporting Metrics:** Aggregate freight-to-price ratio is **`22.71%`** in `North` and **`21.79%`** in `Northeast` vs. **`15.22%`** in `Southeast`. At the order level (**Kruskal-Wallis `H = 2,773.91`, `p < 1e-300`, `ε² = 0.0287`**), median freight ratios are **`0.357`** (`North`, Cliff's δ = `0.345`) and **`0.315`** (`Northeast`, δ = `0.278`) vs. **`0.206`** (`Southeast`). Simultaneously, AOV is higher in `North` (**`R$ 182.11`**) and `Northeast` (**`R$ 165.53`**) vs. `Southeast` (**`R$ 130.64`**).
- **Evidence / Chart:** [`08_regional_segment_analysis.ipynb`](../notebooks/08_regional_segment_analysis.ipynb), [`09_diagnostic_analysis.ipynb`](../notebooks/09_diagnostic_analysis.ipynb), [`nb09_h2_freight_ratio_by_region.png`](./figures/nb09_h2_freight_ratio_by_region.png).
- **Business Interpretation:** High relative freight fees in distant regions are *associated* with customers placing higher-ticket orders (avoiding expensive shipping on low-priced items).
- **Why It Matters:** Flat or unsubsidized inter-state freight likely limits conversion on everyday low-to-mid-ticket categories (`< R$ 100`) outside the Southeast/South.
- **Caveat:** Package weight, carrier distance, and category mix also confound regional freight ratios; observational data cannot prove shipping fees *alone* cause higher AOV or lower order volume.

### Finding 7 — Late Deliveries Show a Steep, Large-Effect Drop in Customer Review Scores
- **Supporting Metrics:** Across **`95,824`** reviewed delivered orders, **`7,661` (`7.99%`)** arrived late (`delivered > estimated`). On-time orders averaged **`4.294` stars** (median `5.0`, `6.6%` 1-star), whereas late orders plunged to **`2.567` stars** (median `2.0`, **`46.1%` 1-star**). Mann-Whitney `U = 524,735,918`, **`p < 1e-300`**, **Cliff's δ = `0.5538`** (large effect), Spearman **`ρ = -0.1757`**. Scores collapse sharply past **3 days late**: `0–3d late = 3.77 -> 3–7d = 2.32 -> 7–14d = 1.75 -> >14d = 1.71`. `Northeast` carries the highest regional late rate (**`14.33%`**) vs. `South` (`7.05%`) and `Southeast` (`7.45%`).
- **Evidence / Chart:** [`09_diagnostic_analysis.ipynb`](../notebooks/09_diagnostic_analysis.ipynb), [`nb09_h1_delay_vs_review.png`](./figures/nb09_h1_delay_vs_review.png).
- **Business Interpretation:** Meeting the **estimated delivery promise** is strongly tied to customer satisfaction — even a 3+ day slip cuts average ratings roughly in half.
- **Why It Matters:** Late deliveries disproportionately damage `Northeast` (`14.33%` late) and `North` (`9.80%` late) customer sentiment, compounding the low-repeat challenge.
- **Contradicting Evidence / Causation Caveat:** `34.6%` (`2,648`) of late orders still received 4–5 stars, and `9.2%` (`8,100`) of on-time orders scored 1–2 stars (indicating product quality, damaged goods, or expectation gaps also matter). Association does not prove delivery delay is the *sole* cause of low ratings.
