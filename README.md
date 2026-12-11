# Airtel Care & Retention Capstone

## Part A — Data Ingestion, Validation and Cleaning

### A-1. Data quality findings

The raw subscriber data contained 90 missing tenure values and 90 billing total mismatches. It also contained 30 exact duplicate rows and 20 additional duplicate subscriber keys. Missing tenure can reduce the reliability of customer retention predictions, while billing mismatches may lead to misleading financial analysis. Duplicate records can overrepresent customers and distort downstream analysis.

### A-2. Imputation strategy

Plan-wise median imputation performed best, with a mean absolute error (MAE) of INR 50.25. Global median imputation had an MAE of INR 187.15, while global mean imputation had an MAE of INR 194.38. Plan-wise median was selected because it produced substantially lower imputation error. A global approach may be preferable when plan information is unavailable or unreliable.

## Part A — Verified Output Counts

- Subscribers: 2,388
- Tickets: 3,568
- Monthly usage rows: 14,328
- Rejected subscriber, ticket and usage rows: 98
- Missing ticket resolution hours: 76
- Repeatability check: PASS
- SHA-256 run 1: 45f820bf700b1b3e275ecadc8ef9cb3a7d402b99b164ec3e9ebd74bd51a7e7a5
- SHA-256 run 2: 45f820bf700b1b3e275ecadc8ef9cb3a7d402b99b164ec3e9ebd74bd51a7e7a5

## How to Run Part A

Run these commands from the project root directory in order:

1. Install dependencies:
   `pip install -r requirements.txt`

2. Generate synthetic data:
   `python generate_data.py`

3. Fetch ticket data and save the ingestion report:
   `python part_a_ingest.py`

4. Clean subscribers and generate the audit report:
   `python part_a_clean.py`

5. Check the output files in `data/clean/` and `outputs/`.

## Note

This README is an initial Part A draft and will be updated with the remaining capstone parts, all required questions, the trade-off ledger and the final decision memo.



# PART B — SQL ANALYSIS

## Overview
Part B uses SQLite to query and analyze the cleaned Airtel subscriber,
support ticket, plan, and monthly usage datasets.

## SQL Queries Completed
- Q01: Filtering
- Q02: Aggregation
- Q03: Plan analysis using LEFT JOIN
- Q04: Idle agent analysis
- Q05: Set operations
- Q06: Billing and resolution analysis
- Q07: Ranking subscribers by city
- Q08: Monthly usage trends
- Q09: Subscriber feature dataset

## Q09 Subscriber Features
The Q09 query combines subscriber, plan, ticket, and monthly usage
information into a subscriber-level feature dataset.

Output file:
outputs/subscriber_features.csv

Verified output:
- Rows: 2388
- Columns: 15

## SQL Output Files
- outputs/sql_q01_filter.csv
- outputs/sql_q02_aggregation.csv
- outputs/sql_q03_plan_leftjoin.csv
- outputs/sql_q04_idle_agents.csv
- outputs/sql_q05_set_operations.csv
- outputs/sql_q06_billing_resolution_above_average.csv
- outputs/sql_q07_top_per_city.csv
- outputs/sql_q08_usage_trend.csv
- outputs/subscriber_features.csv

## Part B Status
Q01 through Q09 have been executed.
Q09 output has been verified with 2388 rows and 15 columns.


## Part B — Written Answers

### B-1. SQL Engine Trade-off

For the current dataset, pandas and DuckDB queries ran very quickly. However, this small dataset does not represent the performance of 100 million rows.

For a large nightly analytical job, I would consider DuckDB because it is designed for analytical SQL workloads. I would benchmark it with realistic data before making the final choice. SQLite is useful for lightweight relational storage, while pandas is convenient for data analysis but can become limited by memory.

In Q05, UNION ALL returned 1501 rows, while UNION returned 1261 distinct rows. UNION ALL keeps duplicates, whereas UNION removes duplicates. The difference is 240 rows.

### B-2. Constraint Tests

- fk_unknown_plan: Prevents subscribers from using a plan that does not exist.
- pk_duplicate: Prevents duplicate subscriber IDs.
- unique_phone: Prevents multiple subscribers from having the same phone number.
- not_null_name: Ensures a subscriber name is provided.
- fk_unknown_subscriber: Prevents tickets from referencing subscribers who do not exist.

These constraints help maintain accurate customer records, reliable joins, and trustworthy reporting.
