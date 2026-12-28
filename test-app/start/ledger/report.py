import calendar
from datetime import date
from decimal import Decimal


def month_days(month):
    """First and last day of a month given as YYYY-MM."""
    year, number = (int(part) for part in month.split("-"))
    return date(year, number, 1), date(year, number, calendar.monthrange(year, number)[1])


def monthly_total(store, project, month):
    first, last = month_days(month)
    total = Decimal("0")
    for entry in store.between(project, first, last):
        total += entry.amount
    return total


def by_service(store, project, month):
    first, last = month_days(month)
    totals = {}
    for entry in store.between(project, first, last):
        totals[entry.service] = totals.get(entry.service, Decimal("0")) + entry.amount
    return dict(sorted(totals.items()))
