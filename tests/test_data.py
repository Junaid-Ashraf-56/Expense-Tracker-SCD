"""Reusable test data fixtures for unit and API tests."""

SAMPLE_EXPENSES = [
    {"id": 1, "title": "Lunch", "amount": 12.50, "category": "Food"},
    {"id": 2, "title": "Uber Ride", "amount": 18.00, "category": "Transport"},
    {"id": 3, "title": "Electricity Bill", "amount": 95.75, "category": "Bills"},
    {"id": 4, "title": "Coffee", "amount": 4.25, "category": "Food"},
    {"id": 5, "title": "Headphones", "amount": 60.00, "category": "Shopping"},
]

SINGLE_EXPENSE = [
    {"id": 1, "title": "Notebook", "amount": 5.00, "category": "Other"},
]

EMPTY_EXPENSES: list[dict] = []
