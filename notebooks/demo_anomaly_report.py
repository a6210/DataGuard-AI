import sys
from pathlib import Path
from pprint import pprint

import pandas as pd


project_root = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(project_root))


from src.anomaly_report import generate_anomaly_report


df = pd.DataFrame({
    "customer_id": list(range(1001, 1102)),

    "transaction_amount":
        [100, 110, 120, 130, 140] * 20
        + [950],

    "monthly_transactions":
        [5, 6, 7, 8, 9] * 20
        + [90]
})


report = generate_anomaly_report(
    df,
    columns=[
        "transaction_amount",
        "monthly_transactions"
    ]
)


print("\nANOMALY REPORT")

print("Total rows:", report["total_rows"])

print("Anomalous rows:", report["anomalous_rows"])

print("Anomaly rate:", report["anomaly_rate"], "%")


print("\nDETECTION METHOD COUNTS")

pprint(report["method_counts"])


print("\nDETAILED ANOMALIES")

pprint(report["anomalies"])