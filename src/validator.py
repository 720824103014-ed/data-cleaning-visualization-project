"""
validator.py
------------
Validates structure, types, ranges, and regex patterns of the cleaned dataset.
Also computes a Data Quality Score.
"""
import re
import pandas as pd
from .logger_config import get_logger

logger = get_logger()

REQUIRED_COLUMNS = [
    "Customer_ID", "Name", "Email", "Phone", "Age",
    "Gender", "Country", "Registration_Date", "Purchase_Amount",
]

EMAIL_REGEX = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")
PHONE_REGEX = re.compile(r"^\(\d{3}\) \d{3}-\d{4}$")
VALID_GENDERS = {"Male", "Female", "Other"}


def validate_dataset(df: pd.DataFrame) -> dict:
    """Run all validation checks. Returns a dict report."""
    report = {"issues": [], "checks": {}}

    # 1. Structural checks
    missing_cols = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing_cols:
        report["issues"].append(f"Missing required columns: {missing_cols}")
    report["checks"]["missing_columns"] = missing_cols

    # 2. Type / value checks
    invalid_emails = df["Email"].dropna().apply(lambda x: not bool(EMAIL_REGEX.match(str(x)))).sum()
    invalid_phones = df["Phone"].dropna().apply(lambda x: not bool(PHONE_REGEX.match(str(x)))).sum()
    invalid_genders = (~df["Gender"].isin(VALID_GENDERS)).sum()
    invalid_ages = ((df["Age"] < 1) | (df["Age"] > 100)).sum()
    invalid_amounts = (df["Purchase_Amount"] < 0).sum()

    report["checks"].update({
        "invalid_emails": int(invalid_emails),
        "invalid_phones": int(invalid_phones),
        "invalid_genders": int(invalid_genders),
        "invalid_ages": int(invalid_ages),
        "invalid_amounts": int(invalid_amounts),
    })

    # 3. Data Quality Score (0-100, weighted average of 5 dimensions)
    total = len(df) * len(REQUIRED_COLUMNS)
    completeness = 1 - (df.isna().sum().sum() / total if total else 0)
    uniqueness = df["Customer_ID"].nunique() / max(len(df), 1)
    validity_issues = invalid_emails + invalid_phones + invalid_genders + invalid_ages + invalid_amounts
    validity = 1 - (validity_issues / max(len(df) * 5, 1))
    consistency = 1.0  # standardized in cleaner; placeholder for richer rules
    accuracy = validity  # proxy

    score = {
        "Completeness": round(completeness * 100, 2),
        "Uniqueness": round(uniqueness * 100, 2),
        "Validity": round(max(validity, 0) * 100, 2),
        "Consistency": round(consistency * 100, 2),
        "Accuracy": round(max(accuracy, 0) * 100, 2),
    }
    score["Overall"] = round(sum(score.values()) / len(score), 2)
    report["quality_score"] = score

    logger.info(f"Validation complete. Overall quality score: {score['Overall']}%")
    return report
