"""Build and validate the SQLite database from cleaned Olist CSV outputs.

Usage (from repository root):
    .\\.venv\\Scripts\\python.exe -m src.build_sqlite_db
"""

from __future__ import annotations

import sqlite3
from pathlib import Path

import pandas as pd

from src.config import DEFAULT_SQLITE_PATH, PROCESSED_DATA_DIR, SQL_DIR

TABLE_LOAD_ORDER: list[tuple[str, str, dict[str, type]]] = [
    (
        "customers",
        "customers_cleaned.csv",
        {"customer_zip_code_prefix": str},
    ),
    (
        "sellers",
        "sellers_cleaned.csv",
        {"seller_zip_code_prefix": str},
    ),
    ("products", "products_cleaned.csv", {}),
    ("orders", "orders_cleaned.csv", {}),
    ("order_items", "order_items_cleaned.csv", {}),
    ("payments", "payments_cleaned.csv", {}),
    ("reviews", "reviews_cleaned.csv", {}),
    (
        "geolocation_zip",
        "geolocation_cleaned.csv",
        {"geolocation_zip_code_prefix": str},
    ),
    (
        "retail_transactions",
        "retail_sales_analysis_ready.csv",
        {"customer_zip_code_prefix": str, "seller_zip_code_prefix": str},
    ),
]


def _load_table_columns(conn: sqlite3.Connection, table_name: str) -> list[str]:
    cursor = conn.execute(f"PRAGMA table_info({table_name})")
    return [row[1] for row in cursor.fetchall()]


def build_database(
    *,
    db_path: Path = DEFAULT_SQLITE_PATH,
    processed_dir: Path = PROCESSED_DATA_DIR,
    schema_path: Path = SQL_DIR / "schema.sql",
) -> dict[str, int]:
    """Recreate the SQLite database cleanly from `data/processed/` CSV files."""
    db_path.parent.mkdir(parents=True, exist_ok=True)
    if db_path.exists():
        db_path.unlink()

    schema_sql = schema_path.read_text(encoding="utf-8")
    row_counts: dict[str, int] = {}

    with sqlite3.connect(db_path) as conn:
        conn.executescript(schema_sql)
        conn.execute("PRAGMA foreign_keys = ON;")

        for table_name, csv_name, dtypes in TABLE_LOAD_ORDER:
            csv_path = processed_dir / csv_name
            if not csv_path.exists():
                raise FileNotFoundError(
                    f"Missing cleaned CSV required for SQLite table {table_name!r}: {csv_path}"
                )
            df = pd.read_csv(csv_path, dtype=dtypes, low_memory=False)
            target_cols = [
                col
                for col in _load_table_columns(conn, table_name)
                if col != "transaction_line_id"
            ]
            missing = [c for c in target_cols if c not in df.columns]
            if missing:
                raise ValueError(
                    f"CSV {csv_name} missing expected column(s) for table {table_name}: {missing}"
                )
            df[target_cols].to_sql(
                table_name,
                conn,
                if_exists="append",
                index=False,
                chunksize=5000,
            )
            inserted = int(
                conn.execute(f"SELECT COUNT(*) FROM {table_name}").fetchone()[0]
            )
            if inserted != len(df):
                raise RuntimeError(
                    f"Row count mismatch for {table_name}: csv={len(df)} db={inserted}"
                )
            row_counts[table_name] = inserted

        fk_violations = conn.execute("PRAGMA foreign_key_check;").fetchall()
        if fk_violations:
            raise RuntimeError(
                f"Foreign key violations detected ({len(fk_violations)}): {fk_violations[:5]}"
            )
        conn.commit()

    return row_counts


def main() -> None:
    counts = build_database()
    print(f"SQLite database built at: {DEFAULT_SQLITE_PATH}")
    for table, count in counts.items():
        print(f"  - {table:<22}: {count:>10,} rows")
    size_mb = DEFAULT_SQLITE_PATH.stat().st_size / (1024 ** 2)
    print(f"Database file size: {size_mb:.2f} MB")


if __name__ == "__main__":
    main()
