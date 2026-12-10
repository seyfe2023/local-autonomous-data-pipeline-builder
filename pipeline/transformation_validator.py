
import pandas as pd

from pipeline.transformation_plan import TransformationPlan


VALID_DTYPES = {
    "int64",
    "float64",
    "string",
    "bool",
    "datetime64[ns]"
}


def validate_transformation_plan(
    plan: TransformationPlan,
    df: pd.DataFrame
) -> bool:
    """Validate a transformation plan against a DataFrame."""

    if not isinstance(plan, TransformationPlan):
        raise ValueError("plan must be an instance of TransformationPlan")

    if not isinstance(df, pd.DataFrame):
        raise ValueError("df must be a Pandas DataFrame")

    current_columns = set(df.columns)

    for transformation in plan.transformations:
        column_name = transformation.column
        parameters = transformation.parameters
        operation = transformation.operation

        if column_name not in current_columns:
            raise ValueError(
                f"'{column_name}' does not exist in the DataFrame"
            )

        if operation == "fill_missing":
            if set(parameters) != {"value"}:
                raise ValueError(
                    f"'{column_name}' requires exactly one parameter named 'value'"
                )

            value = parameters["value"]

            if value is None:
                raise ValueError(
                    f"'{column_name}' cannot have a None value for 'value'"
                )

            if pd.api.types.is_scalar(value) and pd.isna(value):
                raise ValueError(
                    f"'{column_name}' cannot have a missing scalar value for 'value'"
                )

        elif operation == "drop_missing":
            if parameters:
                raise ValueError(
                    f"'{column_name}' does not accept parameters for 'drop_missing'"
                )

        elif operation == "drop_invalid":
            if set(parameters) != {"dtype"}:
                raise ValueError(
                    f"'{column_name}' requires exactly one parameter named 'dtype'"
                )

            dtype = parameters["dtype"]

            if not isinstance(dtype, str) or dtype not in VALID_DTYPES:
                raise ValueError(
                    f"'{column_name}' requires a valid dtype from {VALID_DTYPES}"
                )

        elif operation == "rename_column":
            if set(parameters) != {"new_name"}:
                raise ValueError(
                    f"'{column_name}' requires exactly one parameter named 'new_name'"
                )

            new_name = parameters["new_name"]

            if not isinstance(new_name, str) or not new_name.strip():
                raise ValueError(
                    f"'{column_name}' requires a non-empty string for 'new_name'"
                )

            if new_name in current_columns:
                raise ValueError(
                    f"'{column_name}' cannot be renamed to '{new_name}' "
                    "because it already exists"
                )

            current_columns.remove(column_name)
            current_columns.add(new_name)

        elif operation == "drop_column":
            if parameters:
                raise ValueError(
                    f"'{column_name}' does not accept parameters for 'drop_column'"
                )

            current_columns.remove(column_name)

        elif operation == "convert_dtype":
            if set(parameters) != {"dtype"}:
                raise ValueError(
                    f"'{column_name}' requires exactly one parameter named 'dtype'"
                )

            dtype = parameters["dtype"]

            if not isinstance(dtype, str) or dtype not in VALID_DTYPES:
                raise ValueError(
                    f"'{column_name}' requires a valid dtype from {VALID_DTYPES}"
                )

    return True
