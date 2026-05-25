"""
data_loader.py
--------------
Safely loads CSV/Excel datasets, with encoding fallback and error handling.
"""
import os
import pandas as pd
from .logger_config import get_logger

logger = get_logger()


def load_dataset(path: str) -> pd.DataFrame:
    """Load a CSV or Excel file, with encoding fallback."""
    if not os.path.exists(path):
        logger.error(f"File not found: {path}")
        raise FileNotFoundError(path)

    ext = os.path.splitext(path)[1].lower()
    logger.info(f"Loading dataset: {path}")

    try:
        if ext in (".xlsx", ".xls"):
            df = pd.read_excel(path, engine="openpyxl")
        else:
            # Try several encodings for robustness
            for enc in ("utf-8", "utf-8-sig", "latin-1", "cp1252"):
                try:
                    df = pd.read_csv(path, encoding=enc)
                    logger.info(f"Loaded with encoding={enc}")
                    break
                except UnicodeDecodeError:
                    continue
            else:
                raise UnicodeDecodeError("all", b"", 0, 1, "No working encoding")
        logger.info(f"Loaded shape={df.shape}")
        return df
    except Exception as e:
        logger.exception(f"Failed to load {path}: {e}")
        raise
