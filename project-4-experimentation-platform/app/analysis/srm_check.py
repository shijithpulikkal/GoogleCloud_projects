from scipy.stats import chisquare


def check_srm(
    df,
    expected_ratio=0.5,
    alpha=0.001,
):
    counts = df["variant"].value_counts()

    total_users = counts.sum()

    observed = [
        counts.get("control", 0),
        counts.get("treatment", 0),
    ]

    expected = [
        total_users * (1 - expected_ratio),
        total_users * expected_ratio,
    ]

    chi2_stat, p_value = chisquare(
    observed,
    f_exp=expected,
    )


    return {
        "observed_control": observed[0],
        "observed_treatment": observed[1],
        "expected_control": expected[0],
        "expected_treatment": expected[1],
        "chi2_stat": chi2_stat,
        "p_value": p_value,
        "srm_detected": p_value < alpha,
    }