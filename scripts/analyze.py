from __future__ import annotations

import argparse
from datetime import date
from pathlib import Path

from revenue_cycle.analytics import analyze_csv
from revenue_cycle.report import render_dashboard


ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    parser = argparse.ArgumentParser(description="Analyze synthetic revenue-cycle claims.")
    parser.add_argument("--input", type=Path, default=ROOT / "data" / "claims.csv")
    parser.add_argument("--as-of-date", type=date.fromisoformat, default=date(2026, 12, 10))
    parser.add_argument("--html-out", type=Path, default=ROOT / "reports" / "dashboard.html")
    args = parser.parse_args()
    results = analyze_csv(args.input, args.as_of_date)
    summary = results["summary"]
    print(f"Snapshot date: {results['as_of_date']}")
    print(f"Submitted claims: {summary['submitted_claims']:,}")
    print(f"Adjudicated claims: {summary['adjudicated_claims']:,}")
    print(f"Denial rate: {_percent(summary['denial_rate_pct'])}")
    print(f"First-pass payment rate: {_percent(summary['first_pass_payment_rate_pct'])}")
    print(f"Denied billed charges: {_currency(summary['denied_billed_charges'])}")
    print(f"Appeal overturn rate: {_percent(summary['appeal_overturn_rate_pct'])}")
    print(f"Open A/R balance: {_currency(summary['open_ar_balance'])}")
    print(f"Open claims: {summary['open_claims']:,}")
    print(f"Dashboard: {render_dashboard(results, args.html_out)}")


def _percent(value: float | None) -> str:
    return "N/A" if value is None else f"{value:.2f}%"


def _currency(value: float | None) -> str:
    return "N/A" if value is None else f"${value:,.2f}"


if __name__ == "__main__":
    main()
