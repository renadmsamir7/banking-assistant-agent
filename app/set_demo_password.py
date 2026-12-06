
from getpass import getpass

from app.auth import hash_password
from app.db import get_connection


def set_demo_password():
    password = getpass("Enter demo password: ")
    confirmation = getpass("Confirm demo password: ")

    if password != confirmation:
        print("Passwords do not match.")
        return

    if len(password) < 12:
        print("Password must contain at least 12 characters.")
        return

    password_hash = hash_password(password)

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                UPDATE customers
                SET password_hash = %s
                WHERE customer_id = %s
                """,
                (password_hash, 1),
            )

            if cur.rowcount == 0:
                print("Customer not found.")
                return

    print("Demo customer password updated successfully.")


if __name__ == "__main__":
    set_demo_password()
