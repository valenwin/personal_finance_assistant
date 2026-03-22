from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.db import get_db
from app.models.transaction import AskRequest
from app.models.response import AskResponse
from app.services.analyzer import aggregate_spending, get_summary_stats, get_transactions_df

router = APIRouter()


@router.post("/ask", response_model=AskResponse)
def ask_question(request: AskRequest, db: Session = Depends(get_db)):
    """Send a finance question to Claude with aggregated spending data as context.

    Request body: { "question": "Where am I overspending?" }
    Returns Claude's answer based on the stored transaction data.
    """
    from app.services.llm import ask_finance_question

    summary = get_summary_stats(db)
    df_all = get_transactions_df(db)
    spending = aggregate_spending(df_all)

    context = {
        "total_income": summary["total_income"],
        "total_expenses": summary["total_expenses"],
        "savings_rate": summary["savings_rate"],
        "by_category": spending["by_category"],
        "top_expense": spending["top_expense"],
    }

    answer = ask_finance_question(request.question, context)
    return AskResponse(answer=answer)