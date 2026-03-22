import anthropic
from fastapi import HTTPException

SYSTEM_PROMPT = (
    "You are a personal finance assistant. Analyze the user's spending data and provide "
    "actionable, concise advice. Always be specific with numbers."
)

MODEL = "claude-sonnet-4-0"


def ask_finance_question(question: str, context: dict) -> str:
    """Send aggregated spending context + user question to Claude and return the answer."""
    client = anthropic.Anthropic()

    context_text = (
        f"Spending summary:\n"
        f"- Total expenses: ${context.get('total_expenses', 0):.2f}\n"
        f"- Total income: ${context.get('total_income', 0):.2f}\n"
        f"- Savings rate: {context.get('savings_rate', 0):.1f}%\n"
        f"- Expenses by category: {context.get('by_category', {})}\n"
        f"- Top expense category: {context.get('top_expense')}\n"
    )

    try:
        with client.messages.stream(
            model=MODEL,
            max_tokens=1024,
            system=SYSTEM_PROMPT,
            messages=[
                {"role": "user", "content": f"{context_text}\n\nQuestion: {question}"}
            ],
        ) as stream:
            return stream.get_final_message().content[0].text
    except anthropic.AuthenticationError:
        raise HTTPException(status_code=401, detail="Invalid Anthropic API key.")
    except anthropic.BadRequestError as e:
        raise HTTPException(status_code=400, detail=str(e.message))
    except anthropic.RateLimitError:
        raise HTTPException(status_code=429, detail="Anthropic rate limit reached. Try again later.")
    except anthropic.APIStatusError as e:
        raise HTTPException(status_code=502, detail=f"Anthropic API error: {e.message}")