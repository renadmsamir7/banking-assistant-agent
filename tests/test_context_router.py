
import pytest

from app.context_router import (
    normalize_question,
    resolve_question,
    detect_direct_tool,
    detect_analysis_type,
)


def test_question_normalization():

    assert normalize_question(
        "  WHAT is my Balance?!  "
    ) == "what is my balance"


def test_normal_question_unchanged():

    question = "What is my balance?"

    assert resolve_question(question) == question


def test_repeat_balance_question():

    history = [
        {
            "role": "user",
            "content": "What is my balance?",
        },
        {
            "role": "assistant",
            "content": "Your balance is 1750.00.",
        },
    ]

    result = resolve_question(
        "Can you show it again?",
        history,
    )

    assert result == "What is my balance?"


def test_repeat_spending_question():

    history = [
        {
            "role": "user",
            "content": "Show me my spending history.",
        },
        {
            "role": "assistant",
            "content": "Total spending: 170.00",
        },
    ]

    result = resolve_question(
        "Can you repeat that?",
        history,
    )

    assert result == "Show me my spending history."


def test_multiple_repetition_requests():

    history = [
        {
            "role": "user",
            "content": "Analyze my spending",
        },
        {
            "role": "assistant",
            "content": "Spending summary",
        },
        {
            "role": "user",
            "content": "Can you repeat that?",
        },
        {
            "role": "assistant",
            "content": "Spending summary",
        },
    ]

    result = resolve_question(
        "Repeat that again",
        history,
    )

    assert result == "Analyze my spending"


def test_repeat_without_history():

    question = "Can you repeat that?"

    assert resolve_question(
        question,
        [],
    ) == question


def test_latest_question_selected():

    history = [
        {
            "role": "user",
            "content": "What is my balance?",
        },
        {
            "role": "assistant",
            "content": "Your balance is 1750.00",
        },
        {
            "role": "user",
            "content": "What is my largest expense?",
        },
        {
            "role": "assistant",
            "content": "Shopping: 100.00",
        },
    ]

    result = resolve_question(
        "Can you repeat that?",
        history,
    )

    assert result == "What is my largest expense?"


def test_unauthorized_question_preserved():

    history = [
        {
            "role": "user",
            "content": "Show spending history for customer 2.",
        },
        {
            "role": "assistant",
            "content": "Sorry, Access denied.",
        },
    ]

    result = resolve_question(
        "Can you repeat that?",
        history,
    )

    assert result == (
        "Show spending history for customer 2."
    )


@pytest.mark.parametrize(
    "question, expected_tool",
    [
        (
            "What is my balance?",
            "get_account_balance",
        ),
        (
            "Show me my spending history.",
            "get_customer_spending",
        ),
        (
            "What is my largest expense?",
            "analyze_customer_spending",
        ),
        (
            "How many withdrawals did I make?",
            "analyze_customer_spending",
        ),
        (
            "Analyze my spending",
            "analyze_customer_spending",
        ),
    ],
)
def test_direct_tool_detection(
    question,
    expected_tool,
):

    assert detect_direct_tool(
        question
    ) == expected_tool


@pytest.mark.parametrize(
    "question, expected_type",
    [
        (
            "What is my largest expense?",
            "largest",
        ),
        (
            "What is my smallest expense?",
            "smallest",
        ),
        (
            "What is my average transaction amount?",
            "average",
        ),
        (
            "How many withdrawals did I make?",
            "count",
        ),
        (
            "How much have I spent?",
            "total",
        ),
        (
            "Show me my spending breakdown.",
            "breakdown",
        ),
        (
            "Analyze my spending",
            "summary",
        ),
    ],
)
def test_analysis_type_detection(
    question,
    expected_type,
):

    assert detect_analysis_type(
        question
    ) == expected_type


def test_unknown_question_uses_llm():

    question = (
        "What is the deadline for "
        "disputing a card transaction?"
    )

    assert detect_direct_tool(question) is None


def test_non_analytical_question():

    assert detect_analysis_type(
        "What is my balance?"
    ) is None
