# Operations Guide

## Local setup
1. Use Python 3.11 or newer.
2. Install dependencies: `python -m pip install -r requirements.txt`.
3. Copy `.env.example` to `.env` and set a long random `API_TOKEN`.
4. Set environment variables in your shell (or use a dotenv loader of your choice). The application intentionally does not load `.env` automatically.
5. Start: `uvicorn app.main:app --reload`.
6. Open `/docs`; call `/health` to verify service health.

## PowerShell configuration example
```powershell
$env:API_TOKEN = "replace-with-a-long-random-secret"
$env:DATABASE_URL = "sqlite:///./team_data.db"
uvicorn app.main:app --reload
```

## Authentication
Use the header `Authorization: Bearer <API_TOKEN>` for all `/api/v1` routes. `/health` and `/` are public. If `API_TOKEN` is unset, protected routes return HTTP 503 rather than silently running without authentication.

## Test
`python -m pytest -q`

Tests use a separate in-memory SQLite database and override the production database dependency. They do not modify your local database.

## GitHub submission
This project is intended to be run locally and pushed to GitHub for review. No Render hosting or live deployment is part of the current workflow. Before pushing, confirm that `.env`, database files, and real credentials are excluded by `.gitignore`.

## Troubleshooting
- `API_TOKEN is not configured`: set the environment variable before starting the server.
- `Address already in use`: stop the process using port 8000 or start Uvicorn with another port.
- Database schema changes: this learning project creates tables on startup; use Alembic migrations before evolving the database schema for a larger application.
- CSV request: send the raw CSV text with `Content-Type: text/csv`; do not send multipart form data.
