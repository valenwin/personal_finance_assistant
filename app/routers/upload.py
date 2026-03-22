from fastapi import APIRouter, Depends, UploadFile, File
from sqlalchemy.orm import Session

from app.database.db import get_db
from app.database.models import Transaction
from app.models.response import UploadResponse
from app.services.parser import parse_csv

router = APIRouter()


@router.post("/upload", response_model=UploadResponse)
async def upload_transactions(file: UploadFile = File(...), db: Session = Depends(get_db)):
    """Accept a CSV file, parse transactions with Pandas, and save them to SQLite.

    CSV columns: date, description, amount, category (category is optional).
    Returns the number of uploaded rows and the covered date period.
    """
    content = await file.read()
    df = parse_csv(content)

    records = [
        Transaction(
            date=row["date"],
            description=row["description"],
            amount=row["amount"],
            category=row["category"] if row["category"] else None,
        )
        for _, row in df.iterrows()
    ]
    db.add_all(records)
    db.commit()

    min_date = df["date"].min()
    max_date = df["date"].max()
    period = f"{min_date.strftime('%Y-%m')} to {max_date.strftime('%Y-%m')}"

    return UploadResponse(uploaded=len(records), period=period)