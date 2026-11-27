# Verification Results

Executed locally on 2026-11-27.

## Automated tests
Command: `python -m pytest -q`

Result: **13 passed**.

Coverage includes:
- Public health endpoint.
- Mixed valid/invalid JSON dataset submission.
- Rejected-row details and validation messages.
- Duplicate transaction IDs across batches and within a dataset.
- Transaction create, list/filter, retrieve, delete, and not-found behavior.
- Analytics totals and regional/category grouping.
- CSV ingestion and row-level rejection for malformed numeric values.
- Missing, invalid, and valid bearer-token behavior.
- Core row validation and revenue calculation.

## Additional checks
- `python -m compileall -q app tests` completed successfully.
- FastAPI `/health` returned HTTP 200 with `{"status": "ok"}`.
- FastAPI `/openapi.json` returned HTTP 200.

## Environment used for verification
- Python 3.13 runtime in the build environment.
- FastAPI, Pydantic 2, SQLAlchemy 2, Pandas, pytest, and HTTPX were installed.

These are local verification results, not a claim that the service has been deployed or that a remote GitHub Actions workflow has run. Re-run the test command after extracting the ZIP in your own environment.
