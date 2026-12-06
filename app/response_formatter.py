
from decimal import Decimal

from app.tool_executor import run_agent


def answer_question(question: str) -> str:
    response = run_agent(question)

    if "error" in response:
        return f"Sorry, {response['error']}."

    tool_name = response["selected_tool"]
    result = response["result"]

    if "error" in result:
        return f"Sorry, {result['error']}."

    # Tool 1: Account balance
    if tool_name == "get_account_balance":
        account_number = result["account_number"]
        balance = Decimal(result["balance"])

        return (
            f"The balance of account {account_number} "
            f"is {balance:,.2f}."
        )

    # Tool 2: Banking policy
    if tool_name == "ask_bank_policy":
        return result.get(
            "answer",
            "I could not retrieve a policy answer."
        )

    # Tool 3: Spending history
    if tool_name == "get_customer_spending":
        customer_id = result["customer_id"]
        transactions = result["transactions"]

        if not transactions:
            return (
                f"No withdrawals were found "
                f"for customer {customer_id}."
            )

        lines = [
            f"Spending history for customer {customer_id}:",
            ""
        ]

        total = Decimal("0.00")

        for transaction in transactions:
            amount = Decimal(transaction["amount"])
            description = transaction["description"]
            date = transaction["date"][:10]

            total += amount

            lines.append(
                f"- {date} | {description}: {amount:,.2f}"
            )

        lines.append("")
        lines.append(f"Total spending: {total:,.2f}")

        return "\n".join(lines)

    return "I could not process this question."


if __name__ == "__main__":
    question = "Show the spending history for customer 1"
    print(answer_question(question))
