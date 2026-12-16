# Simple Expense Tracker (SC&D Lab Assignment 4)

A minimal full-stack **Expense Tracker** built with **FastAPI** (backend) and plain **HTML/CSS/JS** (frontend), complete with unit & API tests, a GitHub Actions CI/CD pipeline (`lint → test → build → deploy`), and live **Vercel** deployment.

## Project Structure

- `app/logic.py` — 6 core business logic functions (including refactored `filter_expenses`)
- `api/index.py` — FastAPI backend serving both the HTML UI and JSON API
- `static/index.html` — Simple single-file HTML/CSS/JS frontend
- `tests/test_data.py` — Reusable test data
- `tests/test_logic.py` — Unit tests for all 6 functions (normal, edge, and invalid cases)
- `tests/test_api.py` — FastAPI endpoint tests
- `.github/workflows/ci-cd.yml` — Optimized CI/CD pipeline (pip caching + parallel test jobs)
- `vercel.json` — Vercel Python deployment configuration
- `Deployment_URL.txt` — Live deployed application URL

## Run Locally

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
uvicorn api.index:app --reload
```

## Run Lint & Tests

```bash
ruff check .
pytest -v
```
