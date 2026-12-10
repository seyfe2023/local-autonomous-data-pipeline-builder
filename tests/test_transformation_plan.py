import pytest
from pydantic import ValidationError
from pipeline.transformation_plan import Transformation, TransformationPlan

def test_valid_transformation():
    transformation = Transformation(column="example_column", operation="fill_missing")
    assert transformation.column == "example_column"
    assert transformation.operation == "fill_missing"

def test_valid_transformation_plan_two_transformations():
    transformation1 = Transformation(column="column1", operation="drop_missing")
    transformation2 = Transformation(column="column2", operation="rename_column")
    transformation_plan = TransformationPlan(transformations=[transformation1, transformation2])
    assert len(transformation_plan.transformations) == 2
    assert transformation_plan.transformations[0].column == "column1"
    assert transformation_plan.transformations[0].operation == "drop_missing"
    assert transformation_plan.transformations[1].column == "column2"
    assert transformation_plan.transformations[1].operation == "rename_column"

def test_invalid_operation_name():
    with pytest.raises(ValidationError):
        Transformation(column="example_column", operation="invalid_operation")

def test_empty_column_name():
    with pytest.raises(ValidationError):
        Transformation(column="", operation="fill_missing")

def test_empty_transformation_list():
    with pytest.raises(ValidationError):
        TransformationPlan(transformations=[])

def test_unexpected_field_in_transformation():
    with pytest.raises(ValidationError):
        Transformation(column="example_column", operation="fill_missing", unexpected_field="value")

def test_unexpected_field_in_transformation_plan():
    with pytest.raises(ValidationError):
        TransformationPlan(transformations=[Transformation(column="example_column", operation="fill_missing")], unexpected_field="value")

def test_missing_parameters_default_to_empty_dict():
    transformation = Transformation(column="example_column", operation="fill_missing")
    assert transformation.parameters == {}
