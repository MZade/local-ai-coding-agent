import csv
from datetime import date
from decimal import Decimal, InvalidOperation

from ledger.models import Entry


def parse_entries(lines):
    """Read entries from CSV lines; a bad row raises ValueError("line N: ...")."""
    entries = []
    for number, row in enumerate(csv.DictReader(lines), start=2):
        try:
            amount = Decimal(row["amount"])
            day = date.fromisoformat(row["date"])
        except (InvalidOperation, ValueError, TypeError) as error:
            raise ValueError(f"line {number}: {error}") from error
        if row["kind"] not in ("charge", "refund"):
            raise ValueError(f"line {number}: unknown kind {row['kind']!r}")
        entries.append(Entry(day, row["project"], row["service"], row["kind"], amount))
    return entries
