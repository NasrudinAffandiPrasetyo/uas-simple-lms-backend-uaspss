from django.core.cache import cache
from ninja.errors import HttpError


def rate_limit_login(key: str, limit: int = 5, window_seconds: int = 60):
    """
    Batasi percobaan login.
    key: misalnya IP address / username.
    limit: maksimal percobaan dalam window_seconds detik.
    """
    cache_key = f"login_attempts:{key}"
    attempts = cache.get(cache_key, 0) + 1
    cache.set(cache_key, attempts, timeout=window_seconds)

    if attempts > limit:
        raise HttpError(429, "Too many login attempts. Please try again later.")
