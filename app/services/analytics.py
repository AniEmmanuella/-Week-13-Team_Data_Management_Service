"""Analytics calculations using pandas."""
import pandas as pd
from sqlalchemy.orm import Session
from app.models.entities import Transaction


def build_summary(db: Session) -> dict:
    rows = db.query(Transaction).all()
    columns = ["region", "category", "quantity", "revenue"]
    frame = pd.DataFrame([{"region": r.region, "category": r.category, "quantity": r.quantity, "revenue": r.revenue} for r in rows], columns=columns)
    if frame.empty:
        return {"transaction_count": 0, "total_revenue": 0.0, "by_region": [], "by_category": []}
    by_region = frame.groupby("region", as_index=False).agg(transaction_count=("region", "size"), quantity=("quantity", "sum"), revenue=("revenue", "sum"))
    by_category = frame.groupby("category", as_index=False).agg(transaction_count=("category", "size"), quantity=("quantity", "sum"), revenue=("revenue", "sum"))
    return {"transaction_count": int(len(frame)), "total_revenue": round(float(frame["revenue"].sum()), 2),
            "by_region": by_region.round({"revenue": 2}).to_dict(orient="records"),
            "by_category": by_category.round({"revenue": 2}).to_dict(orient="records")}
