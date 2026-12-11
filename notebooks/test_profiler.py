
import sys
from pathlib import Path

import pandas as pd


# set up project root before importing project modules
project_root = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(project_root))


from config.cleaning_policies import CLEANING_POLICIES
from config.validation_rules import VALIDATION_RULES

from src.profiler import profile_dataset
from src.validator import validate_dataset
from src.quality_score import calculate_quality_scores

from src.cleaner import (
    generate_cleaning_recommendations,
    review_recommendation,
    apply_cleaning_action
)


# sample dataset containing quality issues
data = {
    "customer_id": [
        1001,
        1002,
        1002,
        1004,
        1005
    ],

    "name": [
        "John",
        "Sarah",
        "Sarah",
        None,
        "David"
    ],

    "age": [
        25,
        31,
        31,
        -8,
        None
    ],

    "state": [
        "Florida",
        "FL",
        "Texas",
        "florida",
        "California"
    ],

    "email": [
        "john@gmail.com",
        "sarah@gmail.com",
        "wrong-email",
        "mark@yahoo.com",
        None
    ],

    "signup_date": [
        "2026-01-10",
        "2026-02-14",
        "not-a-date",
        "2026-03-21",
        "2026-04-01"
    ]
}


df = pd.DataFrame(data)


# deliberately add a duplicate row to test approval
df = pd.concat(
    [df, df.iloc[[0]]],
    ignore_index=True
)


# -----------------------------------
# DATASET PROFILING
# -----------------------------------

profile = profile_dataset(df)

print("\nDATASET PROFILE")

print("Rows:", profile["row_count"])
print("Columns:", profile["column_count"])
print("Duplicate rows:", profile["duplicate_rows"])


print("\nCOLUMN DETAILS")

for column, information in profile["columns"].items():

    print(f"\n{column}")

    print(information)


# -----------------------------------
# DATA VALIDATION
# -----------------------------------

issues = validate_dataset(
    df,
    VALIDATION_RULES
)

print("\nVALIDATION ISSUES")

for issue in issues:

    print(issue)


# -----------------------------------
# DATA QUALITY SCORES
# -----------------------------------

quality_scores = calculate_quality_scores(
    df,
    issues
)

print("\nDATA QUALITY SCORES")

print("Overall:", quality_scores["overall_score"])

print("Completeness:", quality_scores["completeness"])

print("Uniqueness:", quality_scores["uniqueness"])

print("Validity:", quality_scores["validity"])

print("Consistency:", quality_scores["consistency"])


# -----------------------------------
# CLEANING RECOMMENDATIONS
# -----------------------------------

recommendations = generate_cleaning_recommendations(
    df,
    issues,
    CLEANING_POLICIES
)

print("\nCLEANING RECOMMENDATIONS")

for recommendation in recommendations:

    print("\nIssue:", recommendation["issue_type"])

    print("Column:", recommendation["column"])

    print(
        "Suggested Action:",
        recommendation["suggested_action"]
    )

    print("Reason:", recommendation["reason"])

    print("Status:", recommendation["status"])


# -----------------------------------
# HUMAN APPROVAL WORKFLOW
# -----------------------------------

audit_log = []

cleaned_df = df.copy()

print("\nREVIEW CLEANING ACTIONS")

for recommendation in recommendations:

    action = recommendation["suggested_action"]

    if action in [
        "fill_with_median",
        "fill_with_mode",
        "remove_duplicate_rows"
    ]:

        print("\nRecommendation:")
        print(recommendation)

        decision = input(
            "Approve this action? (yes/no): "
        ).strip().lower()

        while decision not in ["yes", "no"]:

            decision = input(
                "Please enter yes or no: "
            ).strip().lower()

        reviewed = review_recommendation(
            recommendation,
            approved=(decision == "yes")
        )

        if reviewed["status"] == "approved":

            cleaned_df, audit_entry = apply_cleaning_action(
                cleaned_df,
                reviewed
            )

            audit_log.append(audit_entry)

        else:

            print("Action rejected")


# -----------------------------------
# CLEANED DATA
# -----------------------------------

print("\nCLEANED DATA")

print(cleaned_df)


# -----------------------------------
# AUDIT LOG
# -----------------------------------

print("\nAUDIT LOG")

for entry in audit_log:

    print(entry)


# -----------------------------------
# VERIFY ORIGINAL DATA IS PRESERVED
# -----------------------------------

print("\nDATASET COMPARISON")

print("Original rows:", len(df))

print("Cleaned rows:", len(cleaned_df))

print(
    "Original duplicate rows:",
    df.duplicated().sum()
)

print(
    "Cleaned duplicate rows:",
    cleaned_df.duplicated().sum()
)
