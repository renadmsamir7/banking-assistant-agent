
import pytest

from app.conversation_repository import (
    create_conversation,
    verify_conversation_ownership,
    save_message,
    get_conversation_history,
    list_conversations,
    rename_conversation,
    clear_conversation,
    delete_conversation,
)


pytestmark = pytest.mark.integration

CUSTOMER_ID = 1
OTHER_CUSTOMER_ID = 2


@pytest.fixture
def conversation():

    conversation_id = create_conversation(
        CUSTOMER_ID,
        "Integration test conversation",
    )

    yield conversation_id

    # Clean up test data
    delete_conversation(
        CUSTOMER_ID,
        conversation_id,
    )


def test_create_conversation(conversation):

    assert isinstance(conversation, int)
    assert conversation > 0

    assert verify_conversation_ownership(
        CUSTOMER_ID,
        conversation,
    )


def test_save_and_retrieve_messages(conversation):

    save_message(
        CUSTOMER_ID,
        conversation,
        "user",
        "What is my balance?",
    )

    save_message(
        CUSTOMER_ID,
        conversation,
        "assistant",
        "Your balance is 1750.00.",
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


def test_empty_conversation(conversation):

    history = get_conversation_history(
        CUSTOMER_ID,
        conversation,
    )

    assert history == []


def test_history_limit(conversation):

    for number in range(1, 6):

        save_message(
            CUSTOMER_ID,
            conversation,
            "user",
            f"Question {number}",
        )

        save_message(
            CUSTOMER_ID,
            conversation,
            "assistant",
            f"Answer {number}",
        )

    history = get_conversation_history(
        CUSTOMER_ID,
        conversation,
        limit=4,
    )

    assert len(history) == 4

    assert history[0]["content"] == "Question 4"
    assert history[-1]["content"] == "Answer 5"


def test_list_conversations(conversation):

    conversations = list_conversations(
        CUSTOMER_ID
    )

    conversation_ids = [
        item["conversation_id"]
        for item in conversations
    ]

    assert conversation in conversation_ids


def test_rename_conversation(conversation):

    success = rename_conversation(
        CUSTOMER_ID,
        conversation,
        "Updated test conversation",
    )

    assert success is True

    conversations = list_conversations(
        CUSTOMER_ID
    )

    updated = next(
        item
        for item in conversations
        if item["conversation_id"] == conversation
    )

    assert (
        updated["title"]
        == "Updated test conversation"
    )


def test_clear_conversation(conversation):

    save_message(
        CUSTOMER_ID,
        conversation,
        "user",
        "Test message",
    )

    assert clear_conversation(
        CUSTOMER_ID,
        conversation,
    ) is True

    assert get_conversation_history(
        CUSTOMER_ID,
        conversation,
    ) == []

    assert verify_conversation_ownership(
        CUSTOMER_ID,
        conversation,
    ) is True


def test_delete_conversation(conversation):

    save_message(
        CUSTOMER_ID,
        conversation,
        "user",
        "Message to be deleted",
    )

    assert delete_conversation(
        CUSTOMER_ID,
        conversation,
    ) is True

    assert verify_conversation_ownership(
        CUSTOMER_ID,
        conversation,
    ) is False

    with pytest.raises(PermissionError):

        get_conversation_history(
            CUSTOMER_ID,
            conversation,
        )


def test_unauthorized_ownership(conversation):

    assert verify_conversation_ownership(
        OTHER_CUSTOMER_ID,
        conversation,
    ) is False


def test_unauthorized_history_retrieval(conversation):

    with pytest.raises(
        PermissionError,
        match="Access denied",
    ):

        get_conversation_history(
            OTHER_CUSTOMER_ID,
            conversation,
        )


def test_unauthorized_message_insertion(conversation):

    with pytest.raises(
        PermissionError,
        match="Access denied",
    ):

        save_message(
            OTHER_CUSTOMER_ID,
            conversation,
            "user",
            "Unauthorized message",
        )

    assert get_conversation_history(
        CUSTOMER_ID,
        conversation,
    ) == []


def test_unauthorized_rename(conversation):

    success = rename_conversation(
        OTHER_CUSTOMER_ID,
        conversation,
        "Unauthorized title",
    )

    assert success is False

    conversations = list_conversations(
        CUSTOMER_ID
    )

    original = next(
        item
        for item in conversations
        if item["conversation_id"] == conversation
    )

    assert (
        original["title"]
        == "Integration test conversation"
    )


def test_unauthorized_clear(conversation):

    save_message(
        CUSTOMER_ID,
        conversation,
        "user",
        "Protected message",
    )

    assert clear_conversation(
        OTHER_CUSTOMER_ID,
        conversation,
    ) is False

    history = get_conversation_history(
        CUSTOMER_ID,
        conversation,
    )

    assert len(history) == 1
    assert history[0]["content"] == "Protected message"


def test_unauthorized_delete(conversation):

    assert delete_conversation(
        OTHER_CUSTOMER_ID,
        conversation,
    ) is False

    assert verify_conversation_ownership(
        CUSTOMER_ID,
        conversation,
    ) is True


def test_conversation_list_isolation(conversation):

    conversations = list_conversations(
        OTHER_CUSTOMER_ID
    )

    conversation_ids = [
        item["conversation_id"]
        for item in conversations
    ]

    assert conversation not in conversation_ids


def test_invalid_message_role(conversation):

    with pytest.raises(
        ValueError,
        match="Invalid message role",
    ):

        save_message(
            CUSTOMER_ID,
            conversation,
            "system",
            "Invalid role",
        )


@pytest.mark.parametrize(
    "content",
    ["", "   "],
)
def test_empty_message_rejected(
    conversation,
    content,
):

    with pytest.raises(
        ValueError,
        match="Message cannot be empty",
    ):

        save_message(
            CUSTOMER_ID,
            conversation,
            "user",
            content,
        )


@pytest.mark.parametrize(
    "limit",
    [0, -1, 1001],
)
def test_invalid_history_limit(
    conversation,
    limit,
):

    with pytest.raises(ValueError):

        get_conversation_history(
            CUSTOMER_ID,
            conversation,
            limit=limit,
        )
