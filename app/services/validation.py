"""Row-level validation shared by JSON and CSV dataset submissions."""
from datetime import date
import math

REQUIRED = ("transaction_id", "transaction_date", "region", "category", "quantity", "unit_price")


def validate_row(raw: dict, seen_ids: set[str]) -> tuple[dict | None, list[str]]:
    errors: list[str] = []
    if not isinstance(raw, dict):
        return None, ["row must be an object"]
    missing = [field for field in REQUIRED if field not in raw]
    if missing:
        errors.append("missing required fields: " + ", ".join(missing))
    txid = str(raw.get("transaction_id", "")).strip()
    region = str(raw.get("region", "")).strip()
    category = str(raw.get("category", "")).strip()
    if "transaction_id" in raw and not txid:
        errors.append("transaction_id must not be blank")
    if txid and txid in seen_ids:
        errors.append("duplicate transaction_id")
    if "region" in raw and not region:
        errors.append("region must not be blank")
    if "category" in raw and not category:
        errors.append("category must not be blank")
    try:
        tx_date = date.fromisoformat(str(raw.get("transaction_date", "")))
    except (TypeError, ValueError):
        tx_date = None
        if "transaction_date" in raw:
            errors.append("transaction_date must be a valid ISO date (YYYY-MM-DD)")
    quantity = raw.get("quantity")
    if isinstance(quantity, bool) or not isinstance(quantity, int) or quantity <= 0:
        errors.append("quantity must be a positive integer")
    price = raw.get("unit_price")
    if isinstance(price, bool) or not isinstance(price, (int, float)) or not math.isfinite(price) or price <= 0:
        errors.append("unit_price must be a finite number greater than zero")
    if errors:
        return None, errors
    seen_ids.add(txid)
    price = float(price)
    return {"transaction_id": txid, "transaction_date": tx_date, "region": region, "category": category,
            "quantity": quantity, "unit_price": price, "revenue": round(quantity * price, 2)}, []
