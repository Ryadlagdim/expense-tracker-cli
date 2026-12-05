"""JSON-file persistence for expenses."""

import json
import os

from .models import Expense


class ExpenseStore:
    """Loads and saves expenses in a single JSON file."""

    def __init__(self, path):
        self.path = path
        self._expenses = None

    def _load(self):
        if self._expenses is None:
            if os.path.exists(self.path):
                with open(self.path, encoding="utf-8") as fh:
                    raw = json.load(fh)
                self._expenses = [Expense.from_dict(item) for item in raw]
            else:
                self._expenses = []
        return self._expenses

    def all(self):
        return list(self._load())

    def add(self, expense):
        self._load().append(expense)
        self._save()

    def _save(self):
        os.makedirs(os.path.dirname(os.path.abspath(self.path)), exist_ok=True)
        with open(self.path, "w", encoding="utf-8") as fh:
            json.dump([e.to_dict() for e in self._expenses], fh, indent=2)

    def total_cents(self, month=None):
        return sum(
            e.amount_cents for e in self._load() if month is None or e.month == month
        )

    def by_category(self, month=None):
        totals = {}
        for e in self._load():
            if month is None or e.month == month:
                totals[e.category] = totals.get(e.category, 0) + e.amount_cents
        return dict(sorted(totals.items(), key=lambda kv: kv[1], reverse=True))
