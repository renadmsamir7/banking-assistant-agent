
from decimal import Decimal

from app.tool_executor import run_agent


def format_amount(value: str) -> str:

    return f"{Decimal(value):,.2f}"


def answer_question(
    question: str,
    token: str,
    history: list | None = None,
) -> str:

    response = run_agent(
        question,
        token,
        history,
    )

    # Handle agent errors
    if "error" in response:
        return f"Sorry, {response['error']}."

    tool_name = response["selected_tool"]
    result = response["result"]

    # Handle tool errors
    if "error" in result:
        return f"Sorry, {result['error']}."

    # Tool 1: Account balance
    if tool_name == "get_account_balance":

        account_number = result["account_number"]
        balance = format_amount(result["balance"])

        return (
            f"The balance of account {account_number} "
            f"is {balance}."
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
            "",
        ]

        total = Decimal("0.00")

        for transaction in transactions:

            amount = Decimal(transaction["amount"])
            description = (
                transaction["description"]
                or "Uncategorized"
            )
            date = transaction["date"][:10]

            total += amount

            lines.append(
                f"- {date} | {description}: {amount:,.2f}"
            )

        lines.append("")
        lines.append(f"Total spending: {total:,.2f}")

        return "\n".join(lines)

    # Tool 4: Intelligent spending analytics
    if tool_name == "analyze_customer_spending":

        analysis_type = result.get(
            "analysis_type",
            "summary",
        )

        count = result["transaction_count"]

        total = format_amount(
            result["total_spending"]
        )

        average = format_amount(
            result["average_transaction"]
        )

        largest = result["largest_transaction"]
        smallest = result["smallest_transaction"]
        breakdown = result["spending_breakdown"]

        # No spending records
        if count == 0:
            return (
                "No withdrawals were found "
                "in your spending history."
            )

        # Total spending
        if analysis_type == "total":

            return (
                f"Your total recorded spending is {total} "
                f"across {count} withdrawals."
            )

        # Average spending
        if analysis_type == "average":

            return (
                f"Your average withdrawal amount "
                f"is {average}."
            )

        # Transaction count
        if analysis_type == "count":

            return (
                f"You have made {count} recorded "
                f"{'withdrawal' if count == 1 else 'withdrawals'}."
            )

        # Largest expense
        if analysis_type == "largest":

            description = (
                largest["description"]
                or "Uncategorized"
            )

            amount = format_amount(
                largest["amount"]
            )

            return (
                f"Your largest expense was "
                f"{description}, at {amount}."
            )

        # Smallest expense
        if analysis_type == "smallest":

            description = (
                smallest["description"]
                or "Uncategorized"
            )

            amount = format_amount(
                smallest["amount"]
            )

            return (
                f"Your smallest expense was "
                f"{description}, at {amount}."
            )

        # Spending breakdown
        if analysis_type == "breakdown":

            lines = [
                "Here is your spending breakdown:",
                "",
            ]

            for item in breakdown:

                description = item["description"]
                amount = format_amount(item["amount"])
                percentage = item["percentage"]

                lines.append(
                    f"- {description}: {amount} "
                    f"({percentage}%)"
                )

            lines.append("")
            lines.append(f"Total spending: {total}")

            return "\n".join(lines)

        # Complete spending summary
        if analysis_type == "summary":

            largest_description = (
                largest["description"]
                or "Uncategorized"
            )

            smallest_description = (
                smallest["description"]
                or "Uncategorized"
            )

            largest_amount = format_amount(
                largest["amount"]
            )

            smallest_amount = format_amount(
                smallest["amount"]
            )

            lines = [
                "Here is your spending summary:",
                "",
                f"- Total spending: {total}",
                f"- Number of withdrawals: {count}",
                f"- Average withdrawal: {average}",
                (
                    f"- Largest expense: "
                    f"{largest_description} "
                    f"({largest_amount})"
                ),
                (
                    f"- Smallest expense: "
                    f"{smallest_description} "
                    f"({smallest_amount})"
                ),
                "",
                "Spending breakdown:",
            ]

            for item in breakdown:

                amount = format_amount(item["amount"])

                lines.append(
                    f"- {item['description']}: "
                    f"{amount} "
                    f"({item['percentage']}%)"
                )

            return "\n".join(lines)

        return "I could not process this analysis."

    return "I could not process this question."
