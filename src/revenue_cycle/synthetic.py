"""Generate deterministic, explicitly synthetic claim-level records."""

from __future__ import annotations

import random
from datetime import date, timedelta


PAYERS = ("Commercial", "Medicare", "Medicaid", "Exchange")
SERVICE_LINES = ("Primary Care", "Emergency", "Imaging", "Orthopedics", "Cardiology")
DENIAL_REASONS = (
    "Missing information",
    "Authorization",
    "Coding",
    "Eligibility",
    "Duplicate claim",
)

_DENIAL_BASE_RATE = {
    "Commercial": 0.13,
    "Medicare": 0.09,
    "Medicaid": 0.18,
    "Exchange": 0.16,
}
_ALLOWED_FACTOR = {
    "Commercial": 0.72,
    "Medicare": 0.60,
    "Medicaid": 0.55,
    "Exchange": 0.66,
}
_SERVICE_DENIAL_ADJUSTMENT = {
    "Primary Care": -0.02,
    "Emergency": 0.02,
    "Imaging": 0.00,
    "Orthopedics": 0.04,
    "Cardiology": 0.03,
}


def generate_claims(
    claim_count: int = 5000,
    seed: int = 42,
    as_of_date: date = date(2026, 12, 10),
) -> list[dict[str, str]]:
    if claim_count < 1:
        raise ValueError("claim_count must be positive")

    rng = random.Random(seed)
    records: list[dict[str, str]] = []
    for index in range(1, claim_count + 1):
        payer = rng.choices(PAYERS, weights=(0.38, 0.28, 0.22, 0.12), k=1)[0]
        service_line = rng.choice(SERVICE_LINES)
        submitted = as_of_date - timedelta(days=rng.randint(0, 180))
        billed = round(rng.uniform(180, 12000), 2)
        allowed = round(billed * _ALLOWED_FACTOR[payer], 2)

        pending_probability = 0.09
        denial_probability = min(
            0.45,
            _DENIAL_BASE_RATE[payer] + _SERVICE_DENIAL_ADJUSTMENT[service_line],
        )
        decision = rng.random()
        if decision < pending_probability:
            initial_status = "pending"
            denial_reason = ""
            appeal_status = "not_applicable"
            open_balance = allowed
        elif decision < pending_probability + (1 - pending_probability) * denial_probability:
            initial_status = "denied"
            denial_reason = rng.choice(DENIAL_REASONS)
            appeal_draw = rng.random()
            if appeal_draw < 0.45:
                appeal_status = "not_appealed"
                open_balance = allowed
            elif appeal_draw < 0.60:
                appeal_status = "pending"
                open_balance = allowed
            elif appeal_draw < 0.82:
                appeal_status = "overturned"
                open_balance = 0.0
            else:
                appeal_status = "upheld"
                open_balance = 0.0
        else:
            initial_status = "paid"
            denial_reason = ""
            appeal_status = "not_applicable"
            open_balance = 0.0

        records.append(
            {
                "claim_id": f"CLM-{index:06d}",
                "payer": payer,
                "service_line": service_line,
                "submitted_date": submitted.isoformat(),
                "initial_status": initial_status,
                "denial_reason": denial_reason,
                "appeal_status": appeal_status,
                "billed_amount": f"{billed:.2f}",
                "allowed_amount": f"{allowed:.2f}",
                "open_balance": f"{open_balance:.2f}",
            }
        )
    return records
