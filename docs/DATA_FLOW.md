# Data Flow

1. An authenticated client submits a JSON dataset to `POST /api/v1/datasets/` or sends CSV text to `POST /api/v1/datasets/csv`.
2. The API creates a dataset batch record.
3. The validation service checks each row for required fields, non-empty text, ISO dates, positive integer quantities, finite positive prices, and duplicate transaction IDs (including IDs already stored).
4. Valid rows are stored as transactions with calculated revenue (`quantity × unit_price`). Invalid rows are stored with their original content, row number, and validation messages.
5. The batch stores total, accepted, and rejected counts.
6. Clients can inspect batches/rejected rows, list/filter transactions, retrieve or delete a transaction, and request analytics.
7. The analytics service uses pandas to aggregate transaction count, quantity, and revenue by region and category.

## Integrity notes
- The database has a unique constraint on `transaction_id` as a final integrity guard.
- The shared bearer token is suitable only for a controlled learning demo; it is not per-user authorization.
- Use database migrations and PostgreSQL for a production evolution of this service.
