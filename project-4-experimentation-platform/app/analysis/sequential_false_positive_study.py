import pandas as pd
from google.cloud import bigquery

from cuped import apply_cuped
from sequential_test import (
    sequential_ttest_boundary,
)


PROJECT_ID = "finops-observatory"

REPEATS = 50


def main():
    client = bigquery.Client(
        project=PROJECT_ID
    )

    query = """
    SELECT *
    FROM `finops-observatory.experiments.raw_experiment_data`
    WHERE scenario = 'no_effect_null'
    """

    df = client.query(
        query
    ).to_dataframe()

    naive_hits = 0
    corrected_hits = 0

    for seed in range(REPEATS):

        sampled = df.sample(
            frac=1.0,
            replace=False,
            random_state=seed,
        ).reset_index(
            drop=True
        )

        cuped_df, _ = apply_cuped(
            sampled
        )

        checkpoints = (
            sequential_ttest_boundary(
                cuped_df
            )
        )

        if any(
            x["naive_significant"]
            for x in checkpoints
        ):
            naive_hits += 1

        if any(
            x["corrected_significant"]
            for x in checkpoints
        ):
            corrected_hits += 1

    naive_rate = (
        naive_hits / REPEATS
    )

    corrected_rate = (
        corrected_hits / REPEATS
    )

    print(
        f"Naive false positive rate: "
        f"{naive_rate:.3f}"
    )

    print(
        f"Corrected false positive rate: "
        f"{corrected_rate:.3f}"
    )


if __name__ == "__main__":
    main()
