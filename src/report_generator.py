"""
report_generator.py
-------------------
Generates TXT / CSV / Excel cleaning + validation reports.
"""
import os
import pandas as pd
from .logger_config import get_logger

logger = get_logger()


def generate_reports(clean_stats: dict, validation: dict, cleaned_df: pd.DataFrame,
                     out_dir: str = "reports"):
    os.makedirs(out_dir, exist_ok=True)

    # ---- TXT summary ----
    txt_path = os.path.join(out_dir, "quality_report.txt")
    lines = []
    lines.append("=" * 60)
    lines.append("DATA CLEANING & VALIDATION REPORT")
    lines.append("=" * 60)
    lines.append("\n[CLEANING STATISTICS]")
    for k, v in clean_stats.items():
        lines.append(f"  - {k}: {v}")
    lines.append("\n[VALIDATION CHECKS]")
    for k, v in validation["checks"].items():
        lines.append(f"  - {k}: {v}")
    lines.append("\n[DATA QUALITY SCORE]")
    for k, v in validation["quality_score"].items():
        lines.append(f"  - {k:<14s}: {v}%")
    lines.append("\n[FINAL DATASET STATISTICS]")
    lines.append(str(cleaned_df.describe(include="all").round(2)))
    with open(txt_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

    # ---- CSV validation report ----
    csv_path = os.path.join(out_dir, "validation_report.csv")
    flat = []
    for k, v in clean_stats.items():
        flat.append({"category": "cleaning", "metric": k, "value": str(v)})
    for k, v in validation["checks"].items():
        flat.append({"category": "validation", "metric": k, "value": str(v)})
    for k, v in validation["quality_score"].items():
        flat.append({"category": "quality_score", "metric": k, "value": f"{v}%"})
    pd.DataFrame(flat).to_csv(csv_path, index=False)

    # ---- Excel combined ----
    xlsx_path = os.path.join(out_dir, "cleaning_report.xlsx")
    with pd.ExcelWriter(xlsx_path, engine="openpyxl") as xw:
        pd.DataFrame(flat).to_excel(xw, sheet_name="Summary", index=False)
        cleaned_df.head(100).to_excel(xw, sheet_name="Cleaned_Preview", index=False)

    logger.info(f"Reports written to {out_dir}/")
    return {"txt": txt_path, "csv": csv_path, "xlsx": xlsx_path}
