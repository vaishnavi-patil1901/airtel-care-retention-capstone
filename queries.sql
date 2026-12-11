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

