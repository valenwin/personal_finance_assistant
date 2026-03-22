import io
from unittest.mock import patch
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.main import app
from app.database.db import get_db, Base

TEST_DB_URL = "sqlite:///./test_chat.db"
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
)


def test_ask_returns_answer():
    client.post("/upload", files={"file": ("t.csv", io.BytesIO(SAMPLE_CSV), "text/csv")})

    with patch("app.services.llm.ask_finance_question", return_value="You spend most on food."):
        response = client.post("/ask", json={"question": "Where am I overspending?"})

    assert response.status_code == 200
    assert response.json()["answer"] == "You spend most on food."


def test_ask_missing_question():
    response = client.post("/ask", json={})
    assert response.status_code == 422


def test_ask_empty_db():
    with patch("app.services.llm.ask_finance_question", return_value="No data yet."):
        response = client.post("/ask", json={"question": "How am I doing?"})
    assert response.status_code == 200
    assert "answer" in response.json()