from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
from google.cloud import bigquery


PROJECT_ID = "finops-observatory"

TABLE = (
    "finops-observatory."
    "fraud_detection."
    "transactions_stream_v2"
)

THRESHOLDS = [
    20000,
    30000,
    50000,
    75000,
]


def load_transactions(client):
    query = f"""
    SELECT
      txn_id,
      amount,
      is_simulated_fraud
    FROM `{TABLE}`
    """

    return client.query(query).to_dataframe()


def evaluate_threshold(df, threshold):
    predicted_fraud = df["amount"] > threshold
    actual_fraud = df["is_simulated_fraud"]

    true_positives = (
        actual_fraud & predicted_fraud
    ).sum()

    false_positives = (
        ~actual_fraud & predicted_fraud
    ).sum()

    false_negatives = (
        actual_fraud & ~predicted_fraud
    ).sum()

    true_negatives = (
        ~actual_fraud & ~predicted_fraud
    ).sum()

    precision_denominator = (
        true_positives + false_positives
    )

    recall_denominator = (
        true_positives + false_negatives
    )

    precision = (
        true_positives / precision_denominator
        if precision_denominator > 0
        else 0.0
    )

    recall = (
        true_positives / recall_denominator
        if recall_denominator > 0
        else 0.0
    )

    return {
        "threshold": threshold,
        "true_positives": int(true_positives),
        "false_positives": int(false_positives),
        "false_negatives": int(false_negatives),
        "true_negatives": int(true_negatives),
        "precision": precision,
        "recall": recall,
    }


def save_precision_recall_chart(results, output_path):
    plt.figure(figsize=(8, 6))

    plt.plot(
        results["recall"],
        results["precision"],
        marker="o",
    )

    for _, row in results.iterrows():
        plt.annotate(
            f"₹{int(row['threshold'] / 1000)}k",
            (
                row["recall"],
                row["precision"],
            ),
            xytext=(6, 6),
            textcoords="offset points",
        )

    plt.xlabel("Recall")
    plt.ylabel("Precision")
    plt.title(
        "Fraud Rule Precision vs Recall "
        "Across Amount Thresholds"
    )

    plt.xlim(0, 1.05)
    plt.ylim(0, 1.05)

    plt.grid(True)

    plt.tight_layout()
    plt.savefig(
        output_path,
        dpi=160,
    )

    plt.close()


def main():
    client = bigquery.Client(
        project=PROJECT_ID
    )

    print(
        "Loading corrected streaming transactions..."
    )

    df = load_transactions(client)

    print(
        f"Loaded {len(df)} transactions."
    )

    evaluations = []

    for threshold in THRESHOLDS:
        result = evaluate_threshold(
            df,
            threshold,
        )

        evaluations.append(result)

    results = pd.DataFrame(evaluations)

    output_dir = (
        Path(__file__).resolve().parents[1]
        / "data_sample"
    )

    docs_dir = (
        Path(__file__).resolve().parents[1]
        / "docs"
    )

    output_dir.mkdir(
        exist_ok=True
    )

    docs_dir.mkdir(
        exist_ok=True
    )

    csv_path = (
        output_dir
        / "threshold_evaluation.csv"
    )

    chart_path = (
        docs_dir
        / "precision_recall_thresholds.png"
    )

    results.to_csv(
        csv_path,
        index=False,
    )

    save_precision_recall_chart(
        results,
        chart_path,
    )

    print()
    print("Threshold evaluation complete.")
    print()

    display_results = results.copy()

    display_results["precision"] = (
        display_results["precision"]
        .round(3)
    )

    display_results["recall"] = (
        display_results["recall"]
        .round(3)
    )

    print(
        display_results.to_string(
            index=False
        )
    )

    print()
    print(
        f"CSV saved to: {csv_path}"
    )

    print(
        f"Chart saved to: {chart_path}"
    )


if __name__ == "__main__":
    main()