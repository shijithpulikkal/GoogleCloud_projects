CREATE OR REPLACE VIEW finops.v_jobs AS
SELECT
  job_id,
  user_email,
  creation_time,
  DATE(creation_time) AS run_date,
  statement_type,
  cache_hit,
  query,
  total_bytes_processed,
  total_bytes_billed,
  total_slot_ms,
  TIMESTAMP_DIFF(end_time, start_time, MILLISECOND) AS runtime_ms,
  error_result.reason AS error_reason,
  (SELECT value FROM UNNEST(labels) WHERE key = 'scenario') AS scenario,
  query_info.query_hashes.normalized_literals AS query_hash,
  total_bytes_billed / POW(1024, 4) * 6.25 AS est_cost_usd
FROM `region-us`.INFORMATION_SCHEMA.JOBS_BY_PROJECT
WHERE job_type = 'QUERY'
  AND creation_time > TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 180 DAY)
  AND NOT REGEXP_CONTAINS(query, r'INFORMATION_SCHEMA');