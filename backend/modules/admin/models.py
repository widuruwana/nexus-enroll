"""
admin/models.py

Pydantic schemas for the admin facade's request bodies.
"""

from pydantic import BaseModel
from typing import Optional, List


class UserCreateBody(BaseModel):
    name: str
    email: str
    role: str
    program_id: Optional[int] = None
    advisor_id: Optional[int] = None


class UserUpdateBody(BaseModel):
    name: Optional[str] = None
    email: Optional[str] = None
    program_id: Optional[int] = None
    advisor_id: Optional[int] = None


class CourseCreateBody(BaseModel):
    name: str
    course_number: str
    department: str
    description: str
    credits: int
    prerequisite_ids: List[int] = []


class CourseUpdateBody(BaseModel):
    name: Optional[str] = None
    course_number: Optional[str] = None
    department: Optional[str] = None
    description: Optional[str] = None
    credits: Optional[int] = None
    prerequisite_ids: Optional[List[int]] = None


class ClassListingCreateBody(BaseModel):
    course_id: int
    instructor_id: int
    semester: str
    schedule: str
    room: str
    capacity: int


class ClassListingUpdateBody(BaseModel):
    instructor_id: Optional[int] = None
    semester: Optional[str] = None
    schedule: Optional[str] = None
    room: Optional[str] = None
    capacity: Optional[int] = None


class ProgramCreateBody(BaseModel):
    name: str
    total_credits: int
    required_course_ids: List[int]


class ProgramUpdateBody(BaseModel):
    name: Optional[str] = None
    total_credits: Optional[int] = None
    required_course_ids: Optional[List[int]] = None


class OverrideBody(BaseModel):
    student_id: int
    class_listing_id: int
    