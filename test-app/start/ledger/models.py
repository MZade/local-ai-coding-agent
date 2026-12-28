from dataclasses import dataclass
from datetime import date
from decimal import Decimal


def project_key(name: str) -> str:
    """The form in which project names are compared."""
    return name.strip().lower()


@dataclass(frozen=True)
class Entry:
    day: date
    project: str
    service: str
    kind: str
    amount: Decimal
