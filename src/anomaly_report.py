import pandas as pd

from src.anomaly_detector import (
    detect_iqr_anomalies,
    detect_zscore_anomalies,
    detect_isolation_forest_anomalies
)


def generate_anomaly_report(
    df: pd.DataFrame,
    columns: list,
    iqr_multiplier: float = 1.5,
    zscore_threshold: float = 3.0,
    contamination: float = 0.05
) -> dict:

    if not columns:
        raise ValueError(
            "Select at least one numeric column."
        )

    if not df.columns.is_unique:
        raise ValueError(
            "Dataset column names must be unique."
        )

    if len(columns) != len(set(columns)):
        raise ValueError(
            "Selected columns must be unique."
        )

    numeric_columns = df.select_dtypes(
        include=["number"],
        exclude=["complex"]
    ).columns

    for column in columns:

        if column not in numeric_columns:

            raise ValueError(
                f"{column} is missing or not numeric."
            )

    selected_df = df[columns]

    # Run individual detection methods

    iqr_results = detect_iqr_anomalies(
        selected_df,
        multiplier=iqr_multiplier
    )

    zscore_results = detect_zscore_anomalies(
        selected_df,
        threshold=zscore_threshold
    )

    forest_results = detect_isolation_forest_anomalies(
        selected_df,
        columns=columns,
        contamination=contamination
    )

    # Combine all findings

    all_results = (
        iqr_results
        + zscore_results
        + forest_results
    )

    grouped_anomalies = {}

    # Group by original row position

    for anomaly in all_results:

        row_position = anomaly["row_position"]

        if row_position not in grouped_anomalies:

            grouped_anomalies[row_position] = {
                "row_position": row_position,
                "methods": [],
                "evidence": [],
                "status": "pending_review"
            }

        record = grouped_anomalies[row_position]

        method = anomaly["method"]

        if method not in record["methods"]:

            record["methods"].append(method)

        record["evidence"].append(anomaly)

    # Assign review priorities

    for record in grouped_anomalies.values():

        method_count = len(record["methods"])

        record["method_count"] = method_count

        if method_count == 3:

            record["review_priority"] = "high"

        elif method_count == 2:

            record["review_priority"] = "medium"

        else:

            record["review_priority"] = "low"

    # Convert dictionary into list

    anomaly_records = list(
        grouped_anomalies.values()
    )

    # Sort higher priority records first

    anomaly_records.sort(
        key=lambda record: (
            -record["method_count"],
            record["row_position"]
        )
    )

    total_rows = len(df)

    anomalous_rows = len(anomaly_records)

    anomaly_rate = (
        anomalous_rows / total_rows * 100
        if total_rows > 0
        else 0.0
    )

    method_counts = {}

    for method in [
        "IQR",
        "Z-score",
        "Isolation Forest"
    ]:

        method_counts[method] = sum(
            method in record["methods"]
            for record in anomaly_records
        )

    return {
        "total_rows": total_rows,
        "anomalous_rows": anomalous_rows,
        "anomaly_rate": round(anomaly_rate, 2),
        "method_counts": method_counts,
        "anomalies": anomaly_records
    }