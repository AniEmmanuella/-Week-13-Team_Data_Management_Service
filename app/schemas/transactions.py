from datetime import date
from pydantic import BaseModel, ConfigDict, Field, field_validator


class TransactionInput(BaseModel):
    transaction_id: str = Field(min_length=1, max_length=100)
    transaction_date: date
    region: str = Field(min_length=1, max_length=100)
    category: str = Field(min_length=1, max_length=100)
    quantity: int = Field(gt=0)
    unit_price: float = Field(gt=0, allow_inf_nan=False)

    @field_validator("transaction_id", "region", "category")
    @classmethod
    def strip_text(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("must not be blank")
        return value


class TransactionRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    transaction_id: str
    transaction_date: date
    region: str
    category: str
    quantity: int
    unit_price: float
    revenue: float
    batch_id: int


class DatasetSubmission(BaseModel):
    source_name: str = Field(default="api-submission", min_length=1, max_length=255)
    records: list[dict] = Field(min_length=1, max_length=5000)


class BatchRead(BaseModel):
    id: int
    source_name: str
    total_rows: int
    accepted_rows: int
    rejected_rows: int


class RejectedRead(BaseModel):
    id: int
    batch_id: int
    row_number: int
    raw_data: str
    errors: str


class PaginatedTransactions(BaseModel):
    items: list[TransactionRead]
    total: int
    limit: int
    offset: int
