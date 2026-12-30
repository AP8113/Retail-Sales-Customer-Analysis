# Retail Sales & Customer Performance Analysis

> **Final Project Status (Days 16–30):** All analytical, data-quality, SQL, statistical diagnostic, reporting, presentation-outline, and Power BI *preparation* deliverables are **COMPLETE** (`9/9` notebooks executed, `15` charts, `10` SQL CSV exports, `7` Power BI CSV exports, `42` DAX measures, `18/18` pytest tests passed).  
> **Remaining manual step:** Assemble and save `powerbi/dashboard.pbix` in Power BI Desktop using [`powerbi/dashboard_design.md`](./powerbi/dashboard_design.md), then check off Power BI values in [`powerbi/reconciliation_checklist.md`](./powerbi/reconciliation_checklist.md). *(No fabricated `.pbix` or dashboard screenshots are included.)*

An end-to-end Data Analytics portfolio project analyzing real Brazilian marketplace transactions (**Olist Brazilian E-Commerce Public Dataset**) using **Python, Pandas, SQLite, Matplotlib/Seaborn, SciPy, and Power BI**.

- **Author / GitHub:** `AP8113` · **Local Branch:** `main` (GitHub push pending user approval)
- **Requirements & Roadmap:** [`PRD.md`](./PRD.md) -> [`PRD_Retail_Sales_Customer_Performance_Analysis.md`](./PRD_Retail_Sales_Customer_Performance_Analysis.md) · [`IMPLEMENTATION_PLAN.md`](./IMPLEMENTATION_PLAN.md)

---

## Business Problem

Transform raw, multi-table retail transaction records into a trusted, reconciled analytics foundation to answer:

1. How do merchandise revenue, distinct orders, and AOV change across days, months, and quarters?
2. Which categories and product SKUs contribute most to revenue and unit volume?
3. How much do customers spend, and what share return for repeat purchases?
4. How do demand, seller supply, and freight burden differ across Brazilian regions and states?
5. What statistical patterns explain peak sales periods, regional freight gaps, and low review scores?

---

## Dataset Source & Licensing

- **Dataset:** Brazilian E-Commerce Public Dataset by Olist (`9` relational UTF-8 CSV files, ~`119.36 MB` raw)
- **Official Source:** `https://github.com/olist/work-at-olist-data/tree/master/datasets` *(downloaded unchanged on `2026-12-29`, 9/9 exact byte-length match)*
- **License Note:** Official GitHub repository ships under **MIT License**; companion Kaggle listing (`olistbr/brazilian-ecommerce`) specifies **CC BY-NC-SA 4.0** (NonCommercial-ShareAlike). Raw, interim, processed, SQLite, and Power BI export CSV files stay gitignored by default.
- **Coverage & Currency:** Purchases `2016-09-04` to `2018-10-17` (delivered realized sales: `2016-09-15` to `2018-08-29`), **BRL (`R$`)**
- **Full Documentation:** [`data/README.md`](./data/README.md) · [`docs/data_dictionary.md`](./docs/data_dictionary.md)

---

## Tools & Technologies

| Layer | Tools / Versions Verified Locally |
| :--- | :--- |
| Language & Runtime | Python `3.14.6` (`.venv` via Anaconda `--system-site-packages`) |
| Data Wrangling | `pandas 3.0.3`, `numpy 2.4.6`, `openpyxl 3.1.5`, `pyarrow 23.0.1` |
| Visualization & Stats | `matplotlib 3.11.0`, `seaborn 0.13.2`, `scipy 1.18.0`, `statsmodels 0.14.6` |
| Database & SQL | SQLite (`retail_sales.db`, 9 tables, 0 FK violations), `SQLAlchemy 2.0.51` |
| BI & Reporting | Power BI Desktop `2.161.851.0` (star-schema CSVs + 42 DAX measures), Markdown |
| Testing & Notebooks | `pytest 9.0.3`, `jupyter 1.1.1`, `nbconvert 7.17.1`, `nbformat 5.10.4` |

---

## Repository Structure

```text
Retail-Sales-Customer-Analysis/
├── README.md
├── PRD.md                                             # Pointer to full original PRD
├── PRD_Retail_Sales_Customer_Performance_Analysis.md  # Original full PRD (untouched)
├── IMPLEMENTATION_PLAN.md                             # Phases 0–6 & Day 16–30 roadmap
├── requirements.txt
├── .env.example                                       # Copy locally to .env (gitignored)
├── data/
│   ├── README.md             # Dataset metadata, license nuance, privacy note
│   ├── raw/                  # 9 immutable Olist CSVs (gitignored)
│   ├── interim/              # Multi-status enriched snapshot (gitignored)
│   └── processed/            # Cleaned CSVs, analysis-ready fact & retail_sales.db (gitignored)
├── src/                      # Loaders, validation, cleaning, KPIs, plots, SQLite & exporters
├── sql/                      # schema.sql, data_loading.sql, business_analysis_queries.sql
├── notebooks/                # 01_data_understanding .. 09_diagnostic_analysis (ALL EXECUTED)
├── powerbi/
│   ├── dashboard_design.md   # 5-page layout, star schema, Desktop assembly guide
│   ├── dax_measures.dax      # 42 DAX measures matching exported CSV columns
│   ├── reconciliation_checklist.md
│   └── exports/              # 6 star-schema CSVs + flat reporting CSV (gitignored)
├── reports/
│   ├── data_quality_audit.md # Complete audit, decision matrix & before/after checks
│   ├── sql_query_evidence.md # Executed output of all 10 SQL queries
│   ├── sql_outputs/          # q01..q10 CSV exports
│   ├── figures/              # 15 presentation-ready 150-DPI PNG charts
│   ├── business_insights.md  # 7 evidence-based findings
│   ├── recommendations.md    # 5 prioritized recommendations + metrics
│   └── final_report.md       # Complete <=10-page equivalent report (15 sections)
├── presentation/
│   └── presentation_outline.md  # 7-slide outline with speaker notes
├── docs/                     # data_dictionary.md, kpi_dictionary.md, architecture & progress log
└── tests/                    # 18/18 pytest tests (unit, data integrity & Python-SQL recon)
```

---

## Project Methodology

1. **Preserve & Understand (`01`):** Load 9 immutable raw CSVs, verify grain (`1 row = 1 unit`, PK `(order_id, order_item_id)`), and distinguish `customer_unique_id` from order-scoped `customer_id`.
2. **Audit Read-Only (`02`):** Inspect missing values, exact duplicates, false multi-unit duplicates, timestamp chronology, numeric outliers, dirty text, and payment reconciliation — logging a **Retain / Correct / Exclude / Flag** decision matrix.
3. **Clean Reproducibly (`03`):** Apply non-destructive transformations, preserve all 8 order statuses in relational tables, export realized `delivered` sales, and verify before-vs-after deltas.
4. **KPI & SQL Layer (`04`, `sql/`):** Engineer calendar time dimensions, compute 11 core KPIs, build normalized + star-fact SQLite DB (`0` FK violations), export 10 SQL results, and reconcile Python vs. SQLite (`<= 0.01`).
5. **Descriptive & Diagnostic Analytics (`05`–`09`):** Sales trends, category/SKU Pareto, repeat-purchase gaps, regional/seller supply, and 3 non-parametric hypothesis tests with effect sizes and confounding checks.
6. **BI & Handover (`powerbi/`, `reports/`, `presentation/`):** Export star-schema CSVs, author 42 DAX measures, 5-page wireframe, business insights, prioritized recommendations, final report, and 7-slide presentation outline.

---

## Key Verified Findings (Delivered Realized Sales, Python = SQLite)

| Metric | Verified Baseline |
| :--- | ---: |
| Total Merchandise Revenue (BRL, excl. freight) | **R$ 13,221,498.11** *(gross incl. freight: `R$ 15,424,463.65`)* |
| Distinct Delivered Orders | **96,478** *(vs. `110,197` units; `1.1422` items/order)* |
| Average Order Value (AOV) | **R$ 137.04** |
| Unique Customers (`customer_unique_id`) | **93,358** *(repeat rate: **`3.00%`**, `2,801` customers)* |

- **2017 scale-up -> 2018 plateau:** Q1 YoY **`+283.5%`**, Q2 YoY **`+124.2%`**, flattening at `R$ 826k–978k/mo` in Jan–Aug 2018. Peak month **`2017-11`** (`R$ 987.8k`), anchored by Black Friday `2017-11-24` (`R$ 149.9k`, volume-driven — AOV dipped `-6.39%`).
- **Category Pareto:** **`18` of `74` categories (`24.3%`)** generate **80%+** of revenue (`health_beauty` #1 at `R$ 1.23M`); `54.99%` of SKUs sold only once.
- **Repeat-order nuance:** **`29.55%`** (`922 / 3,120`) of subsequent repeat orders occur `< 1 day` apart (split checkouts).
- **Supply concentration & freight:** `SP` sellers supply **`64.36%`** of revenue (`1,769` sellers); `North` (`22.71%` freight ratio) & `Northeast` (`21.79%`) pay ~50% higher freight share than `Southeast` (`15.22%`).
- **Delivery delays vs. reviews (H1):** Late orders (`7.99%` of `95,824` reviewed) average **`2.57` stars** vs. **`4.29`** on-time (Cliff's δ = **`0.5538`**), collapsing past 3 days late; `Northeast` late rate is **`14.33%`**.

Full evidence: [`reports/business_insights.md`](./reports/business_insights.md) · [`reports/final_report.md`](./reports/final_report.md).

---

## Dashboard Overview & Screenshots

- **Status:** Ready for manual assembly in Power BI Desktop (`powerbi/dashboard.pbix` does **not** exist yet, so **no dashboard screenshots are shown** — analytical PNG figures generated from Python live in `reports/figures/`).
- **How to open / assemble the Power BI dashboard:** Follow Section 6 of [`powerbi/dashboard_design.md`](./powerbi/dashboard_design.md) to import the 6 star-schema CSVs from `powerbi/exports/`, paste [`powerbi/dax_measures.dax`](./powerbi/dax_measures.dax), build Pages 1–5, save as `powerbi/dashboard.pbix`, and complete [`powerbi/reconciliation_checklist.md`](./powerbi/reconciliation_checklist.md).

---

## How to Run the Python Project (Windows PowerShell)

```powershell
# 1. Activate environment & configure local .env
.\.venv\Scripts\Activate.ps1
Copy-Item .env.example .env

# 2. Place the 9 Olist CSV files unchanged into data/raw/
#    (from https://github.com/olist/work-at-olist-data/tree/master/datasets)

# 3. Execute Notebooks 01–09 sequentially in Jupyter (outputs already saved)

# 4. Build SQLite DB, export SQL evidence & Power BI CSVs
.\.venv\Scripts\python.exe -m src.build_sqlite_db
.\.venv\Scripts\python.exe -m src.export_sql_evidence
.\.venv\Scripts\python.exe -m src.export_powerbi_data

# 5. Run automated validation & Python-vs-SQL reconciliation tests
.\.venv\Scripts\python.exe -m pytest -v
```

---

## Limitations

- No COGS/profit/margin, seller commissions, discount rates, marketing spend, `product_name`, `customer_segment`, or explicit return flag exist in Olist.
- Sparse boundary months (`2016-09`, `2016-12`), incomplete `2018Q3` (ends `Aug 29, 2018`), and right-censoring on repeat rates for mid-2018 cohorts.
- Observational associations (e.g., delivery delay vs. review score, freight ratio vs. AOV) do not establish sole causation.

## Future Improvements

1. Assemble `powerbi/dashboard.pbix`, complete Power BI KPI reconciliation, and add verified screenshots.
2. Harmonize upstream category translation typos (`home_confort`, `fashio_female_clothing`, `costruction_tools_*`) via a clean mapping table.
3. Integrate cost/margin, marketing spend, and return/refund data for profitability and CAC/LTV modeling.
4. Build a `DimSeller` table and seller-SLA scorecard page, plus automated CI workflow checks.
