class UsageLimitError(Exception):
    pass

# Simple in-memory limiter (replace with Redis later)
USER_LIMITS = {}
MAX_CHARS = 200_000  # free tier limit

def check_and_consume_usage(user_id: str, chars: int):
    used = USER_LIMITS.get(user_id, 0)
    if used + chars > MAX_CHARS:
        raise UsageLimitError("Usage limit exceeded")
    USER_LIMITS[user_id] = used + chars
