# inspect_db.py
import sqlite3
import pandas as pd
from pathlib import Path

DB_PATH = Path("etl_output.db")

def main():
    if not DB_PATH.exists():
        print("❌ etl_output.db not found!")
        print("Run this first:")
        print("   python -m etl.cli --csv data/sample.csv")
        return

    print("📌 Connected to:", DB_PATH)

    # Connect to SQLite database
    con = sqlite3.connect(DB_PATH)

    try:
        print("\n🔍 Listing tables...")
        tables = pd.read_sql_query(
            "SELECT name FROM sqlite_master WHERE type='table';", con
        )
        print(tables, "\n")

        print("📄 Previewing 'employees' table (first 5 rows)...")
        df_preview = pd.read_sql_query(
            "SELECT * FROM employees LIMIT 5;", con
        )
        print(df_preview, "\n")

        print("📊 Counting total rows...")
        count = pd.read_sql_query(
            "SELECT COUNT(*) AS total FROM employees;", con
        )
        print("Total rows:", count['total'][0], "\n")

        print("🎯 Column names:")
        print(list(df_preview.columns), "\n")

        print("✔️  Inspection complete.")

    finally:
        con.close()


if __name__ == "__main__":
    main()
