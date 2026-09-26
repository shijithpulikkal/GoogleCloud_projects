from google.cloud import bigquery

client = bigquery.Client()

GOOD_QUERIES = [
    # 1. Named columns instead of SELECT *
    """
    SELECT
      id,
      title,
      creation_date,
      score,
      view_count,
      tags
    FROM `finops-observatory.finops.questions_opt`
    WHERE creation_date >= '2020-01-01'
      AND creation_date < '2021-01-01'
    LIMIT 100
    """,

    # 2. Direct partition-column filtering
    """
    SELECT
      id,
      title,
      creation_date,
      score,
      view_count,
      tags
    FROM `finops-observatory.finops.questions_opt`
    WHERE creation_date >= '2020-01-01'
      AND creation_date < '2021-01-01'
    LIMIT 500
    """,

    # 3. Aggregate within a restricted date range
    """
    SELECT
      tags,
      COUNT(*) AS question_count
    FROM `finops-observatory.finops.questions_opt`
    WHERE creation_date >= '2020-01-01'
      AND creation_date < '2021-01-01'
    GROUP BY tags
    ORDER BY question_count DESC
    LIMIT 100
    """,

    # 4. High-scoring questions within a partition range
    """
    SELECT
      id,
      title,
      creation_date,
      score,
      view_count,
      tags
    FROM `finops-observatory.finops.questions_opt`
    WHERE creation_date >= '2020-01-01'
      AND creation_date < '2021-01-01'
      AND score > 10
    LIMIT 100
    """,

    # 5. Most-viewed questions with bounded result set
    """
    SELECT
      id,
      title,
      score,
      view_count,
      creation_date,
      tags
    FROM `finops-observatory.finops.questions_opt`
    WHERE creation_date >= '2020-01-01'
      AND creation_date < '2021-01-01'
    ORDER BY view_count DESC
    LIMIT 100
    """,

    # 6. Python-related questions using clustered tags
    """
    SELECT
      id,
      title,
      creation_date,
      score,
      view_count,
      tags
    FROM `finops-observatory.finops.questions_opt`
    WHERE creation_date >= '2020-01-01'
      AND creation_date < '2021-01-01'
      AND tags LIKE '%python%'
    LIMIT 100
    """,

    # 7. Yearly summary over a restricted partition range
    """
    SELECT
      EXTRACT(YEAR FROM creation_date) AS creation_year,
      COUNT(*) AS question_count,
      AVG(score) AS avg_score,
      AVG(view_count) AS avg_views
    FROM `finops-observatory.finops.questions_opt`
    WHERE creation_date >= '2019-01-01'
      AND creation_date < '2021-01-01'
    GROUP BY creation_year
    ORDER BY creation_year
    LIMIT 10
    """,

    # 8. Tag performance within the selected period
    """
    SELECT
      tags,
      COUNT(*) AS question_count,
      AVG(score) AS avg_score,
      AVG(view_count) AS avg_views
    FROM `finops-observatory.finops.questions_opt`
    WHERE creation_date >= '2020-01-01'
      AND creation_date < '2021-01-01'
    GROUP BY tags
    ORDER BY question_count DESC
    LIMIT 100
    """
]


for rnd in range(3):
    print(f"\n--- Round {rnd + 1} ---")

    for i, q in enumerate(GOOD_QUERIES, start=1):
        cfg = bigquery.QueryJobConfig(
            use_query_cache=False,
            maximum_bytes_billed=100 * 1024**3,
            labels={
                "scenario": "after",
                "project": "finops",
            },
        )

        try:
            print(f"Running query {i}/{len(GOOD_QUERIES)}...")

            job = client.query(q, job_config=cfg)
            job.result()

            print(f"SUCCESS: {job.job_id}")

        except Exception as e:
            print(f"FAILED: Query {i}")
            print(f"Error: {e}")


print("\nAfter workload complete.")