WITH open_claims AS (
    SELECT
        open_balance,
        CAST(julianday(?) - julianday(submitted_date) AS INTEGER) AS age_days
    FROM claims
    WHERE open_balance > 0
)
SELECT
    CASE
        WHEN age_days <= 30 THEN '0-30'
        WHEN age_days <= 60 THEN '31-60'
        WHEN age_days <= 90 THEN '61-90'
        ELSE '91+'
    END AS aging_bucket,
    COUNT(*) AS open_claims,
    ROUND(SUM(open_balance), 2) AS open_ar_balance
FROM open_claims
GROUP BY aging_bucket
ORDER BY CASE aging_bucket
    WHEN '0-30' THEN 1
    WHEN '31-60' THEN 2
    WHEN '61-90' THEN 3
    ELSE 4
END;
