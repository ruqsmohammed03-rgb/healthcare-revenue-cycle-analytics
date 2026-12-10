from __future__ import annotations

import csv
import tempfile
import unittest
from datetime import date
from pathlib import Path

from revenue_cycle.analytics import analyze_csv
from revenue_cycle.report import render_dashboard
from revenue_cycle.synthetic import generate_claims


class RevenueCycleTests(unittest.TestCase):
    def test_synthetic_generation_is_reproducible_and_has_no_personal_fields(self) -> None:
        first = generate_claims(25, seed=7)
        second = generate_claims(25, seed=7)

        self.assertEqual(first, second)
        self.assertEqual(len(first), 25)
        self.assertEqual(len({record["claim_id"] for record in first}), 25)
        self.assertTrue(all("patient_name" not in record for record in first))

    def test_sql_metrics_use_documented_denominators(self) -> None:
        records = [
            _claim("1", "paid", "not_applicable", "0.00", "2026-01-30"),
            _claim("2", "denied", "not_appealed", "100.00", "2026-01-01"),
            _claim("3", "denied", "overturned", "0.00", "2025-11-20"),
            _claim("4", "denied", "upheld", "0.00", "2025-12-20"),
            _claim("5", "pending", "not_applicable", "200.00", "2025-10-01"),
        ]
        with tempfile.TemporaryDirectory() as directory:
            csv_path = Path(directory) / "claims.csv"
            with csv_path.open("w", newline="", encoding="utf-8") as file:
                writer = csv.DictWriter(file, fieldnames=records[0].keys())
                writer.writeheader()
                writer.writerows(records)

            results = analyze_csv(csv_path, date(2026, 1, 31))

        summary = results["summary"]
        self.assertEqual(summary["submitted_claims"], 5)
        self.assertEqual(summary["adjudicated_claims"], 4)
        self.assertEqual(summary["denied_claims"], 3)
        self.assertEqual(summary["denial_rate_pct"], 75.0)
        self.assertEqual(summary["first_pass_payment_rate_pct"], 25.0)
        self.assertEqual(summary["completed_appeals"], 2)
        self.assertEqual(summary["appeal_overturn_rate_pct"], 50.0)
        self.assertEqual(summary["open_claims"], 2)
        self.assertEqual(summary["open_ar_balance"], 300.0)
        self.assertEqual(
            [(row["aging_bucket"], row["open_claims"]) for row in results["aging"]],
            [("0-30", 1), ("91+", 1)],
        )

    def test_invalid_csv_columns_fail_explicitly(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            csv_path = Path(directory) / "claims.csv"
            csv_path.write_text("wrong,column\n1,2\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "CSV columns must be"):
                analyze_csv(csv_path, date(2026, 1, 31))

    def test_dashboard_explains_synthetic_data_and_priorities(self) -> None:
        records = [
            _claim("1", "denied", "not_appealed", "100.00", "2025-01-01"),
            _claim("2", "paid", "not_applicable", "0.00", "2026-01-30"),
        ]
        with tempfile.TemporaryDirectory() as directory:
            csv_path = Path(directory) / "claims.csv"
            with csv_path.open("w", newline="", encoding="utf-8") as file:
                writer = csv.DictWriter(file, fieldnames=records[0].keys())
                writer.writeheader()
                writer.writerows(records)
            results = analyze_csv(csv_path, date(2026, 1, 31))
            dashboard = render_dashboard(results, Path(directory) / "dashboard.html")
            content = dashboard.read_text(encoding="utf-8")

        self.assertIn("Synthetic demonstration data", content)
        self.assertIn("Coding", content)
        self.assertIn("91+ days old", content)


def _claim(
    claim_id: str,
    status: str,
    appeal_status: str,
    open_balance: str,
    submitted_date: str,
) -> dict[str, str]:
    denied = status == "denied"
    return {
        "claim_id": claim_id,
        "payer": "Commercial",
        "service_line": "Primary Care",
        "submitted_date": submitted_date,
        "initial_status": status,
        "denial_reason": "Coding" if denied else "",
        "appeal_status": appeal_status,
        "billed_amount": "150.00",
        "allowed_amount": "100.00",
        "open_balance": open_balance,
    }
