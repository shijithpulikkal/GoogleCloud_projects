CREATE OR REPLACE VIEW finops.v_antipatterns AS
SELECT
  *,
  REGEXP_CONTAINS(query, r'(?i)select\s+\*') AS select_star,

  NOT REGEXP_CONTAINS(query, r'(?i)\bwhere\b')
    AND total_bytes_billed > 1e9 AS full_scan_no_filter,

  REGEXP_CONTAINS(query, r'(?i)order\s+by')
    AND NOT REGEXP_CONTAINS(query, r'(?i)\blimit\b') AS orderby_no_limit,

  REGEXP_CONTAINS(query, r'(?i)extract\(|date\(|cast\(')
    AND REGEXP_CONTAINS(query, r'(?i)\bwhere\b') AS function_on_filter_col,

  COUNT(*) OVER (
    PARTITION BY query_hash
  ) AS times_run,

  SUM(total_bytes_billed) OVER (
    PARTITION BY query_hash
  ) AS hash_total_bytes

FROM finops.v_jobs
WHERE error_reason IS NULL;