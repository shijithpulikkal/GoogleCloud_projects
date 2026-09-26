from google.cloud import bigquery

from cuped import (
    apply_cuped,
    variance_reduction_pct,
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
    print("CUPED VALIDATION")
    print("=" * 60)

    for scenario in scenarios:

        subset = df[
            df["scenario"] == scenario
        ].copy()

        adjusted_df, theta = (
            apply_cuped(subset)
        )

        reduction = (
            variance_reduction_pct(
                adjusted_df
            )
        )

        print()
        print(
            f"Scenario: {scenario}"
        )

        print(
            f"Theta: {theta:.6f}"
        )

        print(
            f"Variance reduction: "
            f"{reduction}%"
        )


if __name__ == "__main__":
    main()