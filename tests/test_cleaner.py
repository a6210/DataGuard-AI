import pandas as pd
import pytest
from src.cleaner import (
    review_recommendation,
    apply_cleaning_action
)
from src.profiler import profile_dataset


def test_fill_with_median():

    df = pd.DataFrame({
        "age": [20, 30, None, 40]
    })

    recommendation = {
        "issue_type": "missing_values",
        "column": "age",
        "count": 1,
        "suggested_action": "fill_with_median",
        "status": "approved"
    }

    cleaned_df, audit = apply_cleaning_action(
        df,
        recommendation
    )

    assert cleaned_df["age"].isna().sum() == 0

    assert cleaned_df.loc[2, "age"] == 30

    assert audit["status"] == "applied"

def test_fill_with_mode():

    df = pd.DataFrame({
        "state": [
            "Florida",
            "Florida",
            "Texas",
            None
        ]
    })

    recommendation = {
        "issue_type": "missing_values",
        "column": "state",
        "count": 1,
        "suggested_action": "fill_with_mode",
        "status": "approved"
    }

    cleaned_df, audit = apply_cleaning_action(
        df,
        recommendation
    )

    assert cleaned_df["state"].isna().sum() == 0

    assert cleaned_df.loc[3, "state"] == "Florida"

    assert audit["status"] == "applied"    

def test_remove_duplicate_rows():

    df = pd.DataFrame({
        "customer_id": [1001, 1002, 1002],
        "name": ["John", "Sarah", "Sarah"]
    })

    recommendation = {
        "issue_type": "duplicate_rows",
        "column": None,
        "count": 1,
        "suggested_action": "remove_duplicate_rows",
        "status": "approved"
    }

    cleaned_df, audit = apply_cleaning_action(
        df,
        recommendation
    )

    assert len(cleaned_df) == 2

    assert cleaned_df.duplicated().sum() == 0

    assert audit["status"] == "applied"
def test_approve_recommendation():

    recommendation = {
        "issue_type": "missing_values",
        "column": "age",
        "count": 1,
        "suggested_action": "fill_with_median",
        "status": "pending"
    }

    reviewed = review_recommendation(
        recommendation,
        approved=True
    )

    assert reviewed["status"] == "approved"

    assert recommendation["status"] == "pending"
def test_reject_recommendation():

    recommendation = {
        "issue_type": "missing_values",
        "column": "age",
        "count": 1,
        "suggested_action": "fill_with_median",
        "status": "pending"
    }

    reviewed = review_recommendation(
        recommendation,
        approved=False
    )

    assert reviewed["status"] == "rejected"
def test_cleaning_without_approval():

    df = pd.DataFrame({
        "age": [25, None, 35]
    })

    original_df = df.copy(deep=True)

    recommendation = {
        "issue_type": "missing_values",
        "column": "age",
        "count": 1,
        "suggested_action": "fill_with_median",
        "status": "pending"
    }

    with pytest.raises(
        ValueError,
        match="Cleaning action must be approved first."
    ):
        apply_cleaning_action(
            df,
            recommendation
        )

    pd.testing.assert_frame_equal(
        df,
        original_df
    )
def test_original_data_preserved():

    df = pd.DataFrame({
        "age": [20, None, 40]
    })

    original_df = df.copy(deep=True)

    recommendation = {
        "issue_type": "missing_values",
        "column": "age",
        "count": 1,
        "suggested_action": "fill_with_median",
        "status": "approved"
    }

    cleaned_df, audit = apply_cleaning_action(
        df,
        recommendation
    )

    pd.testing.assert_frame_equal(
        df,
        original_df
    )

    assert cleaned_df["age"].isna().sum() == 0                    