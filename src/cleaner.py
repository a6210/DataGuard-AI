
from datetime import datetime, timezone

import pandas as pd


# generate recommendations based on cleaning policies
def generate_cleaning_recommendations(
    df: pd.DataFrame,
    issues: list,
    policies: dict
) -> list:

    recommendations = []

    for issue in issues:

        issue_type = issue["issue_type"]
        column = issue["column"]

        recommendation = {
            "issue_type": issue_type,
            "column": column,
            "count": issue["count"],
            "status": "pending"
        }

        column_policy = policies.get(column, {})

        # missing value recommendations
        if issue_type == "missing_values":

            action = column_policy.get(
                "missing_action",
                "manual_review"
            )

            recommendation["suggested_action"] = action

            if action == "fill_with_median":

                recommendation["reason"] = (
                    "The cleaning policy permits "
                    "median imputation for this column."
                )

            elif action == "fill_with_mode":

                recommendation["reason"] = (
                    "The cleaning policy permits "
                    "mode imputation for this column."
                )

            else:

                recommendation["reason"] = (
                    "Missing values require manual review."
                )

        elif issue_type == "duplicate_values":

            recommendation["suggested_action"] = (
                "review_duplicates"
            )

            recommendation["reason"] = (
                "Duplicate identifiers require review."
            )

        elif issue_type == "duplicate_rows":

            recommendation["suggested_action"] = (
                "remove_duplicate_rows"
            )

            recommendation["reason"] = (
                "The dataset contains identical rows."
            )

        elif issue_type in [
            "below_minimum",
            "above_maximum"
        ]:

            recommendation["suggested_action"] = (
                "review_invalid_range"
            )

            recommendation["reason"] = (
                "Values violate the permitted range."
            )

        elif issue_type == "invalid_type":

            recommendation["suggested_action"] = (
                "convert_or_review_type"
            )

            recommendation["reason"] = (
                "Values do not match the expected type."
            )

        elif issue_type == "invalid_date":

            recommendation["suggested_action"] = (
                "standardize_date_format"
            )

            recommendation["reason"] = (
                "Invalid dates require investigation."
            )

        elif issue_type == "invalid_category":

            recommendation["suggested_action"] = (
                "standardize_categories"
            )

            recommendation["reason"] = (
                "Values do not match approved categories."
            )

        elif issue_type == "invalid_format":

            recommendation["suggested_action"] = (
                "review_invalid_format"
            )

            recommendation["reason"] = (
                "Values violate the required format."
            )

        else:

            recommendation["suggested_action"] = (
                "manual_review"
            )

            recommendation["reason"] = (
                "No automatic action is defined."
            )

        recommendations.append(recommendation)

    return recommendations


# review and approve or reject a recommendation
def review_recommendation(
    recommendation: dict,
    approved: bool
) -> dict:

    if recommendation["status"] != "pending":

        raise ValueError(
            "Only pending recommendations can be reviewed."
        )

    reviewed = recommendation.copy()

    if approved:

        reviewed["status"] = "approved"

    else:

        reviewed["status"] = "rejected"

    reviewed["reviewed_at"] = (
        datetime.now(timezone.utc).isoformat()
    )

    return reviewed


# execute approved cleaning actions
def apply_cleaning_action(
    df: pd.DataFrame,
    recommendation: dict
) -> tuple:

    if recommendation.get("status") != "approved":

        raise ValueError(
            "Cleaning action must be approved first."
        )

    cleaned_df = df.copy()

    action = recommendation["suggested_action"]
    column = recommendation["column"]

    audit_entry = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "issue_type": recommendation["issue_type"],
        "column": column,
        "action": action,
        "status": "not_applied",
        "affected_count": 0
    }

    # fill numeric missing values
    if action == "fill_with_median":

        if not pd.api.types.is_numeric_dtype(
            cleaned_df[column]
        ):

            audit_entry["details"] = (
                "Median imputation requires numeric data."
            )

            return cleaned_df, audit_entry

        median_value = cleaned_df[column].median()

        if pd.isna(median_value):

            audit_entry["details"] = (
                "No valid median is available."
            )

            return cleaned_df, audit_entry

        missing_before = int(
            cleaned_df[column].isna().sum()
        )

        # avoid incompatible integer dtype when median is fractional
        if (
            pd.api.types.is_integer_dtype(cleaned_df[column])
            and median_value % 1 != 0
        ):

            cleaned_df[column] = (
                cleaned_df[column].astype("float64")
            )

        cleaned_df[column] = (
            cleaned_df[column].fillna(median_value)
        )

        missing_after = int(
            cleaned_df[column].isna().sum()
        )

        filled_count = missing_before - missing_after

        audit_entry["affected_count"] = filled_count

        if filled_count > 0:
            audit_entry["status"] = "applied"

        audit_entry["details"] = (
            f"Filled {filled_count} missing values "
            f"using median imputation."
        )

    # fill categorical missing values
    elif action == "fill_with_mode":

        mode_values = cleaned_df[column].mode()

        if mode_values.empty:

            audit_entry["details"] = (
                "No mode value was available."
            )

            return cleaned_df, audit_entry

        mode_value = mode_values.iloc[0]

        missing_before = int(
            cleaned_df[column].isna().sum()
        )

        cleaned_df[column] = (
            cleaned_df[column].fillna(mode_value)
        )

        missing_after = int(
            cleaned_df[column].isna().sum()
        )

        filled_count = missing_before - missing_after

        audit_entry["affected_count"] = filled_count

        if filled_count > 0:
            audit_entry["status"] = "applied"

        audit_entry["details"] = (
            f"Filled {filled_count} missing values "
            f"using mode imputation."
        )

    # remove identical duplicate rows
    elif action == "remove_duplicate_rows":

        rows_before = len(cleaned_df)

        cleaned_df = (
            cleaned_df.drop_duplicates().copy()
        )

        rows_after = len(cleaned_df)

        removed_rows = rows_before - rows_after

        audit_entry["affected_count"] = removed_rows

        if removed_rows > 0:
            audit_entry["status"] = "applied"

        audit_entry["details"] = (
            f"Removed {removed_rows} duplicate rows."
        )

    # actions that require manual review
    else:

        audit_entry["status"] = (
            "manual_review_required"
        )

        audit_entry["details"] = (
            "This action is not applied automatically."
        )

    return cleaned_df, audit_entry
