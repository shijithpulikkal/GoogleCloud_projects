CREATE OR REPLACE VIEW `finops-observatory.fraud_detection.v_minutely_volume` AS
SELECT
  TIMESTAMP_TRUNC(event_time, MINUTE) AS minute,
  COUNT(*) AS txn_count,
  SUM(amount) AS total_amount
FROM `finops-observatory.fraud_detection.transactions_stream`
GROUP BY minute;