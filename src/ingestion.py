import io
import pandas as pd
from typing import Union

REQUIRED_COLUMNS = ["arrest_date", "charge"]
OPTIONAL_COLUMNS = {
    "age": 0,
    "gender": "Unknown",
    "race": "Unknown",
    "charge_category": "Other",
    "disposition": "Unknown",
    "zip_code": "",
    "precinct": "",
    "year": 0,
    "month": 0,
}

CHARGE_CATEGORIES = [
    "Violent Crime", "Property Crime", "Drug Offense", "DUI/Traffic",
    "Public Order", "Weapons", "White Collar", "Other",
]

GENDER_MAP = {"m": "Male", "f": "Female", "male": "Male", "female": "Female"}
RACE_LABELS = {"w": "White", "b": "Black", "h": "Hispanic", "a": "Asian",
               "o": "Other", "u": "Unknown"}


def _normalize_columns(df: pd.DataFrame) -> pd.DataFrame:
    df.columns = (
        df.columns.str.strip().str.lower()
        .str.replace(r"[^a-z0-9_]", "_", regex=True)
        .str.replace(r"_+", "_", regex=True)
        .str.strip("_")
    )
    return df


def _parse_date_column(df: pd.DataFrame) -> pd.DataFrame:
    for col in ["arrest_date", "date", "arrest_dt", "incident_date"]:
        if col in df.columns:
            df["arrest_date"] = pd.to_datetime(df[col], errors="coerce")
            if col != "arrest_date":
                df = df.drop(columns=[col])
            break
    if "arrest_date" not in df.columns:
        raise ValueError("Missing required column: arrest_date")
    df["year"] = df["arrest_date"].dt.year.fillna(0).astype(int)
    df["month"] = df["arrest_date"].dt.month.fillna(0).astype(int)
    return df


def _normalize_gender(df: pd.DataFrame) -> pd.DataFrame:
    if "gender" in df.columns:
        df["gender"] = df["gender"].str.strip().str.lower().map(
            lambda x: GENDER_MAP.get(x, "Unknown")
        )
    return df


def _normalize_charge_category(df: pd.DataFrame) -> pd.DataFrame:
    if "charge" in df.columns:
        charge_lower = df["charge"].str.lower().fillna("")
        conditions = [
            (charge_lower.str.contains(r"assault|murder|robbery|rape|homicide|battery", regex=True), "Violent Crime"),
            (charge_lower.str.contains(r"theft|burglary|larceny|vandalism|arson|fraud", regex=True), "Property Crime"),
            (charge_lower.str.contains(r"drug|narcotic|cocaine|heroin|marijuana|meth|possess", regex=True), "Drug Offense"),
            (charge_lower.str.contains(r"dui|dwi|traffic|reckless driving|vehicle", regex=True), "DUI/Traffic"),
            (charge_lower.str.contains(r"weapon|firearm|gun|knife", regex=True), "Weapons"),
            (charge_lower.str.contains(r"embezzle|wire fraud|tax evasion|insider|money launder", regex=True), "White Collar"),
            (charge_lower.str.contains(r"disorderly|trespass|loitering|curfew|disturb", regex=True), "Public Order"),
        ]
        df["charge_category"] = "Other"
        for mask, label in conditions:
            df.loc[mask & (df["charge_category"] == "Other"), "charge_category"] = label
    return df


def parse_upload(data: Union[bytes, io.BytesIO]) -> pd.DataFrame:
    if isinstance(data, bytes):
        data = io.BytesIO(data)

    try:
        df = pd.read_csv(data)
    except Exception as e:
        raise ValueError(f"Could not parse CSV: {e}")

    df = _normalize_columns(df)

    for col in REQUIRED_COLUMNS:
        if col not in df.columns and col != "arrest_date":
            raise ValueError(f"Missing required column: {col}")

    df = _parse_date_column(df)

    for col, default in OPTIONAL_COLUMNS.items():
        if col not in df.columns:
            df[col] = default

    df = _normalize_gender(df)
    df = _normalize_charge_category(df)

    numeric_cols = ["age"]
    for col in numeric_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)

    df["charge"] = df["charge"].fillna("Unknown").astype(str)
    df["charge_category"] = df["charge_category"].fillna("Other")

    return df.reset_index(drop=True)


def validate_dataframe(df: pd.DataFrame) -> list[str]:
    warnings = []
    if df["arrest_date"].isna().any():
        n = df["arrest_date"].isna().sum()
        warnings.append(f"{n} row(s) have unparseable arrest dates and will be excluded from time-series analysis.")
    if (df["age"] == 0).sum() > len(df) * 0.5:
        warnings.append("More than 50% of age values are missing or zero.")
    if len(df) == 0:
        warnings.append("Dataset is empty.")
    return warnings
