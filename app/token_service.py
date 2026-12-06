
import os
from datetime import datetime, timedelta, timezone

import jwt
from dotenv import load_dotenv


load_dotenv()

SECRET_KEY = os.getenv("JWT_SECRET_KEY")
ALGORITHM = "HS256"

EXPIRATION_MINUTES = int(
    os.getenv("JWT_EXPIRATION_MINUTES", "30")
)

if not SECRET_KEY or len(SECRET_KEY) < 64:
    raise RuntimeError("JWT secret key is missing or too short")


def create_access_token(customer_id: int) -> str:

    now = datetime.now(timezone.utc)

    payload = {
        "sub": str(customer_id),
        "iat": now,
        "exp": now + timedelta(
            minutes=EXPIRATION_MINUTES
        ),
    }

    return jwt.encode(
        payload,
        SECRET_KEY,
        algorithm=ALGORITHM,
    )


def verify_access_token(token: str) -> int | None:

    try:
        payload = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM],
            options={
                "require": ["sub", "iat", "exp"]
            },
        )

        customer_id = int(payload["sub"])

        return customer_id if customer_id > 0 else None

    except (
        jwt.InvalidTokenError,
        ValueError,
        TypeError,
    ):
        return None
