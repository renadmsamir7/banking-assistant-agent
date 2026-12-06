
from unittest.mock import patch

from app.tool_executor import run_agent


TEST_TOKEN = "mock-test-token"


def test_invalid_token():

    with (
        patch(
            "app.tool_executor.verify_access_token",
            return_value=None,
        ),
        patch(
            "app.tool_executor.choose_tool"
        ) as mock_router,
    ):
        result = run_agent(
            "What is my balance?",
            "invalid-token",
        )

    assert result["error"] == "Authentication required"
    mock_router.assert_not_called()


def test_automatic_account_selection():

    fake_decision = {
        "name": "get_account_balance",
        "arguments": {},
    }

    fake_accounts = [
        {
            "account_number": "DEMO-0001",
            "account_type": "savings",
        }
    ]

    fake_balance = {
        "account_number": "DEMO-0001",
        "balance": "1750.00",
    }

    with (
        patch(
            "app.tool_executor.verify_access_token",
            return_value=1,
        ),
        patch(
            "app.tool_executor.choose_tool",
            return_value=fake_decision,
        ),
        patch(
            "app.tool_executor.get_customer_accounts",
            return_value=fake_accounts,
        ),
        patch(
            "app.tool_executor.get_account_balance",
            return_value=fake_balance,
        ) as mock_balance,
    ):
        result = run_agent(
            "What is my balance?",
            TEST_TOKEN,
        )

    assert result["selected_tool"] == "get_account_balance"
    assert result["result"]["balance"] == "1750.00"

    mock_balance.assert_called_once_with(
        "DEMO-0001",
        1,
    )


def test_multiple_account_numbers():

    fake_decision = {
        "name": "get_account_balance",
        "arguments": {},
    }

    with (
        patch(
            "app.tool_executor.verify_access_token",
            return_value=1,
        ),
        patch(
            "app.tool_executor.choose_tool",
            return_value=fake_decision,
        ),
        patch(
            "app.tool_executor.get_account_balance"
        ) as mock_balance,
    ):
        result = run_agent(
            "Show balances for DEMO-0001 and DEMO-0002",
            TEST_TOKEN,
        )

    assert result["error"] == (
        "Please specify only one account"
    )

    mock_balance.assert_not_called()


def test_unauthorized_customer_spending():

    fake_decision = {
        "name": "get_customer_spending",
        "arguments": {
            "customer_id": 2,
        },
    }

    with (
        patch(
            "app.tool_executor.verify_access_token",
            return_value=1,
        ),
        patch(
            "app.tool_executor.choose_tool",
            return_value=fake_decision,
        ),
        patch(
            "app.tool_executor.get_customer_spending"
        ) as mock_spending,
    ):
        result = run_agent(
            "Show spending history for customer 2",
            TEST_TOKEN,
        )

    assert result["error"] == "Access denied"

    mock_spending.assert_not_called()


def test_own_spending_history():

    fake_decision = {
        "name": "get_customer_spending",
        "arguments": {},
    }

    with (
        patch(
            "app.tool_executor.verify_access_token",
            return_value=1,
        ),
        patch(
            "app.tool_executor.choose_tool",
            return_value=fake_decision,
        ),
        patch(
            "app.tool_executor.get_customer_spending",
            return_value={
                "customer_id": 1,
                "transactions": [],
            },
        ) as mock_spending,
    ):
        result = run_agent(
            "Show my spending history",
            TEST_TOKEN,
        )

    assert result["selected_tool"] == "get_customer_spending"

    mock_spending.assert_called_once_with(1)


def test_ai_cannot_override_customer_identity():

    fake_decision = {
        "name": "get_customer_spending",
        "arguments": {
            "customer_id": 999,
        },
    }

    with (
        patch(
            "app.tool_executor.verify_access_token",
            return_value=1,
        ),
        patch(
            "app.tool_executor.choose_tool",
            return_value=fake_decision,
        ),
        patch(
            "app.tool_executor.get_customer_spending",
            return_value={
                "customer_id": 1,
                "transactions": [],
            },
        ) as mock_spending,
    ):
        result = run_agent(
            "Show my spending history",
            TEST_TOKEN,
        )

    assert result["result"]["customer_id"] == 1

    mock_spending.assert_called_once_with(1)
