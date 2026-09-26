from google.cloud import bigquery

client = bigquery.Client()

BAD_QUERIES = [
    # 1. SELECT * anti-pattern
    """
    SELECT *
    FROM `bigquery-public-data.stackoverflow.posts_questions`
    LIMIT 100
    """,

    # 2. Function applied to filter column
    """
    SELECT *
    FROM `bigquery-public-data.stackoverflow.posts_questions`
    WHERE EXTRACT(YEAR FROM creation_date) = 2020
    """,

    # 3. GROUP BY + ORDER BY without LIMIT
    """
    SELECT tags, COUNT(*) AS c
    FROM `bigquery-public-data.stackoverflow.posts_questions`
    GROUP BY tags
    ORDER BY c DESC
    """,

    # 4. Large SELECT *
    """
    SELECT *
    FROM `bigquery-public-data.stackoverflow.posts_answers`
    """,

    # 5. SELECT * with score filter
    """
    SELECT *
    FROM `bigquery-public-data.stackoverflow.posts_questions`
    WHERE score > 10
    """,

    # 6. Function on creation_date
    """
    SELECT *
    FROM `bigquery-public-data.stackoverflow.posts_questions`
    WHERE DATE(creation_date) >= '2020-01-01'
    """,

    # 7. ORDER BY without LIMIT
    """
    SELECT id, title, score, view_count
    FROM `bigquery-public-data.stackoverflow.posts_questions`
    ORDER BY view_count DESC
    """,

    # 8. Aggregation with no date filter
    """
    SELECT owner_user_id, COUNT(*) AS answer_count
    FROM `bigquery-public-data.stackoverflow.posts_answers`
    GROUP BY owner_user_id
    ORDER BY answer_count DESC
    """,

    # 9. Join questions and answers without a date filter
    """
    SELECT
        q.id,
        q.title,
        q.tags,
        a.id AS answer_id,
        a.score AS answer_score
    FROM `bigquery-public-data.stackoverflow.posts_questions` AS q
    JOIN `bigquery-public-data.stackoverflow.posts_answers` AS a
        ON q.id = a.parent_id
    WHERE q.score > 20
    """,

    # 10. SELECT * with text search
    """
    SELECT *
    FROM `bigquery-public-data.stackoverflow.posts_questions`
    WHERE LOWER(title) LIKE '%python%'
    """,

    # 11. Aggregation across the table
    """
    SELECT
        EXTRACT(YEAR FROM creation_date) AS creation_year,
        COUNT(*) AS question_count,
        AVG(score) AS avg_score,
        AVG(view_count) AS avg_views
    FROM `bigquery-public-data.stackoverflow.posts_questions`
    GROUP BY creation_year
    ORDER BY creation_year
    """,

    # 12. Cross join example
    """
    SELECT
        q.id AS question_id,
        a.id AS answer_id
    FROM (
        SELECT id
        FROM `bigquery-public-data.stackoverflow.posts_questions`
        LIMIT 1000
    ) AS q
    CROSS JOIN (
        SELECT id
        FROM `bigquery-public-data.stackoverflow.posts_answers`
        LIMIT 1000
    ) AS a
    """,

    # 13. SELECT * with no WHERE clause
    """
    SELECT *
    FROM `bigquery-public-data.stackoverflow.users`
    LIMIT 500
    """,

    # 14. Intentional failure: nonexistent column
    """
    SELECT nonexistent_column
    FROM `bigquery-public-data.stackoverflow.posts_questions`
    """,

    # 15. Intentional failure: nonexistent table
    """
    SELECT *
    FROM `bigquery-public-data.stackoverflow.table_does_not_exist`
    """,

    # 16. Intentional failure: invalid function
    """
    SELECT THIS_FUNCTION_DOES_NOT_EXIST(title)
    FROM `bigquery-public-data.stackoverflow.posts_questions`
    """
]


for rnd in range(3):
    print(f"\n--- Round {rnd + 1} ---")

    for i, q in enumerate(BAD_QUERIES, start=1):
        cfg = bigquery.QueryJobConfig(
            use_query_cache=False,
            maximum_bytes_billed=100 * 1024**3,
            labels={
                "scenario": "before",
                "project": "finops",
            },
        )

        try:
            print(f"Running query {i}/{len(BAD_QUERIES)}...")

            job = client.query(q, job_config=cfg)
            job.result()

            print(f"SUCCESS: {job.job_id}")

        except Exception as e:
            print(f"FAILED as expected/allowed: Query {i}")
            print(f"Error: {e}")


print("\nBefore workload complete.")