from unittest import result

import pytest
import pandas as pd
from pipeline.data_profiler import profile_dataframe

def test_profile_dataframe_normal():
    data = {
        'numeric': [1, 2, 3],
        'text': ['a', 'b', 'c']
    }
    df = pd.DataFrame(data)
    result = profile_dataframe(df)
    assert result['row_count'] == 3
    assert result['column_count'] == 2
    assert result['columns'] == ['numeric', 'text']
    assert result['data_types'] == {'numeric': 'int64', 'text': 'object'}

def test_profile_dataframe_missing_values():
    data = {
        'numeric': [1, None, 3],
        'text': ['a', 'b', None]
    }
    df = pd.DataFrame(data)
    result = profile_dataframe(df)
    assert result['missing_values'] == {'numeric': 1, 'text': 1}
    assert result['missing_percentage']['numeric'] == pytest.approx(33.333333333333336)
    assert result['missing_percentage']['text'] == pytest.approx(33.333333333333336)

def test_profile_dataframe_duplicate_rows():
    data = {
        'numeric': [1, 2, 3],
        'text': ['a', 'b', 'c']
    }
    df = pd.DataFrame(data)
    df.loc[0] = df.iloc[-1]
    result = profile_dataframe(df)
    assert result['duplicate_rows'] == 1

def test_profile_dataframe_numeric_statistics():
    data = {
        'numeric': [1, 2, 3]
    }
    df = pd.DataFrame(data)
    result = profile_dataframe(df)
    stats = result['numeric_statistics']['numeric']
    assert stats['count'] == 3
    assert stats['mean'] == 2.0
    assert stats['std'] == 1.0
    assert stats['min'] == 1
    assert stats['max'] == 3

def test_profile_dataframe_empty_df():
    df = pd.DataFrame()
    result = profile_dataframe(df)
    assert result['row_count'] == 0
    assert result['missing_percentage'] == {}

def test_profile_dataframe_invalid_input():
    with pytest.raises(TypeError):
        profile_dataframe('not a dataframe')

def test_profile_dataframe_original_df_unchanged():
    data = {
        'numeric': [1, 2, 3],
        'text': ['a', 'b', 'c']
    }
    df = pd.DataFrame(data)
    original_df = df.copy()
    profile_dataframe(df)
    assert df.equals(original_df)
