"""
cleaner.py
----------
Cleans and standardizes the raw dataset.

Steps:
  1. Strip/normalize whitespace and capitalization
  2. Standardize emails, phones, dates, gender, country
  3. Handle missing values (median/mode/forward-fill, drop if needed)
  4. Remove exact and near-duplicate rows
  5. Track every action and return cleaning statistics
"""
import re
import pandas as pd
import numpy as np
from .logger_config import get_logger

logger = get_logger()

EMAIL_REGEX = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")

GENDER_MAP = {
    "m": "Male", "male": "Male",
    "f": "Female", "female": "Female",
    "other": "Other",
}

COUNTRY_MAP = {
    "usa": "United States", "u.s.a.": "United States", "united states": "United States",
    "uk": "United Kingdom", "united kingdom": "United Kingdom",
    "india": "India", "germany": "Germany", "france": "France", "canada": "Canada",
}


def _clean_phone(val):
    if pd.isna(val):
        return np.nan
    digits = re.sub(r"\D", "", str(val))
    if len(digits) < 10:
        return np.nan  # invalid
    digits = digits[-10:]
    return f"({digits[:3]}) {digits[3:6]}-{digits[6:]}"


def _clean_email(val):
    if pd.isna(val):
        return np.nan
    e = str(val).strip().lower().replace(" ", "")
    return e if EMAIL_REGEX.match(e) else np.nan


def _clean_date(val):
    if pd.isna(val):
        return pd.NaT
    try:
        return pd.to_datetime(val, errors="coerce", dayfirst=False)
    except Exception:
        return pd.NaT


def _clean_gender(val):
    if pd.isna(val):
        return np.nan
    return GENDER_MAP.get(str(val).strip().lower(), np.nan)


def _clean_country(val):
    if pd.isna(val):
        return np.nan
    return COUNTRY_MAP.get(str(val).strip().lower(), str(val).strip().title())


def _clean_name(val):
    if pd.isna(val):
        return np.nan
    return " ".join(str(val).split()).title()


def clean_dataset(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Run the full cleaning pipeline. Returns (cleaned_df, stats_dict)."""
    stats = {"initial_rows": len(df)}
    df = df.copy()

    # 1. Standardize text fields
    logger.info("Standardizing text columns (Name, Email, Phone, Gender, Country, Date)")
    df["Name"] = df["Name"].apply(_clean_name)
    df["Email"] = df["Email"].apply(_clean_email)
    df["Phone"] = df["Phone"].apply(_clean_phone)
    df["Gender"] = df["Gender"].apply(_clean_gender)
    df["Country"] = df["Country"].apply(_clean_country)
    df["Registration_Date"] = df["Registration_Date"].apply(_clean_date)

    # 2. Coerce numeric columns
    df["Age"] = pd.to_numeric(df["Age"], errors="coerce")
    df["Purchase_Amount"] = pd.to_numeric(df["Purchase_Amount"], errors="coerce")

    # Invalid ages -> NaN (we'll impute below)
    invalid_age_mask = (df["Age"] < 1) | (df["Age"] > 100)
    stats["invalid_ages_nulled"] = int(invalid_age_mask.sum())
    df.loc[invalid_age_mask, "Age"] = np.nan

    # Negative purchase amounts -> NaN
    neg_amt_mask = df["Purchase_Amount"] < 0
    stats["negative_amounts_nulled"] = int(neg_amt_mask.sum())
    df.loc[neg_amt_mask, "Purchase_Amount"] = np.nan

    # 3. Duplicate detection
    exact_dups = df.duplicated().sum()
    stats["exact_duplicates_removed"] = int(exact_dups)
    df = df.drop_duplicates().reset_index(drop=True)

    partial_dups = df.duplicated(subset=["Customer_ID"]).sum()
    stats["partial_duplicates_removed"] = int(partial_dups)
    df = df.drop_duplicates(subset=["Customer_ID"], keep="first").reset_index(drop=True)
    logger.info(f"Removed {exact_dups} exact and {partial_dups} partial duplicates")

    # 4. Missing-value handling
    #    - Numeric: median (robust to outliers vs mean)
    #    - Categorical: mode (most frequent label)
    #    - Dates: forward-fill (assumes ordering proxy)
    stats["missing_before_impute"] = df.isna().sum().to_dict()

    for col in ["Age", "Purchase_Amount"]:
        if df[col].isna().any():
            med = df[col].median()
            df[col] = df[col].fillna(med)
            logger.info(f"Filled {col} missing with median={med}")

    for col in ["Gender", "Country"]:
        if df[col].isna().any():
            mode = df[col].mode(dropna=True)
            if not mode.empty:
                df[col] = df[col].fillna(mode.iloc[0])
                logger.info(f"Filled {col} missing with mode={mode.iloc[0]}")

    if df["Registration_Date"].isna().any():
        df["Registration_Date"] = df["Registration_Date"].ffill().bfill()
        logger.info("Forward/backward-filled Registration_Date")

    # Drop rows still missing required identifiers (Customer_ID, Name, Email)
    before = len(df)
    df = df.dropna(subset=["Customer_ID", "Name"]).reset_index(drop=True)
    stats["rows_dropped_missing_required"] = before - len(df)

    # Format dates as YYYY-MM-DD strings for the output file
    df["Registration_Date"] = pd.to_datetime(df["Registration_Date"]).dt.strftime("%Y-%m-%d")

    stats["final_rows"] = len(df)
    stats["missing_after_impute"] = df.isna().sum().to_dict()
    return df, stats
