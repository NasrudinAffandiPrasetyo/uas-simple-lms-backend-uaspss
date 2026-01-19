from typing import List

from django.contrib.auth import get_user_model
from django.core.cache import cache
from ninja import Router
from ninja.errors import HttpError

from .auth_utils import create_jwt, hash_password, verify_password
from .jwt_auth import JWTAuth
from .models import Course
from .rbac import require_role
from .schemas import (
    CourseCreateSchema,
    CourseSchema,
    LoginSchema,
    UserRegisterSchema,
)
from .utils.rate_limit import rate_limit_login

router = Router(tags=["lms"])

User = get_user_model()
COURSE_LIST_CACHE_KEY = "courses:list"


# ========== AUTH ==========

@router.post("/auth/register")
def register(request, data: UserRegisterSchema):
    if User.objects.filter(username=data.username).exists():
        raise HttpError(400, "Username already exists")

    user = User.objects.create(
        username=data.username,
        password=hash_password(data.password),
        role=data.role,
    )
    return {"id": user.id, "username": user.username, "role": user.role}


@router.post("/auth/login")
def login(request, data: LoginSchema):
    # Rate limiting berdasarkan IP
    client_ip = request.META.get("REMOTE_ADDR", "unknown")
    rate_limit_login(client_ip)

    try:
        user = User.objects.get(username=data.username)
    except User.DoesNotExist:
        raise HttpError(401, "Invalid credentials")

    if not verify_password(data.password, user.password):
        raise HttpError(401, "Invalid credentials")

    token = create_jwt(user)
    return {"access_token": token, "token_type": "bearer"}


# ========== COURSES (CRUD minimal) ==========

@router.get("/courses", response=List[CourseSchema])
def list_courses(request):
    """
    GET /api/lms/courses
    - Public (tanpa auth)
    - Hasilnya di-cache di Redis
    """
    data = cache.get(COURSE_LIST_CACHE_KEY)
    if data is not None:
        return data

    qs = Course.objects.all()
    data = [
        CourseSchema(
            id=c.id,
            title=c.title,
            description=c.description,
            created_at=c.created_at,
        ).model_dump()
        for c in qs
    ]
    cache.set(COURSE_LIST_CACHE_KEY, data, timeout=60)  # cache 60 detik
    return data


@router.post("/courses", auth=JWTAuth(), response=CourseSchema)
@require_role("admin", "dosen")
def create_course(request, data: CourseCreateSchema):
    """
    POST /api/lms/courses
    - Hanya admin & dosen (RBAC)
    - Menghapus cache list course
    """
    course = Course.objects.create(**data.dict())
    cache.delete(COURSE_LIST_CACHE_KEY)
    return course


@router.delete("/courses/{course_id}", auth=JWTAuth())
@require_role("admin", "dosen")
def delete_course(request, course_id: int):
    """
    DELETE /api/lms/courses/{id}
    - Hanya admin & dosen
    - Menghapus cache list course
    """
    deleted, _ = Course.objects.filter(id=course_id).delete()
    if not deleted:
        raise HttpError(404, "Course not found")

    cache.delete(COURSE_LIST_CACHE_KEY)
    return {"success": True}


# ========== TEST SESSION (Redis) ==========

@router.get("/test-session")
def test_session(request):
    """
    GET /api/lms/test-session
    - Naikkan counter di session, disimpan di Redis
    """
    count = request.session.get("count", 0) + 1
    request.session["count"] = count
    return {"session_counter": count}
