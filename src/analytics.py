from typing import Optional
import pandas as pd


def summary_stats(df: pd.DataFrame) -> dict:
    total = len(df)
    date_range = (
        f"{df['arrest_date'].min().date()} to {df['arrest_date'].max().date()}"
        if not df["arrest_date"].isna().all() else "Unknown"
    )
    return {
        "total_arrests": total,
        "date_range": date_range,
        "unique_charges": df["charge"].nunique(),
        "charge_categories": df["charge_category"].nunique(),
        "years_covered": sorted(df["year"].unique().tolist()),
        "avg_age": round(df[df["age"] > 0]["age"].mean(), 1) if (df["age"] > 0).any() else None,
    }


def by_category(df: pd.DataFrame) -> pd.DataFrame:
    return (
        df.groupby("charge_category").size()
        .reset_index(name="count")
        .sort_values("count", ascending=False)
    )


def by_year(df: pd.DataFrame) -> pd.DataFrame:
    valid = df[df["year"] > 0]
    return (
        valid.groupby("year").size()
        .reset_index(name="count")
        .sort_values("year")
    )


def by_month(df: pd.DataFrame, year: Optional[int] = None) -> pd.DataFrame:
    subset = df[df["year"] == year] if year else df
    valid = subset[subset["month"] > 0]
    return (
        valid.groupby("month").size()
        .reset_index(name="count")
        .sort_values("month")
    )


def by_gender(df: pd.DataFrame) -> pd.DataFrame:
    return (
        df.groupby("gender").size()
        .reset_index(name="count")
        .sort_values("count", ascending=False)
    )


def by_race(df: pd.DataFrame) -> pd.DataFrame:
    if "race" not in df.columns:
        return pd.DataFrame(columns=["race", "count"])
    return (
        df.groupby("race").size()
        .reset_index(name="count")
        .sort_values("count", ascending=False)
    )


def age_distribution(df: pd.DataFrame, bins: int = 10) -> pd.DataFrame:
    valid = df[df["age"] > 0]["age"]
    if valid.empty:
        return pd.DataFrame(columns=["age_group", "count"])
    cut = pd.cut(valid, bins=bins)
    counts = cut.value_counts().sort_index()
    return pd.DataFrame({
        "age_group": counts.index.astype(str),
        "count": counts.values,
    })


def top_charges(df: pd.DataFrame, n: int = 10) -> pd.DataFrame:
    return (
        df.groupby("charge").size()
        .reset_index(name="count")
        .sort_values("count", ascending=False)
        .head(n)
    )


def category_by_year(df: pd.DataFrame) -> pd.DataFrame:
    valid = df[df["year"] > 0]
    return (
        valid.groupby(["year", "charge_category"]).size()
        .reset_index(name="count")
    )


def disposition_breakdown(df: pd.DataFrame) -> pd.DataFrame:
    if "disposition" not in df.columns:
        return pd.DataFrame(columns=["disposition", "count"])
    return (
        df[df["disposition"] != "Unknown"].groupby("disposition").size()
        .reset_index(name="count")
        .sort_values("count", ascending=False)
    )
