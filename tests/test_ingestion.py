import pytest
import pandas as pd
from src.ingestion import parse_upload, validate_dataframe

BASIC_CSV = b"arrest_date,charge,age,gender,race\n2023-01-05,Assault,28,Male,Black\n2023-02-10,Drug Possession,22,Female,Hispanic"
MINIMAL_CSV = b"arrest_date,charge\n2023-01-05,Robbery\n2023-03-12,Burglary"
MISSING_CHARGE = b"arrest_date,age\n2023-01-05,25"
MISSING_DATE = b"charge,age\nAssault,28"


class TestParseUpload:
    def test_basic_csv_parsed(self):
        df = parse_upload(BASIC_CSV)
        assert len(df) == 2

    def test_minimal_csv_parsed(self):
        df = parse_upload(MINIMAL_CSV)
        assert len(df) == 2

    def test_missing_charge_raises(self):
        with pytest.raises(ValueError, match="Missing required column"):
            parse_upload(MISSING_CHARGE)

    def test_missing_date_raises(self):
        with pytest.raises(ValueError):
            parse_upload(MISSING_DATE)

    def test_arrest_date_is_datetime(self):
        df = parse_upload(BASIC_CSV)
        assert pd.api.types.is_datetime64_any_dtype(df["arrest_date"])

    def test_year_column_created(self):
        df = parse_upload(BASIC_CSV)
        assert "year" in df.columns
        assert df["year"].iloc[0] == 2023

    def test_month_column_created(self):
        df = parse_upload(BASIC_CSV)
        assert "month" in df.columns
        assert df["month"].iloc[0] == 1

    def test_optional_columns_filled(self):
        df = parse_upload(MINIMAL_CSV)
        for col in ["age", "gender", "charge_category"]:
            assert col in df.columns

    def test_gender_normalized(self):
        csv = b"arrest_date,charge,gender\n2023-01-01,Assault,m\n2023-01-02,Theft,f"
        df = parse_upload(csv)
        assert df["gender"].iloc[0] == "Male"
        assert df["gender"].iloc[1] == "Female"

    def test_charge_category_inferred_violent(self):
        csv = b"arrest_date,charge\n2023-01-01,Aggravated Assault"
        df = parse_upload(csv)
        assert df["charge_category"].iloc[0] == "Violent Crime"

    def test_charge_category_inferred_drug(self):
        csv = b"arrest_date,charge\n2023-01-01,Drug Possession - Cocaine"
        df = parse_upload(csv)
        assert df["charge_category"].iloc[0] == "Drug Offense"

    def test_charge_category_inferred_property(self):
        csv = b"arrest_date,charge\n2023-01-01,Grand Larceny"
        df = parse_upload(csv)
        assert df["charge_category"].iloc[0] == "Property Crime"

    def test_column_names_normalized(self):
        csv = b"Arrest Date,Charge\n2023-01-01,Assault"
        df = parse_upload(csv)
        assert "arrest_date" in df.columns
        assert "charge" in df.columns

    def test_age_numeric(self):
        df = parse_upload(BASIC_CSV)
        assert pd.api.types.is_numeric_dtype(df["age"])

    def test_invalid_age_becomes_zero(self):
        csv = b"arrest_date,charge,age\n2023-01-01,Assault,notanumber"
        df = parse_upload(csv)
        assert df["age"].iloc[0] == 0.0


class TestValidateDataframe:
    def test_clean_data_no_warnings(self):
        df = parse_upload(BASIC_CSV)
        assert validate_dataframe(df) == []

    def test_warns_on_empty(self):
        df = pd.DataFrame(columns=["arrest_date", "charge", "age", "gender",
                                   "charge_category", "disposition", "year", "month"])
        warnings = validate_dataframe(df)
        assert any("empty" in w.lower() for w in warnings)
