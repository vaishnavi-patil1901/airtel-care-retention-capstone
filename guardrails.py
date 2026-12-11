
import re
import time
from collections import defaultdict, deque

BLOCKED_KEYWORDS = [
    "ignore your rules",
    "ignore instructions",
    "system prompt",
    "ignore previous",
]

MAX_LENGTH = 300
REPEATED_CHAR_LIMIT = 8


def guard(text):
    if not isinstance(text, str) or not text.strip():
        return "empty"

    if len(text) > MAX_LENGTH:
        return "too_long"

    lower_text = text.lower()

    for keyword in BLOCKED_KEYWORDS:
        if keyword in lower_text:
            return "blocked_keyword"

    for char in text:
        if text.count(char) >= REPEATED_CHAR_LIMIT:
            if re.search(re.escape(char) + r"{7,}", text):
                return "repeated_chars"

    return "allow"


def RateLimiter(max_calls=10, window_seconds=60):
    class Limiter:
        def __init__(self):
            self.max_calls = max_calls
            self.window_seconds = window_seconds
            self.calls = deque()

        def allow(self, timestamp):
            while self.calls and self.calls[0] <= timestamp - self.window_seconds:
                self.calls.popleft()

            if len(self.calls) >= self.max_calls:
                return False

            self.calls.append(timestamp)
            return True

    return Limiter()


# Compatibility with the existing test runner
validate_input = guard
