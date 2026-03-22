from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.db import get_db
from app.models.transaction import AnalyzeRequest
from app.models.response import AnalyzeResponse, SummaryResponse
from app.services.analyzer import aggregate_spending, get_summary_stats, get_transactions_df

router = APIRouter()


@router.post("/analyze", response_model=AnalyzeResponse)
def analyze_spending(request: AnalyzeRequest = None, db: Session = Depends(get_db)):
    """Aggregate spending by category for a given month (defaults to latest available).

    Request body: { "month": "YYYY-MM" } — month is optional.
    Returns total expenses, breakdown by category, and the top expense category.
    """
    if request is None:
        request = AnalyzeRequest()

    month = request.month
    if not month:
        # Determine the latest month from the database
        import pandas as pd
        df_all = get_transactions_df(db)
        if df_all.empty:
            return AnalyzeResponse(total=0.0, by_category={}, top_expense=None)
        month = str(pd.to_datetime(df_all["date"]).dt.to_period("M").max())

    df = get_transactions_df(db, month)
    result = aggregate_spending(df)
    return AnalyzeResponse(**result)


@router.get("/summary", response_model=SummaryResponse)
def get_summary(db: Session = Depends(get_db)):
    """Return overall financial stats: income, expenses, savings rate, top 3 categories.

    Includes a comparison to the previous month if data for two or more months exists.
    """
    stats = get_summary_stats(db)
    return SummaryResponse(**stats)