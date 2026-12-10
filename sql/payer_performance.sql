SELECT
    payer,
    COUNT(*) AS submitted_claims,
    SUM(CASE WHEN initial_status IN ('paid', 'denied') THEN 1 ELSE 0 END) AS adjudicated_claims,
    SUM(CASE WHEN initial_status = 'denied' THEN 1 ELSE 0 END) AS denied_claims,
    ROUND(
        100.0 * SUM(CASE WHEN initial_status = 'denied' THEN 1 ELSE 0 END)
        / NULLIF(SUM(CASE WHEN initial_status IN ('paid', 'denied') THEN 1 ELSE 0 END), 0),
        2
    ) AS denial_rate_pct,
    ROUND(SUM(open_balance), 2) AS open_ar_balance
FROM claims
GROUP BY payer
ORDER BY open_ar_balance DESC, payer;
