from google.cloud import bigquery

from cuped import apply_cuped
from sequential_test import sequential_ttest_boundary


PROJECT_ID = "finops-observatory"


def run_one_scenario(
    scenario_name,
    df,
):
    scenario_df = df[
        df["scenario"] == scenario_name
    ].copy()

    cuped_df, _ = apply_cuped(
        scenario_df
    )

    checkpoints = sequential_ttest_boundary(
        cuped_df
    )

    naive_fired = any(
        item["naive_significant"]
        for item in checkpoints
    )

    corrected_fired = any(
        item["corrected_significant"]
        for item in checkpoints
    )

    return {
        "scenario": scenario_name,
        "naive_fired": naive_fired,
        "corrected_fired": corrected_fired,
        "checkpoints": checkpoints,
    }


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

    scenario = "no_effect_null"

    result = run_one_scenario(
        scenario,
        df,
    )

    print()
    print(
        f"Scenario: {scenario}"
    )

    print(
        f"Naive fired: "
        f"{result['naive_fired']}"
    )

    print(
        f"Corrected fired: "
        f"{result['corrected_fired']}"
    )

    print()

    for row in result["checkpoints"]:
        print(row)


if __name__ == "__main__":
    main()