"""FastAPI backend for the Simple Expense Tracker (Vercel-ready)."""

from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

from app.logic import (
    ALLOWED_CATEGORIES,
    calculate_budget_status,
    calculate_category_totals,
    calculate_total,
    filter_expenses,
    format_currency,
    validate_expense,
)

BASE_DIR = Path(__file__).resolve().parent.parent
INDEX_HTML_PATH = BASE_DIR / "static" / "index.html"

app = FastAPI(title="Simple Expense Tracker", version="1.0.0")

# In-memory store pre-seeded with a few sample expenses
_state: dict[str, Any] = {
    "budget_limit": 500.0,
    "next_id": 4,
    "expenses": [
        {"id": 1, "title": "Groceries", "amount": 65.50, "category": "Food"},
        {"id": 2, "title": "Bus Pass", "amount": 25.00, "category": "Transport"},
        {"id": 3, "title": "Internet Bill", "amount": 45.00, "category": "Bills"},
    ],
}


class ExpenseCreate(BaseModel):
    title: str
    amount: float
    category: str


class BudgetUpdate(BaseModel):
    budget_limit: float


@app.get("/", response_class=HTMLResponse)
def read_root() -> HTMLResponse:
    """Serve the simple HTML frontend."""
    return HTMLResponse(content=INDEX_HTML_PATH.read_text(encoding="utf-8"))


@app.get("/api/health")
def health_check() -> dict[str, str]:
    """Health check endpoint for monitoring and CI/CD verification."""
    return {"status": "ok"}


@app.get("/api/expenses")
def list_expenses(
    category: str | None = Query(default=None),
    min_amount: float | None = Query(default=None),
    max_amount: float | None = Query(default=None),
) -> dict[str, Any]:
    """Return filtered expenses along with totals and budget status."""
    try:
        filtered = filter_expenses(
            _state["expenses"],
            category=category or None,
            min_amount=min_amount,
            max_amount=max_amount,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    all_total = calculate_total(_state["expenses"])
    filtered_total = calculate_total(filtered)
    budget = calculate_budget_status(all_total, _state["budget_limit"])

    return {
        "expenses": filtered,
        "filtered_total": filtered_total,
        "filtered_total_formatted": format_currency(filtered_total),
        "category_totals": calculate_category_totals(_state["expenses"]),
        "budget": budget,
        "categories": list(ALLOWED_CATEGORIES),
    }


@app.post("/api/expenses", status_code=201)
def create_expense(payload: ExpenseCreate) -> dict[str, Any]:
    """Validate and add a new expense."""
    try:
        validated = validate_expense(payload.title, payload.amount, payload.category)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    expense = {"id": _state["next_id"], **validated}
    _state["next_id"] += 1
    _state["expenses"].insert(0, expense)
    return expense


@app.delete("/api/expenses/{expense_id}")
def delete_expense(expense_id: int) -> dict[str, Any]:
    """Delete an expense by its ID."""
    for idx, item in enumerate(_state["expenses"]):
        if item["id"] == expense_id:
            removed = _state["expenses"].pop(idx)
            return {"deleted": removed}
    raise HTTPException(status_code=404, detail="Expense not found.")


@app.put("/api/budget")
def update_budget(payload: BudgetUpdate) -> dict[str, Any]:
    """Update the monthly budget limit."""
    if payload.budget_limit <= 0:
        raise HTTPException(status_code=400, detail="Budget limit must be greater than zero.")
    _state["budget_limit"] = round(float(payload.budget_limit), 2)
    total = calculate_total(_state["expenses"])
    return calculate_budget_status(total, _state["budget_limit"])
