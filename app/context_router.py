
import re


REPEAT_PHRASES = {
    "repeat",
    "repeat that",
    "repeat it",
    "repeat that again",
    "repeat it again",
    "can you repeat that",
    "can you repeat it",
    "show it again",
    "can you show it again",
    "show me again",
    "say that again",
    "can you say that again",
    "please repeat that",
    "again",
}


def normalize_question(question: str) -> str:

    question = question.lower().strip()

    question = re.sub(
        r"[^\w\s]",
        "",
        question,
    )

    return " ".join(question.split())


def resolve_question(
    question: str,
    history: list | None = None,
) -> str:

    normalized = normalize_question(question)

    if normalized not in REPEAT_PHRASES:
        return question

    if not history:
        return question

    for message in reversed(history):

        if message.get("role") != "user":
            continue

        previous_question = message.get(
            "content", ""
        )

        if not previous_question.strip():
            continue

        if (
            normalize_question(previous_question)
            in REPEAT_PHRASES
        ):
            continue

        return previous_question

    return question


def detect_analysis_type(
    question: str,
) -> str | None:

    normalized = normalize_question(question)

    analysis_patterns = {
        "count": [
            r"how many withdrawals did i make",
            r"how many transactions did i make",
            r"how many spending transactions did i make",
            r"what is my transaction count",
            r"count my withdrawals",
        ],

        "largest": [
            r"what is my largest expense",
            r"what was my largest expense",
            r"what is my biggest expense",
            r"what was my biggest expense",
            r"which transaction was the largest",
            r"which transaction was the most expensive",
        ],

        "smallest": [
            r"what is my smallest expense",
            r"what was my smallest expense",
            r"which transaction was the smallest",
            r"which transaction was the cheapest",
        ],

        "average": [
            r"what is my average transaction amount",
            r"what is my average spending",
            r"what is my average expense",
            r"calculate my average spending",
        ],

        "total": [
            r"how much have i spent",
            r"how much did i spend in total",
            r"what is my total spending",
            r"calculate my total spending",
        ],

        "breakdown": [
            r"show me my spending breakdown",
            r"show my spending breakdown",
            r"where did my money go",
            r"show my spending percentages",
        ],

        "summary": [
            r"analyze my spending",
            r"give me a spending summary",
            r"show my spending analytics",
            r"summarize my spending",
        ],
    }

    for analysis_type, patterns in (
        analysis_patterns.items()
    ):

        for pattern in patterns:

            if re.fullmatch(pattern, normalized):
                return analysis_type

    return None


def detect_direct_tool(
    question: str,
) -> str | None:

    normalized = normalize_question(question)

    # Tool 1: Spending analytics
    if detect_analysis_type(question):
        return "analyze_customer_spending"

    # Tool 2: Account balance
    balance_patterns = [
        r"what is my balance",
        r"what is my account balance",
        r"show me my balance",
        r"show my balance",
        r"how much money do i have",
    ]

    # Tool 3: Spending history
    spending_patterns = [
        r"show me my spending history",
        r"show my spending history",
        r"show my transactions",
        r"show me my transactions",
        r"show spending history for customer \d+",
        r"show the spending history for customer \d+",
    ]

    for pattern in balance_patterns:

        if re.fullmatch(pattern, normalized):
            return "get_account_balance"

    for pattern in spending_patterns:

        if re.fullmatch(pattern, normalized):
            return "get_customer_spending"

    return None
