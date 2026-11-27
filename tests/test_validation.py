from app.services.validation import validate_row

BASE = {"transaction_id": "A-1", "transaction_date": "2026-01-01", "region": "North", "category": "Books", "quantity": 1, "unit_price": 5.0}


def test_validation_calculates_revenue_and_trims_text():
    clean, errors = validate_row({**BASE, "transaction_id": " A-1 ", "region": " North "}, set())
    assert errors == []
    assert clean["transaction_id"] == "A-1"
    assert clean["revenue"] == 5.0


def test_validation_rejects_bad_date_and_non_positive_values():
    clean, errors = validate_row({**BASE, "transaction_date": "yesterday", "quantity": 0, "unit_price": float("inf")}, set())
    assert clean is None
    assert any("ISO date" in error for error in errors)
    assert any("positive integer" in error for error in errors)
    assert any("finite number" in error for error in errors)


def test_validation_rejects_duplicate_within_same_dataset():
    seen = set()
    first, first_errors = validate_row(BASE, seen)
    second, second_errors = validate_row(BASE, seen)
    assert first is not None and first_errors == []
    assert second is None
    assert "duplicate transaction_id" in second_errors
