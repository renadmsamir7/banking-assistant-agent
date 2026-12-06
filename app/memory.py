
from collections import deque


class ConversationMemory:

    def __init__(
        self,
        customer_id: int,
        max_turns: int = 10,
    ):

        self.customer_id = customer_id

        self.messages = deque(
            maxlen=max_turns * 2
        )

    def add_user_message(self, content: str):

        self.messages.append({
            "role": "user",
            "content": content,
        })

    def add_assistant_message(self, content: str):

        self.messages.append({
            "role": "assistant",
            "content": content,
        })

    def get_history(self) -> list:

        return [
            message.copy()
            for message in self.messages
        ]

    def clear(self):

        self.messages.clear()
