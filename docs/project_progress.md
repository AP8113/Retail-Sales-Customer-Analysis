# Project Progress Tracker

**Last Updated:** 2026-12-30  
**Current Phase:** **Days 16–30 COMPLETE (Analytical, SQL, Reporting, Presentation & Power BI Prep)** — manual `dashboard.pbix` assembly & GitHub approval pending

---

## Completed Tasks

- [x] Phase 0 initialization: workspace audit, PRD read, folder structure, `.venv`, `src/` utilities, `sql/` templates, unit tests, Jupyter kernel.
- [x] Evaluated candidate retail datasets (UCI Online Retail II, Sample Superstore, Olist Brazilian E-Commerce, mentor dataset) and selected **Olist Brazilian E-Commerce Public Dataset**.
- [x] Renamed local unborn Git branch from `master` to `main` (still local only — zero commits, zero remotes, zero GitHub push).
- [x] Downloaded all 9 official Olist CSV files from `olist/work-at-olist-data` into `data/raw/` with exact byte-size verification (9/9 matched).
- [x] Recorded source URL, download date (`2026-12-29`), MIT vs. CC BY-NC-SA 4.0 license nuance, and file inventory in `data/README.md`.
- [x] Created `.env` (gitignored) referencing `olist_order_items_dataset.csv` and `sqlite:///data/processed/retail_sales.db`.
- [x] Built & executed **`notebooks/01_data_understanding.ipynb`** (9/9 code cells, 0 errors) and populated `docs/data_dictionary.md`.
- [x] Built & executed **`notebooks/02_data_quality_audit.ipynb`** (10/10 code cells, 0 errors).
- [x] Built & executed **`notebooks/03_data_cleaning.ipynb`** (9/9 code cells, 0 errors); exported 8 cleaned relational CSVs, `data/interim/olist_order_items_all_statuses.csv`, and `data/processed/retail_sales_cleaned.csv`.
- [x] Built & executed **`notebooks/04_kpi_development.ipynb`** (8/8 code cells, 0 errors); exported `data/processed/retail_sales_analysis_ready.csv` (110,197 x 38) and authored `docs/kpi_dictionary.md`.
- [x] Wrote complete `reports/data_quality_audit.md` with decision matrix and exact before-vs-after reconciliation tables.
- [x] Aligned `sql/schema.sql`, `sql/data_loading.sql`, and `sql/business_analysis_queries.sql` (10 queries) to Olist; added reproducible `src/build_sqlite_db.py`.
- [x] Built **`data/processed/retail_sales.db`** (202.14 MB; 8 normalized tables + `retail_transactions` fact table; **0 foreign-key violations**).
- [x] Extended `tests/test_data_validation.py` and `tests/test_kpi_calculations.py` with real-data integrity, SQLite FK/row-count, SQL execution, and Python-vs-SQL KPI reconciliation tests.
- [x] Verified **`18/18` pytest tests PASSED**, `py_compile` syntax clean on all 10 Python files, and `nbformat` v4 valid on all 9 notebooks.
- [x] Updated `README.md`, `IMPLEMENTATION_PLAN.md`, `docs/data_dictionary.md`, `docs/kpi_dictionary.md`, `reports/data_quality_audit.md`, and `docs/project_progress.md`.

- [x] **Day 21:** Added `src/export_sql_evidence.py`, exported all 10 query CSVs to `reports/sql_outputs/` and formatted `reports/sql_query_evidence.md`.
- [x] **Days 22–26:** Built and executed Notebooks `05`–`09` (25/25 code cells executed, 0 errors), generating **15** 150-DPI PNG charts in `reports/figures/` and polishing markdown precision + NB08 axis formatting.
- [x] Re-validated all 9 notebooks (`nbformat` v4), `py_compile`, and **`18/18` pytest tests PASSED**.

- [x] **Days 27–28 (Prep):** Authored `src/export_powerbi_data.py`, exported 7 validated CSVs to `powerbi/exports/` (`diff = 0.000000` vs. SQLite), created `powerbi/dax_measures.dax` (42 measures), `powerbi/dashboard_design.md` (5-page star schema + assembly guide), `powerbi/reconciliation_checklist.md`, and updated `powerbi/README.md`.
- [x] **Day 29:** Authored `reports/business_insights.md` (7 verified findings) and `reports/recommendations.md` (5 prioritized recommendations + metrics).
- [x] **Day 30:** Authored `reports/final_report.md` (15 sections, <= 10-page equivalent) and `presentation/presentation_outline.md` (7 slides + speaker notes); updated `README.md`, `IMPLEMENTATION_PLAN.md`, `docs/kpi_dictionary.md`, `docs/data_dictionary.md`, and `docs/project_progress.md`.

## Final Project Status & Remaining Manual Steps

- **Complete locally:** Data ingestion, audit, cleaning, KPI layer, SQLite DB + 10 SQL CSV exports, Notebooks `01`–`09` (61/61 code cells, 0 errors), 15 PNG charts, 7 Power BI CSV exports, 42 DAX measures, reports, presentation outline, and README.
- **Pending manual steps (user action):**
  - [ ] Assemble & save `powerbi/dashboard.pbix` in Power BI Desktop per `powerbi/dashboard_design.md`, test DAX cards, and complete `powerbi/reconciliation_checklist.md`.
  - [ ] Optionally export Power BI page screenshots to embed in `README.md`.
  - [ ] Approve initial local Git commit and GitHub remote connection/push to `AP8113`.

## Issues & Decisions Log

| ID | Date | Issue / Decision | Impact / Resolution |
| :--- | :--- | :--- | :--- |
| D-01 | 2026-12-29 | PRD file on disk is `PRD_Retail_Sales_Customer_Performance_Analysis.md`. | Preserved untouched; `PRD.md` acts as canonical pointer. |
| D-02 | 2026-12-29 | `.venv` uses `--system-site-packages` from Anaconda Python 3.14.6. | Avoids duplicating binaries inside OneDrive sync. |
| D-04 | 2026-12-29 | Added `04_kpi_development.ipynb` (9 notebooks total vs. 8 in PRD example). | Matches Master Prompt specification and Day 20 milestone. |
| D-05 | 2026-12-29 | Raw/interim/processed data and `*.db` remain gitignored. | Protects storage size and respects companion CC BY-NC-SA 4.0 terms. |
| D-06 | 2026-12-29 | Selected **Olist Brazilian E-Commerce** from official `olist/work-at-olist-data` GitHub repo. | Real anonymized multi-table retail data; MIT repo license noted alongside Kaggle CC BY-NC-SA 4.0. |
| D-07 | 2026-12-29 | Primary KPI revenue basis = **delivered** merchandise `price` (BRL, excl. freight). | Non-delivered orders (2,453 items) and freight (R$ 2.20M) preserved separately for sensitivity & relational checks. |
| D-08 | 2026-12-29 | Derived IBGE 5-region (`customer_region`, `seller_region`) from Brazil's 27 UF state codes. | Supports clean regional comparisons alongside raw states/cities. |
| D-09 | 2026-12-29 | Preserved 10,225 repeated `(order_id, product_id, ...)` item lines in `order_items`. | Legitimate multi-unit purchases with distinct `order_item_id`; NOT duplicates. |
| D-10 | 2026-12-29 | Mapped 2 missing PT categories (`pc_gamer`, `portateis_cozinha_e_preparadores_de_alimentos`) and imputed null categories to `'unknown'`. | Upstream English typos (`home_confort`, `fashio_female_clothing`, `costruction_tools_*`) retained verbatim for benchmark fidelity. |
| I-01 | 2026-12-29 | Default `python` WindowsApps alias unavailable. | Use `.\.venv\Scripts\python.exe` for all project execution. |
| I-02 | 2026-12-29 | `reviews_cleaned.csv` contains embedded newlines in quoted comment messages. | Fixed integration test to count rows via `pd.read_csv()` rather than line count. |
| I-03 | 2026-12-29 | SQL comment line contained `;`, breaking naive test splitter. | Fixed `test_all_business_analysis_sql_queries_execute` to strip `--` comment lines before splitting on `;`. |
| I-04 | 2026-12-29 | 366 orders show payment vs. (price + freight) diff > R$ 0.01 (max R$ 336.93); 1 delivered order has no payment; 4 `shipping_limit_date` rows > 2019. | Documented transparently in `reports/data_quality_audit.md`; retained for downstream diagnostic review. |
