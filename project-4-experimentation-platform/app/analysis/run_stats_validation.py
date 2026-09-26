from google.cloud import bigquery

from cuped import apply_cuped
from stats_test import (
    run_ttest,
    required_sample_size,
)


PROJECT_ID = "finops-observatory"


def main():
    client = bigquery.Client(
        project=PROJECT_ID
    )

    query = """
    SELECT *
    FROM `finops-observatory.experiments.raw_experiment_data`
    """

    df = client.query(
        query
    ).to_dataframe()

    scenarios = sorted(
        df["scenario"].unique()
    )

    print()
    print("=" * 60)
    print("STATISTICAL TEST VALIDATION")
    print("=" * 60)

    for scenario in scenarios:

        print()
        print("-" * 60)
        print(
            f"Scenario: {scenario}"
        )

        scenario_df = df[
            df["scenario"] == scenario
        ]

        cuped_df, _ = apply_cuped(
            scenario_df
        )

        result = run_ttest(
            cuped_df
        )

        for key, value in result.items():
            print(
                f"{key}: {value}"
            )

        if scenario == "small_2pct_lift_underpowered":

            needed_n = required_sample_size(
                effect_size=0.10
            )

            print(
                f"Required sample size: {needed_n}"
            )

            print(
                f"Actual users: {len(scenario_df)}"
            )


if __name__ == "__main__":
    main()python analysis/run_stats_validation.py