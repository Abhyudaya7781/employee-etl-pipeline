# etl/pipeline.py (only show the top part and the start of run_etl)
from pathlib import Path
import pandas as pd
from .cleaning import basic_cleaning, validate
from .db import get_engine, upsert_df, preview_stats
from .logger import configure_logging
from tqdm import tqdm
import os
from loguru import logger

configure_logging()

def run_etl(csv_path: str, table_name: str = "employees", db_url: str = None, batch_size: int = 1000):
    # Defensive: ensure batch_size is an int >= 1
    try:
        batch_size = int(batch_size)
    except Exception:
        raise ValueError("batch_size must be an integer.")
    if batch_size < 1:
        raise ValueError("batch_size must be >= 1.")

    logger.info(f"Starting ETL for {csv_path} with batch_size={batch_size}")
    path = Path(csv_path)
    if not path.exists():
        raise FileNotFoundError(csv_path)

    # Read in chunks (if large)
    chunks = pd.read_csv(path, chunksize=batch_size)
    engine = get_engine(db_url)
    first = True
    stats_list = []

    for chunk in tqdm(chunks, desc="Processing chunks"):
        logger.debug(f"Chunk rows: {len(chunk)}")
        cleaned = basic_cleaning(chunk)
        cleaned, validation = validate(cleaned)
        if not validation["valid"]:
            logger.warning(f"Validation issues: {validation['errors']}")
            # continue or save errors for review
        # Upsert to DB
        upsert_df(cleaned, table_name, engine, primary_key="id")
        stats_list.append(preview_stats(cleaned))

    # Produce an aggregate profile CSV
    if stats_list:
        full_stats = pd.concat(stats_list)
        profile_path = Path("data") / f"{table_name}_profile.csv"
        full_stats.to_csv(profile_path)
        logger.info(f"Saved profiling: {profile_path}")

    logger.info("ETL finished.")
