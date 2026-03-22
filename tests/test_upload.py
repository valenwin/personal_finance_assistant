import io
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.main import app
from app.database.db import get_db, Base

TEST_DB_URL = "sqlite:///./test.db"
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

VALID_CSV = b"date,description,amount,category\n2024-03-01,Supermarket,-85.50,food\n2024-03-02,Salary,3000.00,income\n"


def test_upload_valid_csv():
    response = client.post("/upload", files={"file": ("transactions.csv", io.BytesIO(VALID_CSV), "text/csv")})
    assert response.status_code == 200
    data = response.json()
    assert data["uploaded"] == 2
    assert "2024-03" in data["period"]


def test_upload_missing_column():
    bad_csv = b"date,amount\n2024-03-01,-50.0\n"
    response = client.post("/upload", files={"file": ("bad.csv", io.BytesIO(bad_csv), "text/csv")})
    assert response.status_code == 400


def test_upload_invalid_amount():
    bad_csv = b"date,description,amount,category\n2024-03-01,Test,not_a_number,food\n"
    response = client.post("/upload", files={"file": ("bad.csv", io.BytesIO(bad_csv), "text/csv")})
    assert response.status_code == 400


def test_upload_no_category_column():
    csv = b"date,description,amount\n2024-03-01,Supermarket,-85.50\n"
    response = client.post("/upload", files={"file": ("transactions.csv", io.BytesIO(csv), "text/csv")})
    assert response.status_code == 200
    assert response.json()["uploaded"] == 1