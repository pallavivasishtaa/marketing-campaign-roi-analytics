"""
03_setup_and_query_sql.py
-------------------------
Module 3: SQL Database Setup & Query Execution
Creates the SQLite database (database/marketing_analytics.db) from schema.sql,
loads the cleaned marketing campaign data and date dimension, and executes
all analytical queries from database/analysis_queries.sql.
"""

from __future__ import annotations

import os
import sqlite3
import pandas as pd

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(PROJECT_ROOT, "database", "marketing_analytics.db")
SCHEMA_PATH = os.path.join(PROJECT_ROOT, "database", "schema.sql")
QUERIES_PATH = os.path.join(PROJECT_ROOT, "database", "analysis_queries.sql")
CLEAN_CSV = os.path.join(PROJECT_ROOT, "data", "processed", "marketing_campaigns_clean.csv")
DIM_DATE_CSV = os.path.join(PROJECT_ROOT, "data", "processed", "dim_date.csv")


def build_database() -> None:
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)

    with open(SCHEMA_PATH, "r", encoding="utf-8") as f:
        schema_sql = f.read()

    dim_date_df = pd.read_csv(DIM_DATE_CSV)
    campaigns_df = pd.read_csv(CLEAN_CSV)

    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("PRAGMA foreign_keys = ON;")
        conn.executescript(schema_sql)
        dim_date_df.to_sql("dim_date", conn, if_exists="append", index=False)
        campaigns_df.to_sql("marketing_campaigns", conn, if_exists="append", index=False)

    print(f"SQLite database created at: {DB_PATH}")
    print(f"Loaded {len(dim_date_df)} dim_date rows and {len(campaigns_df)} marketing_campaigns rows.\n")


def run_analysis_queries() -> None:
    with open(QUERIES_PATH, "r", encoding="utf-8") as f:
        raw_sql = f.read()

    # Split on semicolon while preserving query titles from comments
    statements = [s.strip() for s in raw_sql.split(";") if s.strip()]

    pd.set_option("display.max_columns", None)
    pd.set_option("display.width", 140)

    with sqlite3.connect(DB_PATH) as conn:
        for idx, stmt in enumerate(statements, start=1):
            lines = stmt.splitlines()
            title_lines = [ln.lstrip("- ").strip() for ln in lines if ln.strip().startswith("--") and not ln.strip().startswith("-- ==")]
            title = title_lines[0] if title_lines else f"Query {idx}"
            print(f"=== {title} ===")
            result_df = pd.read_sql_query(stmt, conn)
            print(result_df.to_string(index=False))
            print()


def main() -> None:
    build_database()
    run_analysis_queries()


if __name__ == "__main__":
    main()
