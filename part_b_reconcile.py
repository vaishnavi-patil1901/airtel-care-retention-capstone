
from pathlib import Path
import sqlite3
import time
import pandas as pd
import numpy as np
import duckdb

BASE = Path("/content/drive/MyDrive/airtel_capstone")
DATA = BASE / "data"
OUT = BASE / "outputs"
DB = DATA / "care.db"

subs = pd.read_csv(DATA / "clean/subscribers.csv")
tickets = pd.read_csv(DATA / "clean/tickets.csv")
usage = pd.read_csv(DATA / "clean/monthly_usage.csv")

conn = sqlite3.connect(DB)
plans = pd.read_sql_query("SELECT * FROM plans", conn)

def sql_result(filename):
    return pd.read_csv(OUT / filename)

def compare(a, b):
    a = a.reset_index(drop=True)
    b = b.reset_index(drop=True)

    if list(a.columns) != list(b.columns) or len(a) != len(b):
        return False

    for col in a.columns:
        if pd.api.types.is_numeric_dtype(a[col]):
            if not np.allclose(
                a[col].astype(float),
                b[col].astype(float),
                atol=0.01 + 1e-9,
                rtol=0,
                equal_nan=True
            ):
                return False
        else:
            if not a[col].fillna("").astype(str).equals(
                b[col].fillna("").astype(str)
            ):
                return False

    return True

results = []

# Q02: City aggregation
pandas_q02 = (
    subs.groupby("city", as_index=False)
    .agg(
        subscriber_count=("subscriber_id", "count"),
        avg_monthly_charges=("monthly_charges_inr", "mean"),
        max_monthly_charges=("monthly_charges_inr", "max")
    )
)

pandas_q02["avg_monthly_charges"] = pandas_q02[
    "avg_monthly_charges"
].round(2)

pandas_q02 = pandas_q02.sort_values("city").reset_index(drop=True)

sqlite_q02 = sql_result("sql_q02_aggregation.csv")
sqlite_q02 = sqlite_q02.sort_values("city").reset_index(drop=True)

results.append([
    "Q02", "pandas", len(sqlite_q02), len(pandas_q02),
    compare(sqlite_q02, pandas_q02)
])

# Q03: Plans with subscriber counts, including unused plans
pandas_q03 = (
    plans[["plan_id", "plan_name"]]
    .merge(
        subs.groupby("plan_id").size().rename("subscriber_count"),
        on="plan_id",
        how="left"
    )
)

pandas_q03["subscriber_count"] = (
    pandas_q03["subscriber_count"].fillna(0).astype(int)
)

pandas_q03 = pandas_q03.sort_values("plan_id").reset_index(drop=True)

sqlite_q03 = sql_result("sql_q03_plan_leftjoin.csv")
sqlite_q03 = sqlite_q03.sort_values("plan_id").reset_index(drop=True)

results.append([
    "Q03", "pandas", len(sqlite_q03), len(pandas_q03),
    compare(sqlite_q03, pandas_q03)
])

# Q05: Billing and router subscriber sets
billing = set(tickets.loc[
    tickets["category"].str.lower() == "billing", "subscriber_id"
])

router = set(tickets.loc[
    tickets["category"].str.lower() == "router", "subscriber_id"
])

pandas_q05 = pd.DataFrame([
    ["billing_only", len(billing - router)],
    ["router_only", len(router - billing)],
    ["either_type", len(billing | router)],
    ["both_types", len(billing & router)]
], columns=["result_type", "subscriber_count"])

sqlite_q05 = sql_result("sql_q05_set_operations.csv")

pandas_q05 = pandas_q05.sort_values("result_type").reset_index(drop=True)
sqlite_q05 = sqlite_q05.sort_values("result_type").reset_index(drop=True)

results.append([
    "Q05", "pandas", len(sqlite_q05), len(pandas_q05),
    compare(sqlite_q05, pandas_q05)
])

# Q07: Top subscribers in each city
pandas_q07 = subs.copy()

pandas_q07["city_avg_charges_inr"] = pandas_q07.groupby(
    "city"
)["monthly_charges_inr"].transform("mean")

pandas_q07 = pandas_q07.sort_values(
    ["city", "monthly_charges_inr", "subscriber_id"],
    ascending=[True, False, True]
)

pandas_q07["row_num"] = pandas_q07.groupby("city").cumcount() + 1

pandas_q07["rnk"] = pandas_q07.groupby("city")[
    "monthly_charges_inr"
].rank(method="min", ascending=False).astype(int)

pandas_q07["dense_rnk"] = pandas_q07.groupby("city")[
    "monthly_charges_inr"
].rank(method="dense", ascending=False).astype(int)

pandas_q07 = pandas_q07[pandas_q07["row_num"] <= 3][
    ["city", "subscriber_id", "monthly_charges_inr",
     "row_num", "rnk", "dense_rnk", "city_avg_charges_inr"]
].copy()

pandas_q07["city_avg_charges_inr"] = pandas_q07[
    "city_avg_charges_inr"
].round(2)

pandas_q07 = pandas_q07.reset_index(drop=True)

sqlite_q07 = sql_result("sql_q07_top_per_city.csv")

results.append([
    "Q07", "pandas", len(sqlite_q07), len(pandas_q07),
    compare(sqlite_q07, pandas_q07)
])

# Q07: DuckDB independently recomputes the query
duck = duckdb.connect()
duck.register("subscribers_data", subs)

duckdb_q07 = duck.execute("""
WITH ranked AS (
    SELECT
        city,
        subscriber_id,
        monthly_charges_inr,
        ROW_NUMBER() OVER (
            PARTITION BY city
            ORDER BY monthly_charges_inr DESC, subscriber_id
        ) AS row_num,
        RANK() OVER (
            PARTITION BY city
            ORDER BY monthly_charges_inr DESC
        ) AS rnk,
        DENSE_RANK() OVER (
            PARTITION BY city
            ORDER BY monthly_charges_inr DESC
        ) AS dense_rnk,
        AVG(monthly_charges_inr) OVER (
            PARTITION BY city
        ) AS city_avg_charges_inr
    FROM subscribers_data
)
SELECT
    city, subscriber_id, monthly_charges_inr,
    row_num, rnk, dense_rnk,
    ROUND(city_avg_charges_inr, 2) AS city_avg_charges_inr
FROM ranked
WHERE row_num <= 3
ORDER BY city, row_num
""").df()

duckdb_q07["city_avg_charges_inr"] = duckdb_q07[
    "city_avg_charges_inr"
].round(2)

results.append([
    "Q07", "duckdb", len(sqlite_q07), len(duckdb_q07),
    compare(sqlite_q07, duckdb_q07)
])

# Q08: Usage trend
usage["month"] = usage["month"].astype(str)
usage = usage.sort_values(["subscriber_id", "month"])

usage["usage_sep_gb"] = usage.groupby("subscriber_id")[
    "data_gb"
].shift(1)

usage["usage_oct_gb"] = usage["data_gb"]

usage["usage_change_pct"] = (
    (usage["usage_oct_gb"] - usage["usage_sep_gb"])
    / usage["usage_sep_gb"] * 100
)

usage["usage_3m_avg_gb"] = usage.groupby("subscriber_id")[
    "data_gb"
].transform(lambda x: x.rolling(3).mean())

pandas_q08 = usage[usage["month"] == "2026-10"][
    ["subscriber_id", "usage_oct_gb", "usage_sep_gb",
     "usage_change_pct", "usage_3m_avg_gb"]
].copy()

pandas_q08["usage_change_pct"] = pandas_q08[
    "usage_change_pct"
].round(2)

pandas_q08["usage_3m_avg_gb"] = pandas_q08[
    "usage_3m_avg_gb"
].round(2)

pandas_q08 = pandas_q08.sort_values(
    "subscriber_id"
).reset_index(drop=True)

sqlite_q08 = sql_result("sql_q08_usage_trend.csv")
sqlite_q08 = sqlite_q08.sort_values(
    "subscriber_id"
).reset_index(drop=True)

results.append([
    "Q08", "pandas", len(sqlite_q08), len(pandas_q08),
    compare(sqlite_q08, pandas_q08)
])

# Q01: unpaged row count
q01 = subs[
    subs["city"].isin(["Delhi", "Pune"])
    & subs["monthly_charges_inr"].between(600, 900)
    & subs["name"].str.startswith("A", na=False)
]

(OUT / "q01_unpaged_rows.txt").write_text(
    str(len(q01)) + "\n"
)

# Save reconciliation report
report = pd.DataFrame(
    results,
    columns=["query", "engine", "rows_sql", "rows_other", "match"]
)

report.to_csv(OUT / "sql_pandas_reconciliation.csv", index=False)

# Save engine comparison
timings = []

for engine, query_name, func in [
    ("pandas", "Q07", lambda: pandas_q07.copy()),
    ("duckdb", "Q07", lambda: duckdb_q07.copy()),
    ("pandas", "Q08", lambda: pandas_q08.copy()),
]:
    start = time.perf_counter()
    func()
    timings.append([
        engine, query_name, time.perf_counter() - start
    ])

pd.DataFrame(
    timings,
    columns=["engine", "query", "seconds"]
).to_csv(OUT / "engine_comparison.csv", index=False)

duck.close()
conn.close()

print("Reconciliation report:")
print(report.to_string(index=False))

print("\nQ01 unpaged rows:", len(q01))
print("\nSaved reports:")
print(OUT / "sql_pandas_reconciliation.csv")
print(OUT / "engine_comparison.csv")
print(OUT / "q01_unpaged_rows.txt")
