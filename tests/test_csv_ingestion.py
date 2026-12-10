import pytest
from pipeline.csv_ingestion import read_csv
import pandas as pd

@pytest.fixture
def valid_csv_file(tmp_path):
    file = tmp_path / 'valid_file.csv'
    file.write_text('name,age\nAlice,30\nBob,25')
    return str(file)

@pytest.fixture
def empty_csv_file(tmp_path):
    file = tmp_path / 'empty_file.csv'
    file.touch()
    return str(file)

@pytest.fixture
def invalid_csv_file(tmp_path):
    file = tmp_path / 'invalid_file.csv'
    file.write_text('name,age\nAlice,30\nBob,25,extra')
    return str(file)

def test_read_csv_success(valid_csv_file):
    # Test with a valid CSV file
    df = read_csv(valid_csv_file)
    assert isinstance(df, pd.DataFrame)

def test_read_csv_missing_path():
    with pytest.raises(ValueError) as e:
        read_csv('')
    assert str(e.value) == "File path must be a non-empty string."

def test_read_csv_nonexistent_file(tmp_path):
    file_path = tmp_path / 'nonexistent_file.csv'
    with pytest.raises(FileNotFoundError) as e:
        read_csv(str(file_path))  # Change here
    assert str(e.value).startswith(f"The file '{file_path}' does not exist.")

def test_read_csv_empty_file(empty_csv_file):
    with pytest.raises(ValueError) as e:
        read_csv(empty_csv_file)
    assert str(e.value).startswith(f"The file '{empty_csv_file}' is empty.")

def test_read_csv_invalid_content(invalid_csv_file):
    with pytest.raises(ValueError) as e:
        read_csv(invalid_csv_file)
    assert str(e.value).startswith(f"Invalid CSV content in '{invalid_csv_file}': ")
