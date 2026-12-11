
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS plans (
    plan_id TEXT PRIMARY KEY,
    plan_name TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS subscribers (
    subscriber_id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    phone TEXT UNIQUE NOT NULL,
    city TEXT NOT NULL,
    plan_id TEXT NOT NULL,
    contract TEXT NOT NULL,
    tenure_months INTEGER NOT NULL,
    monthly_charges_inr REAL NOT NULL,
    total_billed_inr REAL NOT NULL,
    support_calls_30d INTEGER DEFAULT 0 NOT NULL,
    autopay INTEGER NOT NULL,
    churned INTEGER NOT NULL,
    signup_date TEXT,
    cancellation_reason TEXT,
    country TEXT DEFAULT 'India',
    FOREIGN KEY (plan_id) REFERENCES plans(plan_id)
);

CREATE TABLE IF NOT EXISTS agents (
    agent_id TEXT PRIMARY KEY,
    agent_name TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS tickets (
    ticket_id TEXT PRIMARY KEY,
    subscriber_id TEXT NOT NULL,
    agent_id TEXT NOT NULL,
    category TEXT NOT NULL,
    priority TEXT NOT NULL,
    status TEXT NOT NULL,
    resolution_hours REAL,
    FOREIGN KEY (subscriber_id) REFERENCES subscribers(subscriber_id),
    FOREIGN KEY (agent_id) REFERENCES agents(agent_id)
);

CREATE TABLE IF NOT EXISTS monthly_usage (
    subscriber_id TEXT NOT NULL,
    month TEXT NOT NULL,
    usage_gb REAL NOT NULL,
    PRIMARY KEY (subscriber_id, month),
    FOREIGN KEY (subscriber_id) REFERENCES subscribers(subscriber_id)
);
