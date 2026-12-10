
import pandas as pd

from pipeline.transformation_plan import TransformationPlan
from pipeline.transformation_validator import validate_transformation_plan


def execute_transformation_plan(
    plan: TransformationPlan,
    df: pd.DataFrame
) -> pd.DataFrame:
    """Execute a validated transformation plan on a copy of a DataFrame."""

    if not validate_transformation_plan(plan, df):
        raise ValueError("Invalid transformation plan")

    transformed_df = df.copy()

    for transformation in plan.transformations:
        column_name = transformation.column
        operation = transformation.operation
        parameters = transformation.parameters

        if operation == "fill_missing":
            value = parameters["value"]
            transformed_df[column_name] = (
                transformed_df[column_name].fillna(value)
            )

        elif operation == "drop_missing":
            transformed_df = transformed_df.dropna(
                subset=[column_name]
            )

        elif operation == "drop_invalid":
            dtype = parameters["dtype"]

            if dtype in {"int64", "float64"}:
                converted = pd.to_numeric(
                    transformed_df[column_name],
                    errors="coerce"
                )
                valid_mask = converted.notna()

                if dtype == "int64":
                    valid_mask &= (
                        converted.mod(1).eq(0)
                    )

            elif dtype == "datetime64[ns]":
                converted = pd.to_datetime(
                    transformed_df[column_name],
                    errors="coerce"
                )
                valid_mask = converted.notna()

            elif dtype == "bool":
                valid_values = {"true", "false"}
                valid_mask = (
                    transformed_df[column_name]
                    .astype("string")
                    .str.lower()
                    .isin(valid_values)
                )

            else:
                valid_mask = transformed_df[column_name].notna()

            transformed_df = transformed_df.loc[
                valid_mask
            ].copy()

        elif operation == "rename_column":
            new_name = parameters["new_name"]
            transformed_df = transformed_df.rename(
                columns={column_name: new_name}
            )

        elif operation == "drop_column":
            transformed_df = transformed_df.drop(
                columns=[column_name]
            )

        elif operation == "convert_dtype":
            dtype = parameters["dtype"]

            if dtype == "datetime64[ns]":
                transformed_df[column_name] = pd.to_datetime(
                    transformed_df[column_name]
                )

            elif dtype == "bool":
                boolean_values = (
                    transformed_df[column_name]
                    .astype("string")
                    .str.lower()
                )
                transformed_df[column_name] = boolean_values.map(
                    {"true": True, "false": False}
                ).astype(bool)

            else:
                transformed_df[column_name] = (
                    transformed_df[column_name].astype(dtype)
                )

    return transformed_df
