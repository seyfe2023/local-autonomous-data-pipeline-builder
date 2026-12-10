
import pytest
import pandas as pd

from pipeline.transformation_plan import Transformation, TransformationPlan
from pipeline.transformation_validator import validate_transformation_plan


@pytest.fixture
def sample_df():
    return pd.DataFrame({
        "name": ["Alice", "Bob", "Charlie"],
        "age": [30, 25, None],
        "salary": [50000, 60000, 70000]
    })


def make_plan(*transformations):
    return TransformationPlan(transformations=list(transformations))


# 1. Valid transformation plans

def test_valid_fill_missing(sample_df):
    plan = make_plan(
        Transformation(
            column="age",
            operation="fill_missing",
            parameters={"value": 0}
        )
    )
    assert validate_transformation_plan(plan, sample_df) is True


def test_valid_drop_missing(sample_df):
    plan = make_plan(
        Transformation(column="age", operation="drop_missing")
    )
    assert validate_transformation_plan(plan, sample_df) is True


def test_valid_rename_column(sample_df):
    plan = make_plan(
        Transformation(
            column="name",
            operation="rename_column",
            parameters={"new_name": "full_name"}
        )
    )
    assert validate_transformation_plan(plan, sample_df) is True


def test_valid_drop_column(sample_df):
    plan = make_plan(
        Transformation(column="salary", operation="drop_column")
    )
    assert validate_transformation_plan(plan, sample_df) is True


def test_valid_convert_dtype(sample_df):
    plan = make_plan(
        Transformation(
            column="age",
            operation="convert_dtype",
            parameters={"dtype": "int64"}
        )
    )
    assert validate_transformation_plan(plan, sample_df) is True


# 2. Invalid input types

def test_invalid_plan_type(sample_df):
    with pytest.raises(ValueError):
        validate_transformation_plan({}, sample_df)


def test_invalid_dataframe_type():
    plan = make_plan(
        Transformation(column="age", operation="drop_missing")
    )
    with pytest.raises(ValueError):
        validate_transformation_plan(plan, "not a dataframe")


# 3. Column existence

def test_nonexistent_column(sample_df):
    plan = make_plan(
        Transformation(column="unknown", operation="drop_missing")
    )
    with pytest.raises(ValueError, match="does not exist"):
        validate_transformation_plan(plan, sample_df)


# 4. fill_missing validation

def test_fill_missing_without_value(sample_df):
    plan = make_plan(
        Transformation(column="age", operation="fill_missing")
    )
    with pytest.raises(ValueError):
        validate_transformation_plan(plan, sample_df)


def test_fill_missing_with_none(sample_df):
    plan = make_plan(
        Transformation(
            column="age",
            operation="fill_missing",
            parameters={"value": None}
        )
    )
    with pytest.raises(ValueError):
        validate_transformation_plan(plan, sample_df)


def test_fill_missing_with_nan(sample_df):
    plan = make_plan(
        Transformation(
            column="age",
            operation="fill_missing",
            parameters={"value": float("nan")}
        )
    )
    with pytest.raises(ValueError):
        validate_transformation_plan(plan, sample_df)


def test_fill_missing_with_extra_parameter(sample_df):
    plan = make_plan(
        Transformation(
            column="age",
            operation="fill_missing",
            parameters={"value": 0, "extra": 10}
        )
    )
    with pytest.raises(ValueError):
        validate_transformation_plan(plan, sample_df)


# 5. drop_missing validation

def test_drop_missing_with_extra_parameter(sample_df):
    plan = make_plan(
        Transformation(
            column="age",
            operation="drop_missing",
            parameters={"unexpected": 10}
        )
    )
    with pytest.raises(ValueError):
        validate_transformation_plan(plan, sample_df)


def test_drop_missing_preserves_column_for_next_transformation(sample_df):
    plan = make_plan(
        Transformation(column="age", operation="drop_missing"),
        Transformation(
            column="age",
            operation="fill_missing",
            parameters={"value": 0}
        )
    )
    assert validate_transformation_plan(plan, sample_df) is True


# 6. rename_column validation

def test_rename_column_without_new_name(sample_df):
    plan = make_plan(
        Transformation(column="name", operation="rename_column")
    )
    with pytest.raises(ValueError):
        validate_transformation_plan(plan, sample_df)


def test_rename_column_with_empty_name(sample_df):
    plan = make_plan(
        Transformation(
            column="name",
            operation="rename_column",
            parameters={"new_name": ""}
        )
    )
    with pytest.raises(ValueError):
        validate_transformation_plan(plan, sample_df)


def test_rename_column_with_existing_name(sample_df):
    plan = make_plan(
        Transformation(
            column="name",
            operation="rename_column",
            parameters={"new_name": "age"}
        )
    )
    with pytest.raises(ValueError):
        validate_transformation_plan(plan, sample_df)


def test_rename_column_with_extra_parameter(sample_df):
    plan = make_plan(
        Transformation(
            column="name",
            operation="rename_column",
            parameters={"new_name": "full_name", "extra": 10}
        )
    )
    with pytest.raises(ValueError):
        validate_transformation_plan(plan, sample_df)


def test_rename_updates_columns_for_next_transformation(sample_df):
    plan = make_plan(
        Transformation(
            column="name",
            operation="rename_column",
            parameters={"new_name": "full_name"}
        ),
        Transformation(
            column="full_name",
            operation="fill_missing",
            parameters={"value": "Unknown"}
        )
    )
    assert validate_transformation_plan(plan, sample_df) is True


# 7. drop_column validation

def test_drop_column_with_extra_parameter(sample_df):
    plan = make_plan(
        Transformation(
            column="salary",
            operation="drop_column",
            parameters={"unexpected": 10}
        )
    )
    with pytest.raises(ValueError):
        validate_transformation_plan(plan, sample_df)


def test_drop_column_removes_column_for_next_transformation(sample_df):
    plan = make_plan(
        Transformation(column="salary", operation="drop_column"),
        Transformation(column="salary", operation="drop_missing")
    )
    with pytest.raises(ValueError, match="does not exist"):
        validate_transformation_plan(plan, sample_df)


# 8. convert_dtype validation

def test_convert_dtype_with_invalid_dtype(sample_df):
    plan = make_plan(
        Transformation(
            column="age",
            operation="convert_dtype",
            parameters={"dtype": "invalid_type"}
        )
    )
    with pytest.raises(ValueError):
        validate_transformation_plan(plan, sample_df)


def test_convert_dtype_with_non_string_dtype(sample_df):
    plan = make_plan(
        Transformation(
            column="age",
            operation="convert_dtype",
            parameters={"dtype": ["int64"]}
        )
    )
    with pytest.raises(ValueError):
        validate_transformation_plan(plan, sample_df)


def test_convert_dtype_with_extra_parameter(sample_df):
    plan = make_plan(
        Transformation(
            column="age",
            operation="convert_dtype",
            parameters={"dtype": "int64", "extra": "value"}
        )
    )
    with pytest.raises(ValueError):
        validate_transformation_plan(plan, sample_df)


# 9. Original DataFrame must remain unchanged

def test_validator_does_not_modify_original_dataframe(sample_df):
    original_df = sample_df.copy(deep=True)

    plan = make_plan(
        Transformation(
            column="name",
            operation="rename_column",
            parameters={"new_name": "full_name"}
        ),
        Transformation(column="salary", operation="drop_column"),
        Transformation(
            column="age",
            operation="fill_missing",
            parameters={"value": 0}
        )
    )

    validate_transformation_plan(plan, sample_df)

    pd.testing.assert_frame_equal(sample_df, original_df)
