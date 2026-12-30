# Product Requirements Document (PRD)

## Retail Sales & Customer Performance Analysis

**Project type:** End-to-end Data Analytics portfolio / internship
project\
**Project phase:** Phase 2 --- Project 1\
**Planned duration:** 15 days (Days 16--30)\
**Version:** 1.0\
**Status:** Initial project specification

------------------------------------------------------------------------

## 1. Project Overview

### 1.1 Project objective

Analyze retail sales and customer data to identify sales trends,
high-performing products, customer purchasing patterns, regional or
segment differences, and business improvement opportunities.

The project will demonstrate an end-to-end analytical workflow:
collecting and understanding data, auditing data quality, cleaning and
preprocessing, defining KPIs, querying data with SQL, performing
exploratory and diagnostic analysis, building an interactive Power BI
dashboard, and communicating findings through a report and presentation.

### 1.2 Business context

A retail business needs a reliable view of its sales performance.
Business stakeholders may want to understand:

-   How revenue and order volume change over time.
-   Which products and categories contribute most and least to revenue.
-   How frequently customers purchase and how much they spend.
-   Whether performance differs by region, city, market, or customer
    segment.
-   Which observed patterns deserve further investigation.
-   What practical actions could improve business performance.

The analysis must distinguish facts supported by the dataset from
assumptions or possible explanations.

### 1.3 Intended audience and stakeholders

  -----------------------------------------------------------------------
  Stakeholder                         Primary need
  ----------------------------------- -----------------------------------
  Business owner / senior management  Overall performance and prioritized
                                      recommendations

  Sales manager                       Sales trends, product performance,
                                      and regional comparisons

  Marketing or customer team          Customer purchasing patterns and
                                      repeat-customer indicators, where
                                      supported

  Inventory / category team           Product volume and revenue
                                      contribution

  Data analyst / project mentor       Reproducible methodology, validated
                                      metrics, and clear documentation
  -----------------------------------------------------------------------

------------------------------------------------------------------------

## 2. Problem Statement

The retail business has transaction data but needs a structured and
trustworthy analysis to understand sales performance and customer
purchasing behaviour. The project will transform the available raw data
into a documented, quality-checked, analysis-ready dataset, then use
Python, SQL, Excel, and Power BI to answer prioritized business
questions and provide evidence-based recommendations.

The project will not claim to explain causation unless the available
data and analysis genuinely support such a conclusion.

------------------------------------------------------------------------

## 3. Goals and Success Criteria

### 3.1 Goals

1.  Understand the structure, coverage, and limitations of the supplied
    or selected retail dataset.
2.  Identify and document missing values, duplicates, invalid data
    types, invalid dates, and unusual numeric values.
3.  Produce a reproducible cleaning workflow and a cleaned dataset.
4.  Define consistent KPI formulas that can be reconciled across Python,
    SQL, and Power BI.
5.  Analyze sales trends, product/category performance, customer
    performance, and regional or segment performance where fields are
    available.
6.  Investigate selected patterns using diagnostic analysis and
    hypothesis testing.
7.  Build an interactive Power BI dashboard for business stakeholders.
8.  Validate dashboard metrics against Python and SQL outputs.
9.  Deliver concise business recommendations supported by evidence.
10. Prepare professional project documentation, a report, a
    presentation, and a GitHub-ready repository.

### 3.2 Definition of success

The project is considered complete when:

-   The dataset source and usage conditions are documented.
-   The raw data is preserved unchanged.
-   A data dictionary and data-quality audit are available.
-   Cleaning steps are documented and reproducible.
-   KPI definitions and formulas are documented.
-   SQL queries run successfully against the prepared database.
-   Required analytical questions are answered where the dataset
    supports them.
-   Dashboard metrics are reconciled with Python/SQL results.
-   Findings and recommendations are supported by figures, tables, or
    query outputs.
-   The final report is no more than 10 pages.
-   The final presentation contains 5--7 slides.
-   The README explains the project, setup, workflow, and deliverables.

------------------------------------------------------------------------

## 4. Scope

### 4.1 In scope

-   Retail dataset collection and source documentation.
-   Dataset structure inspection and data dictionary creation.
-   Data-quality audit.
-   Data cleaning and preprocessing.
-   KPI definition and feature creation.
-   SQLite or PostgreSQL database setup.
-   SQL query development.
-   Sales trend analysis.
-   Product and category performance analysis.
-   Customer performance analysis.
-   Regional or segment analysis, depending on available fields.
-   Diagnostic analysis and hypothesis testing.
-   Power BI dashboard planning, development, and validation.
-   Business insights and recommendations.
-   Final report, presentation, README, and repository preparation.

### 4.2 Out of scope

Unless the dataset and project requirements are expanded, the project
will not include:

-   Production deployment or a live retail data pipeline.
-   Real-time streaming analytics.
-   Predictive sales forecasting or machine-learning models.
-   Customer-level identity enrichment or sensitive personal profiling.
-   Causal claims that cannot be established from the available data.
-   Profit, margin, or return calculations without reliable supporting
    fields.
-   Operational changes to a real retailer's systems.

### 4.3 Dataset-dependent scope

Some analyses are conditional on available columns. For example:

-   Regional analysis requires a region, city, market, or comparable
    field.
-   Customer analysis requires a customer identifier or suitable
    customer grouping field.
-   Repeat-customer analysis requires customer identifiers and
    sufficient transaction history.
-   Profit and margin analysis requires reliable cost/profit
    information.
-   Returns analysis requires reliable return indicators or return
    transactions.

If a field is unavailable, document the limitation and omit the
unsupported metric rather than fabricating or estimating it without an
explicitly approved method.

------------------------------------------------------------------------

## 5. Business Questions

Select and prioritize 5--8 questions based on the actual dataset. The
following candidate questions form the initial question bank:

1.  How does revenue change by day, month, or quarter?
2.  How do order counts change over the same periods?
3.  Which products generate the highest and lowest revenue?
4.  Which categories contribute most to total revenue and units sold?
5.  Which customers have the highest purchase totals and order counts?
6.  What share or count of customers can be identified as repeat
    customers, if the data supports this?
7.  Which regions, cities, markets, or customer segments perform better
    or worse?
8.  What factors or characteristics are associated with an observed
    high- or low-sales period?

For each selected question, document the required fields, calculation
method, output, and any limitations.

------------------------------------------------------------------------

## 6. Data Requirements

### 6.1 Dataset sourcing

The dataset may be public or mentor-provided. Record:

-   Dataset name and source URL or provider.
-   Download or access date.
-   License, usage conditions, and attribution requirements.
-   File format and original filename.
-   Date range covered.
-   Known limitations or caveats.

Preserve the original source file. Perform transformations on a working
copy.

### 6.2 Expected fields

The exact schema depends on the selected dataset. Inspect and document
the fields that exist. Common expected fields may include:

  -----------------------------------------------------------------------
  Field                   Purpose                 Required?
  ----------------------- ----------------------- -----------------------
  Order ID                Identify orders         Preferred

  Customer ID             Group transactions by   Required for
                          customer                customer-level analysis

  Product / Product ID    Product analysis        Preferred

  Category                Category comparisons    Optional

  Quantity                Units sold              Preferred

  Unit price / Sales      Revenue calculation     Required for revenue
  amount                                          analysis

  Order date              Time-based analysis     Required for trend
                                                  analysis

  Region / City / Market  Geographic comparison   Optional

  Customer segment        Segment comparison      Optional

  Cost / Profit           Profit and margin       Optional; only use if
                          analysis                reliable

  Return indicator        Return analysis         Optional
  -----------------------------------------------------------------------

Do not assume that a field exists until the dataset has been inspected.

### 6.3 Data dictionary

Create a data dictionary containing:

-   Column name.
-   Business meaning.
-   Data type.
-   Example or allowed values.
-   Missing-value count or percentage.
-   Cleaning or transformation notes.
-   Whether the field is used in a KPI or analysis.

### 6.4 Privacy

Avoid exposing personal customer details in screenshots, reports,
presentations, or public repositories. Use aggregated customer analysis
and anonymize or omit direct identifiers where appropriate. Do not
publish confidential or restricted mentor-provided data.

------------------------------------------------------------------------

## 7. KPI and Metric Requirements

All KPI definitions must be documented and used consistently across
Python, SQL, and Power BI.

  -----------------------------------------------------------------------
  KPI                     Initial definition      Notes
  ----------------------- ----------------------- -----------------------
  Total revenue           Sum of the dataset's    Confirm whether sales
                          valid sales/revenue     amount is already
                          amount                  line-level revenue

  Number of orders        Count of distinct valid Use distinct orders,
                          Order IDs               not raw transaction
                                                  rows

  Average order value     Total revenue ÷ number  Define treatment of
  (AOV)                   of distinct orders      cancelled/returned
                                                  orders if present

  Total units sold        Sum of valid quantity   Document treatment of
                          values                  negative quantities

  Revenue by product      Sum of valid revenue    Requires product field
                          grouped by product      

  Revenue by category     Sum of valid revenue    Requires category field
                          grouped by category     

  Monthly revenue         Sum of valid revenue    Derive month from valid
                          grouped by calendar     order date
                          month                   

  Quarterly revenue       Sum of valid revenue    Derive quarter from
                          grouped by calendar     valid order date
                          quarter                 

  Customer purchase total Sum of valid revenue    Requires customer
                          grouped by customer     identifier

  Customer order count    Count of distinct       Requires customer
                          orders grouped by       identifier and order ID
                          customer                

  Customer AOV            Customer revenue ÷      State the aggregation
                          customer's distinct     level
                          order count             
  -----------------------------------------------------------------------

**Important:** Confirm the dataset's transaction grain before
calculating metrics. If one row represents an order line, a count of
rows is not the same as a count of orders.

Profit, margin, and returns must only be calculated when sufficient
reliable fields are available.

------------------------------------------------------------------------

## 8. Functional Requirements

### FR-01: Dataset ingestion and preservation

-   Obtain a suitable public or mentor-provided dataset.
-   Preserve the original file without modifying it.
-   Create a working copy for analysis.
-   Record source and usage information.
-   Support the actual source format, such as CSV or Excel, after
    inspection.

**Acceptance criteria:** The repository clearly separates raw and
processed data, and the dataset source is documented.

### FR-02: Dataset understanding

-   Inspect row and column counts.
-   Inspect column names and data types.
-   Review sample records and summary statistics.
-   Determine date coverage.
-   Identify candidate fields for orders, customers, products,
    quantities, prices, and dates.
-   Create a data dictionary.

**Acceptance criteria:** A data dictionary and dataset overview are
available.

### FR-03: Data-quality audit

-   Measure missing values.
-   Identify duplicate rows and investigate possible duplicate business
    records.
-   Identify invalid dates and incorrect data types.
-   Investigate negative quantities, prices, and unusual values.
-   Record each issue, its frequency, and its potential impact.

**Acceptance criteria:** A data-quality audit report exists and
distinguishes confirmed issues from items requiring investigation.

### FR-04: Data cleaning and preprocessing

-   Handle missing values using documented, field-appropriate rules.
-   Remove only confirmed duplicate records.
-   Standardize inconsistent category or text values.
-   Convert dates and numeric columns to appropriate types.
-   Document every transformation.
-   Compare record counts and key totals before and after cleaning.

**Acceptance criteria:** The cleaning process can be rerun, and
before/after checks are documented.

### FR-05: KPI and feature creation

-   Define revenue, distinct order count, AOV, and units sold where
    supported.
-   Create month and quarter fields from valid dates.
-   Calculate product/category revenue where supported.
-   Document formulas and assumptions.

**Acceptance criteria:** A KPI dictionary and analysis-ready dataset are
available.

### FR-06: SQL database and query development

-   Use SQLite or PostgreSQL.
-   Create tables with appropriate data types.
-   Load the cleaned dataset.
-   Write and save queries for revenue and order counts.
-   Group results by month and category where fields exist.
-   Rank products by revenue.
-   Save all SQL in a clearly named SQL file or folder.

**Acceptance criteria:** SQL scripts execute successfully and query
outputs can be compared with Python results.

### FR-07: Sales trend analysis

-   Aggregate revenue and order counts by day, month, or quarter.
-   Create time-series visualizations.
-   Identify unusually high or low periods for investigation.
-   Compare revenue changes with order-volume changes.
-   Write at least three observations supported by the data.

**Acceptance criteria:** A notebook or analysis file contains
calculations, charts, and three evidence-based observations.

### FR-08: Product and category analysis

-   Calculate revenue and quantity by product.
-   Group by category when available.
-   Rank highest- and lowest-revenue products.
-   Compare sales volume with revenue contribution.
-   Create appropriate bar charts.
-   Write recommendations based on the findings.

**Acceptance criteria:** Product/category analysis includes ranked
results, charts, and supported observations.

### FR-09: Customer performance analysis

-   Calculate total purchases per customer where customer IDs are
    available.
-   Count distinct orders per customer.
-   Calculate customer-level AOV.
-   Identify repeat customers only when the transaction history supports
    the definition.
-   Compare purchasing patterns across available customer groups.
-   Protect customer privacy in outputs.

**Acceptance criteria:** Customer analysis is aggregated and its
repeat-customer definition and limitations are documented.

### FR-10: Regional and segment analysis

-   Group revenue and order counts by available region, city, market, or
    segment fields.
-   Identify high- and low-performing groups.
-   Create comparison charts.
-   Investigate potential differences in product mix or order volume.
-   Document limitations.

**Acceptance criteria:** Analysis is completed where fields exist;
otherwise, the missing dimension is recorded as a limitation.

### FR-11: Diagnostic analysis and hypothesis testing

-   Select an observation from earlier analysis.
-   Form a testable hypothesis about a possible explanation.
-   Compare relevant periods, categories, regions, segments, or order
    characteristics.
-   Use suitable grouped summaries and statistical methods.
-   Record evidence that supports and contradicts the hypothesis.
-   Distinguish association from causation.

**Acceptance criteria:** A hypothesis-testing document explains the
question, method, evidence, result, and limitations.

### FR-12: Dashboard planning and development

-   Identify the dashboard audience.
-   Sketch a clear dashboard layout before implementation.
-   Include relevant KPI cards.
-   Include sales trend and product/category comparisons.
-   Include customer and regional/segment views where supported.
-   Add useful slicers for date, category, region, or other available
    dimensions.

**Acceptance criteria:** A working Power BI report includes appropriate
visuals and interactive filters.

### FR-13: Dashboard validation

-   Import the cleaned data into Power BI.
-   Create relationships only where the data model requires them.
-   Create appropriate DAX measures.
-   Validate key values against Python and SQL outputs.
-   Record validation checks and discrepancies.

**Acceptance criteria:** A validation checklist shows that key dashboard
metrics reconcile with the reference calculations, or explains any
intentional differences.

### FR-14: Insights and recommendations

-   Select 5--7 important findings.
-   Support every finding with a chart, metric, or query result.
-   Provide 3--5 prioritized recommendations.
-   Explain the expected direction of improvement.
-   Identify a metric that could measure success.
-   State limitations and assumptions.

**Acceptance criteria:** Recommendations are traceable to findings and
do not overstate what the data proves.

### FR-15: Finalization and handover

-   Review the complete analytical workflow.
-   Check that code and queries run correctly.
-   Finalize the dashboard.
-   Prepare a report of no more than 10 pages.
-   Prepare a presentation of 5--7 slides.
-   Prepare a README and GitHub-ready repository.
-   Upload only materials approved for sharing.
-   Prepare to present the project to the mentor.

**Acceptance criteria:** All final deliverables are present, documented,
and reproducible to the extent supported by the supplied data and tools.

------------------------------------------------------------------------

## 9. Dashboard Requirements

### 9.1 Audience

Primary audience: business owner and sales manager. Secondary audience:
customer, product/category, and regional stakeholders.

### 9.2 Suggested dashboard sections

1.  **Executive overview:** total revenue, distinct orders, AOV, units
    sold.
2.  **Sales trends:** monthly/quarterly revenue and order count.
3.  **Product performance:** top and bottom products, category
    contribution, units versus revenue.
4.  **Customer performance:** customer purchase totals, order frequency,
    repeat-customer view where supported.
5.  **Regional / segment performance:** revenue and order comparisons
    where supported.

### 9.3 Interactivity

Provide appropriate slicers for date, category, region, and customer
segment when those fields exist. Ensure slicers affect relevant visuals
consistently.

### 9.4 Usability and presentation

-   Use clear titles, labels, units, and date formats.
-   Avoid clutter and unnecessary visual effects.
-   Make the most important KPIs easy to find.
-   Use consistent definitions across pages.
-   Include data coverage and relevant caveats.
-   Do not show unsupported metrics as zero; omit them or label them
    unavailable.

------------------------------------------------------------------------

## 10. Technical Requirements and Suggested Architecture

### 10.1 Technologies

-   Python
-   Pandas
-   SQL using SQLite or PostgreSQL
-   Excel
-   Power BI
-   Matplotlib
-   Seaborn
-   Git and GitHub

### 10.2 Suggested workflow

1.  Source and preserve the raw dataset.
2.  Inspect and audit it using Python/Pandas.
3.  Clean and document transformations.
4.  Save the analysis-ready dataset.
5.  Load the prepared data into SQLite or PostgreSQL.
6.  Write and validate SQL queries.
7.  Perform descriptive and diagnostic analysis in notebooks.
8.  Build the Power BI dashboard.
9.  Reconcile dashboard KPIs with Python and SQL.
10. Prepare findings, recommendations, report, presentation, and README.

### 10.3 Suggested repository structure

``` text
retail-sales-customer-analysis/
├── README.md
├── PRD.md
├── IMPLEMENTATION_PLAN.md
├── data/
│   ├── raw/
│   ├── processed/
│   └── README.md
├── notebooks/
│   ├── 01_data_understanding.ipynb
│   ├── 02_data_quality_audit.ipynb
│   ├── 03_data_cleaning.ipynb
│   ├── 04_sales_trend_analysis.ipynb
│   ├── 05_product_category_analysis.ipynb
│   ├── 06_customer_analysis.ipynb
│   ├── 07_regional_segment_analysis.ipynb
│   └── 08_diagnostic_analysis.ipynb
├── sql/
│   ├── schema.sql
│   └── business_analysis_queries.sql
├── powerbi/
│   ├── dashboard.pbix
│   └── exports/
├── reports/
│   ├── data_quality_audit.md
│   ├── business_insights.md
│   └── final_report.pdf
├── presentation/
│   └── final_presentation.pptx
├── src/
│   └── (reusable Python modules, if needed)
├── tests/
│   └── (validation checks, if needed)
└── requirements.txt
```

The actual structure may be adjusted to the selected dataset and tools.
Do not create empty or unnecessary files solely to match this example.

### 10.4 Engineering standards

-   Use readable, modular, and well-commented code.
-   Keep raw data unchanged.
-   Avoid hard-coded local absolute paths; use project-relative paths.
-   Keep secrets and credentials out of source control.
-   Include dependency versions in `requirements.txt` where practical.
-   Use Git commits for meaningful milestones.
-   Add validation checks for important metrics.
-   Document setup and execution steps.
-   Do not commit restricted or confidential datasets.

------------------------------------------------------------------------

## 11. Data Quality and Validation Rules

At minimum, check:

-   Row and column counts.
-   Missing values by column.
-   Exact duplicate rows.
-   Potential duplicate business records, investigated separately.
-   Data type validity.
-   Date parsing success and date range.
-   Negative or zero quantities and prices.
-   Unusual numeric values and outliers.
-   Category and region spelling consistency.
-   Revenue calculation logic.
-   Distinct order counts.
-   Record counts and key totals before and after cleaning.

Do not automatically delete unusual values. Investigate them and record
the decision.

### Reconciliation

For key KPIs, compare:

-   Python/Pandas result.
-   SQL query result.
-   Power BI measure result.

The comparison must use the same filters, date range, row inclusion
rules, and metric definitions.

------------------------------------------------------------------------

## 12. Fifteen-Day Delivery Plan

  ----------------------------------------------------------------------------
  Day               Focus              Main activities    Deliverable
  ----------------- ------------------ ------------------ --------------------
  16                Kickoff and        Define problem,    Project charter and
                    problem definition stakeholders,      business-question
                                       scope, and 5--8    list
                                       business questions 

  17                Dataset collection Obtain dataset,    Raw dataset, data
                    and understanding  preserve original, dictionary, source
                                       inspect schema,    documentation
                                       create dictionary, 
                                       record source      

  18                Data-quality audit Check missing      Data-quality audit
                                       values,            report
                                       duplicates, types, 
                                       dates, unusual     
                                       values             

  19                Cleaning and       Handle issues,     Cleaned dataset and
                    preprocessing      standardize        cleaning notebook
                                       fields, document   
                                       transformations,   
                                       compare totals     

  20                KPI and feature    Define revenue,    KPI dictionary and
                    creation           orders, AOV,       analysis-ready
                                       units,             dataset
                                       product/category   
                                       metrics,           
                                       month/quarter      

  21                SQL development    Create             SQL database, query
                                       database/tables,   file, query-result
                                       load data, write   evidence
                                       business queries   

  22                Sales trend        Aggregate trends,  Sales trend notebook
                    analysis           visualize,         and visualizations
                                       identify unusual   
                                       periods, write     
                                       observations       

  23                Product/category   Calculate and rank Product performance
                    analysis           product/category   analysis and charts
                                       results, compare   
                                       volume and revenue 

  24                Customer analysis  Calculate customer Customer performance
                                       purchases, order   report and
                                       counts, AOV,       visualizations
                                       repeat indicators  
                                       if supported       

  25                Regional/segment   Compare available  Regional/segment
                    analysis           regions or         analysis notebook
                                       segments and       
                                       document           
                                       limitations        

  26                Diagnostic         Form and           Hypothesis-testing
                    analysis           investigate a      document
                                       hypothesis, record 
                                       supporting and     
                                       contradictory      
                                       evidence           

  27                Dashboard planning Identify audience, Dashboard wireframe
                                       sketch layout,     and initial Power BI
                                       select KPIs,       report
                                       visuals, and       
                                       slicers            

  28                Dashboard build    Build visuals and  Working dashboard
                    and validation     DAX measures;      and validation
                                       reconcile with     checklist
                                       Python/SQL         

  29                Insights and       Select findings    Business insights
                    recommendations    and prioritize     and recommendation
                                       practical          document
                                       recommendations    

  30                Finalization       Review code,       Final report,
                                       dashboard, report, presentation,
                                       slides, README,    dashboard, and
                                       repository         repository
  ----------------------------------------------------------------------------

------------------------------------------------------------------------

## 13. Final Deliverables

The completed project should contain:

1.  Original raw dataset, subject to usage and sharing permissions.
2.  Cleaned dataset.
3.  Dataset source documentation.
4.  Data dictionary.
5.  Data-quality audit report.
6.  Reproducible data-cleaning notebook.
7.  KPI dictionary.
8.  Analysis-ready dataset.
9.  SQL database and SQL query files.
10. SQL query-result evidence or screenshots.
11. Sales trend notebook and visualizations.
12. Product/category analysis and charts.
13. Customer performance report and visualizations.
14. Regional/segment analysis where supported.
15. Diagnostic hypothesis-testing document.
16. Power BI dashboard wireframe and final `.pbix` report.
17. Dashboard validation checklist.
18. Business insights and recommendations document.
19. Final report (maximum 10 pages).
20. Final presentation (5--7 slides).
21. README and GitHub-ready repository.

------------------------------------------------------------------------

## 14. Risks, Assumptions, and Dependencies

  -----------------------------------------------------------------------
  Item                    Risk / assumption       Mitigation
  ----------------------- ----------------------- -----------------------
  Dataset access          Dataset may not be      Select a suitable
                          available at project    public dataset or
                          start                   request mentor-provided
                                                  data

  Missing fields          Some requested analysis Make analysis
                          may not be possible     conditional and
                                                  document limitations

  Poor data quality       Invalid values may      Audit first; document
                          distort results         cleaning and compare
                                                  totals

  Ambiguous revenue field Sales amount may be     Inspect data grain and
                          line-level or           define the calculation
                          order-level             before aggregation

  Duplicate records       Similar rows may be     Remove only confirmed
                          legitimate transactions duplicates

  Power BI availability   Desktop or licensing    Confirm access early
                          access may vary         and document the actual
                                                  dashboard tool used if
                                                  a change is required

  Data confidentiality    Mentor-provided data    Confirm permission
                          may be restricted       before publishing or
                                                  sharing

  Metric mismatch         Different tools may     Maintain a KPI
                          apply different filters dictionary and
                          or aggregation          reconciliation
                                                  checklist

  Causal overstatement    Observational patterns  Describe associations
                          may not prove causes    and limitations
                                                  accurately
  -----------------------------------------------------------------------

### Assumptions

-   A suitable retail dataset can be obtained.
-   The dataset has enough valid transaction information for at least
    basic sales analysis.
-   Python and the required libraries can be installed.
-   SQLite or PostgreSQL can be used for SQL work.
-   Power BI access is available for dashboard development, or an
    approved alternative is agreed with the mentor.
-   Public sharing is subject to the dataset's license and mentor
    approval.

------------------------------------------------------------------------

## 15. Acceptance and Sign-off Checklist

-   [ ] Project problem, stakeholders, and scope are documented.
-   [ ] Five to eight business questions are selected based on available
    fields.
-   [ ] Dataset source, license, and date coverage are recorded.
-   [ ] Raw dataset is preserved.
-   [ ] Data dictionary is complete.
-   [ ] Data-quality audit is complete.
-   [ ] Cleaning rules and before/after comparisons are documented.
-   [ ] KPI formulas are documented.
-   [ ] SQL schema and queries execute successfully.
-   [ ] Sales trend analysis is complete.
-   [ ] Product/category analysis is complete where supported.
-   [ ] Customer analysis is complete where supported.
-   [ ] Regional/segment analysis is complete where supported.
-   [ ] Diagnostic analysis records evidence and limitations.
-   [ ] Power BI dashboard is usable and interactive.
-   [ ] Dashboard KPIs are reconciled with Python and SQL.
-   [ ] Five to seven findings and three to five recommendations are
    documented.
-   [ ] Final report is no more than 10 pages.
-   [ ] Presentation contains 5--7 slides.
-   [ ] README and repository are ready.
-   [ ] Sharing permissions have been checked.

------------------------------------------------------------------------

## 16. Guidance for AI-Assisted Implementation

Use an AI coding agent as an implementation assistant, not as a source
of invented business facts.

The agent must:

1.  Read this PRD before creating the implementation.
2.  Inspect the existing workspace before changing or overwriting files.
3.  Ask for or locate the actual dataset; never invent dataset columns
    or analysis results.
4.  Create an implementation plan before substantial coding.
5.  Implement in small, verifiable phases.
6.  Explain important decisions and assumptions.
7.  Add data validation and reproducibility checks.
8.  Run tests or relevant checks after each phase.
9.  Keep raw data unchanged.
10. Never fabricate KPI values, charts, findings, screenshots, or
    dashboard validation results.
11. Clearly label any demo data as synthetic and keep it separate from
    real analysis.
12. Report what is complete, what failed, and what requires user input.

**Initial instruction:** Do not start building the complete solution
until the dataset and workspace have been inspected and the
implementation plan has been presented for review.
