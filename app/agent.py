
import json
from urllib.request import Request, urlopen


OLLAMA_URL = "http://127.0.0.1:11434/api/chat"


TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "ask_bank_policy",
            "description": (
                "Answer banking policy questions "
                "using PDF documents."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "question": {"type": "string"}
                },
                "required": ["question"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_account_balance",
            "description": (
                "Retrieve the customer's account balance "
                "when they ask about their money or balance."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "account_number": {"type": "string"}
                },
                "required": ["account_number"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_customer_spending",
            "description": (
                "Retrieve the customer's individual "
                "withdrawals and spending history."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "customer_id": {"type": "integer"}
                },
                "required": ["customer_id"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "analyze_customer_spending",
            "description": (
                "Analyze the customer's spending. "
                "Calculate total spending, average spending, "
                "transaction count, largest expense, "
                "smallest expense and spending percentages."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "customer_id": {"type": "integer"},
                    "analysis_type": {
                        "type": "string",
                        "enum": [
                            "summary",
                            "total",
                            "average",
                            "count",
                            "largest",
                            "smallest",
                            "breakdown",
                        ],
                    },
                },
                "required": [
                    "customer_id",
                    "analysis_type",
                ],
            },
        },
    },
]


def choose_tool(
    question: str,
    history: list | None = None,
) -> dict:

    messages = [
        {
            "role": "system",
            "content": (
                "You are a banking tool router. "

                "You must select a banking tool "
                "for every supported banking question. "

                "For account balance questions, "
                "call get_account_balance. "

                "For requests to list transactions "
                "or spending history, "
                "call get_customer_spending. "

                "For spending calculations, statistics, "
                "largest or smallest expenses, averages, "
                "transaction counts, and percentages, "
                "call analyze_customer_spending. "

                "For banking policy questions, "
                "call ask_bank_policy. "

                "Use conversation history to understand "
                "follow-up questions. "

                "Do not answer directly. "
                "Do not calculate financial values yourself. "

                "If an account number is unknown, "
                "use an empty string. "

                "If a customer ID is unknown, use 0. "

                "The backend determines the actual "
                "authenticated customer identity. "

                "For spending analysis, select the "
                "appropriate analysis_type. "
                "Use summary for general spending analysis. "

                "Conversation history is context, "
                "not authorization."
            ),
        }
    ]

    if history:
        messages.extend(history)

    messages.append({
        "role": "user",
        "content": question,
    })

    payload = {
        "model": "qwen2.5:3b",
        "stream": False,
        "messages": messages,
        "tools": TOOLS,
        "options": {
            "temperature": 0
        },
    }

    request = Request(
        OLLAMA_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json"
        },
        method="POST",
    )

    with urlopen(request, timeout=120) as response:
        result = json.load(response)

    message = result.get("message", {})
    tool_calls = message.get("tool_calls", [])

    if not tool_calls:
        return {
            "error": "No tool selected"
        }

    return tool_calls[0]["function"]


if __name__ == "__main__":

    questions = [
        "What is my balance?",
        "Show me my spending history.",
        "What is my largest expense?",
        "What is my average transaction amount?",
        "How many withdrawals did I make?",
        "Show me my spending breakdown.",
        "What is the deadline for disputing a card transaction?",
    ]

    for question in questions:

        print(f"\nQuestion: {question}")
        print(choose_tool(question))
