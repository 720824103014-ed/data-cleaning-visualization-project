"""
visualizer.py
-------------
Generates data-quality visualizations.
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
from .logger_config import get_logger

logger = get_logger()
sns.set_theme(style="whitegrid")


def generate_visuals(raw: pd.DataFrame, cleaned: pd.DataFrame, report: dict, out_dir: str = "visuals"):
    os.makedirs(out_dir, exist_ok=True)

    # 1. Missing values per column (raw)
    plt.figure(figsize=(9, 5))
    miss = raw.isna().sum().sort_values(ascending=False)
    sns.barplot(x=miss.values, y=miss.index, palette="rocket")
    plt.title("Missing Values per Column (Raw)")
    plt.xlabel("Count"); plt.tight_layout()
    plt.savefig(f"{out_dir}/missing_values.png", dpi=120); plt.close()

    # 2. Before/after row counts
    plt.figure(figsize=(6, 4))
    sns.barplot(x=["Raw", "Cleaned"], y=[len(raw), len(cleaned)], palette="viridis")
    plt.title("Row Count: Raw vs Cleaned"); plt.tight_layout()
    plt.savefig(f"{out_dir}/row_counts.png", dpi=120); plt.close()

    # 3. Quality score bar chart
    score = report["quality_score"]
    plt.figure(figsize=(8, 5))
    sns.barplot(x=list(score.keys()), y=list(score.values()), palette="crest")
    plt.ylim(0, 100); plt.title("Data Quality Score"); plt.ylabel("%")
    plt.xticks(rotation=20); plt.tight_layout()
    plt.savefig(f"{out_dir}/quality_score.png", dpi=120); plt.close()

    # 4. Invalid records summary
    checks = {k: v for k, v in report["checks"].items() if isinstance(v, int)}
    if checks:
        plt.figure(figsize=(8, 4))
        sns.barplot(x=list(checks.keys()), y=list(checks.values()), palette="flare")
        plt.title("Invalid Records by Type (Cleaned)"); plt.xticks(rotation=20)
        plt.tight_layout(); plt.savefig(f"{out_dir}/invalid_records.png", dpi=120); plt.close()

    # 5. Correlation heatmap on numeric cols
    num = cleaned.select_dtypes(include="number")
    if num.shape[1] >= 2:
        plt.figure(figsize=(6, 5))
        sns.heatmap(num.corr(), annot=True, cmap="coolwarm", center=0)
        plt.title("Correlation Heatmap (Numeric)"); plt.tight_layout()
        plt.savefig(f"{out_dir}/correlation_heatmap.png", dpi=120); plt.close()

    logger.info(f"Saved visualizations to {out_dir}/")
