
from argon2 import PasswordHasher
from argon2.exceptions import (
    VerificationError,
    InvalidHashError,
)

from app.db import get_connection


password_hasher = PasswordHasher()


def hash_password(password: str) -> str:
    return password_hasher.hash(password)


def verify_password(
    password: str,
    password_hash: str | None,
) -> bool:

    if not password_hash:
        return False

    try:
        return password_hasher.verify(
            password_hash,
            password,
        )

    except (VerificationError, InvalidHashError):
        return False


def authenticate_customer(
    email: str,
    password: str,
) -> dict | None:

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT
                    customer_id,
                    full_name,
                    email,
                    password_hash
                FROM customers
                WHERE email = %s
                """,
                (email.strip(),),
            )

            customer = cur.fetchone()

    if customer is None:
        return None

    if not verify_password(password, customer[3]):
        return None

    return {
        "customer_id": customer[0],
        "full_name": customer[1],
        "email": customer[2],
    }
