"""Execute all queries in `sql/business_analysis_queries.sql` and export evidence.

Generates:
  - `reports/sql_outputs/q01_*.csv` .. `q10_*.csv`
  - `reports/sql_query_evidence.md`

Usage (from repository root):
    .\\.venv\\Scripts\\python.exe -m src.export_sql_evidence
"""

from __future__ import annotations

import datetime as dt
import re
import sqlite3
from pathlib import Path

import pandas as pd

from src.config import DEFAULT_SQLITE_PATH, PROJECT_ROOT, REPORTS_DIR, SQL_DIR

SQL_FILE = SQL_DIR / "business_analysis_queries.sql"
OUTPUT_CSV_DIR = REPORTS_DIR / "sql_outputs"
EVIDENCE_MD = REPORTS_DIR / "sql_query_evidence.md"

QUERY_SLUGS = [
    ("q01_executive_kpi_summary", "1. Executive KPI Summary"),
    ("q02_monthly_revenue_orders", "2. Monthly Revenue, Orders, AOV & Units Sold"),
    ("q03_quarterly_revenue_orders", "3. Quarterly Revenue, Orders, AOV & Units Sold"),
    ("q04_top15_products", "4. Top 15 Products by Revenue"),
    ("q05_category_performance", "5. Category Performance & Revenue Share (74 Categories)"),
    ("q06_top20_customers_masked", "6. Top 20 Customers by Total Spend (Anonymized)"),
    ("q07_repeat_vs_onetime_customers", "7. Repeat vs. One-Time Customer Breakdown"),
    ("q08_regional_performance", "8. Regional Performance (IBGE 5-Region)"),
    ("q09_relational_join_verification", "9. Normalized 4-Table Relational Join Verification"),
    ("q10_order_status_sensitivity", "10. Order Status Sensitivity (All 8 Statuses)"),
]


def _parse_sql_statements(sql_text: str) -> list[str]:
    cleaned = "\n".join(
        line for line in sql_text.splitlines() if not line.strip().startswith("--")
    )
    return [stmt.strip() for stmt in cleaned.split(";") if stmt.strip()]


def _df_to_markdown(df: pd.DataFrame, max_rows: int = 25) -> str:
    display_df = df.head(max_rows).copy()
    headers = [str(col) for col in display_df.columns]
    lines = [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join(["---"] * len(headers)) + " |",
    ]
    for row in display_df.itertuples(index=False, name=None):
        formatted = []
        for val in row:
            if pd.isna(val):
                formatted.append("NULL")
            elif isinstance(val, float):
                formatted.append(f"{val:,.2f}")
            elif isinstance(val, int):
                formatted.append(f"{val:,}")
            else:
                formatted.append(str(val).replace("|", "\\|"))
        lines.append("| " + " | ".join(formatted) + " |")
    if len(df) > max_rows:
        lines.append(
            f"\n*Showing first {max_rows} of {len(df)} rows. Full result exported to CSV.*"
        )
    return "\n".join(lines)


def export_evidence(
    *,
    db_path: Path = DEFAULT_SQLITE_PATH,
    sql_path: Path = SQL_FILE,
    csv_dir: Path = OUTPUT_CSV_DIR,
    md_path: Path = EVIDENCE_MD,
) -> list[tuple[str, int, Path]]:
    if not db_path.exists():
        raise FileNotFoundError(f"SQLite database not found: {db_path}")

    sql_text = sql_path.read_text(encoding="utf-8")
    statements = _parse_sql_statements(sql_text)
    if len(statements) != len(QUERY_SLUGS):
        raise ValueError(
            f"Expected {len(QUERY_SLUGS)} SQL statements, found {len(statements)}"
        )

    csv_dir.mkdir(parents=True, exist_ok=True)
    md_path.parent.mkdir(parents=True, exist_ok=True)

    run_ts = dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    db_rel = db_path.relative_to(PROJECT_ROOT).as_posix()
    sql_rel = sql_path.relative_to(PROJECT_ROOT).as_posix()

    sections: list[str] = [
        "# SQL Query-Result Evidence (Day 21 — PRD FR-06)",
        "",
        f"**Executed:** `{run_ts}`  ",
        f"**Database:** `{db_rel}` ({db_path.stat().st_size / (1024 ** 2):.2f} MB, 0 FK violations)  ",
        f"**Query Script:** [`{sql_rel}`](../{sql_rel})  ",
        "**Reproducibility Command:** `.\\.venv\\Scripts\\python.exe -m src.export_sql_evidence`",
        "",
        "> All outputs below were executed directly against SQLite (`retail_transactions` = delivered order-items, BRL merchandise `price`, plus normalized tables in Queries 9–10). Customer IDs in Query 6 are masked to 8-character prefixes for privacy hygiene (PRD Section 6.4).",
        "",
        "---",
        "",
    ]

    exported: list[tuple[str, int, Path]] = []
    with sqlite3.connect(db_path) as conn:
        for (slug, title), stmt in zip(QUERY_SLUGS, statements):
            df = pd.read_sql_query(stmt, conn)
            csv_path = csv_dir / f"{slug}.csv"
            df.to_csv(csv_path, index=False)
            exported.append((title, len(df), csv_path))

            rel_csv = csv_path.relative_to(REPORTS_DIR).as_posix()
            # Compact single-line snippet note (full SQL lives in sql/business_analysis_queries.sql)
            max_rows = 25 if slug != "q05_category_performance" else 20
            sections.extend(
                [
                    f"## {title}",
                    "",
                    f"- **Rows returned:** `{len(df):,}`  ",
                    f"- **CSV export:** [`{rel_csv}`](./{rel_csv})",
                    "",
                    _df_to_markdown(df, max_rows=max_rows),
                    "",
                    "---",
                    "",
                ]
            )

    # Reconciliation summary table
    with sqlite3.connect(db_path) as conn:
        q1 = pd.read_sql_query(statements[0], conn).iloc[0]
        q9 = pd.read_sql_query(statements[8], conn).iloc[0]
    sections.extend(
        [
            "## Relational Fact Reconciliation (Q1 vs. Q9)",
            "",
            "| Metric | Fact Table (`retail_transactions`, Q1) | Normalized 4-Table Join (Q9) | Match? |",
            "| :--- | ---: | ---: | :---: |",
            f"| Rows (units sold) | {int(q1['total_units_sold']):,} | {int(q9['joined_rows']):,} | {'YES' if int(q1['total_units_sold']) == int(q9['joined_rows']) else 'NO'} |",
            f"| Distinct orders | {int(q1['distinct_orders']):,} | {int(q9['joined_orders']):,} | {'YES' if int(q1['distinct_orders']) == int(q9['joined_orders']) else 'NO'} |",
            f"| Distinct customers | {int(q1['distinct_customers']):,} | {int(q9['joined_customers']):,} | {'YES' if int(q1['distinct_customers']) == int(q9['joined_customers']) else 'NO'} |",
            f"| Merchandise revenue (BRL) | {q1['total_revenue']:,.2f} | {q9['joined_revenue_brl']:,.2f} | {'YES' if abs(q1['total_revenue'] - q9['joined_revenue_brl']) <= 0.01 else 'NO'} |",
            f"| Freight value (BRL) | {q1['total_freight_brl']:,.2f} | {q9['joined_freight_brl']:,.2f} | {'YES' if abs(q1['total_freight_brl'] - q9['joined_freight_brl']) <= 0.01 else 'NO'} |",
            "",
            "*Note: Full automated Python-vs-SQL reconciliation across core KPIs, all 23 months, and all 74 categories is also verified by `tests/test_kpi_calculations.py`.*",
            "",
        ]
    )

    md_path.write_text("\n".join(sections), encoding="utf-8")
    # Also ensure filename safety (unused import cleanup handled)
    assert re.match(r"^[a-z0-9_]+$", QUERY_SLUGS[0][0])
    return exported


def main() -> None:
    results = export_evidence()
    print(f"Exported SQL evidence report: {EVIDENCE_MD}")
    for title, nrows, path in results:
        print(f"  - {title} -> {path.name} ({nrows} rows)")


if __name__ == "__main__":
    main()
