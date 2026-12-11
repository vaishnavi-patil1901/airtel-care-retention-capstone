
from pathlib import Path
import pandas as pd
import numpy as np
import time

from sklearn.model_selection import train_test_split, StratifiedKFold, cross_validate
from sklearn.pipeline import make_pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.neighbors import KNeighborsClassifier
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier

BASE = Path("/content/drive/MyDrive/airtel_capstone")
OUT = BASE / "outputs"
OUT.mkdir(exist_ok=True)

df = pd.read_csv(OUT / "subscriber_features.csv")

candidates = [
    "tenure_months", "monthly_charges_inr", "support_calls_30d",
    "autopay", "tickets_90d", "avg_resolution_hours",
    "high_priority_tickets", "usage_change_pct", "usage_3m_avg_gb",
    "line", "contract"
]

df["tickets_90d"] = df["tickets_90d"].fillna(0)
df["high_priority_tickets"] = df["high_priority_tickets"].fillna(0)

X = pd.get_dummies(
    df[candidates],
    columns=["line", "contract", "autopay"],
    drop_first=True
).astype(float)

y = df["churned"].astype(int)

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

models = [
    ("lr", LogisticRegression(max_iter=1000, random_state=42)),
    ("knn_k3", KNeighborsClassifier(n_neighbors=3)),
    ("knn_k5", KNeighborsClassifier(n_neighbors=5)),
    ("knn_k7", KNeighborsClassifier(n_neighbors=7)),
    ("knn_k9", KNeighborsClassifier(n_neighbors=9)),
    ("knn_k11", KNeighborsClassifier(n_neighbors=11)),
    ("knn_k7_manhattan", KNeighborsClassifier(n_neighbors=7, p=1)),
    ("dt_entropy", DecisionTreeClassifier(criterion="entropy", random_state=42)),
    ("dt_gini", DecisionTreeClassifier(criterion="gini", random_state=42)),
    ("dt_entropy_d4", DecisionTreeClassifier(
        criterion="entropy", max_depth=4, random_state=42
    )),
    ("rf_10", RandomForestClassifier(n_estimators=10, random_state=42)),
    ("rf_20", RandomForestClassifier(n_estimators=20, random_state=42)),
    ("rf_50", RandomForestClassifier(n_estimators=50, random_state=42)),
    ("rf_100", RandomForestClassifier(n_estimators=100, random_state=42)),
    ("gb_lr0.1", GradientBoostingClassifier(
        learning_rate=0.1, max_depth=3, n_estimators=100, random_state=42
    )),
    ("gb_lr0.5", GradientBoostingClassifier(
        learning_rate=0.5, max_depth=3, n_estimators=100, random_state=42
    ))
]

cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
scoring = {"f1": "f1", "auc": "roc_auc", "accuracy": "accuracy"}

results = []

for name, model in models:
    print("Evaluating:", name)

    pipeline = make_pipeline(
        SimpleImputer(strategy="median"),
        StandardScaler(),
        model
    )

    scores = cross_validate(
        pipeline,
        X_train,
        y_train,
        cv=cv,
        scoring=scoring,
        return_train_score=True,
        n_jobs=-1
    )

    auc_mean = scores["test_auc"].mean()
    auc_std = scores["test_auc"].std(ddof=1)

    results.append({
        "model": name,
        "cv_f1_mean": scores["test_f1"].mean(),
        "cv_f1_std": scores["test_f1"].std(ddof=1),
        "cv_auc_mean": auc_mean,
        "cv_auc_std": auc_std,
        "cv_auc_low": auc_mean - 2 * auc_std,
        "cv_auc_high": auc_mean + 2 * auc_std,
        "cv_accuracy_mean": scores["test_accuracy"].mean(),
        "cv_accuracy_std": scores["test_accuracy"].std(ddof=1),
        "train_accuracy_mean": scores["train_accuracy"].mean(),
        "fit_seconds_mean": scores["fit_time"].mean()
    })

result = pd.DataFrame(results)
result.to_csv(OUT / "model_comparison.csv", index=False)

print("\nPart D Task 3 completed.")
print("Models evaluated:", len(result))
print(result[["model", "cv_f1_mean", "cv_auc_mean", "train_accuracy_mean"]].to_string(index=False))
print("\nSaved:", OUT / "model_comparison.csv")
