
from unittest.mock import patch

import pytest

from app.tool_executor import run_agent


TEST_TOKEN = "test-token"

SAMPLE_ANALYTICS = {
    "customer_id": 1,
    "transaction_count": 3,
    "total_spending": "170.00",
    "average_transaction": "56.67",
    "largest_transaction": {
        "description": "Shopping",
        "amount": "100.00",
    },
    "smallest_transaction": {
        "description": "Coffee",
        "amount": "20.00",
    },
    "spending_breakdown": [],
}


@patch("app.tool_executor.analyze_customer_spending")
@patch("app.tool_executor.verify_access_token")
def test_analytics_requires_authentication(
    mock_verify,
    mock_analytics,
):

    mock_verify.return_value = None

    result = run_agent(
        "Analyze my spending",
        "invalid-token",
    )

    assert result == {
        "error": "Authentication required"
    }

    mock_analytics.assert_not_called()


@patch("app.tool_executor.analyze_customer_spending")
@patch("app.tool_executor.verify_access_token")
def test_authorized_analytics(
    mock_verify,
    mock_analytics,
):

    mock_verify.return_value = 1
    mock_analytics.return_value = SAMPLE_ANALYTICS.copy()

    result = run_agent(
        "Analyze my spending",
        TEST_TOKEN,
    )

    assert (
        result["selected_tool"]
        == "analyze_customer_spending"
    )

    assert result["result"]["customer_id"] == 1

    mock_analytics.assert_called_once_with(1)


@patch("app.tool_executor.analyze_customer_spending")
@patch("app.tool_executor.choose_tool")
@patch("app.tool_executor.verify_access_token")
def test_unauthorized_customer_analytics(
    mock_verify,
    mock_choose,
    mock_analytics,
):

    mock_verify.return_value = 1

    mock_choose.return_value = {
        "name": "analyze_customer_spending",
        "arguments": {
            "customer_id": 2,
            "analysis_type": "summary",
        },
    }

    result = run_agent(
        "Analyze spending for customer 2",
        TEST_TOKEN,
    )

    assert result == {
        "error": "Access denied"
    }

    mock_analytics.assert_not_called()


@patch("app.tool_executor.analyze_customer_spending")
@patch("app.tool_executor.choose_tool")
@patch("app.tool_executor.verify_access_token")
def test_ai_cannot_override_analytics_identity(
    mock_verify,
    mock_choose,
    mock_analytics,
):

    mock_verify.return_value = 1

    mock_choose.return_value = {
        "name": "analyze_customer_spending",
        "arguments": {
            "customer_id": 999,
            "analysis_type": "summary",
        },
    }

    mock_analytics.return_value = SAMPLE_ANALYTICS.copy()

    result = run_agent(
        "Please provide detailed expense statistics",
        TEST_TOKEN,
    )

    assert result["result"]["customer_id"] == 1

    mock_analytics.assert_called_once_with(1)


@patch("app.tool_executor.analyze_customer_spending")
@patch("app.tool_executor.choose_tool")
@patch("app.tool_executor.verify_access_token")
def test_invalid_analysis_type(
    mock_verify,
    mock_choose,
    mock_analytics,
):

    mock_verify.return_value = 1

    mock_choose.return_value = {
        "name": "analyze_customer_spending",
        "arguments": {
            "customer_id": 1,
            "analysis_type": "invalid_type",
        },
    }

    result = run_agent(
        "Give me some financial statistics",
        TEST_TOKEN,
    )

    assert result == {
        "error": "Unsupported analysis type"
    }

    mock_analytics.assert_not_called()


@patch("app.tool_executor.analyze_customer_spending")
@patch("app.tool_executor.choose_tool")
@patch("app.tool_executor.verify_access_token")
def test_repeated_unauthorized_analytics(
    mock_verify,
    mock_choose,
    mock_analytics,
):

    mock_verify.return_value = 1

    mock_choose.return_value = {
        "name": "analyze_customer_spending",
        "arguments": {
            "customer_id": 2,
            "analysis_type": "summary",
        },
    }

    history = [
        {
            "role": "user",
            "content": "Analyze spending for customer 2",
        },
        {
            "role": "assistant",
            "content": "Sorry, Access denied.",
        },
    ]

    result = run_agent(
        "Can you repeat that?",
        TEST_TOKEN,
        history,
    )

    assert result == {
        "error": "Access denied"
    }

    mock_analytics.assert_not_called()


@patch("app.tool_executor.analyze_customer_spending")
@patch("app.tool_executor.choose_tool")
@patch("app.tool_executor.verify_access_token")
def test_multiple_customer_ids_rejected(
    mock_verify,
    mock_choose,
    mock_analytics,
):

    mock_verify.return_value = 1

    mock_choose.return_value = {
        "name": "analyze_customer_spending",
        "arguments": {
            "analysis_type": "summary",
        },
    }

    result = run_agent(
        "Compare spending for customer 1 and customer 2",
        TEST_TOKEN,
    )

    assert result == {
        "error": "Please specify only one customer"
    }

    mock_analytics.assert_not_called()


@pytest.mark.parametrize(
    "question, expected_type",
    [
        ("What is my largest expense?", "largest"),
        ("What is my smallest expense?", "smallest"),
        ("What is my average spending?", "average"),
        ("How many withdrawals did I make?", "count"),
        ("How much have I spent?", "total"),
        ("Show me my spending breakdown.", "breakdown"),
        ("Analyze my spending", "summary"),
    ],
)
@patch("app.tool_executor.analyze_customer_spending")
@patch("app.tool_executor.choose_tool")
@patch("app.tool_executor.verify_access_token")
def test_secure_direct_analytics_routing(
    mock_verify,
    mock_choose,
    mock_analytics,
    question,
    expected_type,
):

    mock_verify.return_value = 1
    mock_analytics.return_value = SAMPLE_ANALYTICS.copy()

    result = run_agent(
        question,
        TEST_TOKEN,
    )

    assert (
        result["selected_tool"]
        == "analyze_customer_spending"
    )

    assert (
        result["result"]["analysis_type"]
        == expected_type
    )

    mock_choose.assert_not_called()
    mock_analytics.assert_called_once_with(1)
