"""
sample_data_generator.py
------------------------
Generates a realistic *dirty* dataset for testing the cleaning pipeline.

The dataset purposely contains:
  - duplicate rows
  - missing values
  - inconsistent date formats
  - invalid email addresses
  - inconsistent phone number formats
  - mixed capitalization & extra whitespace
  - invalid ages (negative, > 100)
  - inconsistent categorical labels (gender, country)
  - negative purchase amounts (invalid)
"""

import os
import random
import numpy as np
import pandas as pd

RNG = np.random.default_rng(42)
random.seed(42)


def generate_dirty_dataset(n: int = 200, out_path: str = "sample_dirty_dataset.csv") -> pd.DataFrame:
    first_names = ["alice", "BOB", " Charlie", "diana ", "EVE", "frank", "Grace", "henry", "  iris", "jack"]
    last_names = ["Smith", "JONES", "brown", " Taylor", "wilson ", "Anderson", "thomas", "MOORE"]
    genders_raw = ["Male", "male", "M", "f", "Female", "FEMALE", "female ", "Other", "unknown", None]
    countries_raw = ["USA", "U.S.A.", "united states", "INDIA", "india ", " India", "UK", "united kingdom",
                     "Germany", "germany", "GERMANY", "France", "france", "Canada", "canada", None]
    date_formats = ["%Y-%m-%d", "%d/%m/%Y", "%m-%d-%Y", "%d-%b-%Y", "%B %d, %Y"]

    rows = []
    for i in range(1, n + 1):
        fn = random.choice(first_names)
        ln = random.choice(last_names)
        name = f"{fn} {ln}"

        # Email — sometimes invalid / inconsistent case / extra spaces
        email_choice = random.random()
        if email_choice < 0.1:
            email = f"{fn.strip()}.at.{ln.strip()}.com"  # invalid (no @)
        elif email_choice < 0.2:
            email = None
        else:
            email = f" {fn.strip()}.{ln.strip()}@Example.COM "
            if random.random() < 0.1:
                email = email.replace("@", "@@")  # invalid

        # Phone — multiple formats
        phone_styles = [
            f"+1-555-{RNG.integers(1000, 9999)}",
            f"(555) {RNG.integers(100, 999)}-{RNG.integers(1000, 9999)}",
            f"555.{RNG.integers(100, 999)}.{RNG.integers(1000, 9999)}",
            f"555{RNG.integers(1000000, 9999999)}",
            "not-a-number",
            None,
        ]
        phone = random.choice(phone_styles)

        # Age — some invalid
        age_roll = random.random()
        if age_roll < 0.05:
            age = -5
        elif age_roll < 0.08:
            age = 250
        elif age_roll < 0.15:
            age = None
        else:
            age = int(RNG.integers(18, 80))

        gender = random.choice(genders_raw)
        country = random.choice(countries_raw)

        # Date — mixed formats / some invalid
        if random.random() < 0.08:
            reg_date = "31/02/2023"  # invalid date
        elif random.random() < 0.1:
            reg_date = None
        else:
            year = int(RNG.integers(2018, 2025))
            month = int(RNG.integers(1, 13))
            day = int(RNG.integers(1, 28))
            d = pd.Timestamp(year=year, month=month, day=day)
            reg_date = d.strftime(random.choice(date_formats))

        # Purchase amount — sometimes negative or missing
        pa_roll = random.random()
        if pa_roll < 0.05:
            purchase = -float(RNG.integers(10, 500))
        elif pa_roll < 0.12:
            purchase = None
        else:
            purchase = round(float(RNG.uniform(5, 2000)), 2)

        rows.append({
            "Customer_ID": i,
            "Name": name,
            "Email": email,
            "Phone": phone,
            "Age": age,
            "Gender": gender,
            "Country": country,
            "Registration_Date": reg_date,
            "Purchase_Amount": purchase,
        })

    df = pd.DataFrame(rows)

    # Inject exact duplicates (~10%)
    dup_idx = RNG.choice(df.index, size=max(1, n // 10), replace=False)
    df = pd.concat([df, df.loc[dup_idx]], ignore_index=True)

    # Inject a few near-duplicates (same Customer_ID, slight variations)
    near = df.sample(5, random_state=1).copy()
    near["Name"] = near["Name"].str.upper()
    df = pd.concat([df, near], ignore_index=True)

    df = df.sample(frac=1, random_state=7).reset_index(drop=True)

    os.makedirs(os.path.dirname(out_path), exist_ok=True) if os.path.dirname(out_path) else None
    df.to_csv(out_path, index=False)
    return df


if __name__ == "__main__":
    df = generate_dirty_dataset(200, "data/raw/sample_dirty_dataset.csv")
    print(f"Generated dirty dataset: {df.shape}")
