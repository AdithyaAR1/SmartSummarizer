from datetime import date


class UsageLimitError(Exception):
    pass


# Simple in-memory limits, reset every day (replace with Redis later).
MAX_CHARS = 200_000          # per visitor, per day
MAX_CHARS_TOTAL = 1_000_000  # everyone together, per day, so the API bill stays small

_day = None
_total = 0
USER_LIMITS = {}


def check_and_consume_usage(user_id: str, chars: int):
    global _day, _total

    if _day != date.today():
        _day = date.today()
        _total = 0
        USER_LIMITS.clear()

    used = USER_LIMITS.get(user_id, 0)

    if used + chars > MAX_CHARS:
        raise UsageLimitError("You have reached today's limit. Please try again tomorrow, or use a shorter file.")
    if _total + chars > MAX_CHARS_TOTAL:
        raise UsageLimitError("This demo has reached its limit for today. Please try again tomorrow.")

    USER_LIMITS[user_id] = used + chars
    _total += chars
