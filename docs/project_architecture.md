# Project Architecture

## 1. System Architecture Overview

```mermaid
flowchart LR
    RAW["data/raw/ (Immutable Source)"] --> NB1["01 Understanding & 02 Audit"]
    NB1 --> NB3["03 Cleaning (src/data_cleaning.py)"]
    NB3 --> INT["data/interim/ (Optional Snapshots)"]
    INT --> NB4["04 KPI Development (src/kpi_calculations.py)"]
    NB3 --> NB4
    NB4 --> PROC["data/processed/ (Clean Dataset)"]
    PROC --> SQL["SQLite DB & sql/*.sql"]
    PROC --> NB5["05–09 Analysis & Diagnostics"]
    SQL --> PBI["Power BI Desktop (powerbi/)"]
    NB5 --> PBI
    NB5 --> REP["reports/ & presentation/"]
    PBI --> RECON["Cross-Tool KPI Reconciliation"]
    SQL --> RECON
    NB4 --> RECON
```

## 2. Data Flow & Immutability Rules

1. **Raw Layer (`data/raw/`):** Read-only source files. `src.data_loader.save_dataframe()` programmatically refuses to write inside `data/raw/` to prevent accidental overwrites.
2. **Interim Layer (`data/interim/`):** Optional working snapshots produced during auditing or intermediate cleaning.
3. **Processed Layer (`data/processed/`):** Cleaned, validated, analysis-ready dataset plus the local SQLite database (`retail_sales.db`).
4. **Analytical & SQL Layer (`notebooks/`, `sql/`, `src/`):** Shared Python helpers drive notebooks and unit tests; SQL scripts independently aggregate the same cleaned dataset for cross-tool validation.
5. **Presentation Layer (`powerbi/`, `reports/`, `presentation/`):** Stakeholder-facing dashboards, written reports, and slides built strictly from reconciled figures and anonymized/aggregated customer data.

## 3. Folder Responsibilities

| Folder / File | Responsibility |
| :--- | :--- |
| `PRD.md` / `PRD_Retail_Sales_Customer_Performance_Analysis.md` | Authoritative project scope, requirements, KPIs, and Day 16–30 schedule |
| `IMPLEMENTATION_PLAN.md` | Phased execution roadmap, milestones, testing strategy, deliverables checklist |
| `src/config.py` | Relative path resolution (`PROJECT_ROOT`), optional `.env` overrides |
| `src/data_loader.py` | Format-agnostic loading (CSV/TSV/Excel/Parquet/JSON) and guarded saving |
| `src/data_cleaning.py` | Pure, non-destructive column, text, date, numeric, duplicate & diff helpers |
| `src/data_validation.py` | Read-only quality audits (missing, duplicates, dates, anomalies, casing, reconciliation) |
| `src/kpi_calculations.py` | Core KPI definitions enforcing distinct-order grain and safe division |
| `src/visualization.py` | Reusable Matplotlib/Seaborn styling and export helpers |
| `sql/` | SQLite schema DDL, loading guide, and business query templates |
| `notebooks/` | Sequenced, reproducible analytical workflow (`01` through `09`) |
| `tests/` | Automated Pytest verification of validation and KPI helper logic |
| `powerbi/` | Dashboard design specification, wireframe, future `.pbix`, and export directory |
| `reports/` & `presentation/` | Structured markdown templates for audit, insights, recommendations, final report, and slides |
| `docs/` | Architecture, expected data dictionary, and live progress log |

## 4. Notable Structural Decisions

- **Preserving original PRD filename:** `PRD_Retail_Sales_Customer_Performance_Analysis.md` already existed in the workspace. It was preserved unmodified, with a lightweight `PRD.md` pointer at the root to satisfy the requested layout without duplicating 36 KB of text.
- **9 notebooks vs. 8 in PRD example:** The initialization blueprint adds `04_kpi_development.ipynb` as a dedicated step aligned with PRD Day 20 (KPI & feature creation), shifting Trend through Diagnostic analysis to `05`–`09`.
- **Virtual environment & Anaconda:** Because the system `python` PATH alias currently points to a missing Python 3.13 install, `.venv` was built with `--system-site-packages` from the installed Anaconda Python 3.14.6 runtime, enabling full offline reproducibility without duplicating large binaries inside OneDrive.
- **Local-only dataset storage:** `data/raw/`, `data/interim/`, `data/processed/`, `*.db`, and `powerbi/exports/*` are excluded from Git by default until dataset licensing and PII privacy checks are complete.
