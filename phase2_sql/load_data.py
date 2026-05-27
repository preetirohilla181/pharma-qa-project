"""
Pharma Batch Quality & Deviation Analysis
Phase 2: Load CSV files into MySQL

Usage:
    pip install mysql-connector-python pandas
    python phase2_sql/load_data.py

Edit the DB_CONFIG dict below to match your MySQL setup.
"""

from pathlib import Path
import pandas as pd
import mysql.connector
from mysql.connector import Error

# ── connection config — edit these ──────────────────────────────────────────
DB_CONFIG = {
    "host":     "localhost",
    "port":     3306,
    "user":     "root",       # your MySQL username
    "password": "",           # your MySQL password
    "database": "pharma_qa",
}

DATA_DIR = Path(__file__).parent.parent / "data"


# ── helpers ──────────────────────────────────────────────────────────────────

def get_connection():
    conn = mysql.connector.connect(**DB_CONFIG)
    conn.autocommit = False
    return conn


def run_schema(conn):
    """Drop and recreate all tables from schema.sql."""
    schema_path = Path(__file__).parent / "schema.sql"
    sql = schema_path.read_text(encoding="utf-8")

    cursor = conn.cursor()
    # mysql-connector requires executing statements one at a time
    for statement in sql.split(";"):
        stmt = statement.strip()
        if stmt:
            cursor.execute(stmt)
    conn.commit()
    cursor.close()
    print("Schema created.")


def load_table(conn, csv_path: Path, table: str, null_columns: list = None):
    """Insert all rows from a CSV into the given table."""
    df = pd.read_csv(csv_path)

    # Replace NaN with None so mysql-connector stores NULL
    if null_columns:
        for col in null_columns:
            if col in df.columns:
                df[col] = df[col].where(df[col].notna(), other=None)

    cols    = list(df.columns)
    placeholders = ", ".join(["%s"] * len(cols))
    col_list     = ", ".join(cols)
    sql = f"INSERT INTO {table} ({col_list}) VALUES ({placeholders})"

    rows = [tuple(None if pd.isna(v) else v for v in row) for row in df.itertuples(index=False, name=None)]

    cursor = conn.cursor()
    cursor.executemany(sql, rows)
    conn.commit()
    cursor.close()
    print(f"Loaded {len(rows):>5} rows into `{table}`.")


# ── main ─────────────────────────────────────────────────────────────────────

def main():
    try:
        conn = get_connection()
        print(f"Connected to MySQL at {DB_CONFIG['host']}:{DB_CONFIG['port']}")
    except Error as e:
        print(f"Connection failed: {e}")
        print("\nCheck that MySQL is running and DB_CONFIG credentials are correct.")
        return

    try:
        run_schema(conn)
        load_table(conn, DATA_DIR / "batches.csv",       "batches")
        load_table(conn, DATA_DIR / "quality_tests.csv", "quality_tests")
        load_table(conn, DATA_DIR / "deviations.csv",    "deviations",
                   null_columns=["closure_date"])
        print("\nAll data loaded successfully.")
    except Error as e:
        conn.rollback()
        print(f"Error during load: {e}")
    finally:
        conn.close()


if __name__ == "__main__":
    main()
