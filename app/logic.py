"""Core business logic for the Simple Expense Tracker."""

import math
from typing import Any

ALLOWED_CATEGORIES = ("Food", "Transport", "Bills", "Shopping", "Other")
CURRENCY_SYMBOLS = {
    "USD": "$",
    "PKR": "Rs. ",
    "EUR": "€",
    "GBP": "£",
}


def validate_expense(title: str, amount: float, category: str) -> dict[str, Any]:
    """Validate and normalize expense fields.

    Raises ValueError if any field is invalid.
    """
    if not isinstance(title, str) or not title.strip():
        raise ValueError("Title must be a non-empty string.")
    cleaned_title = title.strip()
    if len(cleaned_title) > 100:
        raise ValueError("Title must be 100 characters or fewer.")

    if isinstance(amount, bool) or not isinstance(amount, (int, float)):
        raise ValueError("Amount must be a number.")
    if not math.isfinite(amount) or amount <= 0:
        raise ValueError("Amount must be a finite number greater than zero.")

    if not isinstance(category, str) or category not in ALLOWED_CATEGORIES:
        raise ValueError(f"Category must be one of: {', '.join(ALLOWED_CATEGORIES)}.")

    return {
        "title": cleaned_title,
        "amount": round(float(amount), 2),
        "category": category,
    }


def calculate_total(expenses: list[dict[str, Any]]) -> float:
    """Return the rounded sum of all expense amounts."""
    if not isinstance(expenses, list):
        raise ValueError("Expenses must be a list.")

    total = 0.0
    for item in expenses:
        if not isinstance(item, dict) or "amount" not in item:
            raise ValueError("Each expense must be a dictionary with an 'amount' key.")
        amount = item["amount"]
        if isinstance(amount, bool) or not isinstance(amount, (int, float)) or amount < 0:
            raise ValueError("Each expense amount must be a non-negative number.")
        total += float(amount)
    return round(total, 2)


def calculate_category_totals(expenses: list[dict[str, Any]]) -> dict[str, float]:
    """Group expenses by category and return total spent per category."""
    if not isinstance(expenses, list):
        raise ValueError("Expenses must be a list.")

    totals: dict[str, float] = {}
    for item in expenses:
        if not isinstance(item, dict) or "category" not in item or "amount" not in item:
            raise ValueError("Each expense must contain 'category' and 'amount'.")
        amount = item["amount"]
        if isinstance(amount, bool) or not isinstance(amount, (int, float)) or amount < 0:
            raise ValueError("Expense amount must be a non-negative number.")
        category = str(item["category"])
        totals[category] = round(totals.get(category, 0.0) + float(amount), 2)
    return totals


def filter_expenses(
    expenses: list[dict[str, Any]],
    category: str | None = None,
    min_amount: float | None = None,
    max_amount: float | None = None,
) -> list[dict[str, Any]]:
    """Filter expenses by category and optional min/max amount bounds.

    Refactored for stronger input validation, error handling, and readability.
    """
    if not isinstance(expenses, list):
        raise ValueError("Expenses must be a list.")

    if category is not None and category not in ALLOWED_CATEGORIES:
        raise ValueError(f"Category must be one of: {', '.join(ALLOWED_CATEGORIES)}.")

    for label, bound in (("min_amount", min_amount), ("max_amount", max_amount)):
        if bound is not None:
            if isinstance(bound, bool) or not isinstance(bound, (int, float)) or not math.isfinite(bound):
                raise ValueError(f"{label} must be a finite number.")
            if bound < 0:
                raise ValueError(f"{label} must be non-negative.")

    if min_amount is not None and max_amount is not None and min_amount > max_amount:
        raise ValueError("min_amount cannot be greater than max_amount.")

    def _matches(item: dict[str, Any]) -> bool:
        amount = item.get("amount", 0)
        if category is not None and item.get("category") != category:
            return False
        if min_amount is not None and amount < min_amount:
            return False
        if max_amount is not None and amount > max_amount:
            return False
        return True

    return [item for item in expenses if _matches(item)]


def calculate_budget_status(total_spent: float, budget_limit: float) -> dict[str, Any]:
    """Compute remaining budget, percentage used, and health status."""
    if isinstance(total_spent, bool) or not isinstance(total_spent, (int, float)) or total_spent < 0:
        raise ValueError("Total spent must be a non-negative number.")
    if isinstance(budget_limit, bool) or not isinstance(budget_limit, (int, float)) or budget_limit <= 0:
        raise ValueError("Budget limit must be greater than zero.")

    remaining = round(float(budget_limit) - float(total_spent), 2)
    percent_used = round((float(total_spent) / float(budget_limit)) * 100, 1)

    if percent_used > 100:
        status = "exceeded"
    elif percent_used >= 80:
        status = "warning"
    else:
        status = "healthy"

    return {
        "total_spent": round(float(total_spent), 2),
        "budget_limit": round(float(budget_limit), 2),
        "remaining": remaining,
        "percent_used": percent_used,
        "status": status,
    }


def format_currency(amount: float, currency: str = "USD") -> str:
    """Format a numeric amount with a supported currency symbol."""
    if isinstance(amount, bool) or not isinstance(amount, (int, float)) or not math.isfinite(amount):
        raise ValueError("Amount must be a finite number.")
    code = currency.upper() if isinstance(currency, str) else ""
    if code not in CURRENCY_SYMBOLS:
        raise ValueError(f"Unsupported currency: {currency}")

    symbol = CURRENCY_SYMBOLS[code]
    sign = "-" if amount < 0 else ""
    return f"{sign}{symbol}{abs(amount):,.2f}"
