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

## How to Run

Run commands from the project root directory in the required project order.

1. Install dependencies using `pip install -r requirements.txt`
2. Generate synthetic data using `python generate_data.py`
3. Run the Part A ingestion, cleaning, validation and imputation scripts as specified in the capstone instructions.

## Note

This README is an initial Part A draft and will be updated with the remaining capstone parts, all required questions, the trade-off ledger and the final decision memo.
