CREATE OR REPLACE MODEL `finops-observatory.fraud_detection.volume_anomaly_model`
OPTIONS(
  model_type = 'ARIMA_PLUS',
  time_series_timestamp_col = 'minute',
  time_series_data_col = 'total_amount'
) AS
SELECT
  minute,
  total_amount
FROM `finops-observatory.fraud_detection.v_minutely_volume`;