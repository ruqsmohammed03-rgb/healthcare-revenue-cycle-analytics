from __future__ import annotations

import argparse
import csv
from datetime import date
from pathlib import Path

from revenue_cycle.synthetic import generate_claims


ROOT = Path(__file__).resolve().parents[1]
FIELDS = (
    "claim_id",
    "payer",
    "service_line",
    "submitted_date",
    "initial_status",
    "denial_reason",
    "appeal_status",
    "billed_amount",
    "allowed_amount",
    "open_balance",
)


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate synthetic revenue-cycle claims.")
    parser.add_argument("--claims", type=int, default=5000)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--as-of-date", type=date.fromisoformat, default=date(2026, 12, 10))
    parser.add_argument("--output", type=Path, default=ROOT / "data" / "claims.csv")
    args = parser.parse_args()
    if args.claims < 1:
        parser.error("--claims must be positive")

    records = generate_claims(args.claims, args.seed, args.as_of_date)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=FIELDS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(records)
    print(f"Wrote {len(records):,} synthetic claims to {args.output}")


if __name__ == "__main__":
    main()
