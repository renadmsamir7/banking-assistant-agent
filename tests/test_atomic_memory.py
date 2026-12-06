
from unittest.mock import patch

import pytest
from psycopg import DataError

from app.conversation_repository import (
    create_conversation,
    save_turn,
    get_conversation_history,
    delete_conversation,
)

from app.persistent_memory import (
    PersistentConversationMemory,
)


CUSTOMER_ID = 1
OTHER_CUSTOMER_ID = 2


@pytest.fixture
def conversation():

    conversation_id = create_conversation(
        CUSTOMER_ID,
        "Atomic transaction test",
    )

    yield conversation_id

    # Remove only the test conversation
    delete_conversation(
        CUSTOMER_ID,
        conversation_id,
    )


@pytest.mark.integration
def test_save_complete_turn(conversation):

    result = save_turn(
        CUSTOMER_ID,
        conversation,
        "What is my balance?",
        "Your balance is 1750.00.",
    )

    assert result["user_message_id"] > 0
    assert result["assistant_message_id"] > 0

    assert (
        result["assistant_message_id"]
        > result["user_message_id"]
    )

    history = get_conversation_history(
        CUSTOMER_ID,
        conversation,
    )

    assert len(history) == 2

    assert history[0] == {
        "role": "user",
        "content": "What is my balance?",
    }

    assert history[1] == {
        "role": "assistant",
        "content": "Your balance is 1750.00.",
    }


@pytest.mark.integration
def test_multiple_atomic_turns(conversation):

    save_turn(
        CUSTOMER_ID,
        conversation,
        "Question 1",
        "Answer 1",
    )

    save_turn(
        CUSTOMER_ID,
        conversation,
        "Question 2",
        "Answer 2",
    )

    history = get_conversation_history(
        CUSTOMER_ID,
        conversation,
    )

    assert len(history) == 4

    assert [
        message["content"]
        for message in history
    ] == [
        "Question 1",
        "Answer 1",
        "Question 2",
        "Answer 2",
    ]


@pytest.mark.integration
def test_failed_turn_rolls_back(conversation):

    # PostgreSQL cannot store null characters.
    # Psycopg raises DataError for invalid text.

    with pytest.raises(DataError):

        save_turn(
            CUSTOMER_ID,
            conversation,
            "This question must not be saved.",
            "Invalid response\x00",
        )

    history = get_conversation_history(
        CUSTOMER_ID,
        conversation,
    )

    # Neither message should have been saved
    assert history == []


@pytest.mark.integration
def test_rollback_preserves_existing_history(
    conversation,
):

    save_turn(
        CUSTOMER_ID,
        conversation,
        "Original question",
        "Original answer",
    )

    original_history = get_conversation_history(
        CUSTOMER_ID,
        conversation,
    )

    with pytest.raises(DataError):

        save_turn(
            CUSTOMER_ID,
            conversation,
            "New question",
            "Invalid answer\x00",
        )

    current_history = get_conversation_history(
        CUSTOMER_ID,
        conversation,
    )

    # Existing messages must remain unchanged
    assert current_history == original_history


@pytest.mark.integration
def test_unauthorized_atomic_save(conversation):

    with pytest.raises(
        PermissionError,
        match="Access denied",
    ):

        save_turn(
            OTHER_CUSTOMER_ID,
            conversation,
            "Unauthorized question",
            "Unauthorized answer",
        )

    history = get_conversation_history(
        CUSTOMER_ID,
        conversation,
    )

    assert history == []


@pytest.mark.parametrize(
    "user_message",
    ["", "   "],
)
def test_empty_user_message(user_message):

    with pytest.raises(
        ValueError,
        match="User message cannot be empty",
    ):

        save_turn(
            CUSTOMER_ID,
            999,
            user_message,
            "Valid answer",
        )


@pytest.mark.parametrize(
    "assistant_message",
    ["", "   "],
)
def test_empty_assistant_message(assistant_message):

    with pytest.raises(
        ValueError,
        match="Assistant message cannot be empty",
    ):

        save_turn(
            CUSTOMER_ID,
            999,
            "Valid question",
            assistant_message,
        )


@patch("app.persistent_memory.save_turn")
@patch("app.persistent_memory.create_conversation")
def test_memory_add_turn(
    mock_create,
    mock_save,
):

    mock_create.return_value = 10

    mock_save.return_value = {
        "user_message_id": 20,
        "assistant_message_id": 21,
    }

    memory = PersistentConversationMemory(
        customer_id=CUSTOMER_ID
    )

    result = memory.add_turn(
        "What is my balance?",
        "Your balance is 1750.00.",
    )

    mock_save.assert_called_once_with(
        CUSTOMER_ID,
        10,
        "What is my balance?",
        "Your balance is 1750.00.",
    )

    assert result == {
        "user_message_id": 20,
        "assistant_message_id": 21,
    }


@patch("app.persistent_memory.save_turn")
@patch("app.persistent_memory.create_conversation")
def test_memory_propagates_save_failure(
    mock_create,
    mock_save,
):

    mock_create.return_value = 10

    mock_save.side_effect = PermissionError(
        "Access denied"
    )

    memory = PersistentConversationMemory(
        customer_id=CUSTOMER_ID
    )

    with pytest.raises(
        PermissionError,
        match="Access denied",
    ):

        memory.add_turn(
            "Test question",
            "Test answer",
        )


@pytest.mark.integration
def test_restore_atomically_saved_turn(conversation):

    memory = PersistentConversationMemory(
        customer_id=CUSTOMER_ID,
        conversation_id=conversation,
    )

    memory.add_turn(
        "Analyze my spending",
        "Total spending: 170.00",
    )

    restored_memory = PersistentConversationMemory(
        customer_id=CUSTOMER_ID,
        conversation_id=conversation,
    )

    assert restored_memory.get_history() == [
        {
            "role": "user",
            "content": "Analyze my spending",
        },
        {
            "role": "assistant",
            "content": "Total spending: 170.00",
        },
    ]
