
from app.memory import ConversationMemory


def test_store_user_message():

    memory = ConversationMemory(customer_id=1)

    memory.add_user_message(
        "What is my balance?"
    )

    assert memory.get_history() == [
        {
            "role": "user",
            "content": "What is my balance?",
        }
    ]


def test_store_assistant_message():

    memory = ConversationMemory(customer_id=1)

    memory.add_assistant_message(
        "Your balance is 1750.00"
    )

    assert memory.get_history() == [
        {
            "role": "assistant",
            "content": "Your balance is 1750.00",
        }
    ]


def test_conversation_order():

    memory = ConversationMemory(customer_id=1)

    memory.add_user_message("Hello")
    memory.add_assistant_message("Hello, Sara!")
    memory.add_user_message("What is my balance?")

    history = memory.get_history()

    assert len(history) == 3
    assert history[0]["role"] == "user"
    assert history[1]["role"] == "assistant"
    assert history[2]["role"] == "user"


def test_customer_memory_isolation():

    customer_one = ConversationMemory(
        customer_id=1
    )

    customer_two = ConversationMemory(
        customer_id=2
    )

    customer_one.add_user_message(
        "What is my balance?"
    )

    customer_two.add_user_message(
        "Show my spending history."
    )

    assert len(customer_one.get_history()) == 1
    assert len(customer_two.get_history()) == 1

    assert (
        customer_one.get_history()[0]["content"]
        == "What is my balance?"
    )

    assert (
        customer_two.get_history()[0]["content"]
        == "Show my spending history."
    )


def test_clear_memory():

    memory = ConversationMemory(customer_id=1)

    memory.add_user_message("Hello")
    memory.add_assistant_message("Welcome!")

    memory.clear()

    assert memory.get_history() == []


def test_memory_limit():

    memory = ConversationMemory(
        customer_id=1,
        max_turns=2,
    )

    memory.add_user_message("Question 1")
    memory.add_assistant_message("Answer 1")

    memory.add_user_message("Question 2")
    memory.add_assistant_message("Answer 2")

    memory.add_user_message("Question 3")
    memory.add_assistant_message("Answer 3")

    history = memory.get_history()

    assert len(history) == 4

    assert history[0]["content"] == "Question 2"
    assert history[-1]["content"] == "Answer 3"


def test_history_copy_protection():

    memory = ConversationMemory(customer_id=1)

    memory.add_user_message("Original message")

    history = memory.get_history()

    history[0]["content"] = "Modified message"

    assert (
        memory.get_history()[0]["content"]
        == "Original message"
    )


def test_clear_does_not_affect_other_customer():

    customer_one = ConversationMemory(
        customer_id=1
    )

    customer_two = ConversationMemory(
        customer_id=2
    )

    customer_one.add_user_message("Message one")
    customer_two.add_user_message("Message two")

    customer_one.clear()

    assert customer_one.get_history() == []

    assert len(customer_two.get_history()) == 1
