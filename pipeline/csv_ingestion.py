import pandas as pd

def read_csv(file_path):
    try:
        # Check if the file path is missing or empty
        if not file_path or not isinstance(file_path, str):
            raise ValueError("File path must be a non-empty string.")

        # Read the CSV file using Pandas
        df = pd.read_csv(file_path)

        return df

    except FileNotFoundError:
        raise FileNotFoundError(f"The file '{file_path}' does not exist.")

    except pd.errors.EmptyDataError:
        raise ValueError(f"The file '{file_path}' is empty.")

    except pd.errors.ParserError as e:
        raise ValueError(f"Invalid CSV content in '{file_path}': {e}")
