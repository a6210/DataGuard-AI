import pandas as pd
from datetime import datetime


def generate_cleaning_recommendations(
    df: pd.DataFrame,
    issues: list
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

        if issue_type == "missing_values":

            series = df[column]

            if pd.api.types.is_numeric_dtype(series):

                recommendation["suggested_action"] = (
                    "fill_with_median"
                )

                recommendation["reason"] = (
                    "The column is numeric. "
                    "Median imputation is safer "
                    "when outliers may exist."
                )

            else:

                recommendation["suggested_action"] = (
                    "fill_with_mode"
                )

                recommendation["reason"] = (
                    "The column is categorical "
                    "or text-based. Filling with "
                    "the most frequent value is "
                    "a simple baseline."
                )

        elif issue_type == "duplicate_values":

            recommendation["suggested_action"] = (
                "review_duplicates"
            )

            recommendation["reason"] = (
                "This column is expected to be unique. "
                "Duplicate records should be reviewed "
                "before removal."
            )

        elif issue_type == "duplicate_rows":

            recommendation["suggested_action"] = (
                "remove_duplicate_rows"
            )

            recommendation["reason"] = (
                "The dataset contains completely "
                "duplicated rows."
            )

        elif issue_type in [
            "below_minimum",
            "above_maximum"
        ]:

            recommendation["suggested_action"] = (
                "review_invalid_range"
            )

            recommendation["reason"] = (
                "The values violate the expected "
                "business range and should be reviewed "
                "before correction."
            )

        elif issue_type == "invalid_type":

            recommendation["suggested_action"] = (
                "convert_or_review_type"
            )

            recommendation["reason"] = (
                "Some values do not match the "
                "expected data type."
            )

        elif issue_type == "invalid_date":

            recommendation["suggested_action"] = (
                "standardize_date_format"
            )

            recommendation["reason"] = (
                "Some values could not be parsed "
                "as valid dates."
            )

        elif issue_type == "invalid_category":

            recommendation["suggested_action"] = (
                "standardize_categories"
            )

            recommendation["reason"] = (
                "Some values do not match the "
                "approved category list."
            )

        elif issue_type == "invalid_format":

            recommendation["suggested_action"] = (
                "review_invalid_format"
            )

            recommendation["reason"] = (
                "Some values do not match the "
                "required format."
            )

        else:

            recommendation["suggested_action"] = (
                "manual_review"
            )

            recommendation["reason"] = (
                "No automatic recommendation "
                "is defined for this issue."
            )

        recommendations.append(
            recommendation
        )

    return recommendations
from datetime import datetime


def apply_cleaning_action(
    df,
    recommendation
):

    cleaned_df = df.copy()

    action = recommendation[
        "suggested_action"
    ]

    column = recommendation[
        "column"
    ]

    audit_entry = {
        "timestamp": datetime.now().isoformat(),
        "issue_type": recommendation[
            "issue_type"
        ],
        "column": column,
        "action": action,
        "status": "applied"
    }

    # -----------------------------------
    # fill numeric missing values
    # -----------------------------------

    if action == "fill_with_median":

        median_value = (
            cleaned_df[column]
            .median()
        )

        missing_before = int(
            cleaned_df[column]
            .isna()
            .sum()
        )

        cleaned_df[column] = (
            cleaned_df[column]
            .fillna(median_value)
        )

        audit_entry[
            "details"
        ] = (
            f"Filled {missing_before} missing values "
            f"with median {median_value}"
        )

    # -----------------------------------
    # fill categorical missing values
    # -----------------------------------

    elif action == "fill_with_mode":

        mode_values = (
            cleaned_df[column]
            .mode()
        )

        if len(mode_values) > 0:

            mode_value = (
                mode_values.iloc[0]
            )

            missing_before = int(
                cleaned_df[column]
                .isna()
                .sum()
            )

            cleaned_df[column] = (
                cleaned_df[column]
                .fillna(mode_value)
            )

            audit_entry[
                "details"
            ] = (
                f"Filled {missing_before} missing values "
                f"with mode '{mode_value}'"
            )

        else:

            audit_entry[
                "status"
            ] = "not_applied"

            audit_entry[
                "details"
            ] = (
                "No mode value was available"
            )

    # -----------------------------------
    # remove fully duplicated rows
    # -----------------------------------

    elif action == "remove_duplicate_rows":

        rows_before = len(
            cleaned_df
        )

        cleaned_df = (
            cleaned_df
            .drop_duplicates()
            .copy()
        )

        rows_after = len(
            cleaned_df
        )

        removed_rows = (
            rows_before
            -
            rows_after
        )

        audit_entry[
            "details"
        ] = (
            f"Removed {removed_rows} "
            f"duplicate rows"
        )

    # -----------------------------------
    # actions needing manual review
    # -----------------------------------

    else:

        audit_entry[
            "status"
        ] = "manual_review_required"

        audit_entry[
            "details"
        ] = (
            "This action is not applied "
            "automatically"
        )

    return cleaned_df, audit_entry