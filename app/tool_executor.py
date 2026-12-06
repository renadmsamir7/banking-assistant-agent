
import re

from app.agent import choose_tool
from app.banking_tools import (
    get_account_balance,
    get_customer_spending,
)
from app.policy_tools import ask_bank_policy


def run_agent(question: str) -> dict:
    # Step 1: Ask AI which tool to use
    decision = choose_tool(question)

    if "error" in decision:
        return decision

    tool_name = decision.get("name")

    # Step 2: Execute the approved tool
    if tool_name == "ask_bank_policy":
        result = ask_bank_policy(question)

    elif tool_name == "get_account_balance":
        matches = re.findall(
            r"\bDEMO-\d{4}\b",
            question,
            flags=re.IGNORECASE,
        )

        if len(matches) != 1:
            return {
                "error": "Please provide exactly one valid demo account number"
            }

        account_number = matches[0].upper()
        result = get_account_balance(account_number)

    elif tool_name == "get_customer_spending":
        matches = re.findall(
            r"\bcustomer\s*#?\s*(\d+)\b",
            question,
            flags=re.IGNORECASE,
        )

        if len(matches) != 1:
            return {
                "error": "Please provide exactly one customer ID"
            }

        customer_id = int(matches[0])
        result = get_customer_spending(customer_id)

    else:
        return {"error": "Unknown tool"}

    return {
        "selected_tool": tool_name,
        "result": result,
    }


if __name__ == "__main__":
    question = "Show the spending history for customer 1"
    print(run_agent(question))
