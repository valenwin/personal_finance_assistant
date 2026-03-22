from datetime import date, datetime
from typing import Optional
from pydantic import BaseModel


class Transaction(BaseModel):
    id: int
    date: date
    description: str
    amount: float
    category: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


class AnalyzeRequest(BaseModel):
    month: Optional[str] = None  # format "YYYY-MM"


class AskRequest(BaseModel):
    question: str