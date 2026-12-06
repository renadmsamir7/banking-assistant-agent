
from app.db import get_connection



def get_account_balance(
    account_number: str,
    customer_id: int,
) -> dict:

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT account_number, balance
                FROM accounts
                WHERE account_number = %s
                  AND customer_id = %s
                """,
                (account_number, customer_id),
            )

            account = cur.fetchone()

            if account is None:
                return {
                    "error": "Account not found or access denied"
                }

            return {
                "account_number": account[0],
                "balance": str(account[1]),
            }



def get_customer_spending(customer_id: int) -> dict:
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT
                    a.account_number,
                    t.description,
                    t.amount,
                    t.transaction_date
                FROM transactions t
                JOIN accounts a
                    ON t.account_id = a.account_id
                WHERE a.customer_id = %s
                  AND t.transaction_type = 'withdrawal'
                ORDER BY t.transaction_date DESC, t.transaction_id DESC
                """,
                (customer_id,),
            )

            rows = cur.fetchall()

            transactions = []

            for row in rows:
                transactions.append({
                    "account_number": row[0],
                    "description": row[1],
                    "amount": str(row[2]),
                    "date": row[3].isoformat(),
                })

            return {
                "customer_id": customer_id,
                "transactions": transactions,
            }

