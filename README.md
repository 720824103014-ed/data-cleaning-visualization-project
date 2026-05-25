# Data Cleaning & Structural Validation System

Transform raw, messy datasets into clean, validated, analysis-ready data — with
full reports, visualizations, and logs. Internship-ready Python project.

## Features
- Load CSV / Excel with encoding fallback
- Detect & remove exact + partial duplicates
- Intelligent missing-value handling (median / mode / ffill)
- Standardize emails, phones, dates, names, gender, country
- Structural & regex validation (schema, types, ranges)
- Data Quality Score (Completeness, Uniqueness, Validity, Consistency, Accuracy)
- TXT / CSV / Excel reports
- Visualizations: missing values, row counts, quality score, invalid records, correlation heatmap
- Full logging to `logs/project.log`
- Synthetic dirty-data generator for instant demo

## Tech Stack
Python · Pandas · NumPy · Matplotlib · Seaborn · OpenPyXL · Regex · Logging

## Project Structure
```
data_cleaning_project/
├── data/
│   ├── raw/                 # input datasets (dirty)
│   └── cleaned/             # cleaned_dataset.csv
├── reports/                 # quality_report.txt, validation_report.csv, cleaning_report.xlsx
├── logs/                    # project.log
├── visuals/                 # PNG charts
├── src/
│   ├── data_loader.py
│   ├── cleaner.py
│   ├── validator.py
│   ├── visualizer.py
│   ├── report_generator.py
│   ├── sample_data_generator.py
│   ├── logger_config.py
│   └── main.py
├── requirements.txt
└── README.md
```

## Installation
```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Run
```bash
python -m src.main
```
The pipeline will:
1. Generate a dirty dataset at `data/raw/sample_dirty_dataset.csv` (if missing)
2. Clean and validate it
3. Write `data/cleaned/cleaned_dataset.csv`
4. Write reports to `reports/`
5. Write charts to `visuals/`
6. Append actions to `logs/project.log`

## Module Overview
| File | Purpose |
|---|---|
| `data_loader.py` | Safe CSV/Excel loading with encoding fallback |
| `cleaner.py` | Standardization, duplicate removal, missing-value imputation |
| `validator.py` | Schema, regex, range checks + Data Quality Score |
| `visualizer.py` | Matplotlib/Seaborn charts of data quality |
| `report_generator.py` | TXT/CSV/Excel reports |
| `sample_data_generator.py` | Creates realistic dirty data |
| `logger_config.py` | Centralized logger |
| `main.py` | Pipeline orchestrator |

## Sample Output
- `data/cleaned/cleaned_dataset.csv`
- `reports/quality_report.txt`
- `reports/validation_report.csv`
- `reports/cleaning_report.xlsx`
- `visuals/missing_values.png`, `visuals/quality_score.png`, `visuals/correlation_heatmap.png`, etc.

## Future Improvements
- Streamlit dashboard for interactive validation
- Great Expectations / Pandera schema layer
- Outlier detection (IQR / Z-score / IsolationForest)
- AI-based anomaly detection
- Automatic schema inference from new datasets
