import pandas as pd
import numpy as np
from sklearn.ensemble import IsolationForest

def detect_iqr_anomalies(
    df: pd.DataFrame,
    multiplier: float = 1.5
) -> list:

    if not np.isfinite(multiplier) or multiplier <= 0:
        raise ValueError("Multiplier must be positive.")

    anomalies = []

    numeric_columns = df.select_dtypes(
        include=["number"],
        exclude=["complex"]
    ).columns

    for column in numeric_columns:

        series = df[column].astype(float)

        clean_series = series.replace(
            [np.inf, -np.inf],
            np.nan
        ).dropna()

        if len(clean_series) < 4:
            continue

        q1 = clean_series.quantile(0.25)
        q3 = clean_series.quantile(0.75)

        iqr = q3 - q1

        if iqr == 0:
            continue

        lower_bound = q1 - multiplier * iqr
        upper_bound = q3 + multiplier * iqr

        anomaly_mask = (
            (series < lower_bound)
            |
            (series > upper_bound)
        ) & np.isfinite(series)

        anomaly_positions = np.flatnonzero(
            anomaly_mask.to_numpy()
        )

        for position in anomaly_positions:

            anomalies.append({
                "issue_type": "statistical_anomaly",
                "method": "IQR",
                "column": column,
                "row_position": int(position),
                "value": float(series.iloc[position]),
                "lower_bound": float(lower_bound),
                "upper_bound": float(upper_bound),
                "status": "pending_review"
            })

    return anomalies


def detect_zscore_anomalies(
    df: pd.DataFrame,
    threshold: float = 3.0
) -> list:

    if not np.isfinite(threshold) or threshold <= 0:
        raise ValueError("Threshold must be positive.")

    anomalies = []

    numeric_columns = df.select_dtypes(
        include=["number"],
        exclude=["complex"]
    ).columns

    for column in numeric_columns:

        series = df[column].astype(float)

        clean_series = series.replace(
            [np.inf, -np.inf],
            np.nan
        ).dropna()

        if len(clean_series) < 4:
            continue

        mean = clean_series.mean()

        std = clean_series.std(ddof=0)

        if std == 0 or not np.isfinite(std):
            continue

        z_scores = (series - mean) / std

        anomaly_mask = (
            z_scores.abs() > threshold
        ) & np.isfinite(z_scores)

        anomaly_positions = np.flatnonzero(
            anomaly_mask.to_numpy()
        )

        for position in anomaly_positions:

            anomalies.append({
                "issue_type": "statistical_anomaly",
                "method": "Z-score",
                "column": column,
                "row_position": int(position),
                "value": float(series.iloc[position]),
                "z_score": float(z_scores.iloc[position]),
                "mean": float(mean),
                "standard_deviation": float(std),
                "threshold": float(threshold),
                "lower_bound": float(mean - threshold * std),
                "upper_bound": float(mean + threshold * std),
                "status": "pending_review"
            })

    return anomalies
def detect_isolation_forest_anomalies(
    df: pd.DataFrame,
    columns: list,
    contamination: float = 0.05
) -> list:

    if not 0 < contamination <= 0.5:
        raise ValueError(
            "Contamination must be between 0 and 0.5."
        )

    if not columns:
        raise ValueError(
            "Select at least one numeric column."
        )

    anomalies = []

    # Select features

    features = df[columns].astype(float)

    # Handle missing and infinite values

    features = features.replace(
        [np.inf, -np.inf],
        np.nan
    )

    valid_mask = features.notna().all(axis=1)

    valid_positions = np.flatnonzero(
        valid_mask.to_numpy()
    )

    clean_features = features.iloc[
        valid_positions
    ]

    # Check dataset size

    if len(clean_features) < 10:
        return anomalies

    # Create the ML model

    model = IsolationForest(
        n_estimators=100,
        contamination=contamination,
        random_state=42
    )

    # Train the model

    model.fit(clean_features)

    # Generate predictions

    predictions = model.predict(
        clean_features
    )

    scores = model.decision_function(
        clean_features
    )

    # Extract anomalous rows

    for i, prediction in enumerate(predictions):

        if prediction == -1:

            original_position = valid_positions[i]

            row_values = (
                clean_features.iloc[i].to_dict()
            )

            anomalies.append({
                "issue_type": "ml_anomaly",
                "method": "Isolation Forest",
                "row_position": int(original_position),
                "columns": list(columns),
                "values": {
                    key: float(value)
                    for key, value in row_values.items()
                },
                "anomaly_score": float(scores[i]),
                "status": "pending_review"
            })

    return anomalies