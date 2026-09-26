import re

from google.cloud import bigquery


ALLOWED_TABLES = {
    "bigquery-public-data.stackoverflow.posts_questions",
    "bigquery-public-data.stackoverflow.posts_answers",
    "bigquery-public-data.stackoverflow.users",
    "bigquery-public-data.stackoverflow.comments",
    "bigquery-public-data.stackoverflow.tags",
    "bigquery-public-data.stackoverflow.badges",
}

FORBIDDEN_KEYWORDS = [
    "DELETE",
    "DROP",
    "UPDATE",
    "INSERT",
    "TRUNCATE",
    "ALTER",
    "CREATE",
    "MERGE",
]

MAX_BYTES_BILLED = 5 * 1024**3


def validate_sql(sql):
    upper_sql = sql.upper()

    for keyword in FORBIDDEN_KEYWORDS:
        if keyword in upper_sql:
            return (
                False,
                f"Blocked: contains forbidden keyword '{keyword}'"
            )

    tables = re.findall(
        r'`([^`]+)`',
        sql,
    )

    for table in tables:
        if table not in ALLOWED_TABLES:
            return (
                False,
                f"Blocked: table '{table}' is not allow-listed"
            )

    return (
        True,
        "OK"
    )


def dry_run_check(
    sql,
    client,
):
    job_config = bigquery.QueryJobConfig(
        dry_run=True,
        use_query_cache=False,
    )

    job = client.query(
        sql,
        job_config=job_config,
    )

    bytes_processed = (
        job.total_bytes_processed
    )

    if bytes_processed > MAX_BYTES_BILLED:
        return (
            False,
            f"Blocked: estimated "
            f"{bytes_processed / 1e9:.2f} GB "
            f"exceeds cap"
        )

    return (
        True,
        f"Estimated "
        f"{bytes_processed / 1e9:.4f} GB"
    )