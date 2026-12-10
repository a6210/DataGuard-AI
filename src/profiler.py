import pandas as pd


def profile_dataset(df: pd.DataFrame) -> dict:
    """
    Generate a basic profile of a pandas DataFrame.
    """

    profile = {
        "row_count": len(df),
        "column_count": len(df.columns),
        "duplicate_rows": int(
            df.duplicated().sum()
        ),
        "columns": {}
    }

    for column in df.columns:

        series = df[column]

        column_profile = {
            "data_type": str(series.dtype),

            "missing_count": int(
                series.isna().sum()
            ),

            "missing_percentage": round(
                series.isna().mean() * 100,
                2
            ),

            "unique_count": int(
                series.nunique(dropna=True)
            )
        }

        profile["columns"][column] = (
            column_profile
        )

    return profile