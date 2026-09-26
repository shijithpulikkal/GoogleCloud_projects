from pathlib import Path

import pandas as pd
from google.cloud import bigquery


PROJECT_ID = "finops-observatory"
BYTES_PER_GB = 1024 ** 3
BYTES_PER_TIB = 1024 ** 4
EST_PRICE_PER_TIB_USD = 6.25

client = bigquery.Client(project=PROJECT_ID)


def load_antipatterns():
    sql = """
    SELECT
      query_hash,
      query,
      times_run,
      hash_total_bytes,
      total_bytes_billed,
      select_star,
      full_scan_no_filter,
      orderby_no_limit,
      function_on_filter_col
    FROM `finops-observatory.finops.v_antipatterns`
    WHERE scenario = 'before'
      AND query_hash IS NOT NULL
    """

    return client.query(sql).to_dataframe()


def dry_run_estimate(query):
    try:
        job_config = bigquery.QueryJobConfig(
            dry_run=True,
            use_query_cache=False
        )

        job = client.query(
            query,
            job_config=job_config
        )

        bytes_processed = job.total_bytes_processed or 0

        gb_processed = bytes_processed / BYTES_PER_GB

        est_cost_usd = (
            bytes_processed / BYTES_PER_TIB
        ) * EST_PRICE_PER_TIB_USD

        return gb_processed, est_cost_usd

    except Exception:
        return 0.0, 0.0


def build_recommendation(row):
    recommendations = []

    if row["select_star"]:
        recommendations.append(
            "Replace SELECT * with only the columns needed."
        )

    if row["full_scan_no_filter"]:
        recommendations.append(
            "Add a selective WHERE clause and consider partitioning."
        )

    if row["orderby_no_limit"]:
        recommendations.append(
            "Add LIMIT when only the highest-ranked rows are required."
        )

    if row["function_on_filter_col"]:
        recommendations.append(
            "Filter directly on the partition column instead of applying "
            "a function to the filtered column."
        )

    if row["times_run"] > 2:
        recommendations.append(
            "This query is repeatedly executed. Consider caching, "
            "materialization, or reusing previously computed results."
        )

    if not recommendations:
        recommendations.append(
            "Review scanned columns, filters, partitioning, and clustering."
        )

    return " ".join(recommendations)


def main():
    print("Loading BigQuery anti-pattern data...")

    df = load_antipatterns()

    if df.empty:
        print("No BEFORE anti-pattern records found.")
        return

    # Keep one representative row for each normalized query hash.
    ranked = (
        df.sort_values(
            "hash_total_bytes",
            ascending=False
        )
        .drop_duplicates(subset=["query_hash"])
        .copy()
    )

    reports = []

    for _, row in ranked.iterrows():
        dry_run_gb, dry_run_cost = dry_run_estimate(row["query"])

        total_gb = row["hash_total_bytes"] / BYTES_PER_GB

        reports.append(
            {
                "query_hash": row["query_hash"],
                "times_run": int(row["times_run"]),
                "total_gb_billed": round(total_gb, 2),
                "dry_run_gb": round(dry_run_gb, 2),
                "dry_run_est_cost_usd": round(dry_run_cost, 4),
                "select_star": bool(row["select_star"]),
                "full_scan_no_filter": bool(
                    row["full_scan_no_filter"]
                ),
                "orderby_no_limit": bool(
                    row["orderby_no_limit"]
                ),
                "function_on_filter_col": bool(
                    row["function_on_filter_col"]
                ),
                "recommendation": build_recommendation(row),
            }
        )

    report_df = pd.DataFrame(reports)

    report_df = report_df.sort_values(
        "total_gb_billed",
        ascending=False
    )

    output_dir = (
        Path(__file__).resolve().parents[1]
        / "data_sample"
    )

    output_dir.mkdir(exist_ok=True)

    csv_path = output_dir / "recommendations.csv"
    md_path = output_dir / "recommendations.md"

    report_df.to_csv(
        csv_path,
        index=False
    )

    with open(md_path, "w", encoding="utf-8") as file:
        file.write(
            "# BigQuery FinOps Recommendations Report\n\n"
        )

        file.write(
            "Queries are ranked by total historical bytes billed. "
            "Dry-estimates show bytes that BigQuery estimates "
            "would be processed if the representative query were "
            "executed now.\n\n"
        )

        for _, row in report_df.iterrows():
            file.write(
                f"## Query Hash: {row['query_hash']}\n\n"
            )

            file.write(
                f"- Times run: {row['times_run']}\n"
            )

            file.write(
                f"- Historical GB billed: "
                f"{row['total_gb_billed']:.2f} GB\n"
            )

            file.write(
                f"- Dry-run estimate: "
                f"{row['dry_run_gb']:.2f} GB\n"
            )

            file.write(
                f"- Dry-run estimated cost: "
                f"${row['dry_run_est_cost_usd']:.4f}\n"
            )

            file.write(
                f"- Recommendation: "
                f"{row['recommendation']}\n\n"
            )

    print()
    print("Analysis complete.")
    print(f"CSV report: {csv_path}")
    print(f"Markdown report: {md_path}")
    print()
    print("Top recommendations:")

    print(
        report_df[
            [
                "query_hash",
                "times_run",
                "total_gb_billed",
                "recommendation",
            ]
        ].head(10).to_string(index=False)
    )


if __name__ == "__main__":
    main()