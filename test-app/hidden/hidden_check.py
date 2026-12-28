import contextlib, io, os, tempfile, unittest
from decimal import Decimal as D
from ledger.cli import main
from ledger.parser import parse_entries
from ledger.report import by_service, monthly_total
from ledger.store import Store

HEAD = "date,project,service,kind,amount"
ROWS = [HEAD, "2026-02-01,Alpha,search,charge,60.00", "2026-02-28,alpha,storage,charge,30.00",
        "2026-02-10,alpha,search,refund,10.00", "2026-03-01,alpha,search,charge,500"]
BH = "project,limit,warn_at"

def store(rows=ROWS): return Store(parse_entries(rows))
def spend(amount): return store([HEAD, f"2026-02-05,alpha,s,charge,{amount}"])
def status(st, *rows, project="alpha"):
    from ledger.budget import load_budgets, status as f
    return f(st, load_budgets([BH, *rows]), project, "2026-02")
def run(budget=None, project="alpha", rows=ROWS):
    with tempfile.TemporaryDirectory() as d:
        c = os.path.join(d, "c.csv"); open(c, "w").write("\n".join(rows) + "\n")
        args = ["report", c, "--project", project, "--month", "2026-02"]
        if budget is not None:
            b = os.path.join(d, "b.csv"); open(b, "w").write("\n".join([BH, *budget]) + "\n"); args += ["--budgets", b]
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            try: code = main(args)
            except SystemExit as e: code = e.code
        return code or 0, out.getvalue().strip().splitlines()

class Hidden(unittest.TestCase):
    def test_last_day_and_refund_total(self): self.assertEqual(monthly_total(store(), "alpha", "2026-02"), D("80.00"))
    def test_refund_by_service(self): self.assertEqual(by_service(store(), "alpha", "2026-02"), {"search": D("50.00"), "storage": D("30.00")})
    def test_ok(self): self.assertEqual(status(spend("79.99"), "alpha,100,"), "ok")
    def test_default_warning_at_80(self): self.assertEqual(status(spend("80"), "alpha,100,"), "warning")
    def test_custom_warn_at(self): self.assertEqual(status(spend("50"), "alpha,100,50"), "warning")
    def test_exact_limit_is_warning(self): self.assertEqual(status(spend("100"), "alpha,100,"), "warning")
    def test_over(self): self.assertEqual(status(spend("100.01"), "alpha,100,"), "over")
    def test_none(self): self.assertEqual(status(spend("5"), "beta,100,"), "none")
    def test_names_ignore_case(self): self.assertEqual(status(spend("90"), " ALPHA ,100,", project="Alpha"), "warning")
    def test_bad_limit(self):
        with self.assertRaisesRegex(ValueError, "^line 3:"): status(spend("1"), "beta,5,", "alpha,0,")
    def test_limit_not_a_number(self):
        with self.assertRaisesRegex(ValueError, "^line 2:"): status(spend("1"), "alpha,abc,")
    def test_duplicate(self):
        with self.assertRaisesRegex(ValueError, "^line 3:"): status(spend("1"), "alpha,5,", "Alpha,6,")
    def test_cli_unchanged(self): self.assertEqual(run(), (0, ["total: 80.00", "search: 50.00", "storage: 30.00"]))
    def test_cli_over(self):
        code, out = run(["alpha,64,"]); self.assertEqual((code, out[-1]), (2, "budget: over (125%)"))
    def test_cli_round_half_up(self):
        code, out = run(["alpha,200,"], rows=[HEAD, "2026-02-05,alpha,s,charge,25"]); self.assertEqual((code, out[-1]), (0, "budget: ok (13%)"))
    def test_cli_none(self):
        code, out = run(["beta,5,"]); self.assertEqual((code, out[-1]), (0, "budget: none"))
