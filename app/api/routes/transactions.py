from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import or_
from sqlalchemy.orm import Session
from app.core.security import require_api_token
from app.db.session import get_db
from app.models.entities import Transaction
from app.schemas.transactions import TransactionInput, TransactionRead, PaginatedTransactions

router = APIRouter(prefix="/api/v1/transactions", tags=["transactions"], dependencies=[Depends(require_api_token)])


@router.get("/", response_model=PaginatedTransactions)
def list_transactions(limit: int = Query(20, ge=1, le=100), offset: int = Query(0, ge=0),
                      region: str | None = None, category: str | None = None, search: str | None = None,
                      db: Session = Depends(get_db)):
    query = db.query(Transaction)
    if region:
        query = query.filter(Transaction.region.ilike(f"%{region}%"))
    if category:
        query = query.filter(Transaction.category.ilike(f"%{category}%"))
    if search:
        query = query.filter(or_(Transaction.transaction_id.ilike(f"%{search}%"), Transaction.region.ilike(f"%{search}%"), Transaction.category.ilike(f"%{search}%")))
    total = query.count()
    items = query.order_by(Transaction.id).offset(offset).limit(limit).all()
    return {"items": items, "total": total, "limit": limit, "offset": offset}


@router.get("/{transaction_pk}", response_model=TransactionRead)
def get_transaction(transaction_pk: int, db: Session = Depends(get_db)):
    item = db.get(Transaction, transaction_pk)
    if item is None:
        raise HTTPException(status_code=404, detail="Transaction not found")
    return item


@router.post("/", response_model=TransactionRead, status_code=201)
def create_transaction(payload: TransactionInput, db: Session = Depends(get_db)):
    if db.query(Transaction).filter_by(transaction_id=payload.transaction_id).first():
        raise HTTPException(status_code=409, detail="transaction_id already exists")
    item = Transaction(batch_id=None, **payload.model_dump(), revenue=round(payload.quantity * payload.unit_price, 2))
    # Standalone API-created records are assigned to an explicit system batch for traceability.
    from app.models.entities import DatasetBatch
    batch = DatasetBatch(source_name="single-record-api", total_rows=1, accepted_rows=1, rejected_rows=0)
    db.add(batch)
    db.flush()
    item.batch_id = batch.id
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


@router.delete("/{transaction_pk}", status_code=204)
def delete_transaction(transaction_pk: int, db: Session = Depends(get_db)):
    item = db.get(Transaction, transaction_pk)
    if item is None:
        raise HTTPException(status_code=404, detail="Transaction not found")
    db.delete(item)
    db.commit()
