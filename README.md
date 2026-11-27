# Project 13 — Team Data Management Service

A modular FastAPI backend for submitting transaction datasets, validating records, storing accepted transactions, retaining rejected-row audit details, and generating analytics.

> **Project brief status:** proposed; obtain mentor/program approval before reporting it as approved. See `docs/PROJECT_BRIEF.md`.

## Features
- JSON and raw CSV dataset submission.
- Row-level validation with accepted/rejected counts and error details.
- Duplicate transaction ID protection across dataset submissions.
- SQLAlchemy persistence (SQLite by default).
- Transaction create, read, delete, pagination, and region/category/search filters.
- Pandas analytics by region and category.
- Bearer-token protection for API routes.
- Automated tests and GitHub Actions CI.

## Quick start (Windows PowerShell)
```powershell
python -m pip install -r requirements.txt
Copy-Item .env.example .env
$env:API_TOKEN = "replace-with-a-long-random-secret"
$env:DATABASE_URL = "sqlite:///./team_data.db"
uvicorn app.main:app --reload
```
Open `http://127.0.0.1:8000/docs`. Health check: `http://127.0.0.1:8000/health`.

The application reads environment variables directly and does not automatically load `.env`. The `.env.example` file documents the required settings. Never commit a real `.env` file or token.

## Authentication
All `/api/v1` routes require `Authorization: Bearer <API_TOKEN>`. The root and health endpoints are public. If the token is not configured, protected endpoints return HTTP 503.

## Main endpoints
| Method | Path | Purpose |
|---|---|---|
| GET | `/health` | Public health check |
| GET | `/` | Service information |
| POST | `/api/v1/datasets/` | Submit JSON records |
| POST | `/api/v1/datasets/csv` | Submit raw CSV (`Content-Type: text/csv`) |
| GET | `/api/v1/datasets/` | List processing batches |
| GET | `/api/v1/datasets/{batch_id}/rejected` | Inspect rejected rows and reasons |
| POST | `/api/v1/transactions/` | Create one transaction |
| GET | `/api/v1/transactions/` | List/filter/paginate transactions |
| GET | `/api/v1/transactions/{transaction_pk}` | Retrieve one transaction |
| DELETE | `/api/v1/transactions/{transaction_pk}` | Delete one transaction |
| GET | `/api/v1/analytics/summary` | Overall, regional, and category summaries |

## Dataset schema
Each record requires `transaction_id`, `transaction_date` (`YYYY-MM-DD`), `region`, `category`, `quantity` (positive integer), and `unit_price` (finite positive number). Revenue is calculated by the service as quantity multiplied by unit price and rounded to two decimal places.

Example JSON request:
```json
{
  "source_name": "sales-january",
  "records": [
    {
      "transaction_id": "TX-1001",
      "transaction_date": "2026-01-05",
      "region": "North",
      "category": "Electronics",
      "quantity": 2,
      "unit_price": 150.0
    }
  ]
}
```

For CSV, send the file contents as the raw HTTP request body, with `Content-Type: text/csv`. A sample is available at `data/sample_transactions.csv`.

## Tests
```powershell
python -m pytest -q
```
Tests use an isolated in-memory database. They cover health, mixed valid/invalid submissions, duplicate IDs across batches, transaction operations and filtering, analytics, and CSV ingestion.

## Project structure
```text
app/
  api/routes/       # HTTP endpoints
  core/             # settings and authentication
  db/               # SQLAlchemy base and session
  models/           # database entities
  schemas/          # Pydantic request/response models
  services/         # validation and analytics logic
tests/               # automated tests
docs/                # project brief, AI plan, data flow
data/                # synthetic sample CSV
.github/workflows/   # CI
```

## Scope and limitations
This submission is prepared for local execution, source control, and GitHub-based review. No hosting or live deployment is included in this workflow. The shared bearer token is a learning-project authentication mechanism, not a full multi-user identity system. Before real production use, add migrations, per-user authorization, rate limiting, monitoring, backups, and HTTPS.

## GitHub submission checklist
- [ ] Obtain approval for `docs/PROJECT_BRIEF.md`.
- [ ] Create the GitHub repository and push the project source.
- [ ] Keep `.env`, database files, and real secrets out of Git.
- [ ] Run tests locally and retain CI evidence from GitHub Actions.
- [ ] Record actual AI interactions in `AI_USAGE_LOG.md`.
- [ ] Demonstrate dataset submission, rejected-row inspection, transaction retrieval, and analytics locally.
