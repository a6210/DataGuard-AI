import pandas as pd

from src.anomaly_detector import (
    detect_iqr_anomalies,
    detect_zscore_anomalies,
    detect_isolation_forest_anomalies
)


def test_iqr_detects_outlier():

    df = pd.DataFrame({
        "transaction_amount": [
            100, 110, 120, 125, 130,
            135, 140, 150, 950
        ]
    })

    anomalies = detect_iqr_anomalies(df)

    assert len(anomalies) == 1
    assert anomalies[0]["value"] == 950
    assert anomalies[0]["column"] == "transaction_amount"
    assert anomalies[0]["row_position"] == 8
    assert anomalies[0]["status"] == "pending_review"


def test_iqr_normal_data():

    df = pd.DataFrame({
        "transaction_amount": [
            100, 110, 120, 130, 140, 150
        ]
    })

    anomalies = detect_iqr_anomalies(df)

    assert anomalies == []


def test_zscore_detects_outlier():

    df = pd.DataFrame({
        "transaction_amount": [
            100, 105, 110, 115,
            120, 125, 130, 135,
            140, 145, 150, 950
        ]
    })

    anomalies = detect_zscore_anomalies(df)

    assert len(anomalies) == 1
    assert anomalies[0]["value"] == 950
    assert anomalies[0]["z_score"] > 3
    assert anomalies[0]["method"] == "Z-score"


def test_zscore_detects_low_outlier():

    df = pd.DataFrame({
        "transaction_amount": [
            100, 105, 110, 115,
            120, 125, 130, 135,
            140, 145, 150, -800
        ]
    })

    anomalies = detect_zscore_anomalies(df)

    assert len(anomalies) == 1
    assert anomalies[0]["value"] == -800
    assert anomalies[0]["z_score"] < -3


def test_zscore_normal_data():

    df = pd.DataFrame({
        "transaction_amount": [
            100, 110, 120, 130, 140, 150
        ]
    })

    anomalies = detect_zscore_anomalies(df)

    assert anomalies == []


def test_zscore_constant_values():

    df = pd.DataFrame({
        "amount": [100, 100, 100, 100, 100]
    })

    anomalies = detect_zscore_anomalies(df)
def test_isolation_forest_detects_outlier():

    df = pd.DataFrame({
        "transaction_amount":
            [100, 110, 120, 130, 140] * 20
            + [950],

        "monthly_transactions":
            [5, 6, 7, 8, 9] * 20
            + [90]
    })

    anomalies = detect_isolation_forest_anomalies(
        df,
        columns=[
            "transaction_amount",
            "monthly_transactions"
        ],
        contamination=0.05
    )

    assert any(
        anomaly["row_position"] == 100
        for anomaly in anomalies
    )
def test_isolation_forest_small_dataset():

    df = pd.DataFrame({
        "amount": [100, 200, 300]
    })

    anomalies = detect_isolation_forest_anomalies(
        df,
        columns=["amount"]
    )

    assert anomalies == []
def test_isolation_forest_preserves_data():

    df = pd.DataFrame({
        "amount":
            [100, 110, 120, 130, 140] * 20
            + [950]
    })

    original_df = df.copy(deep=True)

    detect_isolation_forest_anomalies(
        df,
        columns=["amount"]
    )

    pd.testing.assert_frame_equal(
        df,
        original_df
    )            
