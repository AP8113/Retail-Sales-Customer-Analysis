# Power BI Dashboard Design Specification (Days 27–28)

**Project:** Retail Sales & Customer Performance Analysis (`AP8113`)  
**Dataset:** Olist Brazilian E-Commerce — Delivered Realized Sales (`BRL`, R$, `2016-09-15` to `2018-08-29`)  
**Target Workbook:** `powerbi/dashboard.pbix` *(**NOT yet created** — see honest status & manual assembly guide below)*  
**DAX Measures File:** [`dax_measures.dax`](./dax_measures.dax) (**42 measures**)  
**Exported CSVs:** `powerbi/exports/` (generated reproducibly via `.\.venv\Scripts\python.exe -m src.export_powerbi_data`)

---

## 1. Audience & Design Principles (PRD Section 9)

- **Primary Audience:** Business owner / senior management and sales manager.
- **Secondary Audience:** Category/inventory team, customer retention team, and logistics/regional managers.
- **Visual Hygiene:** Clear titles, explicit units (`BRL`, `R$`), sparse-month footnotes (`2016-09`, `2016-12`), zero unsupported metrics shown as `0`, and anonymized customer IDs only (`xxxxxxxx...`).

---

## 2. Five-Page Dashboard Architecture

### Page 1 — Executive Overview
- **Top KPI Cards (5 cards):** `[Total Revenue]` (`R$ 13.22M`) · `[Total Orders]` (`96,478`) · `[Average Order Value]` (`R$ 137.04`) · `[Total Units Sold]` (`110,197`) · `[Unique Customers]` (`93,358`)
- **Primary Visuals:**
  - *Line Chart:* Monthly Revenue Trend (`DimDate[year_month]` sorted by `DimDate[year_month_sort]` vs. `[Total Revenue]`)
  - *Horizontal Bar:* Revenue by Category — Top 10 (`DimProduct[category]` vs. `[Total Revenue]`, tooltip: `[Category Revenue Share %]`)
  - *Horizontal Bar:* Top 5 Products (`DimProduct[product_label]` vs. `[Total Revenue]`)
  - *Callout Text Box (Business Highlights):* 2017 scale-up -> 2018 plateau (`R$ 826k–978k/mo`), Nov 2017 Black Friday peak (`R$ 987.8k`), `3.00%` repeat rate, and `7.99%` reviewed late-delivery rate.

### Page 2 — Sales Performance
- **KPI Cards:** `[Total Revenue]` · `[MoM Revenue Growth %]` · `[YoY Revenue Growth %]` · `[Average Order Value]` · `[Average Items per Order]`
- **Primary Visuals:**
  - *Area / Line Chart:* Daily Revenue Trend (`DimDate[date_iso]` vs. `[Total Revenue]`, callout annotation for `2017-11-24` Black Friday `R$ 149.9k`)
  - *Combo Chart (Bar + Line):* Monthly Distinct Orders (`[Total Orders]`) & Monthly AOV (`[Average Order Value]`)
  - *Clustered Column Chart:* Quarterly Revenue (`DimDate[year_quarter]` vs. `[Total Revenue]`, tooltip `[QoQ Revenue Growth %]`, caveat for incomplete `2018Q3`)
  - *Bar Chart:* Weekday vs. Weekend Revenue (`DimDate[day_of_week_name]` vs. `[Total Revenue]`)
- **Comparison Period Note:** Valid YoY comparisons exist only for `2017Q1–2018Q1`, `2017Q2–2018Q2`, and full months `2017-01..2017-08` vs `2018-01..2018-08`.

### Page 3 — Product & Category Performance
- **KPI Cards:** `[Active Products]` (`32,216`) · `[Average Unit Price]` (`R$ 119.98`) · `[Total Units Sold]` (`110,197`)
- **Primary Visuals:**
  - *Pareto Combo Chart:* Top 20 Categories — Bars `[Total Revenue]` + Line `[Category Cumulative Revenue %]` (reference line at `80%`, crossed at Category #18 of 74)
  - *Scatter Plot:* Category Revenue vs. Units Sold (`X = [Total Units Sold]`, `Y = [Total Revenue]`, `Size = [Average Unit Price]`, `Legend/Detail = DimProduct[category]`)
  - *Horizontal Bar:* Top 15 Products by Revenue (`DimProduct[product_label]` vs. `[Total Revenue]`)
  - *Horizontal Bar:* Top 15 Products by Quantity (`DimProduct[product_label]` vs. `[Total Units Sold]`)
  - *Matrix Table:* Category drill-down (`[Total Revenue]`, `[Total Orders]`, `[Total Units Sold]`, `[Average Unit Price]`, `[Category Revenue Share %]`).

### Page 4 — Customer Performance *(Anonymized — No PII)*
- **KPI Cards:** `[Unique Customers]` (`93,358`) · `[Repeat Customers]` (`2,801`) · `[Repeat Customer Rate %]` (`3.00%`) · `[Orders per Customer]` (`1.03`) · `[Average Revenue per Customer]` (`R$ 141.62`)
- **Primary Visuals:**
  - *Clustered Bar:* Customer Spend Tier Distribution (`DimCustomer[spend_tier]` vs. `[Unique Customers]` & `[Total Revenue]`)
  - *100% / Clustered Bar:* One-Time vs. Repeat Share (`DimCustomer[customer_type]` vs. Customer Share vs. `[Repeat Customer Revenue Share %]`)
  - *Column Chart:* Orders per Customer Distribution (`DimCustomer[lifetime_orders]` vs. `[Unique Customers]`)
  - *Table:* Top 20 Customers by Total Spend (`DimCustomer[customer_id_masked]` — NEVER full hashes — `[Total Revenue]`, `[Total Orders]`, `[Average Order Value]`).
- **Context Note:** Call out that `29.55%` (`922 / 3,120`) of subsequent repeat orders occur `< 1 day` apart (same-day split checkouts), and dynamic DAX `[Repeat Customers]` recalculates under active slicers.

### Page 5 — Regional & Business Diagnostics
- **KPI Cards:** `[Freight % of Revenue]` (`16.66%`) · `[Inter-State Revenue Share %]` (`68.73%`) · `[Late Delivery Rate %]` (`8.11%` all delivered w/ date; `7.99%` reviewed) · `[Average Review Score]` (`4.16`)
- **Primary Visuals:**
  - *Horizontal Bar:* Regional Revenue by IBGE Region (`DimGeography[customer_region]` vs. `[Total Revenue]`)
  - *Shape/Filled Map or Bar:* State-Wise Revenue & Late Rate (`DimGeography[customer_state]` vs. `[Total Revenue]` / `[Late Delivery Rate %]`)
  - *Clustered Bar:* Freight-to-Price Ratio & Median Freight Ratio by Region (`[Freight % of Revenue]`, `[Median Freight Ratio]`)
  - *Column Chart:* On-Time vs. Late Average Review Score (`FactOrders[is_late_delivery]` vs. `[Average Review Score]`) — visually reinforces the `4.29` vs. `2.57` gap
  - *Summary Card:* Key Diagnostic Caveats (association ≠ causation; SP seller concentration `64.36%`) + Top 3 Prioritized Recommendations.

---

## 3. Star-Schema Data Model

```mermaid
erDiagram
    DimDate ||--o{ FactSales : "date_key -> order_date_key"
    DimProduct ||--o{ FactSales : "product_key"
    DimCustomer ||--o{ FactSales : "customer_key"
    DimGeography ||--o{ FactSales : "geography_key"
    DimDate ||--o{ FactOrders : "date_key -> order_date_key"
    DimCustomer ||--o{ FactOrders : "customer_key"
    DimGeography ||--o{ FactOrders : "geography_key"
```

### Table Inventory (`powerbi/exports/`)

| Table / CSV | Rows | Cols | Size (MB) | Grain | Primary Key | Notes |
| :--- | ---: | ---: | ---: | :--- | :--- | :--- |
| **`FactSales.csv`** | `110,197` | `20` | `16.51` | 1 delivered item unit (`quantity = 1`) | `sales_line_key` (natural: `order_id, order_item_id`) | Primary revenue/orders/units fact table |
| **`FactOrders.csv`** | `96,478` | `19` | `11.33` | 1 delivered order | `order_id` | Unbiased order-grain delivery & review diagnostics |
| **`DimDate.csv`** | `730` | `15` | `0.06` | 1 calendar day (`2016-09-01`–`2018-08-31`) | `date_key` (`YYYYMMDD`) | Mark as Date Table on `date_iso` (contiguous 2 yrs) |
| **`DimProduct.csv`** | `32,216` | `11` | `3.73` | 1 delivered SKU | `product_key` | English `category` + masked `product_label` |
| **`DimCustomer.csv`** | `93,358` | `12` | `9.22` | 1 person-level customer (`customer_unique_id`) | `customer_key` | Raw hash omitted; `customer_id_masked` only |
| **`DimGeography.csv`** | `4,272` | `5` | `0.15` | 1 unique `(region, state, city)` | `geography_key` | IBGE 5-region, 27 UF states, Brazil |
| `retail_sales_powerbi_flat.csv` | `110,197` | `29` | `28.84` | 1 delivered item unit | `(order_id, order_item_id)` | Standalone flat option for quick Excel/BI exploration (do NOT connect in star schema) |

### Relationships, Cardinality & Filter Direction

| From (1-Side) | To (Many-Side) | Join Column(s) | Cardinality | Cross-Filter Direction | Active? |
| :--- | :--- | :--- | :---: | :---: | :---: |
| `DimDate` | `FactSales` | `date_key` -> `order_date_key` | `1 : *` | Single (`DimDate` -> `FactSales`) | Yes |
| `DimProduct` | `FactSales` | `product_key` -> `product_key` | `1 : *` | Single (`DimProduct` -> `FactSales`) | Yes |
| `DimCustomer` | `FactSales` | `customer_key` -> `customer_key` | `1 : *` | Single (`DimCustomer` -> `FactSales`) | Yes |
| `DimGeography` | `FactSales` | `geography_key` -> `geography_key` | `1 : *` | Single (`DimGeography` -> `FactSales`) | Yes |
| `DimDate` | `FactOrders` | `date_key` -> `order_date_key` | `1 : *` | Single (`DimDate` -> `FactOrders`) | Yes |
| `DimCustomer` | `FactOrders` | `customer_key` -> `customer_key` | `1 : *` | Single (`DimCustomer` -> `FactOrders`) | Yes |
| `DimGeography` | `FactOrders` | `geography_key` -> `geography_key` | `1 : *` | Single (`DimGeography` -> `FactOrders`) | Yes |

*Design rule: Do NOT join `FactSales` directly to `FactOrders` — keep both as clean star-schema facts driven by shared dimensions to avoid ambiguous bidirectional filter paths.*

### Unsupported Dimension Limitations
- **No `DimSegment` (`customer_segment`):** Olist does not supply Consumer/Corporate/B2B labels — omitted per PRD Section 4.3.
- **No `product_name`:** `DimProduct[product_label]` displays `xxxxxxxx (category)` using the 8-char SKU prefix + English category.
- **No `DimSeller` table (intentional):** Seller attributes (`seller_id`, `seller_state`, `seller_region`) live directly on `FactSales` because only 3 regional fields are needed; can be normalized into `DimSeller` if future seller SLA dashboards are added.

---

## 4. Planned Global Slicers & Filters

| Slicer Field | Table / Column | Pages Synced | Notes |
| :--- | :--- | :--- | :--- |
| **Date Range** | `DimDate[date_iso]` / `year_quarter` / `year_month` | Pages 1–5 | Exclude `is_partial_month = 1` toggle optional |
| **Category** | `DimProduct[category]` | Pages 1–4 | Does NOT filter `FactOrders` (order grain mixes categories!) — disable interaction on Page 5 diagnostic cards |
| **Product** | `DimProduct[product_label]` | Page 3 (drill-through) | Searchable dropdown |
| **Region / State** | `DimGeography[customer_region]`, `[customer_state]` | Pages 1–5 | Hierarchy slicer |
| **Payment Type** | `FactSales[payment_type]` | Pages 1–2, 4 | Values: `credit_card`, `boleto`, `multiple`, `debit_card`, `voucher`, `unknown` (note: **does not** cross-filter `FactOrders` unless synced via `FactOrders[payment_type]` or field parameter) |
| **Customer Segment** | *Unavailable in Olist* | N/A | Documented limitation — omitted |

---

## 5. DAX Measures Reference

All **42 measures** are stored verbatim in [`dax_measures.dax`](./dax_measures.dax) grouped into:
1. **Core Executive KPIs (9):** `Total Revenue`, `Total Freight`, `Total Gross Value`, `Total Orders`, `Total Units Sold`, `Average Order Value`, `Average Gross Order Value`, `Average Items per Order`, `Freight % of Revenue`.
2. **Time Intelligence (10):** `Monthly Revenue`, `Previous Month Revenue`, `MoM Revenue Growth %`, `Previous Quarter Revenue`, `QoQ Revenue Growth %`, `Previous Year Revenue`, `YoY Revenue Growth %`, `Previous Period Orders`, `MoM Order Growth %`, `Cumulative Revenue`.
3. **Product & Category Pareto (5):** `Revenue Share %`, `Category Revenue Share %`, `Category Cumulative Revenue %`, `Average Unit Price`, `Active Products`.
4. **Customer & Dynamic Repeat (8):** `Unique Customers`, `Orders per Customer`, `Average Revenue per Customer`, `Repeat Customers`, `One-Time Customers`, `Repeat Customer Rate %`, `Repeat Customer Revenue`, `Repeat Customer Revenue Share %`.
5. **Regional, Freight & Diagnostics (10):** `Regional Revenue Share %`, `Inter-State Revenue Share %`, `Average Review Score`, `Reviewed Orders`, `Late Orders`, `Late Delivery Rate %`, `Median Delivery Days`, `Median Freight Ratio`, `Avg Review (On-Time)`, `Avg Review (Late)`.

---

## 6. Step-by-Step Power BI Desktop Assembly Guide (`dashboard.pbix`)

Power BI Desktop (`Microsoft.MicrosoftPowerBIDesktop 2.161.851.0`) is installed locally, but `.pbix` binary report files cannot be reliably generated programmatically without GUI/COM automation. Follow these steps (~25–35 minutes) to assemble and save **`powerbi/dashboard.pbix`**:

- [ ] **1. Open Power BI Desktop** -> `Get Data` -> `Text/CSV` -> import the **6 star-schema CSVs** from `powerbi/exports/` (`DimDate`, `DimProduct`, `DimCustomer`, `DimGeography`, `FactSales`, `FactOrders`). Do **not** import `retail_sales_powerbi_flat.csv` into the same model.
- [ ] **2. Power Query data-type check:** Confirm `date_key`/`order_date_key` = Whole Number, `date_iso`/`first_order_date`/`last_order_date` = Date, `revenue`/`freight_value`/`gross_value`/`unit_price`/`review_score`/`freight_ratio` = Decimal Number, `order_id`/`seller_id`/`customer_id_masked` = Text.
- [ ] **3. Mark Date Table:** Select `DimDate` -> Table Tools -> `Mark as date table` -> `date_iso`. Sort `year_month` by `year_month_sort`, `month_name` by `month_num`, and `day_of_week_name` by `day_of_week_num`.
- [ ] **4. Configure Relationships (Model View):** Disable auto-detect if needed and verify all 7 single-direction `1 : *` relationships match Section 3 above. Hide surrogate keys (`*_key`) from Report View.
- [ ] **5. Load DAX Measures:** Create blank table `_Measures` (`Enter Data` -> blank), paste measures from [`dax_measures.dax`](./dax_measures.dax), format currency as `R$ #,##0.00`, counts as `#,##0`, and percentages as `0.00%`.
- [ ] **6. Build Pages 1–5:** Follow Section 2 layouts, apply a consistent theme palette (e.g., Navy `#1F4E79`, Slate `#4F81BD`, Amber `#E67E22`, Alert Red `#D9534F`), and configure global slicers (`Sync Slicers`).
- [ ] **7. Reconcile & Screenshot:** Verify KPI cards against [`reconciliation_checklist.md`](./reconciliation_checklist.md), save as `powerbi/dashboard.pbix`, and export non-PII page screenshots to `powerbi/exports/` if desired for the portfolio README.
