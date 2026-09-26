SELECT *
FROM ML.DETECT_ANOMALIES(
  MODEL `finops-observatory.fraud_detection.volume_anomaly_model`,
  STRUCT(0.95 AS anomaly_prob_threshold)
)
ORDER BY minute DESC;