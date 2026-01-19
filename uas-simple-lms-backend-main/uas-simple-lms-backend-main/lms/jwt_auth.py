from ninja.security import HttpBearer
from django.contrib.auth import get_user_model

from .auth_utils import decode_jwt

User = get_user_model()


class JWTAuth(HttpBearer):
    def authenticate(self, request, token: str):
        """
        Dipakai Django Ninja untuk endpoint yang butuh auth.
        Return user kalau token valid, None kalau tidak (-> 401).
        """
        try:
            payload = decode_jwt(token)
        except Exception:
            return None  # akan dianggap 401 Unauthorized

        try:
            user = User.objects.get(id=payload["user_id"])
        except User.DoesNotExist:
            return None

        # simpan ke request untuk dipakai RBAC
        request.user = user
        request.user_role = payload.get("role")
        return user
