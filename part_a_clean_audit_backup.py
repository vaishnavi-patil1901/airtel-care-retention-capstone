
import os
import pandas as pd

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "data")
OUTPUTS = os.path.join(BASE, "outputs")

os.makedirs(OUTPUTS, exist_ok=True)

# Read raw data as strings so placeholders like NA and null stay visible
subs = pd.read_csv(
    os.path.join(DATA, "raw_subscribers.csv"),
    dtype=str,
    keep_default_na=False
)

plans = pd.read_csv(
    os.path.join(DATA, "plans.csv"),
    dtype=str,
    keep_default_na=False
)

def is_missing(value):
    value = str(value).strip()
    return value == "" or value in {"NA", "null", "None"}

checks = []

def add_check(name, value):
    checks.append({"check": name, "value": int(value)})

# 1. Total rows
add_check("rows", len(subs))

# 2. Exact duplicate rows
exact_duplicates = subs.duplicated().sum()
add_check("exact_duplicate_rows", exact_duplicates)

# 3. Duplicate subscriber keys after removing exact duplicates
subs_no_exact = subs.drop_duplicates()
key_duplicates = subs_no_exact.duplicated(
    subset=["subscriber_id"],
    keep="first"
).sum()
add_check("key_duplicate_rows_after_exact", key_duplicates)

# 4. Missing tenure
add_check(
    "missing_tenure_months",
    subs["tenure_months"].apply(is_missing).sum()
)

# 5. Missing monthly charges
add_check(
    "missing_monthly_charges_inr",
    subs["monthly_charges_inr"].apply(is_missing).sum()
)

# 6. Missing support calls
add_check(
    "missing_support_calls_30d",
    subs["support_calls_30d"].apply(is_missing).sum()
)

# 7. Missing plan ID
add_check(
    "missing_plan_id",
    subs["plan_id"].apply(is_missing).sum()
)

# 8. Raw contract distinct count
add_check("contract_distinct_raw", subs["contract"].nunique())

# 9. Raw city distinct count
add_check("city_distinct_raw", subs["city"].nunique())

# Numeric values for checks
tenure = pd.to_numeric(subs["tenure_months"], errors="coerce")
charges = pd.to_numeric(subs["monthly_charges_inr"], errors="coerce")
total = pd.to_numeric(subs["total_billed_inr"], errors="coerce")

# 10. Tenure outside 1 to 72
tenure_out = tenure.notna() & ((tenure < 1) | (tenure > 72))
add_check("tenure_out_of_range", tenure_out.sum())

# 11. Monthly charges not positive
charges_not_positive = charges.notna() & (charges <= 0)
add_check("monthly_charges_not_positive", charges_not_positive.sum())

# 12. Billing total mismatch, only valid tenure and positive charges
valid_for_billing = (
    tenure.notna()
    & (tenure >= 1)
    & (tenure <= 72)
    & charges.notna()
    & (charges > 0)
    & total.notna()
)

billing_mismatch = valid_for_billing & (
    total != tenure * charges
)

add_check("billing_total_mismatch", billing_mismatch.sum())

# 13. Unparseable signup dates
dates = pd.to_datetime(subs["signup_date"], errors="coerce")
add_check("unparseable_signup_date", dates.isna().sum())

# 14. Unknown non-empty plan IDs
known_plans = set(plans["plan_id"])

unknown_plan = (
    ~subs["plan_id"].apply(is_missing)
    & ~subs["plan_id"].isin(known_plans)
)

add_check("unknown_plan_id", unknown_plan.sum())

# Save report in exact requested order
audit = pd.DataFrame(checks, columns=["check", "value"])

audit.to_csv(
    os.path.join(OUTPUTS, "audit_report.csv"),
    index=False
)

print("Audit report saved.")
print(audit.to_string(index=False))
