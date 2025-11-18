# interactive_sql.py
import sqlite3
import pandas as pd
from pathlib import Path

DB = Path("etl_output.db")

def main():
    if not DB.exists():
        print("❌ Database not found! Run the ETL first.")
        return

    con = sqlite3.connect(DB)
    print("📌 Connected to SQLite DB")
    print("Type SQL queries. Type 'exit' to quit.\n")

    while True:
        query = input("SQL> ")

        if query.lower().strip() in ("exit", "quit"):
            print("👋 Bye!")
            break
        
        try:
            df = pd.read_sql_query(query, con)
            print(df)
        except Exception as e:
            print("❌ Error:", e)

    con.close()

if __name__ == "__main__":
    main()
