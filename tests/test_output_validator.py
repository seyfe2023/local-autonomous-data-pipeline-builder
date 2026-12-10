
import pandas as pd
import pytest

from pipeline.output_validator import validate_output


def test_valid_dataframe():
    df = pd.DataFrame({
        "name": ["Alice", "Bob"],
        "age": [30, 25]
    })

    assert validate_output(df) is True


def test_invalid_input_type():
    with pytest.raises(TypeError):
        validate_output(["Alice", "Bob"])


def test_dataframe_without_columns():
    df = pd.DataFrame(index=[0, 1])

    with pytest.raises(ValueError):
        validate_output(df)


def test_duplicate_column_names():
    df = pd.DataFrame(
        [[1, 2]],
        columns=["age", "age"]
    )

    with pytest.raises(ValueError):
        validate_output(df)


def test_missing_required_columns():
    df = pd.DataFrame({
        "name": ["Alice"],
        "age": [30]
    })

    with pytest.raises(ValueError):
        validate_output(df, required_columns=["name", "city"])


def test_all_required_columns_exist():
    df = pd.DataFrame({
        "name": ["Alice"],
        "age": [30],
        "city": ["Berlin"]
    })

    assert validate_output(
        df,
        required_columns=["name", "age"]
    ) is True


def test_empty_dataframe_with_columns():
    df = pd.DataFrame(columns=["name", "age"])

    assert validate_output(df) is True
