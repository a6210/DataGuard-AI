def calculate_quality_scores(
    df,
    issues
):

    total_rows = len(df)

    if total_rows == 0:

        return {
            "overall_score": 0,
            "completeness": 0,
            "uniqueness": 0,
            "validity": 0,
            "consistency": 0
        }

    scores = {
        "completeness": 100.0,
        "uniqueness": 100.0,
        "validity": 100.0,
        "consistency": 100.0
    }

    issue_mapping = {
        "missing_values": "completeness",

        "duplicate_values": "uniqueness",

        "below_minimum": "validity",
        "above_maximum": "validity",
        "invalid_type": "validity",
        "invalid_date": "validity",
        "invalid_format": "validity",

        "invalid_category": "consistency"
    }

    for issue in issues:

        issue_type = issue[
            "issue_type"
        ]

        issue_count = issue[
            "count"
        ]

        dimension = issue_mapping.get(
            issue_type
        )

        if dimension is None:
            continue

        penalty = (
            issue_count
            /
            total_rows
        ) * 100

        scores[dimension] -= (
            penalty
        )

    for dimension in scores:

        scores[dimension] = max(
            0,
            round(
                scores[dimension],
                2
            )
        )

    overall_score = round(
        sum(scores.values())
        /
        len(scores),
        2
    )

    return {
        "overall_score": overall_score,
        **scores
    }