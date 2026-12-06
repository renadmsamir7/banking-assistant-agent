
import json
from urllib.request import Request, urlopen


OLLAMA_URL = "http://127.0.0.1:11434/api/chat"

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "ask_bank_policy",
            "description": "Answer banking policy questions using PDF documents.",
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
            "description": "Retrieve a bank account balance.",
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
                "Retrieve a customer's withdrawal and spending "
                "history using their customer ID."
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
]


def choose_tool(question: str) -> dict:
    payload = {
        "model": "qwen2.5:3b",
        "stream": False,
        "messages": [
            {
                "role": "system",
                "content": (
    "You are a banking tool router. "
    "For banking policy questions, call ask_bank_policy. "
    "For account balance questions, call get_account_balance. "
    "For spending history questions, call get_customer_spending. "
    "Always select the appropriate tool instead of answering "
    "from memory. Never invent account numbers or customer IDs."
),
            },
            {
                "role": "user",
                "content": question,
            },
        ],
        "tools": TOOLS,
    }

    request = Request(
        OLLAMA_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    with urlopen(request, timeout=120) as response:
        result = json.load(response)

    tool_calls = result["message"].get("tool_calls", [])

    if not tool_calls:
        return {"error": "No tool selected"}

    return tool_calls[0]["function"]


if __name__ == "__main__":
    result = choose_tool(
        "What is the deadline for disputing a card transaction?"
    )
    print(result)

