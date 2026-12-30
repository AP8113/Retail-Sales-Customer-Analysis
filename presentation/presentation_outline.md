# Final Presentation Outline — Retail Sales & Customer Performance Analysis (7 Slides)

**Target Length:** 7 slides (aligned with PRD Section 3.2 requirement: **5–7 slides**)  
**Audience:** Internship mentor, business stakeholders, Data Analyst interviewers  
**Author / GitHub:** `AP8113`  
**Note:** Populate visual slots using actual PNG charts from `reports/figures/` and real Power BI screenshots *only after* assembling `powerbi/dashboard.pbix` in Power BI Desktop.

---

## Slide 1 — Project Title and Introduction
- **Main Bullet Points:**
  - **Title:** Retail Sales & Customer Performance Analysis (End-to-End Analytics Portfolio)
  - **Scope:** Python (Pandas, SciPy) · SQLite · Power BI Star Schema · Statistical Diagnostics
  - **Dataset:** Official Olist Brazilian E-Commerce Dataset (9 relational CSV tables, `2016–2018`, BRL / R$)
  - **Author:** `AP8113` | Reproducible workflow with automated validation (`18/18` pytest checks)
- **Recommended Visual:** Clean cover slide with minimal workflow icon bar (`Raw Data -> Python Audit/Clean -> SQLite -> Notebooks -> Power BI -> Insights`).
- **Speaker Notes:**
  > "Hello everyone. This project analyzes real commercial e-commerce data from Brazil's Olist marketplace to deliver a trusted, reconciled view of sales trends, product performance, customer behavior, regional logistics, and actionable recommendations. I followed an end-to-end analyst workflow—preserving raw data, auditing quality issues, validating metrics across Python and SQLite, running diagnostic hypothesis tests, and preparing a five-page Power BI star-schema dashboard."

---

## Slide 2 — Business Problem, Objectives and Dataset
- **Main Bullet Points:**
  - **Business Need:** Transform multi-table raw transaction data into reconciled KPIs and evidence-based growth actions without unsupported causal claims.
  - **Key Questions:** Trends & seasonality, category/SKU contribution, repeat customers, regional/freight disparities, and delivery-delay drivers.
  - **Dataset Snapshot:** `9` CSVs (`1.55M` total rows raw); **`110,197`** delivered order-item rows, **`96,478`** distinct orders, **`93,358`** unique customers (`2016-09-15` to `2018-08-29`).
  - **Key Limitations:** No `product_name`, `customer_segment`, `cost`/`profit`, or explicit return flag — omitted rather than estimated.
- **Recommended Visual:** Simple entity-relationship overview diagram (`orders`, `order_items`, `customers`, `products`, `sellers`, `payments`, `reviews`, `geolocation`) highlighting `customer_unique_id` vs. `customer_id`.
- **Speaker Notes:**
  > "I selected the real Olist Brazilian E-Commerce dataset because its normalized nine-table schema lets us demonstrate true SQL modeling and real-world data-quality engineering, unlike smaller synthetic datasets. Early on I documented two critical grain traps: each row in order items represents one unit sold—not one order—and `customer_id` is unique per order, so customer analysis must use `customer_unique_id`. I also explicitly omitted profit, margin, and segment metrics because those fields don't exist in Olist."

---

## Slide 3 — Data Cleaning, Tools and Methodology
- **Main Bullet Points:**
  - **Tech Stack:** Python `3.14.6` (`pandas`, `numpy`, `matplotlib`, `seaborn`, `scipy`), SQLite (`retail_sales.db`), `pytest`, Power BI Desktop.
  - **Key Quality Findings:** `261,831` exact duplicate rows in `geolocation`, `31` out-of-Brazil GPS pings, `610` products missing category (`1,537` delivered items -> `'unknown'`), `2` untranslated PT categories, `31` dirty `seller_city` strings, `1,396` date-chronology flags, and `10,225` repeated item lines **retained** as legitimate multi-unit orders.
  - **Reconciliation:** All-status cleaned data matches raw `R$ 13,591,643.70` to the cent; delivered realized-sales table = `R$ 13,221,498.11` (`-2,453` non-delivered rows kept in relational tables).
  - **Validation:** `0` SQLite foreign-key violations, `10/10` SQL queries verified, **`18/18` pytest tests passed** (Python = SQLite `<= 0.01`).
- **Recommended Visual:** Before/After data-funnel table (`112,650 raw items -> 110,197 delivered fact rows; 1,000,163 raw geo -> 19,010 zip centroids`).
- **Speaker Notes:**
  > "Rather than blindly deleting unusual values, I audited every table and documented a Retain, Correct, Exclude, or Flag decision. A standout catch was 10,225 repeated product lines within the same order—they have distinct `order_item_id` numbers and are real multi-unit purchases, so dropping them would have destroyed valid revenue. Every core metric in Python reconciles within one centavo against SQLite, backed by 18 automated tests."

---

## Slide 4 — KPI Overview and Sales Performance
- **Main Bullet Points:**
  - **Core KPIs (Delivered, BRL, excl. freight):** Total Revenue **`R$ 13.22M`** · Orders **`96,478`** · AOV **`R$ 137.04`** · Units **`110,197`** · Freight **`R$ 2.20M`**.
  - **Growth Trajectory:** Rapid 2017 scale-up (**Q1 YoY `+283.5%`, Q2 YoY `+124.2%`**), then a **`2018` plateau** (`R$ 826k–978k/mo`).
  - **Peak Event:** **`2017-11`** (`R$ 987.8k`, `7,289` orders), anchored by Black Friday **`2017-11-24`** (`R$ 149.9k`, `1,147` orders — ~2.5x #2 day).
  - **Volume vs. AOV:** Nov 2017 orders jumped **`+62.77%`**, while mean AOV dipped **`-6.39%`** (`p = 0.0653`, not higher-AOV driven). Weekdays drive **`77.23%`** of revenue.
- **Recommended Visual:** 4 KPI cards across top + `reports/figures/nb05_monthly_revenue_orders_aov.png` (noting sparse `2016-09`/`2016-12` markers).
- **Speaker Notes:**
  > "Across nearly two years of delivered orders, Olist generated R$ 13.22 million in merchandise revenue across 96,478 distinct orders. Revenue grew rapidly throughout 2017 before flattening in the R$ 830k to 980k monthly range in 2018. Our peak month was November 2017, driven by a massive Black Friday spike on November 24. Importantly, a Mann-Whitney test showed the spike was volume-driven—orders rose 63% while average order value actually edged down 6%."

---

## Slide 5 — Product, Category, Customer and Regional Insights
- **Main Bullet Points:**
  - **Category Pareto:** **`18` of `74` categories (`24.3%`)** generate **80%+** of revenue (`health_beauty R$ 1.23M`, `watches_gifts R$ 1.17M`, `bed_bath_table R$ 1.02M` #1 in units). SKUs are fragmented (`54.99%` sold once).
  - **Repeat Customers:** Only **`3.00%`** (`2,801 / 93,358`) placed `2+` orders — and **`29.55%`** of repeat orders happened **same-day (`< 24h`)**. Median spend is **`R$ 89.73`**.
  - **Regional Imbalance:** `Southeast` = **`65.41%`** demand; **`SP` sellers alone = `64.36%`** supply. `North` (`22.71%` freight ratio, AOV `R$ 182`) & `Northeast` (`21.79%`, AOV `R$ 166`) face ~50% higher freight burden than `Southeast` (`15.22%`, AOV `R$ 131`).
- **Recommended Visual:** Side-by-side mini charts: `reports/figures/nb06_category_pareto_top20.png` and `reports/figures/nb08_regional_revenue_and_freight.png`.
- **Speaker Notes:**
  > "Three structural patterns stand out. First, revenue concentrates sharply at the category level—just 18 of 74 categories drive 80 percent of sales—while individual SKUs are very fragmented. Second, repeat purchasing is only 3 percent, and nearly 30 percent of those repeat orders happen the very same day, suggesting split checkouts rather than habitual loyalty. Third, São Paulo sellers supply 64 percent of revenue, leaving North and Northeast customers paying much higher freight ratios and waiting roughly twice as long on inter-state shipments."

---

## Slide 6 — Power BI Dashboard & Diagnostic Key Finding
- **Main Bullet Points:**
  - **Diagnostic Spotlight (H1 — Delivery Delays vs. Reviews, `n = 95,824`):** Late orders (`7.99%`, `14.33%` in `Northeast`) average **`2.57` stars** (`46.1%` 1-star) vs. on-time **`4.29` stars** (`6.6%` 1-star); **Cliff's δ = `0.5538`** (large). Biggest cliff hits **past 3 days late** (`3.77 -> 2.32 -> 1.75 -> 1.71`). *(Caveat: `34.6%` of late orders still scored 4–5 stars; association ≠ sole cause.)*
  - **Power BI Architecture (Ready for PBIX Assembly):** 5-page star schema (`FactSales`, `FactOrders`, `DimDate`, `DimProduct`, `DimCustomer`, `DimGeography`) + `powerbi/dax_measures.dax` (42 DAX measures) + `powerbi/exports/*.csv`.
  - **Honest Status:** All CSVs, DAX, wireframes, and reconciliation checklist are ready; `.pbix` visual assembly and Power BI card reconciliation are pending final click-through in Power BI Desktop.
- **Recommended Visual:** `reports/figures/nb09_h1_delay_vs_review.png` alongside a small star-schema diagram *(replace with actual Power BI dashboard screenshot once `.pbix` is saved)*.
- **Speaker Notes:**
  > "Our strongest diagnostic finding links logistics directly to customer satisfaction: once delivery slips more than three days past the estimate, average review scores drop sharply from 4.3 to roughly 2.3 and below. That hit is concentrated in the Northeast, where 14.3 percent of orders arrive late. To put all of these insights into stakeholders' hands, I built a clean star-schema Power BI export, DAX measures, and a five-page dashboard design ready for final desktop assembly and reconciliation."

---

## Slide 7 — Prioritized Recommendations & Conclusion
- **Main Bullet Points:**
  - **1. [High] Curb `> 3-day` Late Deliveries & Calibrate ETAs:** Target Northeast/North lanes & 2-day risk alerts -> *Success metric: Late rate (`7.99%` -> lower), NE late rate (`14.33%`).*
  - **2. [High] Diversify Sellers Beyond SP:** Incentivize regional sellers & cross-dock hubs -> *Metric: Inter-state share & median freight ratio.*
  - **3. [High] Bundle & Run Day-15–45 Retention:** Separate same-day splits from true repeats (`> 7d`) & promote cart add-ons -> *Metric: True repeat rate & items/order (`1.14`).*
  - **4. [Medium] Peak-Event Prep in Top 18 Categories · 5. [Low] Catalog & Payment Governance** (`unknown` categories, `366` payment diffs).
  - **Next Data Needs:** COGS/margins, marketing spend/discounts, explicit return flags.
- **Recommended Visual:** Clean 5-row priority roadmap table (`High / Medium / Low`) with directional arrows and KPI targets.
- **Speaker Notes:**
  > "To turn findings into action, I prioritized five recommendations—led by cutting delays beyond three days, recruiting sellers outside São Paulo to reduce freight burden, and launching bundling plus timed retention aligned to the 29.5-day median repeat gap. Because this dataset excludes costs, discounts, and marketing spend, I avoid claiming guaranteed ROI and instead pair each action with a clear metric to test and measure. Thank you—I welcome your questions."
