from scipy import stats


def sequential_ttest_boundary(
    df,
    group_col="variant",
    outcome_col="outcome_cuped",
    alpha=0.05,
):
    results = []

    n_checkpoints = 10

    step = len(df) // n_checkpoints

    for i in range(
        1,
        n_checkpoints + 1,
    ):
        chunk = df.iloc[
            : i * step
        ]

        control = chunk[
            chunk[group_col] == "control"
        ][outcome_col]

        treatment = chunk[
            chunk[group_col] == "treatment"
        ][outcome_col]

        if (
            len(control) < 30
            or len(treatment) < 30
        ):
            continue

        _, p_value = stats.ttest_ind(
            treatment,
            control,
            equal_var=False,
        )

        naive_flag = (
            p_value < alpha
        )

        corrected_flag = (
            p_value
            < (alpha / n_checkpoints)
        )

        results.append(
            {
                "n_users": i * step,
                "p_value": p_value,
                "naive_significant": naive_flag,
                "corrected_significant": corrected_flag,
            }
        )

    return results