# Arrest Data Analyzer

A multi-page Streamlit web application for analyzing arrest records data. Upload any CSV with arrest data and instantly get demographic breakdowns, temporal trends, charge category analysis, and exportable reports.

## Features

- **CSV Upload** — drag-and-drop any arrest records CSV; auto-detects columns, normalizes gender, infers charge categories from charge text
- **Overview Dashboard** — summary KPIs, arrests by category, top charges, disposition breakdown
- **Charts & Trends** — year/month bar charts, category trend lines, gender/race demographics, age distribution
- **Export** — download color-coded Excel workbook or filtered CSV

## Tech Stack

- Python 3.10+
- Streamlit (multi-page app)
- pandas for data processing
- openpyxl for Excel export

## Setup

```bash
pip install streamlit pandas openpyxl
streamlit run app.py
```

## CSV Format

Required columns: `arrest_date`, `charge`

Optional: `age`, `gender`, `race`, `charge_category`, `disposition`, `zip_code`, `precinct`

Column names are normalized automatically (spaces → underscores, case-insensitive).

## Charge Categories

Automatically inferred from charge text if not provided:

| Category | Keywords |
|----------|----------|
| Violent Crime | assault, murder, robbery, rape, homicide, battery |
| Property Crime | theft, burglary, larceny, vandalism, arson, fraud |
| Drug Offense | drug, narcotic, cocaine, heroin, marijuana, meth, possess |
| DUI/Traffic | DUI, DWI, traffic, reckless driving, vehicle |
| Weapons | weapon, firearm, gun, knife |
| White Collar | embezzle, wire fraud, tax evasion, insider, money laundering |
| Public Order | disorderly, trespass, loitering, curfew, disturb |

## Tests

```bash
pip install pytest
pytest tests/ -v
```

36 tests covering ingestion, normalization, and all analytics functions.
