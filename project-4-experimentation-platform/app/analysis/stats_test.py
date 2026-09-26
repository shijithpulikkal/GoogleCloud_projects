from scipy import stats
from statsmodels.stats.power import TTestIndPower


def run_ttest(
    df,
    group_col="variant",
    outcome_col="outcome_cuped",
):
    control = df[
        df[group_col] == "control"
    ][outcome_col]

    treatment = df[
        df[group_col] == "treatment"
    ][outcome_col]

    t_stat, p_value = stats.ttest_ind(
        treatment,
        control,
        equal_var=False,
    )

    observed_lift = (
        treatment.mean()
        - control.mean()
    ) / control.mean()

    ci_low, ci_high = stats.t.interval(
        confidence=0.95,
        df=len(treatment) - 1,
        loc=treatment.mean() - control.mean(),
        scale=(
            stats.sem(treatment)
            + stats.sem(control)
        ),
    )

    return {
        "control_mean": control.mean(),
        "treatment_mean": treatment.mean(),
        "observed_lift_pct": round(
            observed_lift * 100,
            2,
        ),
        "p_value": p_value,
        "ci_95": (
            ci_low,
            ci_high,
        ),
        "significant": p_value < 0.05,
    }


def required_sample_size(
    effect_size=0.10,
    alpha=0.05,
    power=0.80,
):
    analysis = TTestIndPower()

    n = analysis.solve_power(
        effect_size=effect_size,
        alpha=alpha,
        power=power,
        ratio=1.0,
    )

    return int(round(n))