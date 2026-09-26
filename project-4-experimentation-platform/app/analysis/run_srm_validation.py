import pandas as pd
from google.cloud import bigquery

from srm_check import check_srm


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

    for scenario in scenarios:
        print()
        print("=" * 60)
        print(f"SCENARIO: {scenario}")

        scenario_df = df[
            df["scenario"] == scenario
        ]

        result = check_srm(
            scenario_df
        )

        for key, value in result.items():
            print(
                f"{key}: {value}"
            )


if __name__ == "__main__":
    main()