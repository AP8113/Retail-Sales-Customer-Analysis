# Prioritized Business Recommendations (Day 29 — PRD FR-14)

**Project:** Retail Sales & Customer Performance Analysis (`AP8113`)  
**Basis:** Directly traceable to verified findings in [`business_insights.md`](./business_insights.md).  
**Note:** Expected business benefits describe directional impact only — **no unverified ROI or percentage-lift promises are claimed.**

---

## Summary Matrix

| Rank | Priority | Recommendation | Linked Finding(s) | Primary Success Metric |
| :---: | :---: | :--- | :--- | :--- |
| **1** | **High** | Reduce `> 3-day` delivery delays & calibrate regional ETAs (focus on `Northeast` & `North`) | Finding 7 (`14.33%` NE late rate; score drops `4.29 -> 2.32` at 3–7d late) | Late-delivery rate (`<= 3d` / total late %), Mean review score |
| **2** | **High** | Recruit regional sellers & test cross-regional hubs outside São Paulo (`SP`) | Findings 5 & 6 (`64.36%` seller rev in SP; `100%` North & `98.5%` NE inter-state) | Inter-state order share %, Regional freight-to-price ratio |
| **3** | **High** | Launch multi-item bundling & post-purchase retention campaigns (beyond same-day splits) | Findings 1 & 4 (`3.00%` repeat rate; `29.55%` same-day gaps; `1.14` items/order) | True multi-occasion repeat rate (`> 7d` gap), Items per order |
| **4** | **Medium** | Prioritize peak-event operational readiness & bundling in Top 10–18 Pareto categories | Findings 2 & 3 (`18/74` cats = `80%` rev; Nov 2017 orders `+62.8%`, AOV `-6.4%`) | Peak-day on-time fulfillment %, Peak-event AOV |
| **5** | **Low** | Remediate catalog metadata & telemetry quality (`unknown` categories, `seller_city`, payment diffs) | Finding 3 & Data Audit (`1,537` uncategorized items / `R$ 170.7k`, `366` payment diffs) | % orders with valid category, Payment-match rate % |

---

## Detailed Action Plans

### Recommendation 1 — Delivery SLA Intervention & ETA Calibration (Priority: **High**)
- **Business Problem:** `7.99%` (`7,661`) of reviewed delivered orders arrive late, concentrated in `Northeast` (`14.33%`) and `North` (`9.80%`). Once orders slip **> 3 days** past the promised date, mean review scores collapse from `4.29` (on-time) to `2.32` (3–7 days late) and `1.71` (> 14 days late).
- **Proposed Action:**
  1. Flag carrier lanes and sellers driving the majority of `> 3-day` delays (starting with `Northeast` and `North` corridors).
  2. Set proactive customer notifications and automated recovery protocols when an order crosses the 2-day risk threshold.
  3. Recalibrate overly optimistic estimated delivery windows where historical transit data shows consistent slippage, so checkout promises remain realistic.
- **Supporting Evidence:** Finding 7 (`nb09_h1_delay_vs_review.png`), `08_regional_segment_analysis.ipynb` regional late rates.
- **Expected Business Benefit:** Lower 1-star review incidence, stronger customer trust, and improved repeat-purchase propensity in lagging regions.
- **Success Metric:** Overall late-delivery rate (target: downward trend from `7.99%` baseline), `Northeast` late rate (from `14.33%`), and % of orders arriving `> 3 days` late.
- **Measurement Method:** Monthly cohort tracking in Power BI (`FactOrders[is_late_delivery]`, `[Late Delivery Rate %]`, `[Average Review Score]`) paired with `Mann-Whitney` / pre-post comparisons across treated vs. untreated lanes.

### Recommendation 2 — De-Concentrate Seller Supply Beyond São Paulo (Priority: **High**)
- **Business Problem:** `SP` sellers alone account for **`64.36%`** of merchandise revenue (`1,769` sellers). As a result, **`100.0%` of North** and **`98.5%` of Northeast** orders cross state lines, pushing median freight ratios to **`0.357` (`North`)** and **`0.315` (`Northeast`)** vs. **`0.206` (`Southeast`)**, alongside average inter-state transit of **`15.05` days** vs. **`7.93` days** intra-state.
- **Proposed Action:**
  1. Target seller onboarding incentives (e.g., temporary commission or fulfillment credits) in high-demand regional capitals such as `salvador`, `brasilia`, `recife`, `fortaleza`, `porto alegre`, and `curitiba`.
  2. Evaluate regional cross-docking or consolidated freight partnerships for top-selling lightweight categories (`health_beauty`, `watches_gifts`, `computers_accessories`).
- **Supporting Evidence:** Findings 5 & 6 (`nb08_supply_vs_demand_states.png`, `nb08_regional_revenue_and_freight.png`, `nb09_h2_freight_ratio_by_region.png`).
- **Expected Business Benefit:** Shorter delivery lead times, lower relative freight fees outside the Southeast, and improved conversion potential on `< R$ 100` orders in North/Northeast markets.
- **Success Metric:** Intra-state share of orders in `Northeast`/`South`/`Central-West`/`North`, regional `Median Freight Ratio`, and regional order volume.
- **Measurement Method:** Quarterly tracking via `DimGeography` & `FactSales[is_interstate]` in Power BI plus SQL Query Q8. *(Evaluate seller-recruitment cost vs. freight savings outside this dataset before scaling.)*

### Recommendation 3 — Lifecycle Retention & Checkout Bundling Program (Priority: **High**)
- **Business Problem:** Only **`3.00%`** of customers place 2+ delivered orders — and **`29.55%`** of those repeat orders occur `< 1 day` apart (split checkouts/forgotten add-ons rather than habitual returns). Meanwhile, `2018` monthly revenue plateaued around `R$ 902k/mo`, and average items/order is just **`1.14`**.
- **Proposed Action:**
  1. Add cart-level cross-sell/add-on prompts and free-shipping thresholds to consolidate same-day split orders into larger single baskets (lifting `items/order` and spreading freight cost).
  2. Run timed email/app remarketing at **day 15–45** post-delivery (aligned with the observed `29.5-day` median repeat interval) starting with repeat-prone categories like `health_beauty`, `bed_bath_table`, and `pet_shop`.
  3. Separate `same-day (< 24h)` follow-ups from `true multi-occasion (> 7d)` repeats in KPI reporting so retention dashboards are never inflated.
- **Supporting Evidence:** Findings 1 & 4 (`nb07_customer_spend_and_repeat.png`, `nb07_repeat_order_gaps.png`).
- **Expected Business Benefit:** Higher customer lifetime value, lower reliance on pure paid acquisition to break past the 2018 plateau, and better unit economics per shipment.
- **Success Metric:** `> 7-day` repeat-customer rate (90-day cohort window), `Average Items per Order` (baseline `1.14`), and `Average Revenue per Customer` (baseline `R$ 141.62`).
- **Measurement Method:** Controlled A/B test on post-delivery remarketing & cart-bundle offers measured in 60/90-day customer cohorts.

### Recommendation 4 — Focus Peak-Event Capacity & Bundling on Top Pareto Categories (Priority: **Medium**)
- **Business Problem:** **`18` of `74` categories (`24.3%`)** generate **80%+** of revenue (Top 10 = `62.43%`). During the `2017-11` Black Friday spike, order volume jumped **`+62.77%`**, straining fulfillment while mean AOV dipped **`-6.39%`**.
- **Proposed Action:**
  1. Pre-stage inventory alerts and carrier capacity for the Top 10–18 categories (especially `bed_bath_table`, `furniture_decor`, `health_beauty`, `toys`, `housewares`, which gained the largest share in Nov 2017).
  2. Offer multi-unit or complementary-category bundles during peak promotional windows to defend AOV alongside order volume.
  3. Review low-turn SKUs (`17,716` single-sale SKUs, `54.99%` of catalog) periodically to reduce catalog clutter without removing niche profitable items blindly.
- **Supporting Evidence:** Findings 2 & 3 (`nb06_category_pareto_top20.png`, `nb05_daily_revenue_trend.png`).
- **Expected Business Benefit:** Stronger peak-event fulfillment reliability and better revenue per promotional order.
- **Success Metric:** Peak-week on-time delivery rate %, peak-period AOV vs. prior non-event month, and Top-18 category revenue share / stockout rate (when stock data is connected).
- **Measurement Method:** Event-period vs. baseline dashboard comparison in Power BI Page 2 & Page 3.

### Recommendation 5 — Catalog Taxonomy & Payment-Reconciliation Governance (Priority: **Low**)
- **Business Problem:** `1,537` delivered item lines (**`R$ 170,726.63`**, `1.29%`) lack a raw category (`unknown`); `seller_city` required `31` ad-hoc cleanups (including an email string); `products` contains typo column names and `4` zero-weight SKUs; `366` orders show payment vs. `(price + freight)` diffs > `R$ 0.01`, plus `1` delivered order with zero payment rows.
- **Proposed Action:**
  1. Require mandatory standardized product category and positive shipping weight fields during seller SKU onboarding.
  2. Validate `seller_city` / CEP prefixes against an official Brazilian IBGE/Correios lookup at ingestion.
  3. Reconcile the `366` payment-mismatch orders and `not_defined` payment rows against upstream gateway logs.
- **Supporting Evidence:** [`reports/data_quality_audit.md`](./data_quality_audit.md), `notebooks/02_data_quality_audit.ipynb`.
- **Expected Business Benefit:** Cleaner search/filter discovery, accurate freight quoting, and reliable financial reconciliation.
- **Success Metric:** % of delivered items mapped to valid categories (from `98.61%` toward `100%`), % of orders matching payment within `R$ 0.01` (from `99.63%`).
- **Measurement Method:** Automated ingestion validation rules (`pytest` / dbt / SQL checks) executed on every pipeline refresh.

---

## Follow-Up Data Needed Beyond This Dataset

To convert directional recommendations into ROI-ranked investments, future phases should ingest:
1. **Product cost / seller commission rates** (to measure profit and gross margin per category/SKU).
2. **Marketing spend, discounts, and traffic/funnel events** (to measure CAC, promo ROI, and cart abandonment).
3. **Explicit return/refund records** (distinct from `canceled`/`unavailable` statuses).
4. **Inventory/stockout logs and carrier cost contracts** (to separate freight pricing from carrier cost).
