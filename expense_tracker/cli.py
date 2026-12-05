"""Command-line interface: add, list, summary."""

import argparse
import os
import sys

from .models import Expense, parse_amount
from .storage import ExpenseStore

DEFAULT_STORE = os.path.join(os.path.expanduser("~"), ".expenses.json")


def build_parser():
    parser = argparse.ArgumentParser(
        prog="expense-tracker",
        description="Track personal expenses from the command line.",
    )
    parser.add_argument(
        "--store", default=DEFAULT_STORE, help="path to the JSON store file"
    )
    sub = parser.add_subparsers(dest="command", required=True)

    add = sub.add_parser("add", help="record a new expense")
    add.add_argument("amount", help="amount, e.g. 12.50")
    add.add_argument("category", help="e.g. food, transport")
    add.add_argument("-d", "--description", default="", help="what was it for?")
    add.add_argument("--date", help="YYYY-MM-DD (defaults to today)")

    ls = sub.add_parser("list", help="list recorded expenses")
    ls.add_argument("--month", help="only this month, YYYY-MM")

    summary = sub.add_parser("summary", help="totals by category")
    summary.add_argument("--month", help="only this month, YYYY-MM")
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    store = ExpenseStore(args.store)

    if args.command == "add":
        try:
            expense = Expense(
                amount_cents=parse_amount(args.amount),
                category=args.category.strip().lower(),
                description=args.description,
                **({"date": args.date} if args.date else {}),
            )
        except ValueError as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 2
        store.add(expense)
        print(f"added {expense.amount:.2f} to {expense.category} on {expense.date}")
        return 0

    if args.command == "list":
        expenses = store.all()
        if args.month:
            expenses = [e for e in expenses if e.month == args.month]
        if not expenses:
            print("no expenses recorded")
            return 0
        for e in expenses:
            print(f"{e.date}  {e.category:<12} {e.amount:>8.2f}  {e.description}")
        return 0

    if args.command == "summary":
        month = args.month
        label = month or "all time"
        print(f"Total ({label}): {store.total_cents(month) / 100:.2f}")
        for category, cents in store.by_category(month).items():
            print(f"  {category:<12} {cents / 100:>10.2f}")
        return 0

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
