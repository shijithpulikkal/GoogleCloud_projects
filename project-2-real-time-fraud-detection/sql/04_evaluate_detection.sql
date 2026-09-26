WITH flagged AS (
  SELECT
    txn_id,
    amount,
    is_simulated_fraud,
    amount > 50000 AS rule_flagged
  FROM `finops-observatory.fraud_detection.transactions_stream`
)

SELECT
  COUNT(*) AS total_transactions,

  COUNTIF(
    is_simulated_fraud AND rule_flagged
  ) AS true_positives,

  COUNTIF(
    NOT is_simulated_fraud AND rule_flagged
  ) AS false_positives,

  COUNTIF(
    is_simulated_fraud AND NOT rule_flagged
  ) AS false_negatives,

  COUNTIF(
    NOT is_simulated_fraud AND NOT rule_flagged
  ) AS true_negatives,

  ROUND(
    SAFE_DIVIDE(
      COUNTIF(
        is_simulated_fraud AND rule_flagged
      ),
      COUNTIF(is_simulated_fraud)
    ),
    3
  ) AS recall,

  ROUND(
    SAFE_DIVIDE(
      COUNTIF(
        is_simulated_fraud AND rule_flagged
      ),
      COUNTIF(rule_flagged)
    ),
    3
  ) AS precision

FROM flagged;