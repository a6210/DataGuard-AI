import pandas as pd
import pytest

from src.anomaly_report import generate_anomaly_report


def test_anomaly_report_combines_methods():

    df = pd.DataFrame({
        "amount":
            [100, 110, 120, 130, 140] * 20
            + [950]
    })

    report = generate_anomaly_report(
        df,
        columns=["amount"]
    )

    records = [
        record
        for record in report["anomalies"]
        if record["row_position"] == 100
    ]

    assert len(records) == 1

    assert "IQR" in records[0]["methods"]

    assert "Z-score" in records[0]["methods"]

    assert "Isolation Forest" in records[0]["methods"]

    assert records[0]["review_priority"] == "high"


def test_anomaly_report_no_anomalies():

    df = pd.DataFrame({
        "amount": [100] * 20
    })

    report = generate_anomaly_report(
        df,
        columns=["amount"]
    )

    assert report["anomalous_rows"] == 0

    assert report["anomaly_rate"] == 0

    assert report["anomalies"] == []


def test_anomaly_report_invalid_column():

    df = pd.DataFrame({
        "name": ["John", "Sarah", "David"]
    })

    with pytest.raises(ValueError):

        generate_anomaly_report(
            df,
            columns=["name"]
        )


def test_anomaly_report_preserves_data():

    df = pd.DataFrame({
        "amount":
            [100, 110, 120, 130, 140] * 20
            + [950]
    })

    original_df = df.copy(deep=True)

    generate_anomaly_report(
        df,
        columns=["amount"]
    )

    pd.testing.assert_frame_equal(
        df,
        original_df
    )