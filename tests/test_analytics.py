import pytest
import pandas as pd
from src.ingestion import parse_upload
from src.analytics import (
    summary_stats, by_category, by_year, by_month, by_gender,
    by_race, age_distribution, top_charges, category_by_year,
)

SAMPLE_CSV = b"""arrest_date,charge,age,gender,race,charge_category
2022-01-05,Aggravated Assault,28,Male,Black,Violent Crime
2022-06-10,Drug Possession,22,Female,Hispanic,Drug Offense
2022-11-20,Burglary,35,Male,White,Property Crime
2023-03-15,DUI Alcohol,41,Male,White,DUI/Traffic
2023-08-22,Aggravated Assault,30,Male,Black,Violent Crime
2024-02-01,Drug Distribution,25,Male,Hispanic,Drug Offense
"""


@pytest.fixture
def sample_df():
    return parse_upload(SAMPLE_CSV)


class TestSummaryStats:
    def test_total_arrests(self, sample_df):
        stats = summary_stats(sample_df)
        assert stats["total_arrests"] == 6

    def test_date_range_present(self, sample_df):
        stats = summary_stats(sample_df)
        assert "2022" in stats["date_range"]

    def test_avg_age(self, sample_df):
        stats = summary_stats(sample_df)
        assert stats["avg_age"] is not None
        assert 20 < stats["avg_age"] < 50


class TestByCategory:
    def test_returns_dataframe(self, sample_df):
        result = by_category(sample_df)
        assert isinstance(result, pd.DataFrame)

    def test_has_count_column(self, sample_df):
        result = by_category(sample_df)
        assert "count" in result.columns

    def test_sorted_descending(self, sample_df):
        result = by_category(sample_df)
        counts = result["count"].tolist()
        assert counts == sorted(counts, reverse=True)


class TestByYear:
    def test_returns_dataframe(self, sample_df):
        result = by_year(sample_df)
        assert isinstance(result, pd.DataFrame)

    def test_covers_all_years(self, sample_df):
        result = by_year(sample_df)
        years = result["year"].tolist()
        assert 2022 in years
        assert 2023 in years
        assert 2024 in years

    def test_sorted_by_year(self, sample_df):
        result = by_year(sample_df)
        years = result["year"].tolist()
        assert years == sorted(years)


class TestByMonth:
    def test_returns_dataframe(self, sample_df):
        result = by_month(sample_df)
        assert isinstance(result, pd.DataFrame)

    def test_filter_by_year(self, sample_df):
        result = by_month(sample_df, 2022)
        assert len(result) > 0


class TestByGender:
    def test_returns_dataframe(self, sample_df):
        result = by_gender(sample_df)
        assert isinstance(result, pd.DataFrame)

    def test_male_in_results(self, sample_df):
        result = by_gender(sample_df)
        assert "Male" in result["gender"].values


class TestTopCharges:
    def test_returns_n_rows(self, sample_df):
        result = top_charges(sample_df, 3)
        assert len(result) <= 3

    def test_sorted_descending(self, sample_df):
        result = top_charges(sample_df, 10)
        counts = result["count"].tolist()
        assert counts == sorted(counts, reverse=True)


class TestAgeDistribution:
    def test_returns_dataframe(self, sample_df):
        result = age_distribution(sample_df)
        assert isinstance(result, pd.DataFrame)

    def test_has_age_group_and_count(self, sample_df):
        result = age_distribution(sample_df)
        if not result.empty:
            assert "age_group" in result.columns
            assert "count" in result.columns


class TestCategoryByYear:
    def test_returns_dataframe(self, sample_df):
        result = category_by_year(sample_df)
        assert isinstance(result, pd.DataFrame)

    def test_has_year_and_category(self, sample_df):
        result = category_by_year(sample_df)
        assert "year" in result.columns
        assert "charge_category" in result.columns
