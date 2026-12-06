
from unittest.mock import patch

from app.analytics_tools import analyze_customer_spending


SAMPLE_TRANSACTIONS = [
    {
        "account_number": "DEMO-0001",
        "description": "Shopping",
        "amount": "100.00",
        "date": "2026-10-24",
    },
    {
        "account_number": "DEMO-0001",
        "description": "Coffee",
        "amount": "20.00",
        "date": "2026-10-24",
    },
    {
        "account_number": "DEMO-0001",
        "description": "Grocery shopping",
        "amount": "50.00",
        "date": "2026-10-24",
    },
]


def get_sample_analytics():

    with patch(
        "app.analytics_tools.get_customer_spending"
    ) as mock_spending:

        mock_spending.return_value = {
            "customer_id": 1,
            "transactions": SAMPLE_TRANSACTIONS,
        }

        return analyze_customer_spending(1)


def test_total_spending():

    result = get_sample_analytics()

    assert result["total_spending"] == "170.00"


def test_transaction_count():

    result = get_sample_analytics()

    assert result["transaction_count"] == 3


def test_average_transaction():

    result = get_sample_analytics()

    assert result["average_transaction"] == "56.67"


def test_largest_transaction():

    result = get_sample_analytics()

    assert (
        result["largest_transaction"]["description"]
        == "Shopping"
    )

    assert (
        result["largest_transaction"]["amount"]
        == "100.00"
    )


def test_smallest_transaction():

    result = get_sample_analytics()

    assert (
        result["smallest_transaction"]["description"]
        == "Coffee"
    )

    assert (
        result["smallest_transaction"]["amount"]
        == "20.00"
    )


def test_spending_breakdown():

    result = get_sample_analytics()

    breakdown = result["spending_breakdown"]

    assert len(breakdown) == 3

    assert breakdown[0]["description"] == "Shopping"
    assert breakdown[0]["amount"] == "100.00"
    assert breakdown[0]["percentage"] == "58.82"

    assert breakdown[1]["percentage"] == "29.41"
    assert breakdown[2]["percentage"] == "11.76"


@patch("app.analytics_tools.get_customer_spending")
def test_empty_transaction_history(mock_spending):

    mock_spending.return_value = {
        "customer_id": 1,
        "transactions": [],
    }

    result = analyze_customer_spending(1)

    assert result["transaction_count"] == 0
    assert result["total_spending"] == "0.00"
    assert result["average_transaction"] == "0.00"
    assert result["largest_transaction"] is None
    assert result["smallest_transaction"] is None
    assert result["spending_breakdown"] == []


@patch("app.analytics_tools.get_customer_spending")
def test_spending_error_propagation(mock_spending):

    mock_spending.return_value = {
        "error": "Database unavailable"
    }

    result = analyze_customer_spending(1)

    assert result == {
        "error": "Database unavailable"
    }


@patch("app.analytics_tools.get_customer_spending")
def test_repeated_spending_descriptions(mock_spending):

    mock_spending.return_value = {
        "customer_id": 1,
        "transactions": [
            {
                "description": "Coffee",
                "amount": "10.00",
            },
            {
                "description": "Coffee",
                "amount": "20.00",
            },
            {
                "description": "Shopping",
                "amount": "70.00",
            },
        ],
    }

    result = analyze_customer_spending(1)

    breakdown = result["spending_breakdown"]

    assert len(breakdown) == 2
    assert result["total_spending"] == "100.00"

    assert breakdown[0]["description"] == "Shopping"
    assert breakdown[0]["percentage"] == "70.00"

    assert breakdown[1]["description"] == "Coffee"
    assert breakdown[1]["amount"] == "30.00"
    assert breakdown[1]["percentage"] == "30.00"


@patch("app.analytics_tools.get_customer_spending")
def test_correct_customer_identity(mock_spending):

    mock_spending.return_value = {
        "customer_id": 1,
        "transactions": [],
    }

    analyze_customer_spending(1)

    mock_spending.assert_called_once_with(1)

