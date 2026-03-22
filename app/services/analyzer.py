from typing import Optional
import pandas as pd
from sqlalchemy.orm import Session

from app.database.models import Transaction


def get_transactions_df(db: Session, month: Optional[str] = None) -> pd.DataFrame:
    """Load transactions from DB into a DataFrame, optionally filtered by month."""
    query = db.query(Transaction)
    rows = query.all()
    if not rows:
        return pd.DataFrame(columns=["date", "description", "amount", "category"])

    df = pd.DataFrame([{
        "date": t.date,
        "description": t.description,
        "amount": t.amount,
        "category": t.category,
    } for t in rows])

    df["date"] = pd.to_datetime(df["date"])

    if month:
        df = df[df["date"].dt.to_period("M").astype(str) == month]

    return df


def aggregate_spending(df: pd.DataFrame) -> dict:
    """Return total expenses, breakdown by category, and top expense category."""
    expenses = df[df["amount"] < 0].copy()
    expenses["amount"] = expenses["amount"].abs()

    by_category = (
        expenses.groupby("category")["amount"].sum().round(2).to_dict()
        if not expenses.empty else {}
    )
    total = round(sum(by_category.values()), 2)
    top_expense = max(by_category, key=by_category.get) if by_category else None

    return {"total": total, "by_category": by_category, "top_expense": top_expense}


def get_summary_stats(db: Session) -> dict:
    """Compute overall income, expenses, savings rate, and top 3 categories."""
    df = get_transactions_df(db)
    if df.empty:
        return {
            "total_income": 0.0,
            "total_expenses": 0.0,
            "savings_rate": 0.0,
            "top_3_categories": [],
            "previous_month_comparison": None,
        }

    total_income = round(df[df["amount"] > 0]["amount"].sum(), 2)
    total_expenses = round(df[df["amount"] < 0]["amount"].abs().sum(), 2)
    savings_rate = round((total_income - total_expenses) / total_income * 100, 2) if total_income else 0.0

    expenses_df = df[df["amount"] < 0].copy()
    expenses_df["amount"] = expenses_df["amount"].abs()
    top_3 = (
        expenses_df.groupby("category")["amount"].sum()
        .nlargest(3).index.tolist()
        if not expenses_df.empty else []
    )

    # Compare latest month vs previous month
    df["month"] = df["date"].dt.to_period("M")
    months = sorted(df["month"].unique())
    comparison = None
    if len(months) >= 2:
        latest, previous = str(months[-1]), str(months[-2])
        latest_total = aggregate_spending(get_transactions_df(db, latest))["total"]
        prev_total = aggregate_spending(get_transactions_df(db, previous))["total"]
        comparison = {
            "latest_month": latest,
            "latest_expenses": latest_total,
            "previous_month": previous,
            "previous_expenses": prev_total,
            "change": round(latest_total - prev_total, 2),
        }

    return {
        "total_income": total_income,
        "total_expenses": total_expenses,
        "savings_rate": savings_rate,
        "top_3_categories": top_3,
        "previous_month_comparison": comparison,
    }