from typing import Optional
from ninja import Schema
from datetime import datetime

class UserRegisterSchema(Schema):
    username: str
    password: str
    role: str  # "admin" | "dosen" | "mahasiswa"

class LoginSchema(Schema):
    username: str
    password: str

class CourseCreateSchema(Schema):
    title: str
    description: Optional[str] = None

class CourseSchema(Schema):
    id: int
    title: str
    description: Optional[str] = None
    created_at: Optional[datetime] = None  # ⬅️ dibuat opsional
