# BigQuery FinOps Observatory

> **99.75% reduction in data billed: 586.23 GB -> 1.49 GB**
>
> A reproducible FinOps project that analyzes BigQuery job metadata, detects inefficient query patterns, recommends optimizations, and measures the impact with a before-and-after workload.

[View the live Looker Studio dashboard](https://datastudio.google.com/reporting/a1789e3c-1bd8-467c-af99-fbdc50d80776)

## Results at a Glance

| Metric | Before | After | Improvement |
|---|---:|---:|---:|
| Data billed | 586.23 GB | 1.49 GB | **99.75% reduction** |
| Estimated list-price equivalent | $3.5781 | $0.0091 | **99.75% reduction** |
| Average query runtime | 8,951 ms | 719 ms | **91.97% reduction** |
| Workload query jobs | 48 | 24 | See methodology note |

> **Cost note:** `est_cost_usd` is a list-price equivalent calculated from bytes billed. It is not a claim about the amount actually charged to the billing account. Actual spend can be much smaller because of BigQuery free usage and credits.

> **Methodology note:** The generated BEFORE and AFTER workloads have different total query counts. Aggregate consumption therefore represents an intentionally messy baseline workload versus an optimized demonstration workload, rather than a strict one-for-one benchmark with identical execution counts.

## Problem

BigQuery makes it easy to run analytical SQL, but inefficient query patterns can process far more data than necessary. Common examples include:

- `SELECT *` when only a few columns are required
- large scans without selective filters
- `ORDER BY` without a bounded result set
- functions applied to filter columns
- repeated queries that do not benefit from cached results
- workloads that do not take advantage of partition pruning

The goal of this project was to build a small **BigQuery FinOps Observatory** that could:

1. Generate a realistic, deliberately inefficient baseline workload.
2. Capture BigQuery job metadata and retain it beyond the metadata window.
3. Detect common SQL anti-patterns automatically.
4. Rank expensive and repeated query patterns.
5. Rebuild the workload using partitioning, clustering, selective columns, direct partition filters, and bounded result sets.
6. Measure the difference between the BEFORE and AFTER workloads.
7. Produce a Python recommendations report and a Looker Studio dashboard.
8. Preserve sample results, screenshots, SQL, and Python so the project remains understandable even when the live cloud environment is unavailable.

## Architecture

The observatory combines BigQuery job metadata, Cloud Billing export data, SQL views, a persisted history table, a Python analyzer, and Looker Studio.

```text
BigQuery INFORMATION_SCHEMA.JOBS_BY_PROJECT
                   |
                   v
              finops.v_jobs
                   |
          +--------+---------+
          |                  |
          v                  v
finops.v_antipatterns  finops.jobs_history
          |                  |
          +--------+---------+
                   |
          +--------+---------+
          |                  |
          v                  v
   Looker Studio       Python Analyzer
      Dashboard       pandas + dry runs

Cloud Billing Standard Usage Cost Export
                   |
                   v
            billing_export
                   |
                   v
       Looker Studio Billing Page

Stack Overflow Public Dataset
          |
          +--> workload_bad.py  --> BEFORE job metadata
          |
          +--> questions_opt
                 partitioned + clustered
                       |
                       +--> workload_good.py --> AFTER job metadata
```

If the exported architecture image is included in the repository, it can be displayed here:

```markdown
![Architecture](docs/architecture.png)
```

## Project Workflow

### 1. Cost governance and data collection

- Created a dedicated GCP project and linked billing.
- Created a budget of INR 500 with 50% and 90% alert thresholds.
- Enabled BigQuery Standard Usage Cost export into the `billing_export` dataset.
- Created the `finops` dataset in the US multi-region.

### 2. BEFORE workload

`python/workload_bad.py` creates a deliberately inefficient workload and labels jobs with:

```python
labels={"scenario": "before", "project": "finops"}
```

The workload includes patterns such as `SELECT *`, wide scans, functions on filter columns, `ORDER BY` without `LIMIT`, joins, a controlled cross join, repeated executions, and intentionally failed queries.

Every query uses a safety cap:

```python
maximum_bytes_billed=100 * 1024**3
```

Query cache is disabled for the controlled workload so repeated-query behavior can be observed:

```python
use_query_cache=False
```

### 3. Job metadata and history

`sql/01_base_view.sql` creates `finops.v_jobs` over BigQuery job metadata and exposes fields including:

- job ID and creation time
- query text and statement type
- bytes processed and billed
- slot milliseconds
- runtime
- cache hit status
- errors
- scenario labels
- normalized query hash
- estimated list-price equivalent

A partitioned `finops.jobs_history` table persists job records, with a scheduled query appending new job IDs. This prevents the portfolio evidence from relying only on the temporary INFORMATION_SCHEMA history window.

### 4. Anti-pattern detection

`sql/02_antipatterns.sql` creates `finops.v_antipatterns` and detects:

- `select_star`
- `full_scan_no_filter`
- `orderby_no_limit`
- `function_on_filter_col`
- repeated normalized query hashes
- cumulative bytes billed by query hash

The dashboard uses these fields for the anti-pattern scorecards, Top 10 wasteful queries, and repeated uncached-query analysis.

### 5. Optimization

The optimized `finops.questions_opt` table uses:

- daily partitioning on `creation_date`
- clustering on `tags`
- `require_partition_filter = TRUE`
- only the columns needed by the demonstration workload

The source copy was restricted to a recent-enough historical range so the demo retained daily partitioning without exceeding BigQuery's partition limit during table creation.

`python/workload_good.py` then runs optimized business queries labeled:

```python
labels={"scenario": "after", "project": "finops"}
```

The optimized queries use named columns, direct date-range filters on the partition column, and bounded results with `LIMIT` where appropriate.

### 6. Python analyzer

`python/analyze.py` reads `finops.v_antipatterns` into pandas, ranks normalized query hashes by historical bytes billed, and generates rule-based recommendations.

The analyzer also uses BigQuery dry runs to estimate bytes processed without executing the representative query:

```python
bigquery.QueryJobConfig(
    dry_run=True,
    use_query_cache=False
)
```

Generated reports:

- `data_sample/recommendations.csv`
- `data_sample/recommendations.md`

### 7. Looker Studio dashboard

The dashboard contains four pages:

1. **Overview**: estimated cost, GB billed, cache hit rate, failed query rate, and usage trend.
2. **Anti-patterns**: anti-pattern counts, Top 10 wasteful queries, and repeated uncached queries for the BEFORE workload.
3. **Before vs After**: side-by-side comparison of data billed, estimated cost, and average runtime.
4. **Billing Export**: actual Cloud Billing data by service and day.

**Live dashboard:** [BigQuery FinOps Observatory in Looker Studio](https://datastudio.google.com/reporting/a1789e3c-1bd8-467c-af99-fbdc50d80776)

## Findings

The baseline workload exposed several categories of avoidable BigQuery consumption:

- **Unnecessary column scanning:** `SELECT *` processed columns that were not needed for the business question.
- **Insufficient filtering:** broad scans increased billed bytes when a selective date range could be applied.
- **Filter-column functions:** expressions such as extracting or converting dates made the filtering pattern less suitable for partition-oriented optimization.
- **Unbounded sorting:** `ORDER BY` without `LIMIT` performed work for result sets larger than the consumer needed.
- **Repeated executions:** normalized query hashes showed queries being run repeatedly with cache disabled in the controlled baseline.
- **Missing partition pruning:** the original public tables were queried directly rather than through a purpose-built partitioned and clustered analytical table.

The most important optimization was not a single SQL trick. It was combining **table design and query design**: partitioning, clustering, direct partition filters, selective columns, and bounded results.

## Results

The measured workload comparison produced:

```text
BEFORE
Queries:                   48
Data billed:               586.23 GB
Estimated cost equivalent: $3.5781
Average runtime:           8,951 ms

AFTER
Queries:                   24
Data billed:               1.49 GB
Estimated cost equivalent: $0.0091
Average runtime:           719 ms
```

### Improvement

- **Data billed reduction:** 99.75%
- **Estimated list-price equivalent reduction:** 99.75%
- **Average runtime reduction:** 91.97%
- **Data billed ratio:** approximately 393x lower in the optimized demonstration workload

These numbers demonstrate the FinOps story of the project: build observability, identify waste, optimize the workload, and prove the improvement with measurable job metadata.

## Dashboard Screenshots

The repository preserves dashboard screenshots so the analysis remains visible even if the live dashboard becomes unavailable.

```markdown
![Overview](docs/01_overview.png)
![Anti-patterns](docs/02_antipatterns.png)
![Before vs After](docs/03_before_after.png)
![Billing Export](docs/04_billing_export.png)
```

## Repository Structure

```text
bq-finops-observatory/
|
+-- sql/
|   +-- 01_base_view.sql
|   +-- 02_antipatterns.sql
|   +-- 03_create_optimized_table.sql
|
+-- python/
|   +-- workload_bad.py
|   +-- workload_good.py
|   +-- analyze.py
|
+-- docs/
|   +-- 01_overview.png
|   +-- 02_antipatterns.png
|   +-- 03_before_after.png
|   +-- 04_billing_export.png
|   +-- architecture.drawio
|   +-- architecture.png
|   +-- bigquery_finops_demo.mp4
|
+-- data_sample/
|   +-- jobs_history_sample.csv
|   +-- before_after_results.csv
|   +-- recommendations.csv
|   +-- recommendations.md
|
+-- README.md
```

`data_sample/` contains sanitized portfolio evidence. Personal email addresses and private project identifiers should not be committed to the public repository.

## How to Reproduce

### Prerequisites

- Google Cloud project with billing enabled
- BigQuery API enabled
- Python 3
- Google Cloud CLI
- Access to the BigQuery public Stack Overflow dataset

### 1. Install Python dependencies

```bash
pip install google-cloud-bigquery pandas db-dtypes
```

### 2. Authenticate

```bash
gcloud auth application-default login
```

Set the intended GCP project:

```bash
gcloud config set project YOUR_PROJECT_ID
```

### 3. Create BigQuery datasets

Create these datasets in the **US** multi-region:

```text
billing_export
finops
```

Enable **Cloud Billing Standard Usage Cost export** and point it to `billing_export`.

### 4. Run the baseline workload

```bash
python python/workload_bad.py
```

The script generates the labeled `before` workload with a 100 GB per-query safety cap.

### 5. Create the metadata and anti-pattern views

Run the numbered SQL files in BigQuery:

```text
sql/01_base_view.sql
sql/02_antipatterns.sql
```

Create the partitioned `finops.jobs_history` table and configure the scheduled append query so job history is persisted.

### 6. Create the optimized table

Run:

```text
sql/03_create_optimized_table.sql
```

The optimized table is partitioned by date, clustered by tags, and requires a partition filter.

### 7. Run the optimized workload

```bash
python python/workload_good.py
```

This generates the labeled `after` workload.

### 8. Compare BEFORE and AFTER

Run:

```sql
SELECT
  scenario,
  COUNT(*) AS queries,
  ROUND(SUM(total_bytes_billed) / POW(1024, 3), 2) AS gb_billed,
  ROUND(SUM(est_cost_usd), 4) AS est_cost_usd,
  ROUND(AVG(runtime_ms)) AS avg_ms
FROM `YOUR_PROJECT_ID.finops.v_jobs`
WHERE scenario IN ('before', 'after')
GROUP BY scenario;
```

### 9. Generate the Python recommendations report

```bash
python python/analyze.py
```

The reports are written to `data_sample/`.

### 10. Build the dashboard

Connect Looker Studio to:

```text
finops.v_jobs
finops.v_antipatterns
billing_export
```

Build the Overview, Anti-patterns, Before vs After, and Billing Export pages.

## Data Retention and Reproducibility

The repository intentionally preserves evidence outside the live GCP environment:

- SQL definitions are committed under `sql/`.
- Python workload and analysis scripts are committed under `python/`.
- Sanitized CSV outputs are stored under `data_sample/`.
- Dashboard screenshots and the architecture diagram are stored under `docs/`.
- A short dashboard demo video can be stored in `docs/` or linked externally if repository size is a concern.

This makes the project reviewable even after temporary cloud resources, credits, or live dashboards are no longer available.

## Lessons Learned

1. **Observability comes before optimization.** Query tuning is easier when job metadata exposes bytes billed, runtime, cache behavior, errors, and normalized query hashes.
2. **Labels are extremely useful for experiments.** The `scenario=before` and `scenario=after` labels made controlled workload segmentation straightforward.
3. **Partition pruning materially changes scan volume.** Direct filters on the partition column allow BigQuery to avoid reading irrelevant partitions.
4. **Table design and SQL design work together.** Partitioning alone does not fix wasteful queries, and good query syntax cannot compensate for a poorly designed analytical table in every case.
5. **Repeated queries are a FinOps signal.** A single inexpensive query can become meaningful waste when repeatedly executed without reuse or caching.
6. **Billing data and job metadata answer different questions.** Cloud Billing export shows actual billing activity, while job metadata provides detailed query-level operational evidence.
7. **Historical evidence needs deliberate retention.** Persisting job metadata and exporting sanitized samples protects the analysis from live-environment expiry.
8. **FinOps results should be presented honestly.** Estimated list-price equivalents are clearly separated from actual billing, and different BEFORE/AFTER query counts are disclosed rather than hidden.

## Key Technologies

- Google Cloud Platform
- BigQuery
- BigQuery INFORMATION_SCHEMA
- Cloud Billing export
- Python
- pandas
- Google Cloud BigQuery Python client
- Looker Studio
- draw.io / diagrams.net

## Portfolio Highlights

This project demonstrates practical experience with:

- cloud cost observability and FinOps concepts
- BigQuery metadata analysis
- SQL anti-pattern detection
- partitioning and clustering
- Python-based BigQuery automation
- dry-run query estimation
- workload labeling and comparative measurement
- data retention design
- dashboard development
- reproducible technical documentation

## Dashboard

**Live report:** https://datastudio.google.com/reporting/a1789e3c-1bd8-467c-af99-fbdc50d80776

---

Built as a hands-on BigQuery FinOps portfolio project focused on making query waste visible, actionable, and measurable.
