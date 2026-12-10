SELECT
    COUNT(*) AS submitted_claims,
    SUM(CASE WHEN initial_status IN ('paid', 'denied') THEN 1 ELSE 0 END) AS adjudicated_claims,
    SUM(CASE WHEN initial_status = 'denied' THEN 1 ELSE 0 END) AS denied_claims,
    SUM(CASE WHEN initial_status = 'paid' THEN 1 ELSE 0 END) AS first_pass_paid_claims,
    ROUND(
        100.0 * SUM(CASE WHEN initial_status = 'denied' THEN 1 ELSE 0 END)
        / NULLIF(SUM(CASE WHEN initial_status IN ('paid', 'denied') THEN 1 ELSE 0 END), 0),
        2
    ) AS denial_rate_pct,
    ROUND(
        100.0 * SUM(CASE WHEN initial_status = 'paid' THEN 1 ELSE 0 END)
        / NULLIF(SUM(CASE WHEN initial_status IN ('paid', 'denied') THEN 1 ELSE 0 END), 0),
        2
    ) AS first_pass_payment_rate_pct,
    ROUND(SUM(CASE WHEN initial_status = 'denied' THEN billed_amount ELSE 0 END), 2)
        AS denied_billed_charges,
    SUM(CASE WHEN appeal_status IN ('overturned', 'upheld') THEN 1 ELSE 0 END)
        AS completed_appeals,
    ROUND(
        100.0 * SUM(CASE WHEN appeal_status = 'overturned' THEN 1 ELSE 0 END)
        / NULLIF(SUM(CASE WHEN appeal_status IN ('overturned', 'upheld') THEN 1 ELSE 0 END), 0),
        2
    ) AS appeal_overturn_rate_pct,
    SUM(CASE WHEN open_balance > 0 THEN 1 ELSE 0 END) AS open_claims,
    ROUND(SUM(open_balance), 2) AS open_ar_balance
FROM claims;
