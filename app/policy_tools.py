
import json
from urllib.request import Request, urlopen


def ask_bank_policy(question: str) -> dict:
    url = "http://127.0.0.1:8001/ask"

    data = json.dumps({
        "question": question
    }).encode("utf-8")

    request = Request(
        url,
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    with urlopen(request, timeout=120) as response:
        return json.load(response)

