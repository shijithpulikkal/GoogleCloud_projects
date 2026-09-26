import numpy as np


def apply_cuped(
    df,
    pre_col="pre_experiment_metric",
    outcome_col="outcome_metric",
):
    covariance_matrix = np.cov(
        df[pre_col],
        df[outcome_col],
    )

    covariance = covariance_matrix[0, 1]

    variance_pre = np.var(
        df[pre_col]
    )

    theta = (
        covariance
        / variance_pre
    )

    adjusted = df.copy()

    adjusted["outcome_cuped"] = (
        adjusted[outcome_col]
        - theta
        * (
            adjusted[pre_col]
            - adjusted[pre_col].mean()
        )
    )

    return adjusted, theta


def variance_reduction_pct(
    df,
    outcome_col="outcome_metric",
    cuped_col="outcome_cuped",
):
    variance_before = (
        df[outcome_col].var()
    )

    variance_after = (
        df[cuped_col].var()
    )

    reduction = (
        1
        - variance_after / variance_before
    )

    return round(
        reduction * 100,
        2,
    )