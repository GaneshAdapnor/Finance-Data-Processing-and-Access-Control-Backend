import uuid
from datetime import date as Date
from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, Field, field_validator

from app.models.financial_record import RecordType


class RecordCreate(BaseModel):
    amount: Decimal = Field(gt=0, decimal_places=2)
    type: RecordType
    category: str = Field(min_length=1, max_length=100)
    date: Date
    notes: str | None = Field(default=None, max_length=1000)

    @field_validator("category")
    @classmethod
    def category_stripped(cls, v: str) -> str:
        return v.strip()


class RecordUpdate(BaseModel):
    amount: Decimal | None = Field(default=None, gt=0, decimal_places=2)
    type: RecordType | None = None
    category: str | None = Field(default=None, min_length=1, max_length=100)
    date: Date | None = None
    notes: str | None = Field(default=None, max_length=1000)


class RecordResponse(BaseModel):
    model_config = {"from_attributes": True}

    id: uuid.UUID
    user_id: uuid.UUID
    amount: Decimal
    type: RecordType
    category: str
    date: Date
    notes: str | None
    created_at: datetime
    updated_at: datetime


class RecordFilter(BaseModel):
    """Query parameters for filtering financial records."""
    type: RecordType | None = None
    category: str | None = None
    date_from: Date | None = None
    date_to: Date | None = None
    search: str | None = None  # searches notes + category


class PaginatedRecordResponse(BaseModel):
    total: int
    page: int
    page_size: int
    items: list[RecordResponse]
