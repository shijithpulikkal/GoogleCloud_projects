CREATE OR REPLACE TABLE finops.questions_opt
PARTITION BY DATE(creation_date)
CLUSTER BY tags
OPTIONS (require_partition_filter = TRUE) AS
SELECT
  id,
  title,
  creation_date,
  score,
  view_count,
  tags
FROM `bigquery-public-data.stackoverflow.posts_questions`
WHERE creation_date >= TIMESTAMP('2018-01-01');