# API Mastery Starter

Opinionated starter scaffold for the **API Mastery in Python** course.
Includes a basic Requests client, retry/backoff, tests, linting, CI, and examples.

## Quick Start

```bash
# 1) Create and activate a virtual environment
python -m venv .venv
# Linux/macOS
source .venv/bin/activate
# Windows (PowerShell)
# .venv\Scripts\Activate.ps1

# 2) Upgrade pip and install deps
python -m pip install --upgrade pip
pip install -r requirements.txt

# 3) Install pre-commit hooks (optional but recommended)
pre-commit install

# 4) Copy env template and set your values
cp .env.example .env  # on Windows use: copy .env.example .env

# 5) Run tests
pytest -q

# 6) Try the example
python examples/first_get.py
```

## Layout

```text
src/
  api_mastery/
    clients/       # API client modules
    models/        # Pydantic models
    services/      # orchestration/business logic
    utils/         # helpers (retry, logging)
  tests/
  examples/
```

## Notes
- Keep secrets in `.env`. Never commit `.env`.
- Run `ruff` and `black` before commits; CI enforces them.
