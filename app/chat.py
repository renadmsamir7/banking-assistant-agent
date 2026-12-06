
from getpass import getpass

from app.auth import authenticate_customer

from app.token_service import (
    create_access_token,
    verify_access_token,
)

from app.response_formatter import answer_question
from app.memory import ConversationMemory


def main():

    print("\n=== AI Banking Assistant ===\n")

    # Step 1: Customer authentication
    email = input("Email: ")
    password = getpass("Password: ")

    customer = authenticate_customer(email, password)

    if customer is None:
        print("Invalid email or password.")
        return

    customer_id = customer["customer_id"]

    # Step 2: Generate authentication token
    token = create_access_token(customer_id)

    # Step 3: Initialize conversation memory
    memory = ConversationMemory(customer_id)

    print(f"\nWelcome, {customer['full_name']}!")
    print("How can I help you today?")
    print("Type 'exit' to end the conversation.")
    print("Type 'clear' to reset conversation memory.\n")

    # Step 4: Start the conversation
    try:
        while True:

            if verify_access_token(token) != customer_id:
                print("Session expired. Please log in again.")
                break

            question = input("You: ").strip()

            # Exit command
            if question.lower() in ("exit", "quit"):
                print("Assistant: Thank you. Goodbye!")
                break

            # Clear conversation memory
            if question.lower() == "clear":
                memory.clear()
                print(
                    "Assistant: Conversation history cleared.\n"
                )
                continue

            # Ignore empty messages
            if not question:
                continue

            # Step 5: Generate a context-aware answer
            answer = answer_question(
                question,
                token,
                memory.get_history(),
            )

            # Step 6: Save conversation messages
            memory.add_user_message(question)
            memory.add_assistant_message(answer)

            # Step 7: Display the response
            print(f"\nAssistant: {answer}\n")

    finally:
        memory.clear()


if __name__ == "__main__":
    main()
