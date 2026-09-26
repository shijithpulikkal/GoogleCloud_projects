# Real-Time Fraud & Anomaly Detection on Streaming Transactions

> **3,005 streamed transactions -> 3,005 unique transaction IDs -> 0 duplicates after the pipeline fix**
>
> A Google Cloud streaming engineering project that simulates UPI-style transactions, ingests them through Pub/Sub and Apache Beam/Dataflow, stores them in BigQuery, detects time-series anomalies with BigQuery ML, and evaluates transaction-level fraud rules against known synthetic ground truth.

## Project Highlights

- Built an end-to-end streaming pipeline: **Python Simulator -> Pub/Sub -> Dataflow -> BigQuery -> BigQuery ML -> Looker Studio**.
- Modeled real streaming concerns including **event time, processing time, fixed windows, late arrivals, and deduplication**.
- Found a correctness bug in the first production pipeline where accumulating trigger panes caused repeated sink writes.
- Corrected the pipeline and validated **3,005 rows, 3,005 unique transaction IDs, and 0 duplicate transaction IDs**.
- Trained a BigQuery ML **ARIMA_PLUS** model for minute-level transaction amount anomaly detection.
- Evaluated transaction-level detection against the simulator's `is_simulated_fraud` ground-truth label.
- Compared amount thresholds of **INR 20k, INR 30k, INR 50k, and INR 75k** using Python.
- Built a four-page Looker Studio dashboard covering streaming activity, anomalies, detection performance, and data quality.
- Drained/cancelled Dataflow after controlled test runs to prevent unnecessary streaming cost.

## Problem

A streaming system is not correct simply because records move from a producer to a destination. Real transaction streams can contain delayed events, duplicate messages, variable throughput, unusual transaction values, and out-of-order timestamps.

This project was designed to demonstrate those engineering concerns rather than building a basic source-to-sink tutorial.

The goals were to:

1. Simulate realistic UPI-style payment events.
2. Inject known fraud-like transactions, late events, and occasional duplicates.
3. Stream transactions through Google Cloud Pub/Sub and Apache Beam on Dataflow.
4. process records according to event time rather than only arrival time.
5. Use one-minute event-time windows and tolerate late data.
6. Deduplicate transactions by transaction ID within the windowing design.
7. Persist the corrected stream in BigQuery.
8. Detect anomalous minute-level transaction amounts with BigQuery ML.
9. Evaluate transaction-level fraud rules against known synthetic labels.
10. Visualize operational, anomaly, model-performance, and data-quality metrics in Looker Studio.
11. Preserve code, results, screenshots, and CSV samples so the project remains reviewable after cloud resources are removed.

## Architecture

```text
+---------------------------+
| Python Transaction        |
| Simulator + Faker         |
|                           |
| normal transactions       |
| simulated fraud           |
| backdated events          |
| duplicate injections      |
+-------------+-------------+
              |
              v
+---------------------------+
| Google Cloud Pub/Sub      |
| transactions-raw          |
+-------------+-------------+
              |
              v
+---------------------------+
| Apache Beam / Dataflow    |
|                           |
| JSON parsing              |
| event timestamps          |
| 1-minute windows          |
| allowed lateness          |
| txn_id deduplication      |
| processing timestamp      |
+-------------+-------------+
              |
              v
+---------------------------+
| BigQuery                  |
| transactions_stream_v2    |
+-----------+---------------+
            |
      +-----+-----------------------+
      |                             |
      v                             v
+--------------------+     +----------------------+
| BigQuery ML        |     | Transaction Rules    |
| ARIMA_PLUS         |     | amount thresholds    |
|                    |     | ground-truth compare |
| time-series        |     | precision / recall   |
| anomalies          |     +----------+-----------+
+---------+----------+                |
          |                           |
          +-------------+-------------+
                        |
                        v
              +----------------------+
              | Looker Studio        |
              |                      |
              | Live Overview        |
              | Anomalies            |
              | Detection Performance|
              | Data Quality         |
              +----------------------+

transactions_stream_v2
          |
          v
pipeline/evaluate.py
          |
          v
Threshold evaluation + precision/recall chart
```

If `docs/architecture.png` is included in the repository, add the following directly to the README to display it:

```markdown
![Project architecture](docs/architecture.png)
```

## Streaming Design Decisions

### Event Time vs Processing Time

Each generated transaction contains an `event_time`, representing when the transaction is considered to have occurred.

The Beam pipeline converts that value into the element timestamp so windowing is based on **event time**, not merely on when Dataflow sees the message.

The pipeline also adds a `processing_time` field before writing the corrected output to BigQuery. Comparing the two timestamps makes event-to-processing lag observable.

This distinction matters because some simulator records are deliberately assigned timestamps several minutes in the past to represent delayed network delivery or late-arriving events.

### One-Minute Event-Time Windows

The pipeline uses fixed one-minute windows:

```python
beam.window.FixedWindows(60)
```

Records therefore belong to windows according to their event timestamp.

For example, a record with an event time of `10:20:30` belongs to the `10:20:00-10:20:59` event-time window even if the pipeline processes the record several minutes later.

### Allowed Lateness

The corrected pipeline retains:

```python
allowed_lateness=600
```

This allows up to 600 seconds, or 10 minutes, of lateness in the Beam windowing configuration.

The simulator intentionally creates a small proportion of records with event timestamps several minutes behind the current time so that late-arrival handling can be observed.

### Deduplication

The generator occasionally publishes the same JSON transaction more than once. Duplicate messages carry the same application-level `txn_id`.

The Beam pipeline:

1. Assigns event-time windows.
2. Keys records by `txn_id`.
3. Groups transaction IDs within each window.
4. Retains one transaction from the grouped values.

The deduplication semantics in this project are therefore **window-scoped**, not an unlimited global deduplication guarantee across all time.

## Streaming Correctness Bug and Fix

A particularly useful part of this project came from the first production Dataflow run.

### Initial behavior

The first pipeline combined:

- early triggers,
- late triggers,
- `ACCUMULATING` accumulation mode,
- `GroupByKey`, and
- a BigQuery append sink.

Although a bounded local test correctly reduced duplicate input records, the real streaming run produced repeated sink writes. The same logical key/window could be emitted in multiple accumulating panes, and one transaction was subsequently written from each emitted pane.

The problem was detected in BigQuery by grouping the output on `txn_id` and checking transaction IDs with more than one row.

### Correction

The corrected pipeline removed the repeatedly firing early/late trigger configuration from the deduplication path while retaining:

- one-minute fixed event-time windows,
- 10-minute allowed lateness,
- transaction-ID grouping,
- one retained transaction per transaction ID/window,
- processing-time enrichment, and
- BigQuery output.

The second controlled Dataflow run wrote to a separate authoritative table:

```text
fraud_detection.transactions_stream_v2
```

### Validation result

```text
Total rows:                 3,005
Unique transaction IDs:     3,005
Duplicate transaction IDs:  0
```

This debugging cycle is an important project result: the streaming system was tested for correctness, a production-only behavior was identified, the design was corrected, and the fix was verified quantitatively.

## Transaction Simulator

`generator/simulate_transactions.py` publishes JSON messages to Pub/Sub.

Each transaction contains fields such as:

```json
{
  "txn_id": "unique-transaction-id",
  "user_id": "user-id",
  "merchant": "Amazon",
  "amount": 1250.0,
  "event_time": "timestamp",
  "location": "city",
  "is_simulated_fraud": false
}
```

The controlled simulator uses:

- 500 generated users
- merchant names such as Zomato, Swiggy, Amazon, Flipkart, IRCTC, BigBasket, and PVR
- normal amounts from approximately INR 50 to INR 5,000
- injected fraud-like amounts from approximately INR 50,000 to INR 100,000
- approximately 2% fraud injection probability
- approximately 5% probability of deliberately backdating an event
- occasional duplicate publication
- variable publishing delay to create non-constant throughput

The `is_simulated_fraud` field is intentionally preserved as **ground truth** so detection results can be evaluated rather than merely demonstrated visually.

## BigQuery ML Anomaly Detection

### Minute-Level Time Series

`sql/01_build_timeseries.sql` creates a minute-level view containing:

- `minute`
- `txn_count`
- `total_amount`

The final version reads from `transactions_stream_v2`.

### ARIMA_PLUS Model

`sql/02_train_model.sql` trains:

```text
fraud_detection.volume_anomaly_model
```

using BigQuery ML `ARIMA_PLUS` with:

```text
time series timestamp: minute
time series value:     total_amount
```

### Anomaly Detection

`sql/03_detect_anomalies.sql` uses `ML.DETECT_ANOMALIES` with an anomaly probability threshold of `0.95`.

The resulting `v_volume_anomalies` view is used by the dashboard to visualize unusual minute-level aggregate transaction behavior.

### Important Interpretation

The ARIMA_PLUS model is a **time-series anomaly detector**, not a per-transaction fraud classifier.

It answers a question such as:

> Was the aggregate transaction amount for this minute unusual relative to the observed time series?

Transaction-level fraud decisions are evaluated separately using rule-based thresholds and the known synthetic ground-truth labels.

## Transaction-Level Fraud Evaluation

The primary fixed rule flags a transaction when:

```text
amount > INR 50,000
```

The flagged transactions are compared against:

```text
is_simulated_fraud
```

The evaluation reports:

- true positives
- false positives
- false negatives
- true negatives
- precision
- recall

### Precision

Precision answers:

> Of all transactions flagged by the rule, how many were actually synthetic fraud transactions?

### Recall

Recall answers:

> Of all synthetic fraud transactions, how many did the rule successfully identify?

A separate user-relative rule using approximately three standard deviations from each user's observed average was also explored. That experiment demonstrated how a more conservative personalized rule can achieve high precision while missing many positive examples when each user's historical sample is limited.

## Threshold Evaluation

`pipeline/evaluate.py` evaluates the corrected transaction dataset using the following amount thresholds:

```text
INR 20,000
INR 30,000
INR 50,000
INR 75,000
```

For each threshold, the script calculates:

- true positives
- false positives
- false negatives
- true negatives
- precision
- recall

It exports:

```text
data_sample/threshold_evaluation.csv
docs/precision_recall_thresholds.png
```

### Observed Pattern

The generated precision-recall chart showed the INR 20k, INR 30k, and INR 50k thresholds overlapping at the high-precision/high-recall corner for this synthetic dataset, while the INR 75k threshold preserved high precision but materially reduced recall.

This happens because the synthetic distributions are deliberately well separated: normal transactions are much smaller than the injected fraud-like transactions.

Therefore, the result demonstrates the **evaluation pipeline and threshold tradeoff**, not production-grade real-world fraud accuracy.

## Data Quality Results

The final authoritative corrected table is:

```text
fraud_detection.transactions_stream_v2
```

Measured results:

| Metric | Result |
|---|---:|
| Total transactions | 3,005 |
| Unique transaction IDs | 3,005 |
| Duplicate transaction IDs | **0** |
| Records with event-to-processing lag >60 sec | 1,038 |
| Records with >60 sec lag | 34.54% |
| Maximum observed lag | 634 sec |
| Average lag among >60 sec records | 118.08 sec |

### Late-Data Interpretation

The `34.54%` figure should **not** be interpreted as the simulator deliberately marking 34.54% of events as late.

The generator backdates only a probability-controlled subset of events. The BigQuery metric measures:

```text
processing_time - event_time > 60 seconds
```

That value can include pipeline/windowing delay in addition to deliberately backdated events.

It is therefore described as **observed event-to-processing lag greater than 60 seconds**.

## Dashboard

The Looker Studio report contains four pages.

### 1. Live Overview

- total transactions
- total transaction amount
- unique users
- simulated fraud count
- transaction volume over time
- transaction amount over time
- transactions by merchant

### 2. Anomalies

- BigQuery ML ARIMA_PLUS anomaly count
- minute-level transaction amount time series
- detected anomaly details

### 3. Detection Performance

- precision
- recall
- true positives
- false positives
- false negatives
- true negatives
- confusion-matrix-style KPI layout

### 4. Data Quality

- total rows
- unique transaction IDs
- duplicate count
- records with event-to-processing lag above 60 seconds
- maximum lag
- average lag
- lag distribution
- explanation of the streaming deduplication bug and fix

Add the public Looker Studio URL here after publishing the report:

```text
https://datastudio.google.com/reporting/d38d7b50-cd93-4e86-8cb2-3511fcebbe66
```

## Dashboard Screenshots

```markdown
![Live Overview](dashboard/01_live_overview.png)
![Anomalies](dashboard/02_anomalies.png)
![Detection Performance](dashboard/03_detection_performance.png)
![Data Quality](dashboard/04_data_quality.png)
```

## Additional Portfolio Evidence

```markdown
![Dataflow pipeline graph](docs/dataflow_pipeline_graph.png)
![Precision recall thresholds](docs/precision_recall_thresholds.png)
```

Recommended debugging screenshots:

```text
docs/dedup_before_fix.png
docs/dedup_after_fix.png
```

These preserve the evidence that the initial production stream exposed duplicates and that the corrected run reached zero duplicates.

## Repository Structure

```text
gcp-fraud-stream-detector/
|
+-- generator/
|   +-- simulate_transactions.py
|
+-- pipeline/
|   +-- streaming_pipeline.py
|   +-- test_pipeline_local.py
|   +-- evaluate.py
|
+-- sql/
|   +-- 01_build_timeseries.sql
|   +-- 02_train_model.sql
|   +-- 03_detect_anomalies.sql
|   +-- 04_evaluate_detection.sql
|
+-- dashboard/
|   +-- 01_live_overview.png
|   +-- 02_anomalies.png
|   +-- 03_detection_performance.png
|   +-- 04_data_quality.png
|
+-- docs/
|   +-- architecture.drawio
|   +-- architecture.png
|   +-- dataflow_pipeline_graph.png
|   +-- dedup_before_fix.png
|   +-- dedup_after_fix.png
|   +-- precision_recall_thresholds.png
|   +-- fraud_stream_demo.mp4
|
+-- data_sample/
|   +-- transactions_stream_sample.csv
|   +-- volume_anomalies.csv
|   +-- rule_evaluation.csv
|   +-- threshold_evaluation.csv
|   +-- data_quality_summary.csv
|
+-- README.md
```

## How to Reproduce

### Prerequisites

- Google Cloud project with billing enabled
- Python 3
- Google Cloud CLI
- Pub/Sub API
- Dataflow API
- BigQuery API
- Cloud Storage

### 1. Install Dependencies

```bash
pip install google-cloud-pubsub "apache-beam[gcp]" pandas faker google-cloud-bigquery matplotlib
```

### 2. Authenticate

```bash
gcloud auth application-default login
```

Select the intended project:

```bash
gcloud config set project YOUR_PROJECT_ID
```

### 3. Create Cloud Resources

Create:

```text
Cloud Storage bucket:
gs://YOUR_PROJECT_ID-dataflow-tmp

Pub/Sub topic:
transactions-raw

Pub/Sub debugging subscription:
transactions-raw-sub

BigQuery dataset:
fraud_detection
```

Keep the Dataflow region, BigQuery location, and staging bucket location compatible. This project used `us-central1` for the Dataflow deployment and associated project resources.

### 4. Test the Transaction Simulator

Run:

```bash
python generator/simulate_transactions.py
```

Verify messages through the Pub/Sub debugging subscription, then stop the simulator with `Ctrl+C`.

### 5. Test Beam Logic Locally

Run:

```bash
python pipeline/test_pipeline_local.py
```

The bounded test contains four synthetic inputs, including a duplicate transaction ID, and should emit three unique logical outputs.

This test validates the Beam transformation logic without paying for Dataflow workers.

### 6. Run the Streaming Pipeline on Dataflow

Before launching Dataflow, confirm the pipeline is configured for your project, region, staging bucket, Pub/Sub topic, and BigQuery destination.

Run:

```bash
python pipeline/streaming_pipeline.py
```

Wait until the Dataflow job reaches `Running`.

Then start the simulator in a separate terminal:

```bash
python generator/simulate_transactions.py
```

Run only for a short controlled period.

### 7. Stop the Streaming Infrastructure

Stop the simulator first.

Then in the Google Cloud Console:

```text
Dataflow -> Jobs -> select job -> Stop -> Drain
```

If draining is no longer necessary and the required output is safely stored, cancel the job so workers do not remain active.

**Do not leave a streaming Dataflow job running overnight.**

### 8. Validate Deduplication

Run:

```sql
SELECT
  COUNT(*) AS total_rows,
  COUNT(DISTINCT txn_id) AS unique_txn_ids
FROM `YOUR_PROJECT_ID.fraud_detection.transactions_stream_v2`;
```

Then:

```sql
SELECT
  txn_id,
  COUNT(*) AS copies
FROM `YOUR_PROJECT_ID.fraud_detection.transactions_stream_v2`
GROUP BY txn_id
HAVING COUNT(*) > 1
ORDER BY copies DESC;
```

The corrected validation run for this project produced:

```text
3,005 total rows
3,005 unique transaction IDs
0 duplicate transaction IDs
```

### 9. Build the Time Series and Train BigQuery ML

Run the files under `sql/` in order:

```text
01_build_timeseries.sql
02_train_model.sql
03_detect_anomalies.sql
04_evaluate_detection.sql
```

Ensure the SQL points to the corrected `transactions_stream_v2` table.

### 10. Run Python Threshold Evaluation

```bash
python pipeline/evaluate.py
```

This generates:

```text
data_sample/threshold_evaluation.csv
docs/precision_recall_thresholds.png
```

### 11. Build the Looker Studio Dashboard

Connect Looker Studio to the corrected BigQuery table/views, including:

```text
transactions_stream_v2
v_volume_anomalies
v_rule_evaluation
v_data_quality
```

Build the four report pages described above.

## Cost Control

Streaming Dataflow resources are the most important cost consideration in this project.

The development workflow intentionally used:

1. Pub/Sub-only simulator testing.
2. A bounded local Beam test.
3. Short controlled Dataflow runs.
4. Immediate draining/cancellation after data capture and verification.

The Dataflow pipeline should never be left running merely to preserve the project demonstration. Screenshots, exported CSVs, dashboard captures, and README documentation preserve the portfolio evidence after infrastructure is stopped.

## Limitations

### Synthetic Fraud Distribution

The simulator intentionally makes fraud-like transactions much larger than normal transactions. As a result, simple amount thresholds can achieve unrealistically strong evaluation metrics.

The project demonstrates streaming architecture, evaluation methodology, anomaly detection, and data-quality engineering rather than claiming a production fraud model.

### Short Time-Series History

Dataflow was run only in controlled bursts to limit cloud cost. The resulting ARIMA_PLUS model therefore has a much shorter time series than a production financial anomaly detector would normally use.

### Window-Scoped Deduplication

The corrected pipeline deduplicates transaction IDs within the event-time windowing design. This is not presented as a permanent global deduplication guarantee for arbitrary transaction replays across unlimited time.

### Event-to-Processing Lag

The measured lag includes end-to-end pipeline/window processing behavior. It should not be treated as a pure measurement of the simulator's deliberately backdated-event probability.

## Lessons Learned

1. **A streaming graph that runs is not necessarily correct.** Data quality must be verified at the sink.
2. **Local tests and production streaming behavior can differ.** The bounded duplicate test passed, while the real accumulating-trigger behavior created repeated sink writes.
3. **Trigger and accumulation semantics matter.** Repeated panes can cause duplicate external writes if the sink semantics are not designed around them.
4. **Event time and processing time answer different questions.** Keeping both made late-data behavior measurable.
5. **Windowing provides boundaries for unbounded streams.** It also affects grouping and deduplication semantics.
6. **Allowed lateness must match the intended business tolerance for delayed data.**
7. **Ground-truth labels make evaluation meaningful.** The simulator's `is_simulated_fraud` field enabled precision and recall instead of anecdotal claims.
8. **Precision and recall should be evaluated across thresholds.** A stricter threshold can preserve precision while reducing recall significantly.
9. **Time-series anomaly detection and transaction fraud classification are different problems.** ARIMA_PLUS detects unusual aggregate behavior, while transaction rules operate on individual payments.
10. **Cost control is part of streaming engineering.** Dataflow jobs must be deliberately stopped after required evidence is captured.
11. **A discovered bug can strengthen a portfolio project when the diagnosis and validation are documented honestly.**

## Technologies

- Google Cloud Platform
- Google Cloud Pub/Sub
- Google Cloud Dataflow
- Apache Beam
- BigQuery
- BigQuery ML
- ARIMA_PLUS
- Python
- Faker
- pandas
- matplotlib
- Looker Studio
- Cloud Storage
- draw.io / diagrams.net

## Portfolio Skills Demonstrated

- real-time streaming architecture
- Pub/Sub messaging
- Apache Beam pipeline development
- Dataflow deployment and cost control
- event-time processing
- fixed-window semantics
- late-data handling
- transaction deduplication
- production debugging
- BigQuery streaming analytics
- BigQuery ML anomaly detection
- fraud-rule evaluation
- precision and recall analysis
- Python data analysis
- dashboard development
- data-quality validation
- reproducible cloud-project documentation

## Data Retention and Reproducibility

The repository preserves the project independently of the live GCP environment:

- source code under `generator/`, `pipeline/`, and `sql/`
- sanitized CSV evidence under `data_sample/`
- dashboard screenshots under `dashboard/`
- architecture and Dataflow screenshots under `docs/`
- threshold evaluation chart under `docs/`
- optional demo video under `docs/`

This allows the project to remain understandable after Dataflow jobs, Pub/Sub resources, temporary staging objects, or cloud credits are no longer available.

---

Built as a hands-on streaming engineering and anomaly-detection portfolio project focused on **correctness, observability, measurable detection performance, and cost-aware cloud operations**.
