
import sqlite3
import pandas as pd
from pathlib import Path

BASE = Path(__file__).resolve().parent
DB = BASE / "data" / "care.db"
OUTPUT = BASE / "outputs" / "db_counts.csv"

DB.parent.mkdir(parents=True, exist_ok=True)
OUTPUT.parent.mkdir(parents=True, exist_ok=True)

conn = sqlite3.connect(DB)
conn.execute("PRAGMA foreign_keys = ON")

schema = (BASE / "schema.sql").read_text()
conn.executescript(schema)

# Load plans first because subscribers reference plans
plans = pd.read_csv(BASE / "data" / "plans.csv")
agents = pd.read_csv(BASE / "data" / "agents.csv")
subscribers = pd.read_csv(BASE / "data" / "clean" / "subscribers.csv")
tickets = pd.read_csv(BASE / "data" / "clean" / "tickets.csv")
usage = pd.read_csv(BASE / "data" / "clean" / "monthly_usage.csv")

plans.to_sql("plans", conn, if_exists="replace", index=False)
agents.to_sql("agents", conn, if_exists="replace", index=False)
subscribers.to_sql("subscribers", conn, if_exists="replace", index=False)
tickets.to_sql("tickets", conn, if_exists="replace", index=False)
usage.to_sql("monthly_usage", conn, if_exists="replace", index=False)

tables = ["plans", "subscribers", "agents", "tickets", "monthly_usage"]
counts = []

for table in tables:
    rows = conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
    counts.append({"table": table, "rows": rows})

pd.DataFrame(counts).to_csv(OUTPUT, index=False)

print(pd.DataFrame(counts))
print("Database saved:", DB)
print("Counts saved:", OUTPUT)

conn.close()
