
from decimal import Decimal

from app.banking_tools import get_customer_spending


def analyze_customer_spending(
    customer_id: int,
) -> dict:

    # Step 1: Retrieve customer transactions
    spending = get_customer_spending(customer_id)

    if "error" in spending:
        return spending

    transactions = spending["transactions"]

    # Step 2: Handle empty transaction history
    if not transactions:
        return {
            "customer_id": customer_id,
            "transaction_count": 0,
            "total_spending": "0.00",
            "average_transaction": "0.00",
            "largest_transaction": None,
            "smallest_transaction": None,
            "spending_breakdown": [],
        }

    # Step 3: Calculate total spending
    total = sum(
        (
            Decimal(transaction["amount"])
            for transaction in transactions
        ),
        Decimal("0.00"),
    )

    transaction_count = len(transactions)

    # Step 4: Calculate average transaction
    average = total / transaction_count

    # Step 5: Identify largest and smallest expenses
    largest = max(
        transactions,
        key=lambda transaction: Decimal(
            transaction["amount"]
        ),
    )

    smallest = min(
        transactions,
        key=lambda transaction: Decimal(
            transaction["amount"]
        ),
    )

    # Step 6: Group spending by description
    categories = {}

    for transaction in transactions:

        description = (
            transaction["description"]
            or "Uncategorized"
        )

        amount = Decimal(transaction["amount"])

        categories[description] = (
            categories.get(
                description,
                Decimal("0.00"),
            )
            + amount
        )

    # Step 7: Calculate spending percentages
    breakdown = []

    for description, amount in categories.items():

        percentage = (
            (amount / total) * 100
            if total > 0
            else Decimal("0.00")
        )

        breakdown.append({
            "description": description,
            "amount": f"{amount:.2f}",
            "percentage": f"{percentage:.2f}",
        })

    breakdown.sort(
        key=lambda item: Decimal(item["amount"]),
        reverse=True,
    )

    # Step 8: Return structured analytics
    return {
        "customer_id": customer_id,
        "transaction_count": transaction_count,
        "total_spending": f"{total:.2f}",
        "average_transaction": f"{average:.2f}",
        "largest_transaction": largest,
        "smallest_transaction": smallest,
        "spending_breakdown": breakdown,
    }
