# Power BI Dashboard Directory

**Status:** **Design specification, DAX measures, star-schema CSV exports, and reconciliation checklist are COMPLETE.**  
**Binary `.pbix` status:** `dashboard.pbix` has **NOT** been created yet (see honest note below).

## Environment Check

- **Power BI Desktop:** Installed on this Windows machine (`Microsoft.MicrosoftPowerBIDesktop 2.161.851.0`).
- **Why no `.pbix` yet:** Binary `.pbix` report layouts cannot be authored headlessly without Power BI Desktop UI/COM interaction. All clean inputs and instructions are ready for rapid manual assembly (~25–35 minutes).

## Artifacts in This Folder

| File / Folder | Purpose | Status |
| :--- | :--- | :---: |
| [`dashboard_design.md`](./dashboard_design.md) | 5-page layout, star-schema model, cardinality/filter rules, slicers & step-by-step desktop guide | Complete |
| [`dax_measures.dax`](./dax_measures.dax) | **42 DAX measures** matching actual exported column names | Complete |
| [`reconciliation_checklist.md`](./reconciliation_checklist.md) | Python vs. SQLite (verified) vs. Power BI (pending PBIX build) checklist | Ready |
| `exports/` | 6 star-schema CSVs + `retail_sales_powerbi_flat.csv` (reproducible via `python -m src.export_powerbi_data`; gitignored) | Exported & validated |
| `dashboard.pbix` | Final interactive Power BI workbook | **Pending manual assembly** |

## Quick Regeneration Command

```powershell
.\.venv\Scripts\python.exe -m src.export_powerbi_data
```

Never claim Power BI reconciliation is complete until the measures in `dashboard.pbix` are executed and checked against [`reconciliation_checklist.md`](./reconciliation_checklist.md).
