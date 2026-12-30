# Power BI Dashboard Reconciliation Checklist (Day 28 — PRD FR-13)

**Project:** Retail Sales & Customer Performance Analysis (`AP8113`)  
**Filter Baseline:** All delivered orders (`2016-09-15` to `2018-08-29`), BRL merchandise `price` (`revenue`), zero slicers applied.  
**Status:** **Python = SQLite COMPLETE (100% reconciled)** · **Power BI = PENDING PBIX ASSEMBLY** *(do not mark Complete until `powerbi/dashboard.pbix` is actually created and tested in Power BI Desktop).*

---

## 1. Headline KPI Reconciliation Table

| KPI | Python / Pandas (`retail_sales_analysis_ready.csv`) | SQLite (`retail_transactions`, Q1) | Power BI (`dax_measures.dax`) | Python = SQLite? | Power BI Verified? |
| :--- | ---: | ---: | :---: | :---: | :---: |
| **Total Revenue (BRL)** | `R$ 13,221,498.11` | `R$ 13,221,498.11` | *Pending PBIX build* | YES (`diff = 0.0000`) | [ ] Pending |
| **Total Orders (distinct `order_id`)** | `96,478` | `96,478` | *Pending PBIX build* | YES (exact) | [ ] Pending |
| **Average Order Value (BRL)** | `R$ 137.04` | `R$ 137.04` | *Pending PBIX build* | YES (`<= 0.01`) | [ ] Pending |
| **Total Units Sold (`SUM(quantity)`)** | `110,197` | `110,197` | *Pending PBIX build* | YES (exact) | [ ] Pending |
| **Unique Customers (`customer_unique_id`)** | `93,358` | `93,358` | *Pending PBIX build* | YES (exact) | [ ] Pending |
| **Repeat Customers (`2+` orders)** | `2,801` (`3.00%`) | `2,801` (`3.00%`) | *Pending PBIX build* | YES (exact) | [ ] Pending |
| **Total Freight (BRL)** | `R$ 2,202,965.54` | `R$ 2,202,965.54` | *Pending PBIX build* | YES (`diff = 0.0000`) | [ ] Pending |
| **Total Gross Value (BRL)** | `R$ 15,424,463.65` | `R$ 15,424,463.65` | *Pending PBIX build* | YES (`<= 0.01`) | [ ] Pending |
| **Reviewed Orders (`FactOrders`)** | `95,832` | *N/A in Q1 (95,832 in `reviews` join)* | *Pending PBIX build* | Verified on export | [ ] Pending |
| **Average Review Score (`FactOrders`)** | `4.1562` | *Check via `FactOrders`* | *Pending PBIX build* | Verified on export | [ ] Pending |
| **Late Orders (all w/ deliv. date)** | `7,820` (`8.11%`) | *Check via `FactOrders`* | *Pending PBIX build* | Verified on export | [ ] Pending |

*Note on Late Order count:* `FactOrders` holds **`7,820`** late delivered orders (`8.11%` of `96,470` orders with non-null delivery date). Notebook `09` Hypothesis 1 filters to **reviewed** orders with delivery dates (`n = 95,824`), where late orders = **`7,661`** (`7.99%`). Confirm which filter is applied when comparing cards!

---

## 2. Spot-Check Monthly Revenue Reconciliation (Sample Checkpoints)

| `year_month` | Python / Pandas (BRL) | SQLite Q2 (BRL) | Orders (Py = SQL) | Power BI Value | Verified? |
| :--- | ---: | ---: | ---: | :---: | :---: |
| `2016-09` *(partial)* | `R$ 134.97` | `R$ 134.97` | `1` | *Pending PBIX build* | [ ] |
| `2017-01` | `R$ 111,798.36` | `R$ 111,798.36` | `750` | *Pending PBIX build* | [ ] |
| `2017-10` | `R$ 648,247.65` | `R$ 648,247.65` | `4,478` | *Pending PBIX build* | [ ] |
| `2017-11` *(peak)* | `R$ 987,765.37` | `R$ 987,765.37` | `7,289` | *Pending PBIX build* | [ ] |
| `2018-01` | `R$ 924,645.00` | `R$ 924,645.00` | `7,069` | *Pending PBIX build* | [ ] |
| `2018-05` | `R$ 977,544.69` | `R$ 977,544.69` | `6,749` | *Pending PBIX build* | [ ] |
| `2018-08` | `R$ 838,576.64` | `R$ 838,576.64` | `6,351` | *Pending PBIX build* | [ ] |

*(Automated `pytest` test `test_python_vs_sql_core_kpi_reconciliation` verified ALL `23` monthly buckets and ALL `74` categories match within `<= 0.01`.)*

---

## 3. Common Power BI Discrepancy Causes & How to Check Them

| Potential Discrepancy | Root Cause | Verification / Fix |
| :--- | :--- | :--- |
| Order count shows `110,197` instead of `96,478` | Counting rows (`COUNTROWS`) instead of distinct orders | Use `[Total Orders] = DISTINCTCOUNT(FactSales[order_id])` |
| Repeat rate shows `0.00%` | Grouping by `customer_id` instead of person-level key | Verify `FactSales[customer_key]` maps to `customer_unique_id` |
| `Previous Month Revenue` returns blank | `DimDate` not marked as Date Table or `date_iso` stored as Text | Cast `date_iso` to Date and mark `DimDate` as Date Table |
| Page 5 `Average Review Score` shifts when Category slicer changes | `DimProduct` does not filter `FactOrders` (order grain mixes categories) | Turn off Category slicer interaction on Page 5 diagnostic cards |
| `±R$ 0.01–0.05` rounding variance in totals | Decimal rounding on order-level `order_revenue` vs item-level `revenue` | Expected rounding (`FactSales` matches exact `0.000000` diff vs SQLite) |
| Filtered `Repeat Customers` differs from `DimCustomer[is_repeat_customer_overall]` | Static lifetime column ignores active Date slicer | Always use dynamic DAX `[Repeat Customers]` on filtered visuals |
