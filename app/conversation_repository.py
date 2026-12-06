
from app.db import get_connection


def create_conversation(
    customer_id: int,
    title: str = "New conversation",
) -> int:

    title = title.strip()[:255] or "New conversation"

    with get_connection() as conn:
        with conn.cursor() as cur:

            cur.execute(
                """
                INSERT INTO conversations (
                    customer_id,
                    title
                )
                VALUES (%s, %s)
                RETURNING conversation_id
                """,
                (customer_id, title),
            )

            return cur.fetchone()[0]


def verify_conversation_ownership(
    customer_id: int,
    conversation_id: int,
) -> bool:

    with get_connection() as conn:
        with conn.cursor() as cur:

            cur.execute(
                """
                SELECT 1
                FROM conversations
                WHERE conversation_id = %s
                AND customer_id = %s
                """,
                (conversation_id, customer_id),
            )

            return cur.fetchone() is not None


def save_message(
    customer_id: int,
    conversation_id: int,
    role: str,
    content: str,
) -> int:

    if role not in ("user", "assistant"):
        raise ValueError("Invalid message role")

    if not content.strip():
        raise ValueError("Message cannot be empty")

    with get_connection() as conn:
        with conn.cursor() as cur:

            cur.execute(
                """
                UPDATE conversations
                SET updated_at = CURRENT_TIMESTAMP
                WHERE conversation_id = %s
                AND customer_id = %s
                RETURNING conversation_id
                """,
                (conversation_id, customer_id),
            )

            if cur.fetchone() is None:
                raise PermissionError("Access denied")

            cur.execute(
                """
                INSERT INTO conversation_messages (
                    conversation_id,
                    role,
                    content
                )
                VALUES (%s, %s, %s)
                RETURNING message_id
                """,
                (conversation_id, role, content),
            )

            return cur.fetchone()[0]


# NEW: Save both messages in one transaction
def save_turn(
    customer_id: int,
    conversation_id: int,
    user_message: str,
    assistant_message: str,
) -> dict:

    if not user_message.strip():
        raise ValueError("User message cannot be empty")

    if not assistant_message.strip():
        raise ValueError("Assistant message cannot be empty")

    with get_connection() as conn:

        # Both messages must succeed in one transaction
        with conn.transaction():
            with conn.cursor() as cur:

                # Validate ownership and lock conversation
                cur.execute(
                    """
                    UPDATE conversations
                    SET updated_at = CURRENT_TIMESTAMP
                    WHERE conversation_id = %s
                    AND customer_id = %s
                    RETURNING conversation_id
                    """,
                    (conversation_id, customer_id),
                )

                if cur.fetchone() is None:
                    raise PermissionError("Access denied")

                # Insert user message
                cur.execute(
                    """
                    INSERT INTO conversation_messages (
                        conversation_id,
                        role,
                        content
                    )
                    VALUES (%s, 'user', %s)
                    RETURNING message_id
                    """,
                    (conversation_id, user_message),
                )

                user_message_id = cur.fetchone()[0]

                # Insert assistant message
                cur.execute(
                    """
                    INSERT INTO conversation_messages (
                        conversation_id,
                        role,
                        content
                    )
                    VALUES (%s, 'assistant', %s)
                    RETURNING message_id
                    """,
                    (conversation_id, assistant_message),
                )

                assistant_message_id = cur.fetchone()[0]

    return {
        "user_message_id": user_message_id,
        "assistant_message_id": assistant_message_id,
    }


def get_conversation_history(
    customer_id: int,
    conversation_id: int,
    limit: int = 20,
) -> list:

    if not 1 <= limit <= 1000:
        raise ValueError("Invalid history limit")

    with get_connection() as conn:
        with conn.cursor() as cur:

            cur.execute(
                """
                SELECT 1
                FROM conversations
                WHERE conversation_id = %s
                AND customer_id = %s
                FOR SHARE
                """,
                (conversation_id, customer_id),
            )

            if cur.fetchone() is None:
                raise PermissionError("Access denied")

            cur.execute(
                """
                SELECT
                    m.role,
                    m.content
                FROM conversation_messages AS m
                JOIN conversations AS c
                    ON m.conversation_id = c.conversation_id
                WHERE m.conversation_id = %s
                AND c.customer_id = %s
                ORDER BY m.message_id DESC
                LIMIT %s
                """,
                (
                    conversation_id,
                    customer_id,
                    limit,
                ),
            )

            rows = cur.fetchall()
            rows.reverse()

            return [
                {
                    "role": row[0],
                    "content": row[1],
                }
                for row in rows
            ]


def list_conversations(
    customer_id: int,
) -> list:

    with get_connection() as conn:
        with conn.cursor() as cur:

            cur.execute(
                """
                SELECT
                    conversation_id,
                    title,
                    created_at,
                    updated_at
                FROM conversations
                WHERE customer_id = %s
                ORDER BY updated_at DESC,
                         conversation_id DESC
                """,
                (customer_id,),
            )

            rows = cur.fetchall()

            return [
                {
                    "conversation_id": row[0],
                    "title": row[1],
                    "created_at": row[2].isoformat(),
                    "updated_at": row[3].isoformat(),
                }
                for row in rows
            ]


def rename_conversation(
    customer_id: int,
    conversation_id: int,
    title: str,
) -> bool:

    title = title.strip()[:255]

    if not title:
        raise ValueError("Title cannot be empty")

    with get_connection() as conn:
        with conn.cursor() as cur:

            cur.execute(
                """
                UPDATE conversations
                SET title = %s,
                    updated_at = CURRENT_TIMESTAMP
                WHERE conversation_id = %s
                AND customer_id = %s
                RETURNING conversation_id
                """,
                (
                    title,
                    conversation_id,
                    customer_id,
                ),
            )

            return cur.fetchone() is not None


def clear_conversation(
    customer_id: int,
    conversation_id: int,
) -> bool:

    with get_connection() as conn:
        with conn.cursor() as cur:

            cur.execute(
                """
                UPDATE conversations
                SET updated_at = CURRENT_TIMESTAMP
                WHERE conversation_id = %s
                AND customer_id = %s
                RETURNING conversation_id
                """,
                (conversation_id, customer_id),
            )

            if cur.fetchone() is None:
                return False

            cur.execute(
                """
                DELETE FROM conversation_messages
                WHERE conversation_id = %s
                """,
                (conversation_id,),
            )

            return True


def delete_conversation(
    customer_id: int,
    conversation_id: int,
) -> bool:

    with get_connection() as conn:
        with conn.cursor() as cur:

            cur.execute(
                """
                DELETE FROM conversations
                WHERE conversation_id = %s
                AND customer_id = %s
                RETURNING conversation_id
                """,
                (conversation_id, customer_id),
            )

            return cur.fetchone() is not None
