import csv
import io
import json
from fastapi import APIRouter, Body, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.security import require_api_token
from app.db.session import get_db
from app.models.entities import DatasetBatch, RejectedRecord, Transaction
from app.schemas.transactions import DatasetSubmission, BatchRead, RejectedRead
from app.services.validation import validate_row

router = APIRouter(prefix="/api/v1/datasets", tags=["datasets"], dependencies=[Depends(require_api_token)])


def process_rows(rows: list[dict], source_name: str, db: Session):
    batch = DatasetBatch(source_name=source_name, total_rows=len(rows))
    db.add(batch)
    db.flush()
    seen = {value for (value,) in db.query(Transaction.transaction_id).all()}
    for row_number, raw in enumerate(rows, start=1):
        clean, errors = validate_row(raw, seen)
        if errors:
            db.add(RejectedRecord(batch_id=batch.id, row_number=row_number,
                                  raw_data=json.dumps(raw, default=str), errors="; ".join(errors)))
        else:
            db.add(Transaction(batch_id=batch.id, **clean))
            batch.accepted_rows += 1
    batch.rejected_rows = batch.total_rows - batch.accepted_rows
    db.commit()
    db.refresh(batch)
    return batch


@router.post("/", response_model=BatchRead, status_code=201)
def submit_dataset(payload: DatasetSubmission, db: Session = Depends(get_db)):
    return process_rows(payload.records, payload.source_name, db)


@router.post("/csv", response_model=BatchRead, status_code=201)
def submit_csv(csv_text: str = Body(media_type="text/csv"), source_name: str = "csv-upload", db: Session = Depends(get_db)):
    try:
        reader = csv.DictReader(io.StringIO(csv_text))
        if not reader.fieldnames:
            raise ValueError("CSV must contain a header row")
        rows = list(reader)
        if not rows:
            raise ValueError("CSV must contain at least one data row")
        for row in rows:
            if "quantity" in row:
                try:
                    row["quantity"] = int(row["quantity"].strip())
                except (TypeError, ValueError):
                    row["quantity"] = row["quantity"]  # row-level validation will reject it
            if "unit_price" in row:
                try:
                    row["unit_price"] = float(row["unit_price"].strip())
                except (TypeError, ValueError):
                    row["unit_price"] = row["unit_price"]  # row-level validation will reject it
    except (csv.Error, ValueError) as exc:
        raise HTTPException(status_code=422, detail=f"Invalid CSV: {exc}") from exc
    return process_rows(rows, source_name, db)


@router.get("/", response_model=list[BatchRead])
def list_batches(limit: int = 20, offset: int = 0, db: Session = Depends(get_db)):
    if not 1 <= limit <= 100 or offset < 0:
        raise HTTPException(status_code=422, detail="limit must be 1-100 and offset must be non-negative")
    return db.query(DatasetBatch).order_by(DatasetBatch.id.desc()).offset(offset).limit(limit).all()


@router.get("/{batch_id}/rejected", response_model=list[RejectedRead])
def rejected_rows(batch_id: int, db: Session = Depends(get_db)):
    if db.get(DatasetBatch, batch_id) is None:
        raise HTTPException(status_code=404, detail="Dataset batch not found")
    return db.query(RejectedRecord).filter_by(batch_id=batch_id).order_by(RejectedRecord.row_number).all()
