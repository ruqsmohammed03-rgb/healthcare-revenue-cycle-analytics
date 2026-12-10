CREATE TABLE claims (
    claim_id TEXT PRIMARY KEY,
    payer TEXT NOT NULL,
    service_line TEXT NOT NULL,
    submitted_date TEXT NOT NULL,
    initial_status TEXT NOT NULL CHECK (initial_status IN ('paid', 'denied', 'pending')),
    denial_reason TEXT NOT NULL,
    appeal_status TEXT NOT NULL CHECK (
        appeal_status IN ('not_applicable', 'not_appealed', 'pending', 'overturned', 'upheld')
    ),
    billed_amount REAL NOT NULL CHECK (billed_amount >= 0),
    allowed_amount REAL NOT NULL CHECK (allowed_amount >= 0),
    open_balance REAL NOT NULL CHECK (open_balance >= 0)
);
