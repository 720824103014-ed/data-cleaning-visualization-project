"""
main.py
-------
Orchestrates the full pipeline:
  generate -> load -> clean -> validate -> report -> visualize
"""
import os
import sys

# Allow running both as `python -m src.main` and `python src/main.py`
if __package__ is None or __package__ == "":
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    from src.sample_data_generator import generate_dirty_dataset
    from src.data_loader import load_dataset
    from src.cleaner import clean_dataset
    from src.validator import validate_dataset
    from src.visualizer import generate_visuals
    from src.report_generator import generate_reports
    from src.logger_config import get_logger
else:
    from .sample_data_generator import generate_dirty_dataset
    from .data_loader import load_dataset
    from .cleaner import clean_dataset
    from .validator import validate_dataset
    from .visualizer import generate_visuals
    from .report_generator import generate_reports
    from .logger_config import get_logger

logger = get_logger()

RAW_PATH = "data/raw/sample_dirty_dataset.csv"
CLEAN_PATH = "data/cleaned/cleaned_dataset.csv"


def run():
    logger.info("===== PIPELINE START =====")

    if not os.path.exists(RAW_PATH):
        logger.info("No raw dataset found — generating sample dirty dataset.")
        generate_dirty_dataset(200, RAW_PATH)

    raw_df = load_dataset(RAW_PATH)
    cleaned_df, stats = clean_dataset(raw_df)

    os.makedirs(os.path.dirname(CLEAN_PATH), exist_ok=True)
    cleaned_df.to_csv(CLEAN_PATH, index=False)
    logger.info(f"Wrote cleaned dataset: {CLEAN_PATH} ({cleaned_df.shape})")

    report = validate_dataset(cleaned_df)
    generate_reports(stats, report, cleaned_df)
    generate_visuals(raw_df, cleaned_df, report)

    logger.info("===== PIPELINE COMPLETE =====")
    print("\n✅ Done. See data/cleaned/, reports/, visuals/, logs/")


if __name__ == "__main__":
    run()
