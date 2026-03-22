from typing import Optional
from pydantic import BaseModel


class UploadResponse(BaseModel):
    uploaded: int
    period: str


class AnalyzeResponse(BaseModel):
    total: float
    by_category: dict[str, float]
    top_expense: Optional[str] = None


class AskResponse(BaseModel):
    answer: str


class SummaryResponse(BaseModel):
    total_income: float
    total_expenses: float
    savings_rate: float
    top_3_categories: list[str]
    previous_month_comparison: Optional[dict] = None