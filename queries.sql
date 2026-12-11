-- name: q01_filter
SELECT
    subscriber_id,
    name,
    city,
    monthly_charges_inr
FROM subscribers
WHERE city IN ('Delhi', 'Pune')
  AND monthly_charges_inr BETWEEN 600 AND 900
  AND name LIKE 'A%'
ORDER BY monthly_charges_inr DESC, subscriber_id ASC
LIMIT 10 OFFSET 5;


-- name: q02_aggregation
SELECT
    city,
    COUNT(*) AS subscriber_count,
    ROUND(AVG(monthly_charges_inr), 2) AS avg_monthly_charges,
    MAX(monthly_charges_inr) AS max_monthly_charges
FROM subscribers
GROUP BY city
HAVING COUNT(*) >= 50
ORDER BY subscriber_count DESC, city ASC;



-- name: q03_plan_leftjoin
SELECT
    p.plan_id,
    p.plan_name,
    COUNT(s.subscriber_id) AS subscriber_count
FROM plans p
LEFT JOIN subscribers s
    ON p.plan_id = s.plan_id
GROUP BY p.plan_id, p.plan_name
ORDER BY p.plan_id;



-- name: q04_idle_agents
SELECT
    a.agent_id,
    a.agent_name
FROM agents a
LEFT JOIN tickets t
    ON a.agent_id = t.agent_id
WHERE t.ticket_id IS NULL
ORDER BY a.agent_id;


-- name: q05_set_operations

WITH billing AS (
    SELECT DISTINCT subscriber_id FROM tickets
    WHERE category = 'billing'
),
router AS (
    SELECT DISTINCT subscriber_id FROM tickets
    WHERE category = 'router'
),
either_type AS (
    SELECT subscriber_id FROM billing
    UNION
    SELECT subscriber_id FROM router
),
both_types AS (
    SELECT subscriber_id FROM billing
    INTERSECT
    SELECT subscriber_id FROM router
)
SELECT 'billing_only' AS result_type, COUNT(*) AS subscriber_count
FROM billing
WHERE subscriber_id NOT IN (SELECT subscriber_id FROM router)
UNION ALL
SELECT 'router_only', COUNT(*)
FROM router
WHERE subscriber_id NOT IN (SELECT subscriber_id FROM billing)
UNION ALL
SELECT 'either_type', COUNT(*) FROM either_type
UNION ALL
SELECT 'both_types', COUNT(*) FROM both_types;

-- name: q06_slow_billing_subscribers

WITH subscriber_avg AS (
    SELECT
        subscriber_id,
        AVG(resolution_hours) AS avg_hours
    FROM tickets
    WHERE category = 'billing'
      AND status = 'closed'
      AND resolution_hours IS NOT NULL
    GROUP BY subscriber_id
),
overall_avg AS (
    SELECT AVG(resolution_hours) AS avg_hours
    FROM tickets
    WHERE category = 'billing'
      AND status = 'closed'
      AND resolution_hours IS NOT NULL
)
SELECT
    subscriber_id,
    avg_hours
FROM subscriber_avg
WHERE avg_hours > (SELECT avg_hours FROM overall_avg)
ORDER BY avg_hours DESC, subscriber_id
LIMIT 5;



-- name: q06_billing_resolution_above_average
WITH subscriber_avg AS (
    SELECT
        subscriber_id,
        AVG(resolution_hours) AS avg_hours
    FROM tickets
    WHERE category = 'billing'
      AND resolution_hours IS NOT NULL
    GROUP BY subscriber_id
),
overall_avg AS (
    SELECT AVG(resolution_hours) AS avg_hours
    FROM tickets
    WHERE category = 'billing'
      AND resolution_hours IS NOT NULL
)
SELECT
    subscriber_id,
    ROUND(avg_hours, 2) AS avg_resolution_hours
FROM subscriber_avg
WHERE avg_hours > (SELECT avg_hours FROM overall_avg)
ORDER BY avg_hours DESC, subscriber_id ASC
LIMIT 5;



-- name: q06_billing_resolution_above_average
WITH subscriber_avg AS (
    SELECT
        subscriber_id,
        AVG(resolution_hours) AS avg_hours
    FROM tickets
    WHERE category = 'billing'
      AND resolution_hours IS NOT NULL
    GROUP BY subscriber_id
),
overall_avg AS (
    SELECT AVG(resolution_hours) AS avg_hours
    FROM tickets
    WHERE category = 'billing'
      AND resolution_hours IS NOT NULL
)
SELECT
    subscriber_id,
    ROUND(avg_hours, 2) AS avg_resolution_hours
FROM subscriber_avg
WHERE avg_hours > (SELECT avg_hours FROM overall_avg)
ORDER BY avg_hours DESC, subscriber_id ASC
LIMIT 5;

-- name: q06_slow_billing_subscribers

WITH subscriber_avg AS (
    SELECT
        subscriber_id,
        AVG(resolution_hours) AS avg_hours
    FROM tickets
    WHERE category = 'billing'
      
      AND resolution_hours IS NOT NULL
    GROUP BY subscriber_id
),
overall_avg AS (
    SELECT AVG(resolution_hours) AS avg_hours
    FROM tickets
    WHERE category = 'billing'
      AND status = 'closed'
      AND resolution_hours IS NOT NULL
)
SELECT
    subscriber_id,
    avg_hours
FROM subscriber_avg
WHERE avg_hours > (SELECT avg_hours FROM overall_avg)
ORDER BY avg_hours DESC, subscriber_id
LIMIT 5;



-- name: q06_billing_resolution_above_average
WITH subscriber_avg AS (
    SELECT
        subscriber_id,
        AVG(resolution_hours) AS avg_hours
    FROM tickets
    WHERE category = 'billing'
      AND resolution_hours IS NOT NULL
    GROUP BY subscriber_id
),
overall_avg AS (
    SELECT AVG(resolution_hours) AS avg_hours
    FROM tickets
    WHERE category = 'billing'
      AND resolution_hours IS NOT NULL
)
SELECT
    subscriber_id,
    ROUND(avg_hours, 2) AS avg_resolution_hours
FROM subscriber_avg
WHERE avg_hours > (SELECT avg_hours FROM overall_avg)
ORDER BY avg_hours DESC, subscriber_id ASC
LIMIT 5;



-- name: q06_billing_resolution_above_average
WITH subscriber_avg AS (
    SELECT
        subscriber_id,
        AVG(resolution_hours) AS avg_hours
    FROM tickets
    WHERE category = 'billing'
      AND resolution_hours IS NOT NULL
    GROUP BY subscriber_id
),
overall_avg AS (
    SELECT AVG(resolution_hours) AS avg_hours
    FROM tickets
    WHERE category = 'billing'
      AND resolution_hours IS NOT NULL
)
SELECT
    subscriber_id,
    ROUND(avg_hours, 2) AS avg_resolution_hours
FROM subscriber_avg
WHERE avg_hours > (SELECT avg_hours FROM overall_avg)
ORDER BY avg_hours DESC, subscriber_id ASC
LIMIT 5;


-- name: q07_top_per_city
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
    FROM subscribers
)
SELECT
    city,
    subscriber_id,
    monthly_charges_inr,
    row_num,
    rnk,
    dense_rnk,
    city_avg_charges_inr
FROM ranked
WHERE row_num <= 3
ORDER BY city, row_num;


-- name: q08_usage_trend
WITH usage_ordered AS (
    SELECT
        subscriber_id,
        month,
        data_gb,
        LAG(data_gb) OVER (
            PARTITION BY subscriber_id
            ORDER BY month
        ) AS previous_usage_gb,
        AVG(data_gb) OVER (
            PARTITION BY subscriber_id
            ORDER BY month
            ROWS BETWEEN 2 PRECEDING AND CURRENT ROW
        ) AS usage_3m_avg_gb
    FROM monthly_usage
),
usage_trend AS (
    SELECT
        subscriber_id,
        MAX(CASE WHEN month = '2026-10' THEN data_gb END) AS usage_oct_gb,
        MAX(CASE WHEN month = '2026-09' THEN data_gb END) AS usage_sep_gb,
        MAX(CASE WHEN month = '2026-10' THEN usage_3m_avg_gb END) AS usage_3m_avg_gb
    FROM usage_ordered
    GROUP BY subscriber_id
)
SELECT
    subscriber_id,
    usage_oct_gb,
    usage_sep_gb,
    ROUND(
        100.0 * (usage_oct_gb - usage_sep_gb) / NULLIF(usage_sep_gb, 0),
        2
    ) AS usage_change_pct,
    ROUND(usage_3m_avg_gb, 2) AS usage_3m_avg_gb
FROM usage_trend
ORDER BY subscriber_id;



-- name: q09_features
WITH ticket_counts AS (
    SELECT
        subscriber_id,
        COUNT(*) AS tickets_90d
    FROM tickets
    GROUP BY subscriber_id
),
closed_ticket_stats AS (
    SELECT
        subscriber_id,
        ROUND(AVG(resolution_hours), 2) AS avg_resolution_hours
    FROM tickets
    WHERE resolution_hours IS NOT NULL
    GROUP BY subscriber_id
),
high_priority_stats AS (
    SELECT
        subscriber_id,
        COUNT(*) AS high_priority_tickets
    FROM tickets
    WHERE priority = 'High'
    GROUP BY subscriber_id
),
usage_stats AS (
    SELECT
        subscriber_id,
        data_gb AS usage_oct_gb,
        LAG(data_gb) OVER (
            PARTITION BY subscriber_id
            ORDER BY month
        ) AS usage_sep_gb,
        AVG(data_gb) OVER (
            PARTITION BY subscriber_id
            ORDER BY month
            ROWS BETWEEN 2 PRECEDING AND CURRENT ROW
        ) AS usage_3m_avg_gb
    FROM monthly_usage
),
october_usage AS (
    SELECT
        subscriber_id,
        ROUND(
            100.0 * (usage_oct_gb - usage_sep_gb)
            / NULLIF(usage_sep_gb, 0),
            2
        ) AS usage_change_pct,
        ROUND(usage_3m_avg_gb, 2) AS usage_3m_avg_gb
    FROM usage_stats
    WHERE month = '2026-10'
)
SELECT
    s.subscriber_id,
    p.line,
    s.contract,
    s.tenure_months,
    s.monthly_charges_inr,
    s.support_calls_30d,
    s.autopay,
    tc.tickets_90d,
    cts.avg_resolution_hours,
    hps.high_priority_tickets,
    ou.usage_change_pct,
    ou.usage_3m_avg_gb,
    s.cancellation_reason,
    s.retention_offer_declined,
    s.churned
FROM subscribers s
INNER JOIN plans p
    ON s.plan_id = p.plan_id
LEFT JOIN ticket_counts tc
    ON s.subscriber_id = tc.subscriber_id
LEFT JOIN closed_ticket_stats cts
    ON s.subscriber_id = cts.subscriber_id
LEFT JOIN high_priority_stats hps
    ON s.subscriber_id = hps.subscriber_id
LEFT JOIN october_usage ou
    ON s.subscriber_id = ou.subscriber_id
ORDER BY s.subscriber_id;
