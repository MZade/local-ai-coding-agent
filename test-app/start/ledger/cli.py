import argparse
import sys

from ledger.parser import parse_entries
from ledger.report import by_service, monthly_total
from ledger.store import Store


def main(argv=None):
    parser = argparse.ArgumentParser(prog="ledger")
    commands = parser.add_subparsers(dest="command", required=True)
    report = commands.add_parser("report")
    report.add_argument("file")
    report.add_argument("--project", required=True)
    report.add_argument("--month", required=True)
    args = parser.parse_args(argv)

    with open(args.file, newline="") as source:
        store = Store(parse_entries(source))
    print(f"total: {monthly_total(store, args.project, args.month):.2f}")
    for service, amount in by_service(store, args.project, args.month).items():
        print(f"{service}: {amount:.2f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
