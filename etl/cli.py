# etl/cli.py
import click
import os
from .pipeline import run_etl
from dotenv import load_dotenv

load_dotenv()

@click.command()
@click.option("--csv", "-c", required=True, help="Path to input CSV")
@click.option("--table", "-t", default="employees", help="DB table name")
@click.option("--db", "-d", default=None, help="Database URL (overrides .env)")
# <-- add type=int and a fallback default
@click.option(
    "--batch",
    "-b",
    default=lambda: int(os.getenv("BATCH_SIZE", "1000")),
    type=int,
    help="Chunk size (integer)",
)
def main(csv, table, db, batch):
    run_etl(csv_path=csv, table_name=table, db_url=db, batch_size=batch)

if __name__ == "__main__":
    main()
