import io
import pandas as pd
from fastapi import HTTPException


def parse_csv(content: bytes) -> pd.DataFrame:
    """Parse CSV bytes into a DataFrame with validated columns."""
    try:
        df = pd.read_csv(io.BytesIO(content))
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to parse CSV: {e}")

    required = {"date", "description", "amount"}
    missing = required - set(df.columns.str.lower())
    if missing:
        raise HTTPException(status_code=400, detail=f"Missing columns: {missing}")

    df.columns = df.columns.str.lower()

    try:
        df["date"] = pd.to_datetime(df["date"]).dt.date
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid date format in 'date' column")

    try:
        df["amount"] = pd.to_numeric(df["amount"])
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid numeric values in 'amount' column")

    if "category" not in df.columns:
        df["category"] = None
    else:
        df["category"] = df["category"].where(df["category"].notna(), None)

    return df[["date", "description", "amount", "category"]]