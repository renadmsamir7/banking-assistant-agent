
from app.db import get_connection


def verify_account_ownership(
    customer_id: int,
    account_number: str,
) -> bool:

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT 1
                FROM accounts
                WHERE customer_id = %s
                  AND account_number = %s
                """,
                (customer_id, account_number),
            )

            return cur.fetchone() is not None


def get_customer_accounts(customer_id: int) -> list:

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT account_number, account_type
                FROM accounts
                WHERE customer_id = %s
                ORDER BY account_id
                """,
                (customer_id,),
            )

            rows = cur.fetchall()

    return [
        {
            "account_number": row[0],
            "account_type": row[1],
        }
        for row in rows
    ]
