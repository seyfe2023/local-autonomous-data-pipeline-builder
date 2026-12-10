
import pandas as pd


def validate_output(
    df: pd.DataFrame,
    required_columns: list[str] | None = None
) -> bool:
    """Validate the structure of a transformed DataFrame."""

    # Check that the output is a Pandas DataFrame
    if not isinstance(df, pd.DataFrame):
        raise TypeError("Output must be a Pandas DataFrame.")

    # Check that the DataFrame contains at least one column
    if df.shape[1] == 0:
        raise ValueError("Output must contain at least one column.")

    # Check for duplicate column names
    if df.columns.duplicated().any():
        raise ValueError("Output contains duplicate column names.")

    # Check that all required columns exist
    if required_columns is not None:
        missing_columns = [
            column for column in required_columns
            if column not in df.columns
        ]

        if missing_columns:
            raise ValueError(
                f"Output is missing required columns: {missing_columns}"
            )

    return True
