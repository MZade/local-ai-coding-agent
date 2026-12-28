# Ledger

Tracks what each project spends on services.

## Rules

- Input is CSV with the columns `date,project,service,kind,amount`. `kind` is `charge` or `refund`; amounts are always positive.
- A refund lowers every figure it is part of.
- Project names are compared without regard to upper or lower case or surrounding spaces.
- Amounts are `Decimal`, never `float`.
- A bad input row raises `ValueError` with a message that starts with `line N:`, where the header is line 1.

## Command

`python3 -m ledger.cli report costs.csv --project alpha --month 2026-02` prints the total and one line per service.

## Budgets (to do)

- New module `ledger/budget.py`.
- `load_budgets(lines)` reads CSV with the columns `project,limit,warn_at`. `warn_at` is a percentage; when it is empty it is 80. A limit that is not above zero, or a second row for the same project, is a bad input row.
- `status(store, budgets, project, month)` returns one of these words:
  - `none`: the project has no budget
  - `over`: the month's total is above the limit
  - `warning`: the total is at or above `warn_at` percent of the limit, but not above the limit
  - `ok`: anything else
- `report` gets an option `--budgets FILE`. It adds a last line `budget: <status> (<used>%)`, where `<used>` is the total as a percentage of the limit, rounded half up to a whole number. For `none` the line is just `budget: none`.
- The command's exit code is 2 when the status is `over`, otherwise 0. Without `--budgets` nothing changes.
