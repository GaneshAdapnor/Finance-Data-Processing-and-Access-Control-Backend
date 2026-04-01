from decimal import Decimal

from pydantic import BaseModel

from app.models.financial_record import RecordType
from app.schemas.financial_record import RecordResponse


class DashboardSummary(BaseModel):
    total_income: Decimal
    total_expenses: Decimal
    net_balance: Decimal
    total_records: int


class CategoryTotal(BaseModel):
    category: str
    type: RecordType
    total: Decimal
    count: int


class MonthlyTrend(BaseModel):
    year: int
    month: int
    income: Decimal
    expenses: Decimal
    net: Decimal


class DashboardAnalytics(BaseModel):
    summary: DashboardSummary
    category_totals: list[CategoryTotal]
    monthly_trends: list[MonthlyTrend]
    recent_transactions: list[RecordResponse]
