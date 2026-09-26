import numpy as np
import pandas as pd
from google.cloud import bigquery


np.random.seed(42)


def simulate_experiment(
    n_users=20000,
    true_lift_pct=0.05,
    srm_bug=False,
    baseline_mean=50.0,
    baseline_std=15.0,
):
    if srm_bug:
        split_ratio = 0.48
    else:
        split_ratio = 0.50

    variant = np.random.choice(
        ["control", "treatment"],
        size=n_users,
        p=[
            1 - split_ratio,
            split_ratio,
        ],
    )

    pre_metric = np.random.normal(
        baseline_mean,
        baseline_std,
        n_users,
    )

    noise = np.random.normal(
        0,
        baseline_std * 0.8,
        n_users,
    )

    outcome = (
        pre_metric * 0.6
        + noise
        + baseline_mean * 0.4
    )

    treatment_mask = (
        variant == "treatment"
    )

    outcome[treatment_mask] = (
        outcome[treatment_mask]
        * (1 + true_lift_pct)
    )

    df = pd.DataFrame(
        {
            "user_id": range(n_users),
            "variant": variant,
            "pre_experiment_metric": pre_metric,
            "outcome_metric": outcome,
            "true_lift_pct": true_lift_pct,
        }
    )

    return df


def load_scenarios():
    scenarios = {
        "clean_5pct_lift": simulate_experiment(
            true_lift_pct=0.05
        ),

        "no_effect_null": simulate_experiment(
            true_lift_pct=0.0
        ),

        "small_2pct_lift_underpowered": simulate_experiment(
            n_users=1500,
            true_lift_pct=0.02,
        ),

        "srm_bug": simulate_experiment(
            true_lift_pct=0.05,
            srm_bug=True,
        ),
    }

    client = bigquery.Client(
        project="finops-observatory"
    )

    destination_table = (
        "finops-observatory."
        "experiments."
        "raw_experiment_data"
    )

    for scenario_name, df in scenarios.items():

        df["scenario"] = scenario_name

        load_job = client.load_table_from_dataframe(
            df,
            destination_table,
            job_config=bigquery.LoadJobConfig(
                write_disposition="WRITE_APPEND"
            ),
        )

        load_job.result()

        print(
            f"Loaded {scenario_name}: "
            f"{len(df)} rows"
        )


if __name__ == "__main__":
    load_scenarios()