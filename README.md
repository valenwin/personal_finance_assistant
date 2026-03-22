# Personal Finance Assistant

A FastAPI application that lets you upload bank transactions, analyze spending, and ask questions about your finances using Claude AI.

## Features

- **Upload CSV transactions** — parse and store your bank exports
- **Analyze spending** — category breakdowns for any month
- **Ask Claude** — natural language questions about your finances
- **Summary stats** — income, expenses, savings rate, month-over-month comparison
- **Simple web UI** — available at `http://localhost:8000`

## Requirements

- Python 3.13+
- Anthropic API key ([console.anthropic.com](https://console.anthropic.com))

## Setup

### Local

```bash
# 1. Install dependencies
make install

# 2. Configure API key
cp .env.example .env
# Edit .env and set ANTHROPIC_API_KEY

# 3. Run the server
python main.py
```

### Docker

```bash
# Build
docker build -t finance-assistant .

# Run
docker run -p 8000:8000 --env-file .env finance-assistant
```

The API will be available at `http://localhost:8000`. Interactive docs at `http://localhost:8000/docs`.

## Code Quality

```bash
make lint       # ruff linter
make format     # ruff formatter
make typecheck  # mypy type checks
make test       # pytest
make check      # all of the above
```

## Endpoints

### `POST /upload`
Upload a CSV file with your transactions.

**CSV format:**
```
date,description,amount,category
2024-03-01,Supermarket,-85.50,food
2024-03-02,Salary,3000.00,income
```
- `amount`: negative = expense, positive = income
- `category`: optional

**Response:**
```json
{ "uploaded": 142, "period": "2024-01 to 2024-03" }
```

---

### `POST /analyze`
Spending breakdown by category for a given month.

**Request:**
```json
{ "month": "2024-03" }
```
`month` is optional — defaults to the latest month in the database.

**Response:**
```json
{
  "total": 320.50,
  "by_category": { "food": 130.50, "transport": 40.00 },
  "top_expense": "food"
}
```

---

### `POST /ask`
Ask a natural language question about your finances. Claude answers using your aggregated spending data.

**Request:**
```json
{ "question": "Where am I overspending?" }
```

**Response:**
```json
{ "answer": "Your largest expense is food at $130.50..." }
```

---

### `GET /summary`
Overall financial stats with optional month-over-month comparison.

**Response:**
```json
{
  "total_income": 6000.00,
  "total_expenses": 512.50,
  "savings_rate": 91.46,
  "top_3_categories": ["food", "shopping", "health"],
  "previous_month_comparison": {
    "latest_month": "2024-03",
    "latest_expenses": 245.00,
    "previous_month": "2024-02",
    "previous_expenses": 267.50,
    "change": -22.50
  }
}
```

## Project Structure

```
├── app/
│   ├── main.py              # FastAPI app
│   ├── routers/             # Endpoint handlers
│   ├── services/            # Business logic (parser, analyzer, LLM)
│   ├── models/              # Pydantic schemas
│   └── database/            # SQLAlchemy + SQLite
├── tests/                   # pytest test suite
├── static/                  # Web UI
├── sample_data/             # Example CSV for testing
├── Dockerfile
├── Makefile
├── ruff.toml
├── main.py                  # Uvicorn entrypoint
└── requirements.txt
```

## Sample Data

A sample CSV is included at `sample_data/transactions.csv`. Upload it to get started:

```bash
curl -X POST http://localhost:8000/upload \
  -F "file=@sample_data/transactions.csv"
```