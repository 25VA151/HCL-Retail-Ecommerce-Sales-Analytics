"""
Optional Oracle CSV Loader & Schema Runner (Phase 2)
----------------------------------------------------
Loads data/processed/retail_ecommerce_sales_cleaned.csv into Oracle Database
using the pure-Python `oracledb` driver (thin mode - no Instant Client needed)
as an alternative to SQL*Loader (`sqlldr`).

Usage:
    python python/oracle_csv_loader.py --user retail_bi --password <pwd> --dsn localhost:1521/XEPDB1
"""

from __future__ import annotations

import argparse
from pathlib import Path
import pandas as pd


ROOT_DIR = Path(__file__).resolve().parent.parent
CLEANED_CSV_PATH = ROOT_DIR / "data" / "processed" / "retail_ecommerce_sales_cleaned.csv"
SQL_DIR = ROOT_DIR / "sql"


def load_csv_to_oracle(user: str, password: str, dsn: str, batch_size: int = 1000) -> None:
    """Connect to Oracle, bulk-insert cleaned CSV into STG_RETAIL_SALES, and run ETL."""
    try:
        import oracledb  # type: ignore
    except ImportError as exc:
        raise RuntimeError(
            "The 'oracledb' package is not installed. Run: python -m pip install oracledb"
        ) from exc

    df = pd.read_csv(CLEANED_CSV_PATH, encoding="utf-8")
    df["order_date"] = pd.to_datetime(df["order_date"], format="%Y-%m-%d").dt.date
    df["ship_date"] = pd.to_datetime(df["ship_date"], format="%Y-%m-%d").dt.date

    insert_sql = """
        INSERT INTO stg_retail_sales (
            order_id, order_date, ship_date, order_year, order_quarter,
            order_month, order_month_name, ship_days, sales_channel, ship_mode,
            customer_id, customer_name, segment, city, region,
            product_id, category, sub_category, product_name,
            unit_price, quantity, discount, gross_sales, discount_amount,
            total_sales, unit_cost, total_cost, profit, profit_margin_pct, data_source
        ) VALUES (
            :1, :2, :3, :4, :5,
            :6, :7, :8, :9, :10,
            :11, :12, :13, :14, :15,
            :16, :17, :18, :19,
            :20, :21, :22, :23, :24,
            :25, :26, :27, :28, :29, :30
        )
    """

    rows = [tuple(x) for x in df.itertuples(index=False, name=None)]

    with oracledb.connect(user=user, password=password, dsn=dsn) as conn:
        with conn.cursor() as cur:
            cur.execute("TRUNCATE TABLE stg_retail_sales")
            for start in range(0, len(rows), batch_size):
                cur.executemany(insert_sql, rows[start : start + batch_size])
            conn.commit()
            print(f"Loaded {len(rows):,} rows into STG_RETAIL_SALES.")

        # Note: For DDL/ETL/Views with PL/SQL blocks, run via SQL*Plus:
        #   sqlplus user/password@dsn @sql/03_etl_populate_tables.sql
        #   sqlplus user/password@dsn @sql/06_powerbi_views.sql
        print("Next step: execute @sql/03_etl_populate_tables.sql and @sql/06_powerbi_views.sql in SQL*Plus/SQLcl.")


def main() -> None:
    parser = argparse.ArgumentParser(description="Load Phase 1 cleaned CSV into Oracle STG_RETAIL_SALES.")
    parser.add_argument("--user", required=True, help="Oracle database username")
    parser.add_argument("--password", required=True, help="Oracle database password")
    parser.add_argument("--dsn", default="localhost:1521/XEPDB1", help="Oracle DSN (host:port/service)")
    args = parser.parse_args()
    load_csv_to_oracle(args.user, args.password, args.dsn)


if __name__ == "__main__":
    main()
