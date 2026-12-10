import pytest
from unittest.mock import patch
from pydantic import ValidationError

from agents.repair_agent import RepairAgent
from pipeline.transformation_plan import TransformationPlan, Transformation


@pytest.fixture
def repair_agent():
    return RepairAgent()


@patch("agents.repair_agent.ollama.chat")
def test_repair_plan_valid_json(mock_ollama_chat, repair_agent):
    mock_ollama_chat.return_value = {
        "message": {
            "content": """
            {
                "transformations": [
                    {
                        "column": "age",
                        "operation": "fill_missing",
                        "parameters": {"value": 0}
                    },
                    {
                        "column": "name",
                        "operation": "rename_column",
                        "parameters": {"new_name": "full_name"}
                    }
                ]
            }
            """
        }
    }

    response = repair_agent.repair_plan(
        "Fill missing values in age with 0 and rename name to full_name.",
        {
            "columns": ["age", "name"],
            "data_types": {"age": "int64", "name": "object"}
        },
        {
            "transformations": [
                {
                    "column": "age",
                    "operation": "fill_missing",
                    "parameters": {"value": 0}
                },
                {
                    "column": "name",
                    "operation": "rename_column",
                    "parameters": {"new_name": "full_name"}
                }
            ]
        },
        "Failed to fill missing values in age."
    )

    assert isinstance(response, TransformationPlan)
    assert len(response.transformations) == 2

    assert response.transformations[0] == Transformation(
        column="age",
        operation="fill_missing",
        parameters={"value": 0}
    )

    assert response.transformations[1] == Transformation(
        column="name",
        operation="rename_column",
        parameters={"new_name": "full_name"}
    )


@patch("agents.repair_agent.ollama.chat")
def test_repair_plan_invalid_json(mock_ollama_chat, repair_agent):
    mock_ollama_chat.return_value = {
        "message": {
            "content": "{invalid json"
        }
    }

    with pytest.raises(ValidationError):
        repair_agent.repair_plan(
            "Clean the data.",
            {
                "columns": ["age", "name"],
                "data_types": {"age": "int64", "name": "object"}
            },
            {
                "transformations": [
                    {
                        "column": "age",
                        "operation": "fill_missing",
                        "parameters": {"value": 0}
                    },
                    {
                        "column": "name",
                        "operation": "rename_column",
                        "parameters": {"new_name": "full_name"}
                    }
                ]
            },
            "Failed to fill missing values in age."
        )


@patch("agents.repair_agent.ollama.chat")
def test_repair_plan_unsupported_operation(
    mock_ollama_chat,
    repair_agent
):
    mock_ollama_chat.return_value = {
        "message": {
            "content": """
            {
                "transformations": [
                    {
                        "column": "age",
                        "operation": "fill_missing",
                        "parameters": {"value": 0}
                    },
                    {
                        "column": "name",
                        "operation": "unsupported_operation",
                        "parameters": {}
                    }
                ]
            }
            """
        }
    }

    with pytest.raises(ValidationError):
        repair_agent.repair_plan(
            "Clean the data.",
            {
                "columns": ["age", "name"],
                "data_types": {"age": "int64", "name": "object"}
            },
            {
                "transformations": [
                    {
                        "column": "age",
                        "operation": "fill_missing",
                        "parameters": {"value": 0}
                    },
                    {
                        "column": "name",
                        "operation": "rename_column",
                        "parameters": {"new_name": "full_name"}
                    }
                ]
            },
            "Failed to fill missing values in age."
        )


@patch("agents.repair_agent.ollama.chat")
def test_repair_plan_failed_plan_serialization(mock_ollama_chat, repair_agent):
    mock_ollama_chat.return_value = {
        "message": {
            "content": """
            {
                "transformations": [
                    {
                        "column": "age",
                        "operation": "fill_missing",
                        "parameters": {"value": 0}
                    },
                    {
                        "column": "name",
                        "operation": "rename_column",
                        "parameters": {"new_name": "full_name"}
                    }
                ]
            }
            """
        }
    }

    response = repair_agent.repair_plan(
        "Clean the data.",
        {
            "columns": ["age", "name"],
            "data_types": {"age": "int64", "name": "object"}
        },
        TransformationPlan(
            transformations=[
                Transformation(
                    column="age",
                    operation="fill_missing",
                    parameters={"value": 0}
                ),
                Transformation(
                    column="name",
                    operation="rename_column",
                    parameters={"new_name": "full_name"}
                )
            ]
        ),
        "Failed to fill missing values in age."
    )

    assert isinstance(response, TransformationPlan)
