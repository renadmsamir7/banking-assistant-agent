
from app.conversation_repository import (
    create_conversation,
    verify_conversation_ownership,
    save_message,
    save_turn,
    get_conversation_history,
    list_conversations,
    rename_conversation,
    clear_conversation,
    delete_conversation,
)


class PersistentConversationMemory:

    def __init__(
        self,
        customer_id: int,
        conversation_id: int | None = None,
        max_turns: int = 10,
    ):

        if not 1 <= max_turns <= 500:
            raise ValueError("Invalid memory limit")

        self.customer_id = customer_id
        self.max_turns = max_turns

        # Create a new conversation
        if conversation_id is None:

            self.conversation_id = create_conversation(
                self.customer_id
            )

        # Restore an existing conversation
        else:

            if not verify_conversation_ownership(
                self.customer_id,
                conversation_id,
            ):
                raise PermissionError("Access denied")

            self.conversation_id = conversation_id

    # Save a user message individually
    def add_user_message(self, content: str):

        return save_message(
            self.customer_id,
            self.conversation_id,
            "user",
            content,
        )

    # Save an assistant message individually
    def add_assistant_message(self, content: str):

        return save_message(
            self.customer_id,
            self.conversation_id,
            "assistant",
            content,
        )

    # NEW: Atomically save a complete conversation turn
    def add_turn(
        self,
        user_message: str,
        assistant_message: str,
    ) -> dict:

        return save_turn(
            self.customer_id,
            self.conversation_id,
            user_message,
            assistant_message,
        )

    # Retrieve recent conversation context
    def get_history(self) -> list:

        return get_conversation_history(
            self.customer_id,
            self.conversation_id,
            limit=self.max_turns * 2,
        )

    # Retrieve available conversations
    def get_conversations(self) -> list:

        return list_conversations(
            self.customer_id
        )

    # Start a new conversation
    def new_conversation(
        self,
        title: str = "New conversation",
    ) -> int:

        self.conversation_id = create_conversation(
            self.customer_id,
            title,
        )

        return self.conversation_id

    # Switch to an existing conversation
    def switch_conversation(
        self,
        conversation_id: int,
    ):

        if not verify_conversation_ownership(
            self.customer_id,
            conversation_id,
        ):
            raise PermissionError("Access denied")

        self.conversation_id = conversation_id

    # Rename the active conversation
    def rename(self, title: str):

        success = rename_conversation(
            self.customer_id,
            self.conversation_id,
            title,
        )

        if not success:
            raise PermissionError("Access denied")

    # Clear the active conversation history
    def clear(self):

        success = clear_conversation(
            self.customer_id,
            self.conversation_id,
        )

        if not success:
            raise PermissionError("Access denied")

    # Delete a conversation
    def delete(self, conversation_id: int):

        success = delete_conversation(
            self.customer_id,
            conversation_id,
        )

        if not success:
            raise PermissionError("Access denied")

        # Create a replacement if the active chat
        # was deleted
        if conversation_id == self.conversation_id:

            self.new_conversation()
