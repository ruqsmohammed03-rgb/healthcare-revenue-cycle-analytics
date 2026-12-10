SELECT
    denial_reason,
    COUNT(*) AS denied_claims,
    ROUND(SUM(billed_amount), 2) AS denied_billed_charges,
    ROUND(SUM(open_balance), 2) AS open_ar_balance
FROM claims
WHERE initial_status = 'denied'
GROUP BY denial_reason
ORDER BY open_ar_balance DESC, denied_claims DESC;
