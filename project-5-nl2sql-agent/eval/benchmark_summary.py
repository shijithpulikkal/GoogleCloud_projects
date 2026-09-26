import pandas as pd

df = pd.read_csv(
    "data_sample/benchmark_results.csv"
)

summary = (
    df.groupby("difficulty")["correct"]
      .agg(["mean", "count"])
      .reset_index()
)

summary["accuracy_pct"] = (
    summary["mean"] * 100
).round(1)

summary.to_csv(
    "data_sample/accuracy_by_difficulty.csv",
    index=False,
)

print(summary)

print()
print(
    "Overall Accuracy:",
    round(
        df["correct"].mean() * 100,
        1,
    ),
    "%"
)