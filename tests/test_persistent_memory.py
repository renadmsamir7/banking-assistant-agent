
from unittest.mock import patch

import pytest

from app.persistent_memory import PersistentConversationMemory


CUSTOMER_ID = 1
CONVERSATION_ID = 10


@pytest.fixture
def memory():

    with patch(
        "app.persistent_memory.create_conversation",
        return_value=CONVERSATION_ID,
    ):

        return PersistentConversationMemory(
            customer_id=CUSTOMER_ID
        )


@patch("app.persistent_memory.create_conversation")
def test_create_new_conversation(mock_create):

    mock_create.return_value = CONVERSATION_ID

    memory = PersistentConversationMemory(
        customer_id=CUSTOMER_ID
    )

    assert memory.customer_id == CUSTOMER_ID
    assert memory.conversation_id == CONVERSATION_ID

    mock_create.assert_called_once_with(CUSTOMER_ID)


@patch(
    "app.persistent_memory.verify_conversation_ownership"
)
def test_restore_existing_conversation(mock_verify):

    mock_verify.return_value = True

    memory = PersistentConversationMemory(
        customer_id=CUSTOMER_ID,
        conversation_id=CONVERSATION_ID,
    )

    assert memory.conversation_id == CONVERSATION_ID

    mock_verify.assert_called_once_with(
        CUSTOMER_ID,
        CONVERSATION_ID,
    )


@patch(
    "app.persistent_memory.verify_conversation_ownership"
)
def test_unauthorized_conversation_restore(mock_verify):

    mock_verify.return_value = False

    with pytest.raises(
        PermissionError,
        match="Access denied",
    ):

        PersistentConversationMemory(
            customer_id=2,
            conversation_id=CONVERSATION_ID,
        )


@patch("app.persistent_memory.save_message")
def test_save_user_message(mock_save, memory):

    memory.add_user_message("What is my balance?")

    mock_save.assert_called_once_with(
        CUSTOMER_ID,
        CONVERSATION_ID,
        "user",
        "What is my balance?",
    )


@patch("app.persistent_memory.save_message")
def test_save_assistant_message(mock_save, memory):

    memory.add_assistant_message(
        "Your balance is 1750.00."
    )

    mock_save.assert_called_once_with(
        CUSTOMER_ID,
        CONVERSATION_ID,
        "assistant",
        "Your balance is 1750.00.",
    )


@patch("app.persistent_memory.get_conversation_history")
def test_retrieve_conversation_history(
    mock_history,
    memory,
):

    mock_history.return_value = [
        {
            "role": "user",
            "content": "What is my balance?",
        },
        {
            "role": "assistant",
            "content": "Your balance is 1750.00.",
        },
    ]

    history = memory.get_history()

    assert len(history) == 2
    assert history[0]["role"] == "user"
    assert history[1]["role"] == "assistant"

    mock_history.assert_called_once_with(
        CUSTOMER_ID,
        CONVERSATION_ID,
        limit=20,
    )


@patch("app.persistent_memory.get_conversation_history")
@patch("app.persistent_memory.create_conversation")
def test_custom_memory_limit(
    mock_create,
    mock_history,
):

    mock_create.return_value = CONVERSATION_ID
    mock_history.return_value = []

    memory = PersistentConversationMemory(
        customer_id=CUSTOMER_ID,
        max_turns=5,
    )

    memory.get_history()

    mock_history.assert_called_once_with(
        CUSTOMER_ID,
        CONVERSATION_ID,
        limit=10,
    )


@pytest.mark.parametrize(
    "max_turns",
    [0, -1, 501],
)
def test_invalid_memory_limit(max_turns):

    with pytest.raises(ValueError):

        PersistentConversationMemory(
            customer_id=CUSTOMER_ID,
            max_turns=max_turns,
        )


@patch("app.persistent_memory.list_conversations")
def test_list_customer_conversations(
    mock_list,
    memory,
):

    mock_list.return_value = [
        {
            "conversation_id": 10,
            "title": "My finances",
        },
        {
            "conversation_id": 11,
            "title": "Spending analysis",
        },
    ]

    conversations = memory.get_conversations()

    assert len(conversations) == 2

    mock_list.assert_called_once_with(CUSTOMER_ID)


@patch("app.persistent_memory.create_conversation")
def test_start_new_conversation(mock_create, memory):

    mock_create.return_value = 20

    new_id = memory.new_conversation(
        "Spending analysis"
    )

    assert new_id == 20
    assert memory.conversation_id == 20

    mock_create.assert_called_once_with(
        CUSTOMER_ID,
        "Spending analysis",
    )


@patch(
    "app.persistent_memory.verify_conversation_ownership"
)
def test_switch_conversation(mock_verify, memory):

    mock_verify.return_value = True

    memory.switch_conversation(20)

    assert memory.conversation_id == 20

    mock_verify.assert_called_once_with(
        CUSTOMER_ID,
        20,
    )


@patch(
    "app.persistent_memory.verify_conversation_ownership"
)
def test_unauthorized_conversation_switch(
    mock_verify,
    memory,
):

    mock_verify.return_value = False

    with pytest.raises(
        PermissionError,
        match="Access denied",
    ):

        memory.switch_conversation(999)

    assert memory.conversation_id == CONVERSATION_ID


@patch("app.persistent_memory.rename_conversation")
def test_rename_conversation(mock_rename, memory):

    mock_rename.return_value = True

    memory.rename("Monthly expenses")

    mock_rename.assert_called_once_with(
        CUSTOMER_ID,
        CONVERSATION_ID,
        "Monthly expenses",
    )


@patch("app.persistent_memory.rename_conversation")
def test_unauthorized_rename(mock_rename, memory):

    mock_rename.return_value = False

    with pytest.raises(PermissionError):

        memory.rename("Unauthorized title")


@patch("app.persistent_memory.clear_conversation")
def test_clear_conversation(mock_clear, memory):

    mock_clear.return_value = True

    memory.clear()

    mock_clear.assert_called_once_with(
        CUSTOMER_ID,
        CONVERSATION_ID,
    )


@patch("app.persistent_memory.clear_conversation")
def test_unauthorized_clear(mock_clear, memory):

    mock_clear.return_value = False

    with pytest.raises(PermissionError):

        memory.clear()


@patch("app.persistent_memory.delete_conversation")
def test_delete_inactive_conversation(
    mock_delete,
    memory,
):

    mock_delete.return_value = True

    memory.delete(20)

    mock_delete.assert_called_once_with(
        CUSTOMER_ID,
        20,
    )

    assert memory.conversation_id == CONVERSATION_ID


@patch("app.persistent_memory.create_conversation")
@patch("app.persistent_memory.delete_conversation")
def test_delete_active_conversation(
    mock_delete,
    mock_create,
    memory,
):

    mock_delete.return_value = True
    mock_create.return_value = 30

    memory.delete(CONVERSATION_ID)

    mock_delete.assert_called_once_with(
        CUSTOMER_ID,
        CONVERSATION_ID,
    )

    assert memory.conversation_id == 30


@patch("app.persistent_memory.delete_conversation")
def test_unauthorized_deletion(mock_delete, memory):

    mock_delete.return_value = False

    with pytest.raises(
        PermissionError,
        match="Access denied",
    ):

        memory.delete(999)

    assert memory.conversation_id == CONVERSATION_ID
