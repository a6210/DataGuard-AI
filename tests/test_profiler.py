import pandas as pd

from src.profiler import profile_dataset


def test_row_count():

    df = pd.DataFrame({
        "age": [25, 30, 35]
    })

    result = profile_dataset(df)

    assert result["row_count"] == 3


def test_column_count():

    df = pd.DataFrame({
        "name": ["John", "Sarah"],
        "age": [25, 30]
    })

    result = profile_dataset(df)

    assert result["column_count"] == 2


def test_missing_values():

    df = pd.DataFrame({
        "age": [25, None, 35]
    })

    result = profile_dataset(df)

    assert result["columns"]["age"]["missing_count"] == 1


def test_duplicate_rows():

    df = pd.DataFrame({
        "customer_id": [1, 2, 2],
        "name": ["John", "Sarah", "Sarah"]
    })

    result = profile_dataset(df)

    assert result["duplicate_rows"] == 1


def test_unique_values():

    df = pd.DataFrame({
        "state": ["Florida", "Texas", "Florida"]
    })

    result = profile_dataset(df)

    assert result["columns"]["state"]["unique_count"] == 2