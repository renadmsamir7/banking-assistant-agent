
from unittest.mock import patch

from app.tool_executor import run_agent


def test_missing_account_number():
    # Simulate the AI selecting the balance tool
    fake_decision = {
        "name": "get_account_balance",
        "arguments": {},
    }

    with patch(
        "app.tool_executor.choose_tool",
        return_value=fake_decision,
    ):
        result = run_agent("What is my account balance?")

    assert result == {
        "error": "Please provide exactly one valid demo account number"
    }


def test_multiple_account_numbers():
    fake_decision = {
        "name": "get_account_balance",
        "arguments": {
            "account_number": "DEMO-0001",
        },
    }

    question = (
        "What is the balance of accounts "
        "DEMO-0001 and DEMO-0002?"
    )

    with patch(
        "app.tool_executor.choose_tool",
        return_value=fake_decision,
    ):
        with patch(
            "app.tool_executor.get_account_balance"
        ) as mock_balance:
            result = run_agent(question)

    assert result == {
        "error": "Please provide exactly one valid demo account number"
    }

    # Make sure we never queried the database
    mock_balance.assert_not_called()
