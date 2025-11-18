# etl/logger.py
from loguru import logger
import os

def configure_logging(level: str = None):
    level = level or os.getenv("LOG_LEVEL", "INFO")
    logger.remove()
    logger.add(
        sink=lambda msg: print(msg, end=""),
        level=level,
        backtrace=True,
        diagnose=False,
    )
    return logger
