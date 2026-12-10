
from typing import Literal, Any
from pydantic import BaseModel, ConfigDict, Field


class Transformation(BaseModel):
    model_config = ConfigDict(extra="forbid")

    column: str = Field(..., min_length=1)

    operation: Literal[
        "fill_missing",
        "drop_missing",
        "drop_invalid",
        "rename_column",
        "drop_column",
        "convert_dtype"
    ]

    parameters: dict[str, Any] = Field(default_factory=dict)


class TransformationPlan(BaseModel):
    model_config = ConfigDict(extra="forbid")

    transformations: list[Transformation] = Field(..., min_length=1)
