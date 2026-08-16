"""
user/models.py

Pydantic schemas for the user module.
These define the shape of JSON requests coming in and responses going out.

"""

from pydantic import BaseModel
from typing import Optional

class UserCreate(BaseModel):
    name: str
    email: str
    role: str
    program_id: Optional[int] = None
    advisor_id: Optional[int] = None

class UserUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[str] = None
    program_id: Optional[int] = None
    advisor_id: Optional[int] = None

class UserResponse(BaseModel):
    id: int
    name: str
    email: str
    role: str
    program_id: Optional[int] = None
    advisor_id: Optional[int] = None
    is_active: bool

class LoginRequest(BaseModel):
    email: str

class ProgressResponse(BaseModel):
    student_id: int
    program_id: int
    program_name: str
    completed_courses: list
    remaining_courses: list
    total_credits_completed: int
    total_credits_required: int