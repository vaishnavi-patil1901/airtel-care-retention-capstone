
from pathlib import Path
import pandas as pd
import numpy as np

BASE = Path("/content/drive/MyDrive/airtel_capstone")
OUT = BASE / "outputs"
OUT.mkdir(exist_ok=True)

# Load cleaned Part A tickets
tickets = pd.read_csv(BASE / "data/clean/tickets.csv")

# Closed tickets = non-empty resolution_hours
df = tickets[tickets["resolution_hours"].notna()].copy()
values = df["resolution_hours"].astype(float)

print("Closed tickets:", len(df))

# TASK 1: Descriptive statistics
descriptive_values = {
    "n": len(values),
    "mean": values.mean(),
    "median": values.median(),
    "std_sample": values.std(ddof=1),
    "std_population": values.std(ddof=0),
    "skew": values.skew(),
    "q1": values.quantile(0.25),
    "q3": values.quantile(0.75)
}

descriptives = pd.DataFrame(
    list(descriptive_values.items()),
    columns=["metric", "value"]
)

descriptives.to_csv(OUT / "descriptives.csv", index=False)

# TASK 1: Outlier detection using IQR
q1 = values.quantile(0.25)
q3 = values.quantile(0.75)
iqr = q3 - q1

outlier_results = []

for multiplier in [1.0, 1.5, 3.0]:
    upper_fence = q3 + multiplier * iqr
    count = int((values > upper_fence).sum())

    outlier_results.append({
        "method": "IQR",
        "parameter": multiplier,
        "count": count
    })

# Z-score rule using population standard deviation
population_std = values.std(ddof=0)
z_scores = (values - values.mean()) / population_std
z_count = int((z_scores.abs() > 3).sum())

outlier_results.append({
    "method": "z_score",
    "parameter": 3,
    "count": z_count
})

outliers = pd.DataFrame(
    outlier_results,
    columns=["method", "parameter", "count"]
)

outliers.to_csv(OUT / "outliers.csv", index=False)

print("\\nDescriptive statistics:")
print(descriptives.to_string(index=False))

print("\\nOutlier results:")
print(outliers.to_string(index=False))

print("\\nSaved:")
print(OUT / "descriptives.csv")
print(OUT / "outliers.csv")


# ==========================
# PART C - TASK 2
# Sampling and Central Limit Theorem
# ==========================

import json
import numpy as np
import pandas as pd

BASE = Path("/content/drive/MyDrive/airtel_capstone")
OUT = BASE / "outputs"
OUT.mkdir(exist_ok=True)

tickets = pd.read_csv(BASE / "data/clean/tickets.csv")
df = tickets[tickets["resolution_hours"].notna()].copy()

population_mean = df["resolution_hours"].mean()

# Three samples of about 400 tickets
srs = df.sample(400, random_state=7)

stratified = df.groupby(
    "city", group_keys=False
).sample(frac=400 / len(df), random_state=7)

convenience = df.sort_values(
    ["city", "ticket_id"]
).head(400)

def city_tvd(sample, population):
    pop_share = population["city"].value_counts(normalize=True)
    sample_share = sample["city"].value_counts(normalize=True)

    shares = pd.concat(
        [pop_share, sample_share], axis=1
    ).fillna(0)

    return 0.5 * (
        shares.iloc[:, 0] - shares.iloc[:, 1]
    ).abs().sum()

sampling_rows = []

for method, sample in [
    ("srs", srs),
    ("stratified", stratified),
    ("convenience", convenience)
]:
    sampling_rows.append({
        "method": method,
        "n": len(sample),
        "mean_error": abs(
            sample["resolution_hours"].mean() - population_mean
        ),
        "city_tvd": city_tvd(sample, df)
    })

sampling_results = pd.DataFrame(sampling_rows)
sampling_results.to_csv(OUT / "sampling.csv", index=False)

# Central Limit Theorem simulation
values = df["resolution_hours"].to_numpy()
rng = np.random.default_rng(42)

sample_means = []

for _ in range(500):
    sample = rng.choice(values, size=50, replace=True)
    sample_means.append(sample.mean())

sample_means = np.array(sample_means)

clt_results = {
    "empirical_sd_of_means": float(sample_means.std(ddof=0)),
    "theoretical_se": float(values.std(ddof=0) / np.sqrt(50)),
    "ratio": float(
        sample_means.std(ddof=0) /
        (values.std(ddof=0) / np.sqrt(50))
    ),
    "skew_of_means": float(pd.Series(sample_means).skew()),
    "skew_of_population": float(pd.Series(values).skew())
}

with open(OUT / "clt.json", "w") as f:
    json.dump(clt_results, f, indent=2)

print("\\nSampling results:")
print(sampling_results)

print("\\nCLT results:")
print(json.dumps(clt_results, indent=2))

print("\\nSaved:")
print(OUT / "sampling.csv")
print(OUT / "clt.json")
print("\\nPart C Task 2 completed successfully.")


# ==========================
# PART C - TASK 3
# Five Hypothesis Tests
# ==========================

import numpy as np
import pandas as pd
from scipy import stats

BASE = Path("/content/drive/MyDrive/airtel_capstone")
OUT = BASE / "outputs"
OUT.mkdir(exist_ok=True)

tickets = pd.read_csv(BASE / "data/clean/tickets.csv")
df = tickets[tickets["resolution_hours"].notna()].copy()

alpha = 0.05
results = []

# T1: One-sample t-test against 24 hours
x = df["resolution_hours"].to_numpy()
n = len(x)
t1 = (x.mean() - 24) / (x.std(ddof=1) / np.sqrt(n))
p1 = 2 * stats.t.sf(abs(t1), df=n-1)

results.append({
    "test_id": "T1",
    "description": "One-sample mean resolution time = 24 hours",
    "statistic": t1,
    "df": n-1,
    "p_value": p1
})

# T2: Weekday vs weekend tickets
df["created_at"] = pd.to_datetime(df["created_at"])
weekday = df[df["created_at"].dt.dayofweek < 5]["resolution_hours"].to_numpy()
weekend = df[df["created_at"].dt.dayofweek >= 5]["resolution_hours"].to_numpy()

n1, n2 = len(weekday), len(weekend)

t2 = (weekday.mean() - weekend.mean()) / np.sqrt(
    weekday.var(ddof=1)/n1 + weekend.var(ddof=1)/n2
)

df2 = n1 + n2 - 2
p2 = 2 * stats.t.sf(abs(t2), df=df2)

results.append({
    "test_id": "T2",
    "description": "Weekday vs weekend mean resolution time",
    "statistic": t2,
    "df": df2,
    "p_value": p2
})

# T3: Paired test for agents' hours_before vs hours_after
agents = pd.read_csv(BASE / "data/agents.csv")

differences = (
    agents["hours_before"].to_numpy()
    - agents["hours_after"].to_numpy()
)

n3 = len(differences)
t3 = differences.mean() / (
    differences.std(ddof=1) / np.sqrt(n3)
)
p3 = 2 * stats.t.sf(abs(t3), df=n3-1)

results.append({
    "test_id": "T3",
    "description": "Paired agent hours_before vs hours_after",
    "statistic": t3,
    "df": n3-1,
    "p_value": p3
})

# T4: One-way ANOVA for four metro cities
cities = ["Bengaluru", "Delhi", "Hyderabad", "Mumbai"]

groups = [
    df.loc[df["city"] == city, "resolution_hours"].to_numpy()
    for city in cities
]

f4, p4 = stats.f_oneway(*groups)

results.append({
    "test_id": "T4",
    "description": "ANOVA mean resolution time across four metro cities",
    "statistic": f4,
    "df": 3,
    "p_value": p4
})

# T5: Chi-square independence between city and channel
metro = df[df["city"].isin(cities)]
table = pd.crosstab(metro["city"], metro["channel"])

chi5, p5, df5, expected = stats.chi2_contingency(table)

results.append({
    "test_id": "T5",
    "description": "Chi-square independence of city and channel",
    "statistic": chi5,
    "df": df5,
    "p_value": p5
})

# Decisions at alpha = 0.05
for row in results:
    row["decision"] = (
        "reject_H0" if row["p_value"] < alpha
        else "fail_to_reject_H0"
    )

result_df = pd.DataFrame(results, columns=[
    "test_id", "description", "statistic",
    "df", "p_value", "decision"
])

result_df.to_csv(OUT / "hypothesis_tests.csv", index=False)

print("\\nHypothesis test results:")
print(result_df.to_string(index=False))

print("\\nSaved:", OUT / "hypothesis_tests.csv")
print("\\nPart C Task 3 completed successfully.")


# ==========================
# PART C - TASK 4
# Confidence Intervals and Simulated Error Rates
# ==========================

import json
import numpy as np
import pandas as pd
from scipy import stats

BASE = Path("/content/drive/MyDrive/airtel_capstone")
OUT = BASE / "outputs"
OUT.mkdir(exist_ok=True)

tickets = pd.read_csv(BASE / "data/clean/tickets.csv")
df = tickets[tickets["resolution_hours"].notna()].copy()

cities = ["Bengaluru", "Delhi", "Hyderabad", "Mumbai"]

# 95% confidence intervals for the four metro cities
ci_rows = []

for city in cities:
    x = df.loc[df["city"] == city, "resolution_hours"].to_numpy()
    n = len(x)
    mean = x.mean()
    s = x.std(ddof=1)
    critical = stats.t.ppf(0.975, df=n-1)
    margin = critical * s / np.sqrt(n)

    ci_rows.append({
        "city": city,
        "n": n,
        "mean": mean,
        "ci_low": mean - margin,
        "ci_high": mean + margin
    })

ci_df = pd.DataFrame(ci_rows)
ci_df.to_csv(OUT / "confidence_intervals.csv", index=False)

print("\\n95% Confidence intervals:")
print(ci_df.to_string(index=False))

# Simulated rejection rates / Type I error and power
population = df["resolution_hours"].to_numpy()
scenarios = [(24, 40), (28, 40), (24, 160), (28, 160)]
error_rows = []

for true_mean, sample_size in scenarios:
    shifted_population = population + (true_mean - population.mean())
    rng = np.random.default_rng(11)
    critical = stats.t.ppf(0.975, df=sample_size-1)
    rejected = 0

    for _ in range(2000):
        sample = rng.choice(
            shifted_population,
            size=sample_size,
            replace=True
        )

        sample_mean = sample.mean()
        sample_sd = sample.std(ddof=1)
        t_stat = (sample_mean - 24) / (
            sample_sd / np.sqrt(sample_size)
        )

        if abs(t_stat) > critical:
            rejected += 1

    error_rows.append({
        "true_mean": true_mean,
        "sample_size": sample_size,
        "rejection_rate": rejected / 2000
    })

error_df = pd.DataFrame(error_rows)
error_df.to_csv(OUT / "error_rates.csv", index=False)

print("\\nSimulated error rates:")
print(error_df.to_string(index=False))

print("\\nSaved:")
print(OUT / "confidence_intervals.csv")
print(OUT / "error_rates.csv")
print("\\nPart C Task 4 completed successfully.")
