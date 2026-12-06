
from unittest.mock import patch

from app.response_formatter import answer_question


def test_account_balance_formatting():
    # Fake result from our banking tool
    fake_result = {
        "selected_tool": "get_account_balance",
        "result": {
            "account_number": "DEMO-0001",
            "balance": "1750.00",
        },
    }

    # Replace run_agent with our fake response
    with patch(
        "app.response_formatter.run_agent",
        return_value=fake_result,
    ):
        answer = answer_question(
            "What is the balance of account DEMO-0001?"
        )

    # Check that the answer is exactly what we expect
    assert answer == (
        "The balance of account DEMO-0001 is 1,750.00."
    )


def test_spending_history_formatting():
    fake_result = {
        "selected_tool": "get_customer_spending",
        "result": {
            "customer_id": 1,
            "transactions": [
                {
                    "description": "Shopping",
                    "amount": "100.00",
                    "date": "2026-10-24T12:00:00+00:00",
                },
                {
                    "description": "Coffee",
                    "amount": "20.00",
                    "date": "2026-10-24T13:00:00+00:00",
                },
                {
                    "description": "Groceries",
                    "amount": "50.00",
                    "date": "2026-10-24T14:00:00+00:00",
                },
            ],
        },
    }

    with patch(
        "app.response_formatter.run_agent",
        return_value=fake_result,
    ):
        answer = answer_question(
            "Show the spending history for customer 1"
        )

    assert "Shopping: 100.00" in answer
    assert "Coffee: 20.00" in answer
    assert "Groceries: 50.00" in answer
    assert "Total spending: 170.00" in answer


def test_bank_policy_answer():
    fake_result = {
        "selected_tool": "ask_bank_policy",
        "result": {
            "answer": (
                "The dispute deadline is 30 days. "
                "[Source 1] (bank-policy.pdf, page 8)"
            ),
            "answer_status": "generated",
        },
    }

    with patch(
        "app.response_formatter.run_agent",
        return_value=fake_result,
    ):
        answer = answer_question(
            "What is the card dispute deadline?"
        )

    assert "30 days" in answer
    assert "bank-policy.pdf, page 8" in answer

