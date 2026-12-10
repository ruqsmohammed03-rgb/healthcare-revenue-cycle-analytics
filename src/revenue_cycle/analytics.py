"""Load claim records into SQLite and run the project's metric queries."""

from __future__ import annotations

import csv
import sqlite3
from datetime import date
from pathlib import Path
from typing import Any


PROJECT_ROOT = Path(__file__).resolve().parents[2]
_COLUMNS = (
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


def analyze_csv(csv_path: str | Path, as_of_date: date) -> dict[str, Any]:
    connection = sqlite3.connect(":memory:")
    connection.row_factory = sqlite3.Row
    try:
        schema = (PROJECT_ROOT / "sql" / "schema.sql").read_text(encoding="utf-8")
        connection.executescript(schema)
        with Path(csv_path).open(newline="", encoding="utf-8") as file:
            reader = csv.DictReader(file)
            if tuple(reader.fieldnames or ()) != _COLUMNS:
                raise ValueError(f"CSV columns must be: {', '.join(_COLUMNS)}")
            connection.executemany(
                """
                INSERT INTO claims (
                    claim_id, payer, service_line, submitted_date, initial_status,
                    denial_reason, appeal_status, billed_amount, allowed_amount, open_balance
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    tuple(
                        float(row[column]) if column in {
                            "billed_amount",
                            "allowed_amount",
                            "open_balance",
                        } else row[column]
                        for column in _COLUMNS
                    )
                    for row in reader
                ),
            )
        if connection.execute("SELECT COUNT(*) FROM claims").fetchone()[0] == 0:
            raise ValueError("CSV contains no claim records")

        return {
            "summary": _query(connection, "summary.sql").fetchone(),
            "payers": _query(connection, "payer_performance.sql").fetchall(),
            "denial_reasons": _query(connection, "denial_reasons.sql").fetchall(),
            "aging": _query(
                connection,
                "ar_aging.sql",
                (as_of_date.isoformat(),),
            ).fetchall(),
            "as_of_date": as_of_date.isoformat(),
        }
    finally:
        connection.close()


def _query(
    connection: sqlite3.Connection,
    filename: str,
    parameters: tuple[object, ...] = (),
) -> sqlite3.Cursor:
    sql = (PROJECT_ROOT / "sql" / filename).read_text(encoding="utf-8")
    return connection.execute(sql, parameters)
