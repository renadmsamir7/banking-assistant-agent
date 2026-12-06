
import logging
from getpass import getpass

from app.auth import authenticate_customer

from app.token_service import (
    create_access_token,
    verify_access_token,
)

from app.response_formatter import answer_question
from app.persistent_memory import PersistentConversationMemory
from app.conversation_repository import list_conversations


logging.basicConfig(level=logging.WARNING)
logger = logging.getLogger(__name__)


def show_help():

    print("\n=== Available Commands ===\n")
    print("new           - Start a new conversation")
    print("history       - List saved conversations")
    print("open ID       - Open an existing conversation")
    print("rename TITLE  - Rename the active conversation")
    print("delete ID     - Delete a conversation")
    print("clear         - Clear the active conversation")
    print("help          - Show available commands")
    print("exit          - Log out")
    print()


def show_conversations(memory):

    conversations = memory.get_conversations()

    if not conversations:
        print("\nNo saved conversations.\n")
        return

    print("\n=== Saved Conversations ===\n")

    for conversation in conversations:

        conversation_id = conversation["conversation_id"]
        title = conversation["title"]
        updated_at = conversation["updated_at"][:10]

        active = (
            " [ACTIVE]"
            if conversation_id == memory.conversation_id
            else ""
        )

        print(
            f"{conversation_id}. {title} "
            f"({updated_at}){active}"
        )

    print()


def show_messages(memory):

    history = memory.get_history()

    if not history:
        print("\nThis conversation is empty.\n")
        return

    print("\n=== Recent Conversation History ===\n")

    for message in history:

        role = (
            "You"
            if message["role"] == "user"
            else "Assistant"
        )

        print(f"{role}: {message['content']}\n")


def main():

    print("\n=== AI Banking Assistant ===\n")

    # Customer authentication
    email = input("Email: ").strip()
    password = getpass("Password: ")

    customer = authenticate_customer(email, password)

    if customer is None:
        print("Invalid email or password.")
        return

    customer_id = customer["customer_id"]

    token = create_access_token(customer_id)

    # Restore the most recent conversation
    conversations = list_conversations(customer_id)

    if conversations:

        latest_id = conversations[0]["conversation_id"]

        memory = PersistentConversationMemory(
            customer_id=customer_id,
            conversation_id=latest_id,
        )

    else:

        memory = PersistentConversationMemory(
            customer_id=customer_id
        )

    print(f"\nWelcome, {customer['full_name']}!")
    print("How can I help you today?")
    print("Type 'help' to see available commands.")
    print("Type 'exit' to log out.\n")

    if conversations:

        print(
            f"Restored conversation "
            f"#{memory.conversation_id}."
        )

        show_messages(memory)

    # Main conversation loop
    while True:

        if verify_access_token(token) != customer_id:
            print("Session expired. Please log in again.")
            break

        question = input("You: ").strip()

        if not question:
            continue

        if verify_access_token(token) != customer_id:
            print("Session expired. Please log in again.")
            break

        command = question.lower()

        try:

            # Exit without deleting saved history
            if command in ("exit", "quit"):

                print(
                    "\nAssistant: Goodbye! "
                    "Saved conversations are available "
                    "when you log in again."
                )

                break

            # Show available commands
            elif command == "help":

                show_help()
                continue

            # List conversations
            elif command == "history":

                show_conversations(memory)
                continue

            # Start a new conversation
            elif command == "new":

                conversation_id = memory.new_conversation()

                print(
                    f"\nAssistant: Created conversation "
                    f"#{conversation_id}.\n"
                )

                continue

            # Open an existing conversation
            elif command.startswith("open "):

                conversation_id = int(
                    question.split(maxsplit=1)[1]
                )

                memory.switch_conversation(
                    conversation_id
                )

                print(
                    f"\nAssistant: Opened conversation "
                    f"#{conversation_id}."
                )

                show_messages(memory)
                continue

            # Rename the active conversation
            elif command.startswith("rename "):

                title = question.split(maxsplit=1)[1]

                memory.rename(title)

                print(
                    "\nAssistant: Conversation renamed.\n"
                )

                continue

            # Delete a conversation
            elif command.startswith("delete "):

                conversation_id = int(
                    question.split(maxsplit=1)[1]
                )

                confirmation = input(
                    f"Delete conversation "
                    f"#{conversation_id}? (y/n): "
                ).strip().lower()

                if confirmation != "y":
                    print("\nDeletion cancelled.\n")
                    continue

                if verify_access_token(token) != customer_id:
                    print("Session expired.")
                    break

                memory.delete(conversation_id)

                print(
                    "\nAssistant: Conversation deleted.\n"
                )

                continue

            # Clear the active conversation
            elif command == "clear":

                confirmation = input(
                    "Clear all messages in this "
                    "conversation? (y/n): "
                ).strip().lower()

                if confirmation != "y":
                    print("\nOperation cancelled.\n")
                    continue

                if verify_access_token(token) != customer_id:
                    print("Session expired.")
                    break

                memory.clear()

                print(
                    "\nAssistant: Conversation "
                    "history cleared.\n"
                )

                continue

            # Retrieve context from PostgreSQL
            history = memory.get_history()

            # Generate AI response
            answer = answer_question(
                question,
                token,
                history,
            )

            # Verify session before saving
            if verify_access_token(token) != customer_id:
                print("Session expired.")
                break

            # NEW: Save both messages atomically
            memory.add_turn(
                question,
                answer,
            )

            # Automatically title new conversations
            # A title failure must not hide a saved answer
            if not history:

                try:

                    for conversation in memory.get_conversations():

                        if (
                            conversation["conversation_id"]
                            == memory.conversation_id
                            and conversation["title"]
                            == "New conversation"
                        ):

                            title = question[:60]

                            if len(question) > 60:
                                title += "..."

                            memory.rename(title)
                            break

                except Exception as error:

                    logger.warning(
                        "Conversation title update failed: %s",
                        type(error).__name__,
                    )

            # Display the successfully saved response
            print(f"\nAssistant: {answer}\n")

        except PermissionError:

            print("\nAssistant: Access denied.\n")

        except ValueError:

            print("\nAssistant: Invalid command or value.\n")

        except Exception as error:

            logger.warning(
                "Chat operation failed: %s",
                type(error).__name__,
            )

            print(
                "\nAssistant: Something went wrong. "
                "Please try again.\n"
            )


if __name__ == "__main__":

    try:

        main()

    except (KeyboardInterrupt, EOFError):

        print("\nSession ended. Goodbye!")

    except Exception as error:

        logger.error(
            "Application startup failed: %s",
            type(error).__name__,
        )

        print(
            "\nUnable to start the banking assistant. "
            "Please check the application services."
        )
