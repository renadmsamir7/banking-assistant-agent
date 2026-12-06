
from unittest.mock import patch

from app.response_formatter import answer_question


TEST_TOKEN = "mock-test-token"


def test_account_balance_formatting():

    fake_result = {
        "selected_tool": "get_account_balance",
        "result": {
            "account_number": "DEMO-0001",
            "balance": "1750.00",
        },
    }

    question = "What is my account balance?"

    with patch(
        "app.response_formatter.run_agent",
        return_value=fake_result,
    ) as mock_agent:

        answer = answer_question(
            question,
            TEST_TOKEN,
        )

        mock_agent.assert_called_once_with(
            question,
            TEST_TOKEN,
            None,
        )

    assert answer == (
        "The balance of account DEMO-0001 "
        "is 1,750.00."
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
            "Show me my spending history",
            TEST_TOKEN,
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
            "What is the card dispute deadline?",
            TEST_TOKEN,
        )

    assert "30 days" in answer
    assert "[Source 1]" in answer
    assert "page 8" in answer


def test_authentication_error_formatting():

    with patch(
        "app.response_formatter.run_agent",
        return_value={
            "error": "Authentication required"
        },
    ):
        answer = answer_question(
            "What is my balance?",
            TEST_TOKEN,
        )

    assert answer == "Sorry, Authentication required."
