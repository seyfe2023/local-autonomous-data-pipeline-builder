
import pytest
import pandas as pd

from pipeline.transformation_plan import TransformationPlan, Transformation
from pipeline.transformation_executor import execute_transformation_plan


def test_execute_transformation_plan():
    # Test 1: Fill missing values
    df = pd.DataFrame({
        "A": [1, None, 3],
        "B": ["a", "b", None]
    })

    plan = TransformationPlan(transformations=[
        Transformation(
            column="A",
            operation="fill_missing",
            parameters={"value": 0}
        ),
        Transformation(
            column="B",
            operation="fill_missing",
            parameters={"value": "missing"}
        )
    ])

    expected_df = pd.DataFrame({
        "A": [1.0, 0.0, 3.0],
        "B": ["a", "b", "missing"]
    })

    assert execute_transformation_plan(plan, df).equals(expected_df)

    # Test 2: Drop missing values
    df = pd.DataFrame({
        "A": [1, None, 3],
        "B": ["a", "b", None]
    })

    plan = TransformationPlan(transformations=[
        Transformation(column="A", operation="drop_missing"),
        Transformation(column="B", operation="drop_missing")
    ])

    expected_df = pd.DataFrame({
        "A": [1.0],
        "B": ["a"]
    })

    assert execute_transformation_plan(plan, df).equals(expected_df)

    # Test 3: Rename column
    df = pd.DataFrame({"A": [1, 2, 3]})

    plan = TransformationPlan(transformations=[
        Transformation(
            column="A",
            operation="rename_column",
            parameters={"new_name": "B"}
        )
    ])

    expected_df = pd.DataFrame({"B": [1, 2, 3]})

    assert execute_transformation_plan(plan, df).equals(expected_df)

    # Test 4: Drop column
    df = pd.DataFrame({
        "A": [1, 2, 3],
        "B": ["a", "b", "c"]
    })

    plan = TransformationPlan(transformations=[
        Transformation(column="A", operation="drop_column")
    ])

    expected_df = pd.DataFrame({"B": ["a", "b", "c"]})

    assert execute_transformation_plan(plan, df).equals(expected_df)

    # Test 5: Convert data types
    df = pd.DataFrame({
        "A": ["1", "2", "3"],
        "B": ["a", "b", "c"]
    })

    plan = TransformationPlan(transformations=[
        Transformation(
            column="A",
            operation="convert_dtype",
            parameters={"dtype": "int64"}
        ),
        Transformation(
            column="B",
            operation="convert_dtype",
            parameters={"dtype": "string"}
        )
    ])

    result = execute_transformation_plan(plan, df)

    assert result["A"].dtype == "int64"
    assert result["B"].dtype == "string"
    assert result["A"].tolist() == [1, 2, 3]

    # Test 6: Invalid plan
    plan = TransformationPlan(transformations=[
        Transformation(
            column="A",
            operation="fill_missing",
            parameters={"value": None}
        )
    ])

    with pytest.raises(ValueError):
        execute_transformation_plan(plan, df)

    # Test 7: Invalid column name
    plan = TransformationPlan(transformations=[
        Transformation(
            column="C",
            operation="fill_missing",
            parameters={"value": 0}
        )
    ])

    with pytest.raises(ValueError):
        execute_transformation_plan(plan, df)

    # Test 8: Multiple operations in sequence
    df = pd.DataFrame({
        "A": [1, None, 3],
        "B": ["a", "b", None]
    })

    plan = TransformationPlan(transformations=[
        Transformation(
            column="A",
            operation="fill_missing",
            parameters={"value": 0}
        ),
        Transformation(column="B", operation="drop_missing"),
        Transformation(
            column="A",
            operation="rename_column",
            parameters={"new_name": "C"}
        )
    ])

    expected_df = pd.DataFrame({
        "C": [1.0, 0.0],
        "B": ["a", "b"]
    })

    assert execute_transformation_plan(plan, df).equals(expected_df)

    # Test 9: Original DataFrame remains unchanged
    df = pd.DataFrame({"A": [1, 2, 3]})
    original_df = df.copy()

    plan = TransformationPlan(transformations=[
        Transformation(
            column="A",
            operation="rename_column",
            parameters={"new_name": "B"}
        )
    ])

    execute_transformation_plan(plan, df)

    assert df.equals(original_df)
