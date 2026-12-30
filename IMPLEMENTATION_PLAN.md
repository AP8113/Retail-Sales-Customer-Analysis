# Implementation Plan

**Project:** Retail Sales & Customer Performance Analysis (Phase 2 — Project 1)  
**Primary Source of Truth:** [`PRD.md`](./PRD.md) -> [`PRD_Retail_Sales_Customer_Performance_Analysis.md`](./PRD_Retail_Sales_Customer_Performance_Analysis.md)  
**Selected Dataset:** Olist Brazilian E-Commerce Public Dataset (9 CSVs in `data/raw/`)  
**Planned Duration:** 15 days (Days 16–30)  
**Current Status:** **Days 16–30 Documentation, Analytics, SQL & Power BI Prep COMPLETE** — only manual `powerbi/dashboard.pbix` assembly, PBIX card reconciliation, and GitHub connection remain (pending user approval)

---

## 1. Project Objectives

Transform the real, documented Olist Brazilian E-Commerce transaction dataset into a trusted, reproducible end-to-end analytics solution covering:

1. Data ingestion, preservation, and source/license documentation.
2. Data-quality auditing and reproducible, non-destructive cleaning.
3. Standardized KPI definitions reconciled across **Python/Pandas**, **SQLite**, and **Power BI**.
4. Descriptive analysis across sales trends, products/categories, customers, and Brazilian regions/states.
5. Diagnostic investigation and statistical hypothesis testing (distinguishing association from causation).
6. Interactive Power BI stakeholder dashboard with documented validation.
7. Evidence-based insights, prioritized recommendations, a final report (<= 10 pages), a presentation (5–7 slides), and a GitHub-ready portfolio repository (`AP8113`).

---

## 2. Development Phases

| Phase | Scope | Days | Status | Gate / Exit Criteria |
| :--- | :--- | :---: | :---: | :--- |
| **Phase 0 — Initialization & Architecture** | Workspace audit, repo structure, `.venv`, `src/` scaffolding, SQL templates, docs, unit tests, local Git (`main`) | Pre-Day 16 / Day 16 | **Done** | Architecture validated, local branch renamed to `main` |
| **Phase 1 — Scoping & Data Understanding** | Select Olist, download 9 raw CSVs unchanged, execute Notebook `01`, complete `data/README.md` & `docs/data_dictionary.md` | Days 16–17 | **Done** | Source metadata, byte verification & schema dictionary signed off |
| **Phase 2 — Audit, Cleaning & KPI Layer** | Execute Notebooks `02`–`04`, export cleaned & analysis-ready CSVs, write `reports/data_quality_audit.md` & `docs/kpi_dictionary.md` | Days 18–20 | **Done** | Reproducible pipeline, before/after reconciliation, 0 unexplained drops |
| **Phase 3 — SQL Layer** | Align `sql/schema.sql`, build `retail_sales.db`, validate 10 queries & export `reports/sql_query_evidence.md` + CSVs | Day 21 | **Done** | 0 FK violations, Python = SQL exact match (`<= 0.01`), 10 CSV exports |
| **Phase 4 — Exploratory & Diagnostic Analysis** | Trends, product/category, customer, regional/state, and hypothesis testing (3 tests) | Days 22–26 | **Done** | Notebooks `05`–`09` executed with 15 charts, observations & caveats |
| **Phase 5 — Power BI Dashboard & Validation** | 5-page wireframe, star-schema CSV exports, 42 DAX measures, reconciliation checklist (manual `.pbix` build pending) | Days 27–28 | **Prep Done** | Manual `.pbix` assembly & PBIX card check pending |
| **Phase 6 — Synthesis & Final Handover** | Business insights (7), recommendations (5), final report (15 sections, <=10 pages), 7-slide outline, README & GitHub review | Days 29–30 | **Done** *(push pending approval)* | All written deliverables reviewed & GitHub prep ready |

---

## 3. Day 16–30 Mapping (Aligned with PRD Section 12)

| Day | Focus | Primary Artifact(s) | Status |
| :---: | :--- | :--- | :---: |
| **16** | Kickoff & problem definition | `PRD_Retail_Sales_Customer_Performance_Analysis.md`, `IMPLEMENTATION_PLAN.md` | Done |
| **17** | Dataset collection & understanding | 9 Olist CSVs in `data/raw/`, `notebooks/01_data_understanding.ipynb`, `data/README.md`, `docs/data_dictionary.md` | **Done** |
| **18** | Data-quality audit | `notebooks/02_data_quality_audit.ipynb`, `reports/data_quality_audit.md` | **Done** |
| **19** | Cleaning & preprocessing | `notebooks/03_data_cleaning.ipynb`, cleaned CSVs in `data/interim/` & `data/processed/` | **Done** |
| **20** | KPI & feature creation | `notebooks/04_kpi_development.ipynb`, `docs/kpi_dictionary.md`, `retail_sales_analysis_ready.csv` | **Done** |
| **21** | SQL development | `data/processed/retail_sales.db`, `src/build_sqlite_db.py`, `src/export_sql_evidence.py`, `reports/sql_query_evidence.md`, `reports/sql_outputs/` | **Done** |
| **22** | Sales trend analysis | `notebooks/05_sales_trend_analysis.ipynb`, 4 charts in `reports/figures/` | **Done** |
| **23** | Product/category analysis | `notebooks/06_product_category_analysis.ipynb`, 3 charts in `reports/figures/` | **Done** |
| **24** | Customer analysis | `notebooks/07_customer_performance_analysis.ipynb`, 2 charts in `reports/figures/` | **Done** |
| **25** | Regional/state analysis | `notebooks/08_regional_segment_analysis.ipynb`, 3 charts in `reports/figures/` | **Done** |
| **26** | Diagnostic analysis | `notebooks/09_diagnostic_analysis.ipynb`, 3 charts in `reports/figures/` | **Done** |
| **27** | Dashboard planning | `powerbi/dashboard_design.md`, `powerbi/dax_measures.dax` (42 measures), `powerbi/exports/` (7 CSVs) | **Done** |
| **28** | Dashboard build & validation | `powerbi/reconciliation_checklist.md` (manual `powerbi/dashboard.pbix` build pending) | **Prep Done** |
| **29** | Insights & recommendations | `reports/business_insights.md` (7 findings), `reports/recommendations.md` (5 actions) | **Done** |
| **30** | Finalization & handover | `reports/final_report.md`, `presentation/presentation_outline.md` (7 slides), `README.md` | **Done** |

---

## 4. Technical Milestones

1. **M1 — Initialization Sign-Off:** Done (folder structure, `.venv`, `src/`, SQL templates, local Git `main`).
2. **M2 — Data Readiness:** **Done** (Olist 9 CSVs downloaded, byte-verified, schema/grain documented).
3. **M3 — Clean & Trusted Dataset:** **Done** (audit completed, cleaning reproducible, before/after deltas explained).
4. **M4 — Cross-Tool SQL Reconciliation:** **Done** (SQLite built, 0 FK violations, all 10 queries run, Pandas = SQLite exact match within `<= 0.01`).
5. **M5 — Analytical Coverage:** **Done** (Notebooks `05`–`09` executed, 15 PNG charts, 3 hypothesis tests).
6. **M6 — Dashboard Reconciliation:** Prep Done (Power BI CSVs, 42 DAX measures & checklist ready; `.pbix` visual verification pending manual Desktop build).
7. **M7 — Portfolio-Ready Release:** **Done locally** (final report, 7-slide outline, README & `.gitignore` ready; GitHub commit/push pending approval).

---

## 5. Final Deliverables Checklist (PRD Section 13)

- [x] Original raw dataset (`data/raw/`, gitignored — 9 Olist CSVs)
- [x] Cleaned dataset & analysis-ready dataset (`data/processed/`)
- [x] Dataset source documentation (`data/README.md`)
- [x] Complete data dictionary (`docs/data_dictionary.md`)
- [x] Data-quality audit report (`reports/data_quality_audit.md`)
- [x] Reproducible cleaning notebook (`notebooks/03_data_cleaning.ipynb`)
- [x] KPI dictionary & feature development (`notebooks/04_kpi_development.ipynb`, `docs/kpi_dictionary.md`)
- [x] SQLite database & SQL query files (`data/processed/retail_sales.db`, `sql/`)
- [x] SQL query-result evidence (`reports/sql_query_evidence.md` + `reports/sql_outputs/q01..q10.csv`)
- [x] Analytical & diagnostic notebooks (`notebooks/05`–`09`, 15 PNG charts in `reports/figures/`)
- [ ] Power BI `.pbix` report & PBIX card reconciliation *(design, 42 DAX measures, 7 CSV exports & checklist DONE; manual Desktop build pending)*
- [x] Business insights & recommendations (`reports/business_insights.md`, `reports/recommendations.md`)
- [x] Final report, <= 10 pages equivalent (`reports/final_report.md`)
- [x] Final presentation outline, 7 slides (`presentation/presentation_outline.md`)
- [x] Portfolio-ready `README.md` *(GitHub `AP8113` commit/push pending user approval)*
