from functools import wraps

from ninja.errors import HttpError


def require_role(*roles):
    """
    Contoh pemakaian:
        @require_role("admin", "dosen")
    """
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            user_role = getattr(request, "user_role", None)
            if user_role not in roles:
                raise HttpError(403, "Forbidden")
            return view_func(request, *args, **kwargs)
        return wrapper

    return decorator
