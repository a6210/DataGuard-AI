import re

import pandas as pd


def validate_dataset(
    df: pd.DataFrame,
    rules: dict
) -> list:

    issues = []

    # check complete duplicate rows
    duplicate_rows = int(
        df.duplicated().sum()
    )

    if duplicate_rows > 0:

        issues.append({
            "issue_type": "duplicate_rows",
            "column": None,
            "count": duplicate_rows,
            "message": (
                f"Dataset has "
                f"{duplicate_rows} duplicate rows"
            )
        })

    # go through every rule-defined column
    for column, column_rules in rules.items():

        # check whether expected column exists
        if column not in df.columns:

            issues.append({
                "issue_type": "missing_column",
                "column": column,
                "count": 1,
                "message": (
                    f"Required column '{column}' "
                    f"is missing from the dataset"
                )
            })

            continue

        # get the current column
        series = df[column]

        # -----------------------------------
        # missing value validation
        # -----------------------------------

        if column_rules.get("nullable") is False:

            missing_count = int(
                series.isna().sum()
            )

            if missing_count > 0:

                issues.append({
                    "issue_type": "missing_values",
                    "column": column,
                    "count": missing_count,
                    "message": (
                        f"{column} has "
                        f"{missing_count} missing values"
                    )
                })

        # -----------------------------------
        # uniqueness validation
        # -----------------------------------

        if column_rules.get("unique") is True:

            duplicate_count = int(
                series.dropna()
                .duplicated()
                .sum()
            )

            if duplicate_count > 0:

                issues.append({
                    "issue_type": "duplicate_values",
                    "column": column,
                    "count": duplicate_count,
                    "message": (
                        f"{column} has "
                        f"{duplicate_count} duplicate values"
                    )
                })

        # -----------------------------------
        # minimum value validation
        # -----------------------------------

        if "min" in column_rules:

            numeric_series = pd.to_numeric(
                series,
                errors="coerce"
            )

            invalid_min_count = int(
                (
                    numeric_series.dropna()
                    < column_rules["min"]
                ).sum()
            )

            if invalid_min_count > 0:

                issues.append({
                    "issue_type": "below_minimum",
                    "column": column,
                    "count": invalid_min_count,
                    "message": (
                        f"{column} has "
                        f"{invalid_min_count} values below "
                        f"{column_rules['min']}"
                    )
                })

        # -----------------------------------
        # maximum value validation
        # -----------------------------------

        if "max" in column_rules:

            numeric_series = pd.to_numeric(
                series,
                errors="coerce"
            )

            invalid_max_count = int(
                (
                    numeric_series.dropna()
                    > column_rules["max"]
                ).sum()
            )

            if invalid_max_count > 0:

                issues.append({
                    "issue_type": "above_maximum",
                    "column": column,
                    "count": invalid_max_count,
                    "message": (
                        f"{column} has "
                        f"{invalid_max_count} values above "
                        f"{column_rules['max']}"
                    )
                })

        # -----------------------------------
        # data type validation
        # -----------------------------------

        expected_type = column_rules.get(
            "type"
        )

        if expected_type == "numeric":

            numeric_values = pd.to_numeric(
                series,
                errors="coerce"
            )

            invalid_type_count = int(
                (
                    series.notna()
                    &
                    numeric_values.isna()
                ).sum()
            )

            if invalid_type_count > 0:

                issues.append({
                    "issue_type": "invalid_type",
                    "column": column,
                    "count": invalid_type_count,
                    "message": (
                        f"{column} has "
                        f"{invalid_type_count} "
                        f"non-numeric values"
                    )
                })

        elif expected_type == "integer":

            numeric_values = pd.to_numeric(
                series,
                errors="coerce"
            )

            invalid_numeric_count = int(
                (
                    series.notna()
                    &
                    numeric_values.isna()
                ).sum()
            )

            non_integer_count = int(
                (
                    numeric_values.dropna()
                    % 1
                    != 0
                ).sum()
            )

            invalid_type_count = (
                invalid_numeric_count
                +
                non_integer_count
            )

            if invalid_type_count > 0:

                issues.append({
                    "issue_type": "invalid_type",
                    "column": column,
                    "count": invalid_type_count,
                    "message": (
                        f"{column} has "
                        f"{invalid_type_count} "
                        f"non-integer values"
                    )
                })

        elif expected_type == "string":

            invalid_string_count = int(
                series.dropna()
                .map(
                    lambda value:
                    not isinstance(
                        value,
                        str
                    )
                )
                .sum()
            )

            if invalid_string_count > 0:

                issues.append({
                    "issue_type": "invalid_type",
                    "column": column,
                    "count": invalid_string_count,
                    "message": (
                        f"{column} has "
                        f"{invalid_string_count} "
                        f"non-string values"
                    )
                })

        elif expected_type == "date":

            parsed_dates = pd.to_datetime(
                series,
                errors="coerce"
            )

            invalid_date_count = int(
                (
                    series.notna()
                    &
                    parsed_dates.isna()
                ).sum()
            )

            if invalid_date_count > 0:

                issues.append({
                    "issue_type": "invalid_date",
                    "column": column,
                    "count": invalid_date_count,
                    "message": (
                        f"{column} has "
                        f"{invalid_date_count} "
                        f"invalid date values"
                    )
                })

        # -----------------------------------
        # allowed category validation
        # -----------------------------------

        if "allowed_values" in column_rules:

            allowed_values = (
                column_rules[
                    "allowed_values"
                ]
            )

            invalid_category_count = int(
                (
                    series.notna()
                    &
                    ~series.isin(
                        allowed_values
                    )
                ).sum()
            )

            if invalid_category_count > 0:

                issues.append({
                    "issue_type": "invalid_category",
                    "column": column,
                    "count": invalid_category_count,
                    "message": (
                        f"{column} has "
                        f"{invalid_category_count} "
                        f"values outside the allowed list"
                    )
                })

        # -----------------------------------
        # regex / pattern validation
        # -----------------------------------

        if "pattern" in column_rules:

            pattern = column_rules[
                "pattern"
            ]

            invalid_pattern_count = 0

            for value in series.dropna():

                if not re.match(
                    pattern,
                    str(value)
                ):

                    invalid_pattern_count += 1

            if invalid_pattern_count > 0:

                issues.append({
                    "issue_type": "invalid_format",
                    "column": column,
                    "count": invalid_pattern_count,
                    "message": (
                        f"{column} has "
                        f"{invalid_pattern_count} "
                        f"values with invalid format"
                    )
                })

    return issues