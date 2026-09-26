# BigQuery FinOps Recommendations Report

Queries are ranked by total historical bytes billed. Dry-estimates show bytes that BigQuery estimates would be processed if the representative query were executed now.

## Query Hash: 76ff841e6879acf9b041b874d0308ab8cfb9f2faf879d693c3b74208780f2347

- Times run: 3
- Historical GB billed: 111.51 GB
- Dry-run estimate: 37.17 GB
- Dry-run estimated cost: $0.2269
- Recommendation: Replace SELECT * with only the columns needed. Filter directly on the partition column instead of applying a function to the filtered column. This query is repeatedly executed. Consider caching, materialization, or reusing previously computed results.

## Query Hash: b3c8fbbc90c9625eade3dc5e2842b3080935817ff6e586e8d6b3e0f960fe8b17

- Times run: 3
- Historical GB billed: 111.51 GB
- Dry-run estimate: 37.17 GB
- Dry-run estimated cost: $0.2269
- Recommendation: Replace SELECT * with only the columns needed. This query is repeatedly executed. Consider caching, materialization, or reusing previously computed results.

## Query Hash: 564e40c4d9fafce13058ba4718f472a003e121ddf6ad660a6e7cc108f02a40ee

- Times run: 3
- Historical GB billed: 111.51 GB
- Dry-run estimate: 37.17 GB
- Dry-run estimated cost: $0.2269
- Recommendation: Replace SELECT * with only the columns needed. Filter directly on the partition column instead of applying a function to the filtered column. This query is repeatedly executed. Consider caching, materialization, or reusing previously computed results.

## Query Hash: 73fedb1a625cd014af2df3f3a7354da9926a4baa22041c86c0a4553e1f74a5ec

- Times run: 3
- Historical GB billed: 111.51 GB
- Dry-run estimate: 37.17 GB
- Dry-run estimated cost: $0.2269
- Recommendation: Replace SELECT * with only the columns needed. This query is repeatedly executed. Consider caching, materialization, or reusing previously computed results.

## Query Hash: fb9bb3edc5b967e4f3dacfa0ea63b0df1cd20e5f73a06f0f6e86d35d836fd3e9

- Times run: 3
- Historical GB billed: 111.51 GB
- Dry-run estimate: 37.17 GB
- Dry-run estimated cost: $0.2269
- Recommendation: Replace SELECT * with only the columns needed. Add a selective WHERE clause and consider partitioning. This query is repeatedly executed. Consider caching, materialization, or reusing previously computed results.

## Query Hash: 6656fbaef19066bd87ba748925f7532b4432903af1d810da41920b43e41579f0

- Times run: 3
- Historical GB billed: 9.41 GB
- Dry-run estimate: 3.14 GB
- Dry-run estimated cost: $0.0191
- Recommendation: Replace SELECT * with only the columns needed. Add a selective WHERE clause and consider partitioning. This query is repeatedly executed. Consider caching, materialization, or reusing previously computed results.

## Query Hash: 18bde0ef53b1ff49c2dc6f907092e37312e3efef43bbd11931434cdaebf31ed6

- Times run: 3
- Historical GB billed: 8.72 GB
- Dry-run estimate: 2.91 GB
- Dry-run estimated cost: $0.0177
- Recommendation: This query is repeatedly executed. Consider caching, materialization, or reusing previously computed results.

## Query Hash: 196b5736c020a1d06d8ba4a8050ec9d2404a37da7ff47d209dd4b6089908728b

- Times run: 3
- Historical GB billed: 5.19 GB
- Dry-run estimate: 1.73 GB
- Dry-run estimated cost: $0.0106
- Recommendation: Add a selective WHERE clause and consider partitioning. Add LIMIT when only the highest-ranked rows are required. This query is repeatedly executed. Consider caching, materialization, or reusing previously computed results.

## Query Hash: 6662801dc780d0c9e3897782f6ae312bbd8c07cfe2c823244b02826d8d3ed593

- Times run: 3
- Historical GB billed: 1.77 GB
- Dry-run estimate: 0.59 GB
- Dry-run estimated cost: $0.0036
- Recommendation: Add LIMIT when only the highest-ranked rows are required. This query is repeatedly executed. Consider caching, materialization, or reusing previously computed results.

## Query Hash: 75f11e7230cc22572e5bacd9e928c877a969a5e0355dfdd7c236c7f2dbd2581f

- Times run: 3
- Historical GB billed: 1.54 GB
- Dry-run estimate: 0.51 GB
- Dry-run estimated cost: $0.0031
- Recommendation: Add LIMIT when only the highest-ranked rows are required. This query is repeatedly executed. Consider caching, materialization, or reusing previously computed results.

## Query Hash: cb7ac5a74284db7a341340ffeb8f9bcbe896db79cd42edf8fb87447492577cad

- Times run: 3
- Historical GB billed: 1.28 GB
- Dry-run estimate: 0.43 GB
- Dry-run estimated cost: $0.0026
- Recommendation: This query is repeatedly executed. Consider caching, materialization, or reusing previously computed results.

## Query Hash: 546af615c26d0d56d58d1798a388c6c1cd26058486582ccf29a33f902c51a091

- Times run: 3
- Historical GB billed: 0.75 GB
- Dry-run estimate: 0.25 GB
- Dry-run estimated cost: $0.0015
- Recommendation: Add LIMIT when only the highest-ranked rows are required. This query is repeatedly executed. Consider caching, materialization, or reusing previously computed results.

