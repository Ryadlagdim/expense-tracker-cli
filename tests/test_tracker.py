import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from expense_tracker.cli import main
from expense_tracker.models import Expense, parse_amount
from expense_tracker.storage import ExpenseStore


class ModelTests(unittest.TestCase):
    def test_parse_amount(self):
        self.assertEqual(parse_amount("12.50"), 1250)
        self.assertEqual(parse_amount("0.1"), 10)

    def test_parse_amount_rejects_bad_input(self):
        for bad in ("abc", "-5", "0"):
            with self.assertRaises(ValueError):
                parse_amount(bad)

    def test_expense_validation(self):
        with self.assertRaises(ValueError):
            Expense(amount_cents=0, category="food", description="")
        with self.assertRaises(ValueError):
            Expense(amount_cents=100, category=" ", description="")
        with self.assertRaises(ValueError):
            Expense(amount_cents=100, category="food", description="", date="not-a-date")

    def test_month_bucket(self):
        e = Expense(amount_cents=100, category="food", description="", date="2026-03-15")
        self.assertEqual(e.month, "2026-03")


class StoreTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.store = ExpenseStore(os.path.join(self.tmp.name, "data.json"))

    def tearDown(self):
        self.tmp.cleanup()

    def test_add_and_reload(self):
        self.store.add(Expense(500, "food", "lunch", "2026-03-01"))
        fresh = ExpenseStore(self.store.path)
        self.assertEqual(len(fresh.all()), 1)
        self.assertEqual(fresh.all()[0].description, "lunch")

    def test_totals_and_categories(self):
        self.store.add(Expense(500, "food", "a", "2026-03-01"))
        self.store.add(Expense(250, "food", "b", "2026-03-02"))
        self.store.add(Expense(900, "transport", "c", "2026-04-01"))
        self.assertEqual(self.store.total_cents(), 1650)
        self.assertEqual(self.store.total_cents("2026-03"), 750)
        self.assertEqual(self.store.by_category(), {"transport": 900, "food": 750})


class CliTests(unittest.TestCase):
    def test_end_to_end(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "data.json")
            self.assertEqual(
                main(["--store", path, "add", "9.99", "books", "-d", "novel"]), 0
            )
            self.assertEqual(
                main(["--store", path, "add", "bad", "books"]), 2
            )
            self.assertEqual(main(["--store", path, "list"]), 0)
            self.assertEqual(main(["--store", path, "summary"]), 0)
            store = ExpenseStore(path)
            self.assertEqual(store.total_cents(), 999)


if __name__ == "__main__":
    unittest.main(verbosity=2)
