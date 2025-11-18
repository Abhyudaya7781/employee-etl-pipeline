# etl/db.py
from sqlalchemy import create_engine, MetaData, Table, Column, Integer, String, Float, DateTime
from sqlalchemy.dialects.mysql import insert as mysql_insert
import pandas as pd
import os
from loguru import logger

def get_engine(db_url: str = None):
    db_url = db_url or os.getenv("DATABASE_URL", "sqlite:///etl_output.db")
    engine = create_engine(db_url, pool_pre_ping=True)
    return engine

def upsert_df(df: pd.DataFrame, table_name: str, engine, primary_key: str = "id"):
    """
    Upsert (insert or update) rows from df to table_name using a naive method:
    - If table exists, perform per-row insert-or-update for MySQL via ON DUPLICATE KEY,
      otherwise, for SQLite we replace the table (or use a temp-table merge).
    This function is kept simple for demonstration (batching recommended for large data).
    """
    dialect = engine.dialect.name
    logger.info(f"DB dialect: {dialect}")
    if dialect == "mysql":
        with engine.begin() as conn:
            metadata = MetaData()
            # ensure table exists via pandas first, then do upserts
            df.head(0).to_sql(table_name, con=engine, if_exists="append", index=False)
            table = Table(table_name, metadata, autoload_with=engine)
            for row in df.to_dict(orient="records"):
                insert_stmt = mysql_insert(table).values(**row)
                pk_cols = [primary_key]
                update_cols = {c.name: insert_stmt.inserted[c.name] for c in table.columns if c.name not in pk_cols}
                upsert = insert_stmt.on_duplicate_key_update(**update_cols)
                conn.execute(upsert)
    else:
        # SQLite or others: replace table (or use merge logic)
        logger.info("Using SQLAlchemy to replace table (use MySQL for production upserts).")
        df.to_sql(table_name, engine, if_exists='replace', index=False)

def preview_stats(df: pd.DataFrame) -> pd.DataFrame:
    # return a simple profiling summary
    numeric = df.select_dtypes(include=['number'])
    stats = numeric.describe().transpose()
    return stats
