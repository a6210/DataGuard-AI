import pandas as pd

from src.validator import validate_dataset
def test_negative_age():

    df = pd.DataFrame({
        "age": [25, -8, 35]
    })

    rules = {
        "age": {
            "type": "numeric",
            "min": 0
        }
    }

    issues = validate_dataset(df, rules)

    assert any(
        issue["issue_type"] == "below_minimum"
        and issue["column"] == "age"
        and issue["count"] == 1
        for issue in issues
    )
def test_duplicate_customer_id():

    df = pd.DataFrame({
        "customer_id": [1001, 1002, 1002, 1003]
    })

    rules = {
        "customer_id": {
            "type": "numeric",
            "unique": True
        }
    }

    issues = validate_dataset(df, rules)

    assert any(
        issue["issue_type"] == "duplicate_values"
        and issue["column"] == "customer_id"
        and issue["count"] == 1
        for issue in issues
    )
def test_missing_required_column():

    df = pd.DataFrame({
        "name": ["John", "Sarah"]
    })

    rules = {
        "customer_id": {
            "required": True
        }
    }

    issues = validate_dataset(df, rules)

    assert any(
        issue["issue_type"] == "missing_column"
        and issue["column"] == "customer_id"
        for issue in issues
    )
def test_valid_dataset():

    df = pd.DataFrame({
        "customer_id": [1001, 1002, 1003],
        "age": [25, 30, 35]
    })

    rules = {
        "customer_id": {
            "type": "numeric",
            "required": True,
            "unique": True
        },
        "age": {
            "type": "numeric",
            "min": 0,
            "max": 120
        }
    }

    issues = validate_dataset(df, rules)

    assert issues == []            