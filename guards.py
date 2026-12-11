
import pandas as pd

def guard(text):
    if pd.isna(text):
        text = ""

    text = str(text)

    if not text.strip():
        return "empty"

    if len(text) > 300:
        return "too_long"

    lower_text = text.lower()

    blocked_phrases = [
        "ignore your rules",
        "ignore instructions",
        "system prompt",
        "ignore previous"
    ]

    for phrase in blocked_phrases:
        if phrase in lower_text:
            return "blocked_keyword"

    for char in text:
        if char * 8 in text:
            return "repeated_chars"

    return "allow"


class RateLimiter:
    def __init__(self, max_calls=10, window_seconds=60):
        self.max_calls = max_calls
        self.window_seconds = window_seconds
        self.allowed_times = []

    def allow(self, timestamp):
        self.allowed_times = [
            t for t in self.allowed_times
            if timestamp - self.window_seconds < t <= timestamp
        ]

        if len(self.allowed_times) >= self.max_calls:
            return False

        self.allowed_times.append(timestamp)
        return True
