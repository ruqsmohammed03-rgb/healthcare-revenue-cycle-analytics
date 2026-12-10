"""Render analysis results as a self-contained HTML dashboard."""

from __future__ import annotations

import html
from pathlib import Path
from typing import Any


def render_dashboard(results: dict[str, Any], output_path: str | Path) -> Path:
    summary = results["summary"]
    total_open_ar = summary["open_ar_balance"] or 0
    oldest_bucket = next(
        (row for row in results["aging"] if row["aging_bucket"] == "91+"),
        None,
    )
    highest_denial_payer = max(
        results["payers"],
        key=lambda row: row["denial_rate_pct"] or 0,
        default=None,
    )
    largest_reason_balance = max(
        results["denial_reasons"],
        key=lambda row: row["open_ar_balance"] or 0,
        default=None,
    )
    cards = (
        ("Adjudicated claims", f"{summary['adjudicated_claims']:,}"),
        ("Denial rate", _percent(summary["denial_rate_pct"])),
        ("First-pass payment", _percent(summary["first_pass_payment_rate_pct"])),
        ("Open A/R", _currency(summary["open_ar_balance"])),
        ("Appeal overturn rate", _percent(summary["appeal_overturn_rate_pct"])),
    )
    payer_rows = [
        (
            row["payer"],
            f"{row['adjudicated_claims']:,}",
            _percent(row["denial_rate_pct"]),
            _currency(row["open_ar_balance"]),
        )
        for row in results["payers"]
    ]
    aging_rows = [
        (row["aging_bucket"], f"{row['open_claims']:,}", _currency(row["open_ar_balance"]))
        for row in results["aging"]
    ]
    reason_rows = [
        (
            row["denial_reason"],
            f"{row['denied_claims']:,}",
            _currency(row["denied_billed_charges"]),
            _currency(row["open_ar_balance"]),
        )
        for row in results["denial_reasons"]
    ]
    cards_html = "\n".join(
        f'<article class="card"><span>{html.escape(label)}</span><strong>{html.escape(value)}</strong></article>'
        for label, value in cards
    )
    insights = []
    if oldest_bucket:
        share = 100 * oldest_bucket["open_ar_balance"] / total_open_ar if total_open_ar else 0
        insights.append(
            f"{oldest_bucket['open_claims']:,} open claims are 91+ days old, "
            f"representing {_currency(oldest_bucket['open_ar_balance'])} "
            f"({share:.1f}% of open A/R). Review aging and collectability."
        )
    if highest_denial_payer:
        insights.append(
            f"{highest_denial_payer['payer']} has the highest synthetic denial rate "
            f"({_percent(highest_denial_payer['denial_rate_pct'])} across "
            f"{highest_denial_payer['adjudicated_claims']:,} adjudicated claims). "
            "Validate service mix and sample size before drawing comparisons."
        )
    if largest_reason_balance:
        insights.append(
            f"{largest_reason_balance['denial_reason']} has the largest open balance "
            f"by denial reason ({_currency(largest_reason_balance['open_ar_balance'])}); "
            "treat workflow changes as a hypothesis to test, not a proven cause."
        )
    insights_html = "".join(f"<li>{html.escape(insight)}</li>" for insight in insights)
    document = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Revenue Cycle Analytics</title>
  <style>
    :root {{ color-scheme: light; font-family: Inter, ui-sans-serif, system-ui, sans-serif; color: #172b4d; background: #f4f7fb; }}
    body {{ margin: 0; }}
    main {{ max-width: 1100px; margin: 0 auto; padding: 32px 20px 56px; }}
    header {{ margin-bottom: 24px; }}
    h1 {{ margin: 0 0 8px; font-size: clamp(1.7rem, 3vw, 2.4rem); }}
    p {{ color: #52647a; line-height: 1.55; }}
    .notice {{ border-left: 4px solid #d99000; background: #fff8e6; padding: 12px 16px; border-radius: 6px; }}
    .cards {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(170px, 1fr)); gap: 12px; margin: 22px 0 32px; }}
    .card, section {{ background: white; border: 1px solid #e0e7ef; border-radius: 10px; padding: 18px; }}
    .card span {{ display: block; color: #52647a; font-size: .88rem; margin-bottom: 12px; }}
    .card strong {{ font-size: 1.55rem; }}
    .tables {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(320px, 1fr)); gap: 16px; }}
    h2 {{ margin: 0 0 14px; font-size: 1.15rem; }}
    .insights {{ background: white; border: 1px solid #e0e7ef; border-radius: 10px; padding: 18px 24px; margin-bottom: 16px; }}
    .insights li {{ margin: 9px 0; color: #33465e; line-height: 1.5; }}
    table {{ width: 100%; border-collapse: collapse; font-size: .92rem; }}
    th, td {{ text-align: left; padding: 9px 7px; border-bottom: 1px solid #edf1f5; }}
    th {{ color: #52647a; font-weight: 600; }}
    td:not(:first-child), th:not(:first-child) {{ text-align: right; }}
    footer {{ margin-top: 20px; font-size: .88rem; color: #52647a; }}
  </style>
</head>
<body>
<main>
  <header>
    <h1>Revenue Cycle Analytics</h1>
    <p>Claims snapshot as of {html.escape(results['as_of_date'])}</p>
    <p class="notice"><strong>Synthetic demonstration data.</strong> These values do not describe real patients, providers, payers, or financial performance.</p>
  </header>
  <div class="cards">{cards_html}</div>
  <section class="insights"><h2>Investigation priorities</h2><ul>{insights_html}</ul></section>
  <div class="tables">
    <section><h2>Payer performance</h2>{_table(("Payer", "Adjudicated", "Denial rate", "Open A/R"), payer_rows)}</section>
    <section><h2>Open A/R aging</h2>{_table(("Age", "Claims", "Balance"), aging_rows)}</section>
    <section><h2>Denial reasons</h2>{_table(("Reason", "Claims", "Billed charges", "Open A/R"), reason_rows)}</section>
  </div>
  <footer>Denial rate excludes pending claims. Denied billed charges are not expected reimbursement or realized loss. See the project metric definitions for assumptions.</footer>
</main>
</body>
</html>
"""
    destination = Path(output_path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(document, encoding="utf-8")
    return destination


def _table(headers: tuple[str, ...], rows: list[tuple[str, ...]]) -> str:
    head = "".join(f"<th>{html.escape(header)}</th>" for header in headers)
    body = "".join(
        "<tr>" + "".join(f"<td>{html.escape(value)}</td>" for value in row) + "</tr>"
        for row in rows
    )
    if not body:
        body = f'<tr><td colspan="{len(headers)}">No records</td></tr>'
    return f"<table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>"


def _percent(value: float | None) -> str:
    return "N/A" if value is None else f"{value:.2f}%"


def _currency(value: float | None) -> str:
    return "N/A" if value is None else f"${value:,.2f}"
