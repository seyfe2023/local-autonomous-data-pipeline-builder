
import pytest
from unittest.mock import patch
from pydantic import ValidationError

from agents.planning_agent import PlanningAgent, TransformationPlan
from pipeline.transformation_plan import Transformation


@pytest.fixture
def planning_agent():
    return PlanningAgent()


@patch("agents.planning_agent.ollama.chat")
def test_generate_plan_valid_json(mock_ollama_chat, planning_agent):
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

    response = planning_agent.generate_plan(
        "Fill missing values in age with 0 and rename name to full_name.",
        {
            "columns": ["age", "name"],
            "data_types": {"age": "int64", "name": "object"}
        }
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


@patch("agents.planning_agent.ollama.chat")
def test_generate_plan_invalid_json(mock_ollama_chat, planning_agent):
    mock_ollama_chat.return_value = {
        "message": {
            "content": "{invalid json"
        }
    }

    with pytest.raises(ValidationError):
        planning_agent.generate_plan(
            "Clean the data.",
            {
                "columns": ["age", "name"],
                "data_types": {"age": "int64", "name": "object"}
            }
        )


@patch("agents.planning_agent.ollama.chat")
def test_generate_plan_unsupported_operation(
    mock_ollama_chat,
    planning_agent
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
        planning_agent.generate_plan(
            "Clean the data.",
            {
                "columns": ["age", "name"],
                "data_types": {"age": "int64", "name": "object"}
            }
        )
