import pandas as pd

def profile_dataframe(df):
    if not isinstance(df, pd.DataFrame):
        raise TypeError("Input must be a Pandas DataFrame")

    # Calculate row and column counts
    row_count = df.shape[0]
    column_count = df.shape[1]

    # Get column names
    columns = df.columns.tolist()

    # Determine data types for each column
    data_types = {col: str(df[col].dtype) for col in columns}

    # Calculate missing values and percentages per column
    missing_values = df.isnull().sum()
    if row_count == 0:
        missing_percentage = {col: 0.0 for col in columns}
    else:
        missing_percentage = {
            col: (missing_values[col] / row_count) * 100
            for col in columns
        }

    # Count duplicate rows, excluding the first occurrence
    num_duplicate_rows = df.duplicated().sum()

    # Calculate numeric statistics for each column
    numeric_statistics = {}
    for col in columns:
        if pd.api.types.is_numeric_dtype(df[col]):
            stats = {
                'count': df[col].count(),
                'mean': df[col].mean(),
                'std': df[col].std(),
                'min': df[col].min(),
                'max': df[col].max()
            }
            numeric_statistics[col] = stats

    # Return the profile as a dictionary
    return {
        'row_count': row_count,
        'column_count': column_count,
        'columns': columns,
        'data_types': data_types,
        'missing_values': missing_values.to_dict(),
        'missing_percentage': missing_percentage,
        'duplicate_rows': num_duplicate_rows,
        'numeric_statistics': numeric_statistics
    }
