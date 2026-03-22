import io
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.main import app
from app.database.db import get_db, Base

TEST_DB_URL = "sqlite:///./test_analyze.db"
engine = create_engine(TEST_DB_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture(autouse=True)
def setup_db():
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)

SAMPLE_CSV = (
    b"date,description,amount,category\n"
    b"2024-03-01,Supermarket,-85.50,food\n"
    b"2024-03-02,Salary,3000.00,income\n"
    b"2024-03-03,Uber,-12.00,transport\n"
    b"2024-03-04,Netflix,-15.00,subscriptions\n"
    b"2024-02-01,Salary,3000.00,income\n"
    b"2024-02-05,Supermarket,-100.00,food\n"
)


def upload_sample():
    client.post("/upload", files={"file": ("t.csv", io.BytesIO(SAMPLE_CSV), "text/csv")})


def test_analyze_specific_month():
    upload_sample()
    response = client.post("/analyze", json={"month": "2024-03"})
    assert response.status_code == 200
    data = response.json()
    assert data["total"] == pytest.approx(112.50)
    assert "food" in data["by_category"]
    assert data["top_expense"] == "food"


def test_analyze_defaults_to_latest():
    upload_sample()
    response = client.post("/analyze", json={})
    assert response.status_code == 200
    data = response.json()
    assert data["total"] > 0


def test_analyze_empty_db():
    response = client.post("/analyze", json={"month": "2024-03"})
    assert response.status_code == 200
    assert response.json()["total"] == 0.0


def test_summary():
    upload_sample()
    response = client.get("/summary")
    assert response.status_code == 200
    data = response.json()
    assert data["total_income"] == pytest.approx(6000.0)
    assert data["total_expenses"] > 0
    assert 0 <= data["savings_rate"] <= 100
    assert isinstance(data["top_3_categories"], list)