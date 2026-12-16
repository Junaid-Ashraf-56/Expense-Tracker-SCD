"""Unit tests for all 6 core functions in app.logic (normal, edge, and invalid cases)."""

import math

import pytest

from app.logic import (
    calculate_budget_status,
    calculate_category_totals,
    calculate_total,
    filter_expenses,
    format_currency,
    validate_expense,
)
from tests.test_data import EMPTY_EXPENSES, SAMPLE_EXPENSES, SINGLE_EXPENSE


# 1. validate_expense
class TestValidateExpense:
    def test_normal_valid_expense(self):
        result = validate_expense("  Dinner  ", 24.999, "Food")
        assert result == {"title": "Dinner", "amount": 25.0, "category": "Food"}

    def test_edge_max_title_length_and_small_amount(self):
        title = "A" * 100
        result = validate_expense(title, 0.01, "Other")
        assert result == {"title": title, "amount": 0.01, "category": "Other"}

    @pytest.mark.parametrize(
        "title,amount,category",
        [
            ("", 10.0, "Food"),
            ("   ", 10.0, "Food"),
            ("A" * 101, 10.0, "Food"),
            ("Lunch", 0, "Food"),
            ("Lunch", -5.0, "Food"),
            ("Lunch", math.inf, "Food"),
            ("Lunch", math.nan, "Food"),
            ("Lunch", True, "Food"),
            ("Lunch", 10.0, "InvalidCategory"),
        ],
    )
    def test_invalid_inputs_raise_value_error(self, title, amount, category):
        with pytest.raises(ValueError):
            validate_expense(title, amount, category)


# 2. calculate_total
class TestCalculateTotal:
    def test_normal_sample_expenses(self):
        assert calculate_total(SAMPLE_EXPENSES) == 190.50

    def test_edge_empty_and_single_list(self):
        assert calculate_total(EMPTY_EXPENSES) == 0.0
        assert calculate_total(SINGLE_EXPENSE) == 5.0

    def test_invalid_inputs(self):
        with pytest.raises(ValueError):
            calculate_total("not-a-list")  # type: ignore[arg-type]
        with pytest.raises(ValueError):
            calculate_total([{"title": "Missing amount"}])
        with pytest.raises(ValueError):
            calculate_total([{"amount": -10}])


# 3. calculate_category_totals
class TestCalculateCategoryTotals:
    def test_normal_grouping(self):
        totals = calculate_category_totals(SAMPLE_EXPENSES)
        assert totals == {
            "Food": 16.75,
            "Transport": 18.00,
            "Bills": 95.75,
            "Shopping": 60.00,
        }

    def test_edge_empty_list(self):
        assert calculate_category_totals(EMPTY_EXPENSES) == {}

    def test_invalid_inputs(self):
        with pytest.raises(ValueError):
            calculate_category_totals(None)  # type: ignore[arg-type]
        with pytest.raises(ValueError):
            calculate_category_totals([{"category": "Food"}])
        with pytest.raises(ValueError):
            calculate_category_totals([{"category": "Food", "amount": -2}])


# 4. filter_expenses (refactored function)
class TestFilterExpenses:
    def test_normal_filter_by_category_and_range(self):
        food = filter_expenses(SAMPLE_EXPENSES, category="Food")
        assert len(food) == 2

        mid_range = filter_expenses(SAMPLE_EXPENSES, min_amount=10, max_amount=60)
        assert [e["title"] for e in mid_range] == ["Lunch", "Uber Ride", "Headphones"]

    def test_edge_no_filters_and_exact_boundary(self):
        assert len(filter_expenses(SAMPLE_EXPENSES)) == len(SAMPLE_EXPENSES)
        exact = filter_expenses(SAMPLE_EXPENSES, min_amount=18.0, max_amount=18.0)
        assert [e["title"] for e in exact] == ["Uber Ride"]
        assert filter_expenses(EMPTY_EXPENSES, category="Food") == []

    def test_invalid_filter_arguments(self):
        with pytest.raises(ValueError):
            filter_expenses("invalid")  # type: ignore[arg-type]
        with pytest.raises(ValueError):
            filter_expenses(SAMPLE_EXPENSES, category="Unknown")
        with pytest.raises(ValueError):
            filter_expenses(SAMPLE_EXPENSES, min_amount=-1)
        with pytest.raises(ValueError):
            filter_expenses(SAMPLE_EXPENSES, min_amount=50, max_amount=10)


# 5. calculate_budget_status
class TestCalculateBudgetStatus:
    def test_normal_healthy_status(self):
        status = calculate_budget_status(200, 500)
        assert status["remaining"] == 300.0
        assert status["percent_used"] == 40.0
        assert status["status"] == "healthy"

    def test_edge_warning_and_exceeded_thresholds(self):
        warning = calculate_budget_status(400, 500)
        assert warning["percent_used"] == 80.0
        assert warning["status"] == "warning"

        exact = calculate_budget_status(500, 500)
        assert exact["remaining"] == 0.0
        assert exact["status"] == "warning"

        exceeded = calculate_budget_status(550, 500)
        assert exceeded["remaining"] == -50.0
        assert exceeded["status"] == "exceeded"

    def test_invalid_budget_inputs(self):
        with pytest.raises(ValueError):
            calculate_budget_status(-10, 500)
        with pytest.raises(ValueError):
            calculate_budget_status(100, 0)
        with pytest.raises(ValueError):
            calculate_budget_status(100, -50)


# 6. format_currency
class TestFormatCurrency:
    def test_normal_currencies(self):
        assert format_currency(1250.5, "USD") == "$1,250.50"
        assert format_currency(3500, "pkr") == "Rs. 3,500.00"
        assert format_currency(99.9, "EUR") == "€99.90"

    def test_edge_zero_and_negative(self):
        assert format_currency(0, "USD") == "$0.00"
        assert format_currency(-42.1, "GBP") == "-£42.10"

    def test_invalid_currency_or_amount(self):
        with pytest.raises(ValueError):
            format_currency(100, "JPY")
        with pytest.raises(ValueError):
            format_currency(math.nan, "USD")
        with pytest.raises(ValueError):
            format_currency(True, "USD")
