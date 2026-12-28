import unittest
from decimal import Decimal

from ledger.parser import parse_entries
from ledger.report import by_service, monthly_total
from ledger.store import Store

ROWS = [
    "date,project,service,kind,amount",
    "2026-02-01,Alpha,search,charge,10.00",
    "2026-02-14,alpha,storage,charge,5.50",
    "2026-02-14,beta,search,charge,99.00",
    "2026-03-01,alpha,search,charge,7.00",
]


class LedgerTest(unittest.TestCase):
    def setUp(self):
        self.store = Store(parse_entries(ROWS))

    def test_total(self):
        self.assertEqual(monthly_total(self.store, "alpha", "2026-02"), Decimal("15.50"))

    def test_by_service(self):
        self.assertEqual(
            by_service(self.store, "ALPHA", "2026-02"),
            {"search": Decimal("10.00"), "storage": Decimal("5.50")},
        )

    def test_bad_row(self):
        with self.assertRaisesRegex(ValueError, "^line 2:"):
            parse_entries([ROWS[0], "2026-02-01,alpha,search,gift,1"])


if __name__ == "__main__":
    unittest.main()
