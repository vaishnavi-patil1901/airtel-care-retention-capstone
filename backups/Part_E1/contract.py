
import json

CONTRACT = {
    "reasoning": "string (one sentence)",
    "customer_name": "string or null",
    "product": "string or null",
    "issue_type": ["billing", "technical", "cancellation", "other"],
    "urgency": ["urgent", "normal", "low"],
    "refund_requested": "boolean",
    "amount_inr": "number or null"
}

def clean_for_prompt(text):
    return " ".join(text.replace("!", "").split())

def build_prompt(text, feedback=""):
    parts = [
        "Write only valid JSON following this contract.",
        json.dumps(CONTRACT, indent=2),
    ]

    if feedback:
        parts.append(feedback)

    parts.append("MESSAGE: " + clean_for_prompt(text))
    return "\\n".join(parts)

def parse(raw):
    try:
        result = json.loads(raw)
    except Exception as e:
        raise ValueError("Parse failure: " + str(e))

    if not isinstance(result, dict):
        raise ValueError("Parse failure: response must be a JSON object")

    return result

def check(result):
    problems = []

    for key, rule in CONTRACT.items():
        if key not in result:
            problems.append("Missing key: " + key)
            continue

        value = result[key]

        if key == "reasoning":
            if not isinstance(value, str):
                problems.append("reasoning must be a string")

        elif key in ["customer_name", "product"]:
            if value is not None and not isinstance(value, str):
                problems.append(key + " must be a string or null")

        elif key == "issue_type":
            if value not in rule:
                problems.append("issue_type must be one of " + str(rule))

        elif key == "urgency":
            if value not in rule:
                problems.append("urgency must be one of " + str(rule))

        elif key == "refund_requested":
            if not isinstance(value, bool):
                problems.append("refund_requested must be boolean")

        elif key == "amount_inr":
            if value is not None and (
                isinstance(value, bool) or not isinstance(value, (int, float))
            ):
                problems.append("amount_inr must be a number or null")

    extra_keys = set(result) - set(CONTRACT)
    if extra_keys:
        problems.append("Unexpected keys: " + str(sorted(extra_keys)))

    return problems
