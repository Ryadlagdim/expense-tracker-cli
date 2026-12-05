"""Domain model for a single expense."""

from dataclasses import dataclass, field
from datetime import date


@dataclass
class Expense:
    """One expense entry.

    amount is stored as integer cents to avoid floating-point drift.
    """

    amount_cents: int
    category: str
    description: str
    date: str = field(default_factory=lambda: date.today().isoformat())

    def __post_init__(self):
        if self.amount_cents <= 0:
            raise ValueError("amount must be positive")
        if not self.category.strip():
            raise ValueError("category must not be empty")
        # Validate the date string early.
        date.fromisoformat(self.date)

    @property
    def amount(self):
        return self.amount_cents / 100

    @property
    def month(self):
        """The YYYY-MM bucket this expense belongs to."""
        return self.date[:7]

    def to_dict(self):
        return {
            "amount_cents": self.amount_cents,
            "category": self.category,
            "description": self.description,
            "date": self.date,
        }

    @classmethod
    def from_dict(cls, data):
        return cls(
            amount_cents=int(data["amount_cents"]),
            category=data["category"],
            description=data.get("description", ""),
            date=data.get("date", date.today().isoformat()),
        )


def parse_amount(text):
    """Parse '12.50' into 1250 cents, rejecting bad input."""
    try:
        cents = round(float(text) * 100)
    except (TypeError, ValueError):
        raise ValueError(f"invalid amount: {text!r}")
    if cents <= 0:
        raise ValueError("amount must be positive")
    return cents
