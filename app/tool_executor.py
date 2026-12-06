
import re

from app.agent import choose_tool

from app.banking_tools import (
    get_account_balance,
    get_customer_spending,
)

from app.analytics_tools import analyze_customer_spending
from app.authorization import get_customer_accounts
from app.policy_tools import ask_bank_policy
from app.token_service import verify_access_token

from app.context_router import (
    resolve_question,
    detect_direct_tool,
    detect_analysis_type,
)


ALLOWED_ANALYSIS_TYPES = {
    "summary",
    "total",
    "average",
    "count",
    "largest",
    "smallest",
    "breakdown",
}


def run_agent(
    question: str,
    token: str,
    history: list | None = None,
) -> dict:

    # Step 1: Authenticate the customer
    customer_id = verify_access_token(token)

    if customer_id is None:
        return {
            "error": "Authentication required"
        }

    # Step 2: Resolve contextual questions
    resolved_question = resolve_question(
        question,
        history,
    )

    # Step 3: Select the appropriate tool
    direct_tool = detect_direct_tool(
        resolved_question
    )

    if direct_tool:

        decision = {
            "name": direct_tool,
            "arguments": {},
        }

    else:

        routing_history = history

        if resolved_question != question:
            routing_history = None

        decision = choose_tool(
            resolved_question,
            routing_history,
        )

    if "error" in decision:
        return decision

    tool_name = decision.get("name")
    arguments = decision.get("arguments", {})

    if not isinstance(arguments, dict):
        arguments = {}

    # Step 4: Validate customer identity
    if tool_name in (
        "get_account_balance",
        "get_customer_spending",
        "analyze_customer_spending",
    ):

        matches = re.findall(
            r"\bcustomer\s*#?\s*(\d+)\b",
            resolved_question,
            flags=re.IGNORECASE,
        )

        if len(matches) > 1:
            return {
                "error": "Please specify only one customer"
            }

        if matches and int(matches[0]) != customer_id:
            return {
                "error": "Access denied"
            }

    # Tool 1: Banking policy
    if tool_name == "ask_bank_policy":

        result = ask_bank_policy(
            resolved_question
        )

    # Tool 2: Account balance
    elif tool_name == "get_account_balance":

        matches = re.findall(
            r"\bDEMO-\d{4}\b",
            resolved_question,
            flags=re.IGNORECASE,
        )

        if len(matches) > 1:
            return {
                "error": "Please specify only one account"
            }

        if len(matches) == 1:

            account_number = matches[0].upper()

        else:

            accounts = get_customer_accounts(
                customer_id
            )

            if not accounts:
                return {
                    "error": "No accounts found"
                }

            if len(accounts) > 1:
                return {
                    "error": "Please specify which account"
                }

            account_number = accounts[0]["account_number"]

        result = get_account_balance(
            account_number,
            customer_id,
        )

    # Tool 3: Customer spending history
    elif tool_name == "get_customer_spending":

        result = get_customer_spending(
            customer_id
        )

    # Tool 4: Intelligent spending analytics
    elif tool_name == "analyze_customer_spending":

        # Determine the requested analysis type
        analysis_type = detect_analysis_type(
            resolved_question
        )

        if analysis_type is None:
            analysis_type = arguments.get(
                "analysis_type",
                "summary",
            )

        # Validate the analysis type
        if (
            not isinstance(analysis_type, str)
            or analysis_type not in ALLOWED_ANALYSIS_TYPES
        ):
            return {
                "error": "Unsupported analysis type"
            }

        # Always use the authenticated customer ID
        result = analyze_customer_spending(
            customer_id
        )

        if "error" not in result:
            result["analysis_type"] = analysis_type

    else:

        return {
            "error": "Unknown tool"
        }

    # Step 5: Return the tool result
    return {
        "selected_tool": tool_name,
        "result": result,
    }
