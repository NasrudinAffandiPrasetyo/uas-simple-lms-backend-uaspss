# lms/auth_utils.py

from datetime import datetime, timedelta

import jwt
from django.conf import settings
from django.contrib.auth.hashers import make_password, check_password

JWT_ALGORITHM = "HS256"
JWT_EXPIRE_MINUTES = 15  # bisa kamu kecilkan nanti untuk demo expired token


def hash_password(raw_password: str) -> str:
    """Hash password sebelum disimpan di database."""
    return make_password(raw_password)


def verify_password(raw_password: str, hashed_password: str) -> bool:
    """Bandingkan password input dengan hash di database."""
    return check_password(raw_password, hashed_password)


def create_jwt(user):
    """Buat JWT token dengan exp & role user."""
    payload = {
        "user_id": user.id,
        "username": user.username,
        "role": user.role,
        "exp": datetime.utcnow() + timedelta(minutes=JWT_EXPIRE_MINUTES),
        "iat": datetime.utcnow(),
    }
    return jwt.encode(payload, settings.SECRET_KEY, algorithm=JWT_ALGORITHM)


def decode_jwt(token: str):
    """Decode JWT token, akan raise error kalau expired / invalid."""
    return jwt.decode(token, settings.SECRET_KEY, algorithms=[JWT_ALGORITHM])
