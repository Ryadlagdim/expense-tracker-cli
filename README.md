# Expense Tracker CLI

A small command-line expense tracker in pure Python (standard library only), with a clean module layout and a full unit-test suite.

## Screenshots

![CLI session](screenshots/cli.png)

_Captured from a real run of the CLI._

## Features

- Record expenses with amount, category, description and date
- Amounts stored as integer cents: no floating-point rounding bugs
- List expenses, filter by month
- Monthly and all-time summaries with per-category totals
- Data saved as human-readable JSON (`~/.expenses.json` by default)

## Usage

```bash
python expense-tracker add 12.50 food -d "lunch with friends"
python expense-tracker add 30 transport --date 2026-01-14
python expense-tracker list --month 2026-01
python expense-tracker summary
```

`python -m expense_tracker ...` works too, and on Linux/macOS you can run `./expense-tracker ...`.

Example summary output:

```
Total (2026-01): 42.50
  food            12.50
  transport       30.00
```

## Project structure

```
expense_tracker/
├── models.py     # Expense dataclass + amount parsing
├── storage.py    # JSON persistence (ExpenseStore)
└── cli.py        # argparse command-line interface
tests/
└── test_tracker.py
```

## Tests

```bash
python tests/test_tracker.py
```

Covers model validation, amount parsing, persistence round-trips, monthly totals and an end-to-end CLI run.
